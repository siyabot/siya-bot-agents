"""Apply Siya's canon materials to the open Blender file. No geometry is changed.

    blender -b siya.blend -P blender/apply_materials.py -- --out siya-shaded.blend

If --out is omitted, the open file is overwritten. Expects materials named
Siya_Cream, Siya_HeadFace, Siya_TorsoPearlPink, Siya_Hair, Siya_HairBun,
Siya_Eye, Siya_Mouth, Siya_Tutu, Siya_BodicePink, Siya_Bow_Satin,
Siya_DarkJoint, Siya_Heart, Siya_Envelope, Siya_GoldSeal, Siya_Brow,
Siya_ShoeLetters, Siya_EyeHighlight.
"""
import sys
import bpy


def args_after_dash():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def lin(h):
    c = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1,)


def principled(name):
    return bpy.data.materials[name].node_tree.nodes['Principled BSDF']


def apply():
    materials = bpy.data.materials
    white = lin('#F4F0EE')

    for name in ('Siya_Cream', 'Siya_HeadFace', 'Siya_TorsoPearlPink'):
        b = principled(name)
        b.inputs['Roughness'].default_value = 0.34
        b.inputs['Coat Weight'].default_value = 0.3
        b.inputs['Coat Roughness'].default_value = 0.22
        b.inputs['Subsurface Weight'].default_value = 0.15

    # Face plate and blush mask.
    head = materials['Siya_HeadFace'].node_tree.nodes
    mix = head['Mix']
    mix.inputs[6].default_value = white
    mix.inputs[7].default_value = lin('#F07F95')
    for node in (head['Map Range'], head['Map Range.001']):
        node.inputs['From Min'].default_value = 0.006
        node.inputs['From Max'].default_value = 0.05

    for name in ('Siya_Cream', 'Siya_TorsoPearlPink'):
        for node in materials[name].node_tree.nodes:
            if node.type == 'MIX' and node.data_type == 'RGBA':
                if not node.inputs[6].is_linked:
                    node.inputs[6].default_value = white
                if name == 'Siya_TorsoPearlPink' and node.name == 'Mix' and not node.inputs[7].is_linked:
                    node.inputs[7].default_value = lin('#F09DB2')

    for name in ('Siya_Hair', 'Siya_HairBun'):
        nodes = materials[name].node_tree.nodes
        ramp = [n for n in nodes if n.type == 'VALTORGB'][0].color_ramp
        ramp.elements[0].color = lin('#0E0604')
        ramp.elements[-1].color = lin('#2A140C')
        for bump in [n for n in nodes if n.type == 'BUMP']:
            bump.inputs['Strength'].default_value = 0.35
        b = nodes['Principled BSDF']
        b.inputs['Roughness'].default_value = 0.3
        b.inputs['Coat Weight'].default_value = 0.35
        b.inputs['Coat Roughness'].default_value = 0.15

    iris = [n for n in materials['Siya_Eye'].node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp
    for element, hex_color in zip(iris.elements, ('#3A1E12', '#1A0C07', '#070303')):
        element.color = lin(hex_color)
    principled('Siya_Eye').inputs['Coat Weight'].default_value = 0.6
    principled('Siya_Eye').inputs['Coat Roughness'].default_value = 0.03

    if 'Siya_EyeHighlight' in materials:
        b = principled('Siya_EyeHighlight')
        b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
        b.inputs['Emission Strength'].default_value = 1.6

    mouth = [n for n in materials['Siya_Mouth'].node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp
    mouth.elements[0].color = lin('#7A3530')
    mouth.elements[1].color = lin('#2E0F0B')

    tutu = principled('Siya_Tutu')
    tutu.inputs['Base Color'].default_value = lin('#F09DB2')
    tutu.inputs['Roughness'].default_value = 0.48
    tutu.inputs['Coat Weight'].default_value = 0.0
    tutu.inputs['Sheen Weight'].default_value = 0.6
    tutu.inputs['Sheen Tint'].default_value = lin('#FFD6E0')
    tutu.inputs['Subsurface Weight'].default_value = 0.12
    principled('Siya_BodicePink').inputs['Base Color'].default_value = lin('#F09DB2')

    # Satin bow: colour and sheen, no clear-coat (that read as glass).
    bow = principled('Siya_Bow_Satin')
    bow.inputs['Base Color'].default_value = lin('#F29AB1')
    bow.inputs['Roughness'].default_value = 0.45
    bow.inputs['Coat Weight'].default_value = 0.0
    bow.inputs['Sheen Weight'].default_value = 0.7
    bow.inputs['Sheen Tint'].default_value = lin('#FFE0EA')
    bow.inputs['Subsurface Weight'].default_value = 0.0

    principled('Siya_DarkJoint').inputs['Base Color'].default_value = lin('#4A4B55')
    principled('Siya_Heart').inputs['Base Color'].default_value = lin('#EE7F98')
    principled('Siya_Envelope').inputs['Base Color'].default_value = lin('#F2A0B4')
    principled('Siya_GoldSeal').inputs['Base Color'].default_value = lin('#E0A227')
    principled('Siya_GoldSeal').inputs['Metallic'].default_value = 1.0
    principled('Siya_Brow').inputs['Base Color'].default_value = lin('#2A140C')
    if 'Siya_ShoeLetters' in materials:
        letters = principled('Siya_ShoeLetters')
        letters.inputs['Base Color'].default_value = lin('#B02A4E')
        letters.inputs['Roughness'].default_value = 0.5

    for material in materials:
        if material.name.startswith('Siya_') and hasattr(material, 'blend_method'):
            material.blend_method = 'OPAQUE'
        if hasattr(material, 'surface_render_method'):
            material.surface_render_method = 'DITHERED'


def main():
    apply()
    argv = args_after_dash()
    out = argv[argv.index('--out') + 1] if '--out' in argv else bpy.data.filepath
    if not out:
        raise SystemExit('Pass --out path.blend, or open a saved file.')
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print('saved', out)


if __name__ == '__main__':
    main()
