"""Import each STL in a folder, log mesh stats, and clay-render four views.

    blender -b --factory-startup -P blender/analyze_stl.py -- /path/to/stls [/path/to/review]
"""
import glob
import json
import os
import sys

import bmesh
import bpy
from mathutils import Vector


def args_after_dash():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def main():
    argv = args_after_dash()
    if not argv:
        raise SystemExit('Usage: blender -b --factory-startup -P analyze_stl.py -- /path/to/stls [/path/to/review]')
    src = os.path.abspath(argv[0])
    out = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(src, 'stl-review'))
    os.makedirs(out, exist_ok=True)
    report = {}
    paths = sorted(glob.glob(os.path.join(src, '*.stl')))
    if not paths:
        raise SystemExit('No .stl files in %s' % src)
    for path in paths:
        name = os.path.splitext(os.path.basename(path))[0]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.wm.stl_import(filepath=path)
        obj = bpy.context.selected_objects[0] if bpy.context.selected_objects else None
        if obj is None or len(obj.data.polygons) == 0:
            report[name] = {'error': 'no geometry'}
            continue
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        nonman = sum(1 for e in bm.edges if not e.is_manifold)
        boundary = sum(1 for e in bm.edges if e.is_boundary)
        bm.verts.ensure_lookup_table()
        seen = set()
        parts = []
        for v in bm.verts:
            if v.index in seen:
                continue
            stack = [v]
            seen.add(v.index)
            idx = []
            while stack:
                x = stack.pop()
                idx.append(x.index)
                for e in x.link_edges:
                    y = e.other_vert(x)
                    if y.index not in seen:
                        seen.add(y.index)
                        stack.append(y)
            cos = [bm.verts[i].co for i in idx]
            mn = Vector((min(c.x for c in cos), min(c.y for c in cos), min(c.z for c in cos)))
            mx = Vector((max(c.x for c in cos), max(c.y for c in cos), max(c.z for c in cos)))
            parts.append({'verts': len(idx), 'min': [round(c, 2) for c in mn], 'max': [round(c, 2) for c in mx]})
        parts.sort(key=lambda p: -p['verts'])
        bm.to_mesh(me)
        bm.free()
        cos = [v.co for v in me.vertices]
        mn = Vector((min(c.x for c in cos), min(c.y for c in cos), min(c.z for c in cos)))
        mx = Vector((max(c.x for c in cos), max(c.y for c in cos), max(c.z for c in cos)))
        size = mx - mn
        r = {
            'tris': len(me.polygons),
            'verts': len(me.vertices),
            'bbox_min': [round(c, 2) for c in mn],
            'bbox_max': [round(c, 2) for c in mx],
            'size': [round(c, 2) for c in size],
            'non_manifold_edges': nonman,
            'boundary_edges': boundary,
            'watertight': nonman == 0,
            'loose_parts': len(parts),
            'largest_parts': parts[:12],
        }
        for ax, i in (('X', 0), ('Y', 1), ('Z', 2)):
            for sgn, lim in ((-1, mn[i]), (1, mx[i])):
                area = sum(
                    p.area for p in me.polygons
                    if abs(p.normal[i] * sgn - 1) < 0.02 and abs(p.center[i] - lim) < 0.002 * size.length
                )
                r['flat_cap_%s%s' % ('-' if sgn < 0 else '+', ax)] = round(area, 2)
        report[name] = r

        obj.data.materials.clear()
        mat = bpy.data.materials.new('Clay')
        mat.use_nodes = True
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.75, 0.75, 0.75, 1)
        mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6
        obj.data.materials.append(mat)
        for p in obj.data.polygons:
            p.use_smooth = False
        sc = bpy.context.scene
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
        sc.eevee.taa_render_samples = 8
        sc.render.resolution_x, sc.render.resolution_y = 720, 720
        sc.view_settings.view_transform = 'Standard'
        world = bpy.data.worlds.new('w')
        sc.world = world
        world.use_nodes = True
        world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
        centre = (mn + mx) / 2
        length = size.length
        for light_name, loc, energy in (('k', (-1, -1.4, 1.2), 3.0), ('f', (1.3, -1, 0.4), 1.2), ('r', (0.3, 1.5, 1), 2.0)):
            lamp = bpy.data.lights.new(light_name, 'SUN')
            lamp.energy = energy
            obj_l = bpy.data.objects.new(light_name, lamp)
            sc.collection.objects.link(obj_l)
            obj_l.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam_data = bpy.data.cameras.new('c')
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = max(size.x, size.y, size.z) * 1.1
        cam = bpy.data.objects.new('c', cam_data)
        sc.collection.objects.link(cam)
        sc.camera = cam
        r['assumed_up_axis'] = 'XYZ'[r['size'].index(max(r['size']))]
        views = {'front': (0, -1, 0), 'three-quarter': (0.6, -0.8, 0), 'top': (0, 0, 1), 'side': (1, 0, 0)}
        for view_name, direction in views.items():
            direction = Vector(direction).normalized()
            cam.location = centre + direction * length * 2
            up = 'Z' if view_name != 'top' else 'Y'
            cam.rotation_euler = (centre - cam.location).to_track_quat('-Z', up).to_euler()
            sc.render.filepath = os.path.join(out, '%s-%s.png' % (name, view_name))
            bpy.ops.render.render(write_still=True)
        print('DONE', name)
    with open(os.path.join(out, 'stl-report.json'), 'w') as fh:
        json.dump(report, fh, indent=1)
    slim = {k: {kk: vv for kk, vv in v.items() if kk != 'largest_parts'} for k, v in report.items()}
    print(json.dumps(slim, indent=1))


if __name__ == '__main__':
    main()
