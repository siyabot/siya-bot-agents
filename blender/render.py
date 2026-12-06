"""Render Siya stills, a turnaround, or a short greeting clip. CPU, EEVEE Next.

    blender -b siya.blend -P blender/render.py -- <stills|turn|clip> [samples] [--out DIR] [--plain]

stills  — front, three-quarter and face close-up at 1920x1080, in the namaste rest pose.
turn    — front, three-quarter, side, back, plus a close-up, at 1280x720.
clip    — 60 frames at 12 fps, 720p: wave out of namaste, a squint-smile blink, back to namaste with a shy tilt.
--plain — skip the night-village backdrop (useful for a quick clay or lighting check).
CLIP_FRAMES=24,32,60  — render only those clip frames, as previews, then exit.

The open file must contain Siya_Rig. Output defaults to ./renders.
"""
import math
import os
import random
import sys
import time

import bpy
from mathutils import Matrix, Quaternion, Vector


def args_after_dash():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def srgb(h):
    c = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1,)


def emission_mat(name, hex_color, strength):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    emit = tree.nodes.new('ShaderNodeEmission')
    emit.inputs['Color'].default_value = srgb(hex_color)
    emit.inputs['Strength'].default_value = strength
    out = tree.nodes.new('ShaderNodeOutputMaterial')
    tree.links.new(emit.outputs[0], out.inputs[0])
    return mat


def princ_mat(name, hex_color, rough=0.8):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hex_color)
    b.inputs['Roughness'].default_value = rough
    return mat


def parse_args():
    argv = args_after_dash()
    out = 'renders'
    if '--out' in argv:
        i = argv.index('--out')
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    plain = False
    if '--plain' in argv:
        plain = True
        argv = [a for a in argv if a != '--plain']
    mode = argv[0] if argv else 'stills'
    samples = int(argv[1]) if len(argv) > 1 else 24
    return mode, samples, os.path.abspath(out), plain


def setup_render(scene, samples):
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    ee = scene.eevee
    ee.taa_render_samples = samples
    ee.use_shadows = True
    ee.use_raytracing = True
    ee.ray_tracing_options.resolution_scale = '2'
    ee.fast_gi_method = 'GLOBAL_ILLUMINATION'
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Punchy'
    scene.view_settings.exposure = 0.28
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new('CompositorNodeRLayers')
    glare = tree.nodes.new('CompositorNodeGlare')
    glare.glare_type = 'FOG_GLOW'
    glare.quality = 'HIGH'
    glare.mix = -0.85
    glare.threshold = 4.0
    glare.size = 7
    comp = tree.nodes.new('CompositorNodeComposite')
    tree.links.new(rl.outputs['Image'], glare.inputs['Image'])
    tree.links.new(glare.outputs['Image'], comp.inputs['Image'])
    world = bpy.data.worlds.new('Night')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = srgb('#1B2650')
    bg.inputs['Strength'].default_value = 0.55


def build_village(scene):
    random.seed(7)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    ground = bpy.context.object
    ground.name = 'Set_Snow'
    snow = princ_mat('Set_Snow', '#E9ECF6', 0.55)
    snow.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.3
    ground.data.materials.append(snow)
    warm = [emission_mat('Set_Bulb%d' % i, c, s) for i, (c, s) in enumerate(
        (('#FFB45A', 30), ('#FFC879', 24), ('#FF9E45', 26), ('#FFE0A8', 20))
    )]
    window = emission_mat('Set_Window', '#FFB766', 6.0)
    tree_mat = princ_mat('Set_Tree', '#1E3524', 0.9)
    wood = princ_mat('Set_House', '#3A2418', 0.9)
    roof = princ_mat('Set_Roof', '#E8ECF5', 0.6)
    setcol = bpy.data.collections.new('Set')
    scene.collection.children.link(setcol)

    def link(obj):
        for col in obj.users_collection:
            col.objects.unlink(obj)
        setcol.objects.link(obj)

    def add_sphere(loc, radius, mat):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=12, ring_count=6)
        obj = bpy.context.object
        obj.data.materials.append(mat)
        link(obj)
        return obj

    def village(sign):
        for hx in (-3.6, -2.0, 2.2, 3.8):
            depth = 6.5 + random.random() * 2.0
            bpy.ops.mesh.primitive_cube_add(size=1, location=(hx, sign * depth, 0.9))
            house = bpy.context.object
            house.scale = (1.4, 1.0, 1.8)
            house.data.materials.append(wood)
            link(house)
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.15, depth=0.9, location=(hx, sign * depth, 2.25))
            roof_obj = bpy.context.object
            roof_obj.rotation_euler = (0, 0, math.pi / 4)
            roof_obj.scale = (1.25, 0.9, 1)
            roof_obj.data.materials.append(roof)
            link(roof_obj)
            lamp = bpy.data.lights.new('Set_HouseGlow', 'POINT')
            lamp.energy = 90
            lamp.color = srgb('#FFB060')[:3]
            lamp.shadow_soft_size = 0.5
            lamp.use_shadow = False
            lamp_obj = bpy.data.objects.new('Set_HouseGlow', lamp)
            setcol.objects.link(lamp_obj)
            lamp_obj.location = (hx, sign * (depth - 1.3), 1.3)
            for wx in (-0.35, 0.35):
                bpy.ops.mesh.primitive_plane_add(size=0.34, location=(hx + wx, sign * (depth - 0.52), 1.05))
                pane = bpy.context.object
                pane.rotation_euler = (math.radians(90), 0, 0)
                pane.data.materials.append(window)
                link(pane)
            for i in range(14):
                t = i / 13
                x = hx - 0.8 + 1.6 * t
                z = 1.85 + 0.75 * (1 - abs(2 * t - 1))
                add_sphere((x, sign * (depth - 0.55), z), 0.028, random.choice(warm))
        for tx in (-1.2, 1.1, -2.8, 3.0, 0.2):
            depth = 4.0 + random.random() * 3.0
            bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.55, depth=1.9, location=(tx, sign * depth, 0.95))
            tree = bpy.context.object
            tree.data.materials.append(tree_mat)
            link(tree)
            for _ in range(40):
                a = random.random() * 2 * math.pi
                zt = random.random()
                rr = 0.55 * (1 - zt) + 0.02
                add_sphere((tx + rr * math.cos(a), sign * depth + rr * math.sin(a), 0.05 + 1.85 * zt), 0.022, random.choice(warm))
            add_sphere((tx, sign * depth, 1.98), 0.06, emission_mat('Set_Star', '#FFE3A0', 18))
        for lx in (-1.9, 2.4):
            add_sphere((lx, sign * 2.6, 1.55), 0.09, emission_mat('Set_Lamp', '#FFC27A', 16))
        flake = emission_mat('Set_SnowFlake', '#FFFFFF', 2.0)
        for _ in range(160):
            add_sphere((random.uniform(-3, 3), sign * random.uniform(0.6, 4.5), random.uniform(0.2, 2.6)), 0.006, flake)

    village(1)
    village(-1)


def area_light(scene, name, loc, energy, size, color, target=(0, 0, 0.55)):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.size = size
    data.color = srgb(color)[:3]
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return obj


def figure_height():
    deps = bpy.context.evaluated_depsgraph_get()
    z = 0
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and obj.name.startswith('Siya_') and not obj.hide_render:
            ev = obj.evaluated_get(deps)
            z = max(z, max((ev.matrix_world @ v.co).z for v in ev.data.vertices))
    return z


class Studio:
    def __init__(self, scene, samples, plain=False):
        self.scene = scene
        self.rig = bpy.data.objects['Siya_Rig']
        self.pose = self.rig.pose.bones
        setup_render(scene, samples)
        if not plain:
            build_village(scene)
        # Warm key and rims, soft fill. Tuned for the namaste greeting.
        self.key = area_light(scene, 'Key', (-1.4, -2.3, 1.9), 360, 2.2, '#FFC995')
        self.fill = area_light(scene, 'Fill', (2.0, -1.8, 0.9), 45, 2.5, '#FFE6D2')
        self.bounce = area_light(scene, 'Bounce', (0, -1.6, 0.05), 35, 2.0, '#FFF2E8', target=(0, 0, 0.45))
        self.rim_l = area_light(scene, 'RimL', (-1.6, 1.8, 1.6), 210, 1.0, '#FFB46E')
        self.rim_r = area_light(scene, 'RimR', (1.7, 1.6, 1.4), 210, 1.0, '#FFB46E')
        cam_data = bpy.data.cameras.new('Cam')
        self.cam = bpy.data.objects.new('Cam', cam_data)
        scene.collection.objects.link(self.cam)
        scene.camera = self.cam
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = 2.2
        self.cam_data = cam_data
        self.reset()
        self.height = figure_height()

    def lights_for(self, view):
        sign = 1 if view == 'front' else -1
        self.key.location = (-1.4 * sign, -2.3 * sign, 1.9)
        self.fill.location = (2.0 * sign, -1.8 * sign, 0.9)
        self.bounce.location = (0, -1.6 * sign, 0.05)
        self.rim_l.location = (-1.6 * sign, 1.8 * sign, 1.6)
        self.rim_r.location = (1.7 * sign, 1.6 * sign, 1.4)
        for obj in (self.key, self.fill, self.rim_l, self.rim_r):
            obj.rotation_euler = (Vector((0, 0, 0.55)) - obj.location).to_track_quat('-Z', 'Y').to_euler()

    def shoot(self, loc, target, lens=50, focus=None, fstop=2.2):
        self.cam_data.lens = lens
        self.cam_data.sensor_fit = 'HORIZONTAL'
        self.cam_data.sensor_width = 36
        self.cam.location = loc
        self.cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        self.cam_data.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
        self.cam_data.dof.aperture_fstop = fstop

    def reset(self):
        for bone in self.pose:
            bone.location = (0, 0, 0)
            bone.rotation_quaternion = (1, 0, 0, 0)
            bone.rotation_euler = (0, 0, 0)
            bone.scale = (1, 1, 1)
        face = self.pose['face_ctrl']
        for key in list(face.keys()):
            if isinstance(face[key], float):
                face[key] = 1.0 if key == 'shoe_letters' else 0.0
        bpy.context.view_layer.update()

    def set_bone_world(self, name, head, ydir, zdir):
        y = Vector(ydir).normalized()
        z = Vector(zdir)
        x = y.cross(z).normalized()
        z = x.cross(y).normalized()
        matrix = Matrix((x, y, z)).transposed().to_4x4()
        matrix.translation = Vector(head)
        self.pose[name].matrix = matrix
        bpy.context.view_layer.update()

    def still(self, path, res=(1280, 720)):
        self.scene.render.resolution_x, self.scene.render.resolution_y = res
        self.scene.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print('RENDER', os.path.basename(path), '%.1fs' % (time.time() - t0))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def render_stills(studio, out, close_only=False):
    studio.reset()
    studio.lights_for('front')
    height = studio.height
    shots = (('front', 0), ('three-quarter', 35))
    if not close_only:
        for name, yaw in shots:
            studio.pose['root'].rotation_mode = 'QUATERNION'
            studio.pose['root'].rotation_quaternion = Quaternion((0, 0, 1), math.radians(yaw))
            bpy.context.view_layer.update()
            studio.shoot((0, -3.0, 0.55 * height), (0, 0, 0.50 * height), lens=50, fstop=2.2)
            studio.still(os.path.join(out, 'siya-%s.png' % name), (1920, 1080))
        studio.pose['root'].rotation_quaternion = (1, 0, 0, 0)
        bpy.context.view_layer.update()
    studio.shoot((0, -1.6, 0.74 * height), (0, 0, 0.72 * height), lens=60, fstop=2.4)
    studio.still(os.path.join(out, 'siya-closeup.png'), (1920, 1080))


def render_turn(studio, out):
    studio.reset()
    studio.lights_for('front')
    height = studio.height
    for name, yaw in (('front', 0), ('three-quarter', 35), ('side', 90), ('back', 180)):
        studio.pose['root'].rotation_mode = 'XYZ'
        studio.pose['root'].rotation_euler = (0, 0, math.radians(yaw))
        bpy.context.view_layer.update()
        studio.shoot((0, -3.3, 0.55 * height), (0, 0, 0.50 * height), lens=50, fstop=2.0)
        studio.still(os.path.join(out, 'turnaround-%s.png' % name))
    studio.pose['root'].rotation_euler = (0, 0, 0)
    studio.reset()
    studio.lights_for('front')
    studio.shoot((0, -1.6, 0.74 * height), (0, 0, 0.72 * height), lens=60, fstop=2.0)
    studio.still(os.path.join(out, 'closeup-face.png'))


def render_clip(studio, out):
    scene = studio.scene
    height = studio.height
    scene.render.fps = 12
    scene.frame_start, scene.frame_end = 1, 60
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    studio.reset()
    studio.lights_for('front')
    face = studio.pose['face_ctrl']
    rest_r = studio.pose['hand_IK.R'].matrix.copy()
    rest_l = studio.pose['hand_IK.L'].matrix.copy()
    studio.pose['head'].rotation_mode = 'XYZ'
    studio.pose['hips'].rotation_mode = 'XYZ'
    for frame in range(1, 61):
        scene.frame_set(frame)
        t = (frame - 1) / 59.0
        k = ease(t)
        studio.shoot(
            (0, -3.15 + 0.75 * k, (0.55 + 0.06 * k) * height),
            (0, 0, (0.50 + 0.07 * k) * height),
            lens=50, fstop=2.2,
        )
        studio.cam.keyframe_insert('location', frame=frame)
        studio.cam.keyframe_insert('rotation_euler', frame=frame)
        studio.cam_data.dof.keyframe_insert('focus_distance', frame=frame)
        up = ease((frame - 8) / 10.0) * (1 - ease((frame - 44) / 10.0))
        sway = math.sin((frame - 18) / 12.0 * 2 * math.pi * 1.25) if 18 <= frame <= 46 else 0.0
        studio.pose['hand_IK.L'].matrix = rest_l
        studio.pose['hand_IK.R'].matrix = rest_r
        bpy.context.view_layer.update()
        if up > 0:
            pos = Vector((-0.27, -0.09, 0.53)) + Vector((0.014 * sway, 0, 0))
            studio.set_bone_world('hand_IK.R', pos, Vector((-0.10 + 0.35 * sway, -0.12, 1)), Vector((0.25, -1, 0)))
            waved = studio.pose['hand_IK.R'].matrix.copy()
            studio.pose['hand_IK.R'].matrix = rest_r.lerp(waved, up)
            bpy.context.view_layer.update()
        for bone in ('hand_IK.L', 'hand_IK.R'):
            studio.pose[bone].keyframe_insert('location', frame=frame)
            studio.pose[bone].keyframe_insert('rotation_quaternion', frame=frame)
        bob = 0.005 * up * abs(math.sin((frame - 18) / 12.0 * 2 * math.pi * 1.25)) if 18 <= frame <= 46 else 0.0
        studio.pose['hips'].location = (0, 0, 0)
        bpy.context.view_layer.update()
        studio.pose['hips'].location = studio.pose['hips'].bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, -bob))
        studio.pose['hips'].keyframe_insert('location', frame=frame)
        squint = max(0.0, 1 - abs(frame - 32) / 3.0)
        face['blink_L'] = face['blink_R'] = 0.78 * squint
        for viseme in ('A', 'E', 'I', 'O', 'U', 'MBP', 'FV'):
            face['vis_' + viseme] = 0.0
        face['vis_E'] = 0.25 * squint + 0.12 * up
        face['heart_glow'] = 0.35 * ease((frame - 46) / 10.0)
        for key in ('blink_L', 'blink_R', 'vis_A', 'vis_E', 'vis_I', 'vis_O', 'vis_U', 'vis_MBP', 'vis_FV', 'heart_glow'):
            face.keyframe_insert('["%s"]' % key, frame=frame)
        for side in ('L', 'R'):
            studio.pose['brow.' + side].location = (0, 0.003 * squint, 0)
            studio.pose['brow.' + side].keyframe_insert('location', frame=frame)
        shy = ease((frame - 48) / 10.0)
        studio.pose['head'].rotation_euler = (
            math.radians(1.5 * math.sin(frame / 9.0) - 4 * shy),
            math.radians(2.5 * math.sin(frame / 14.0) + 9 * shy),
            math.radians(3 * up * sway * 0.5 + 4 * shy),
        )
        studio.pose['head'].keyframe_insert('rotation_euler', frame=frame)

    preview = os.environ.get('CLIP_FRAMES')
    if preview:
        for frame in map(int, preview.split(',')):
            scene.frame_set(frame)
            studio.still(os.path.join(out, 'clipcheck-f%02d.png' % frame), (1280, 720))
        return
    clip_dir = os.path.join(out, 'clip')
    os.makedirs(clip_dir, exist_ok=True)
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.join(clip_dir, 'f_')
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    print('CLIP %.1fs total, %.2fs/frame' % (dt, dt / 60))


def main():
    mode, samples, out, plain = parse_args()
    if mode not in ('stills', 'turn', 'clip'):
        raise SystemExit('Mode must be stills, turn or clip. Got %r' % mode)
    os.makedirs(out, exist_ok=True)
    studio = Studio(bpy.context.scene, samples, plain=plain)
    print('figure height', round(studio.height, 4), 'samples', samples, 'out', out)
    if mode == 'stills':
        render_stills(studio, out)
    elif mode == 'turn':
        render_turn(studio, out)
    elif mode == 'clip':
        render_clip(studio, out)
    print('DONE', mode)


if __name__ == '__main__':
    main()
