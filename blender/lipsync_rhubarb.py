"""Key Siya's mouth from a Rhubarb Lip Sync TSV (https://github.com/DanielSWolf/rhubarb-lip-sync).

    rhubarb -f tsv line.wav > line.tsv
    blender -b shot.blend -P blender/lipsync_rhubarb.py -- line.tsv <start_frame> [fps]

Rhubarb shapes map to Siya visemes on Siya_Rig.face_ctrl:
  A=MBP  B=I  C=E  D=A  E=O  F=U  G=FV  H=E  X=rest
Each change cross-fades over 2 frames so the mouth never pops.
"""
import sys

import bpy


def args_after_dash():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


MAP = {'A': 'MBP', 'B': 'I', 'C': 'E', 'D': 'A', 'E': 'O', 'F': 'U', 'G': 'FV', 'H': 'E', 'X': None}
VIS = ['A', 'E', 'I', 'O', 'U', 'MBP', 'FV']


def main():
    argv = args_after_dash()
    if len(argv) < 2:
        raise SystemExit('Usage: blender -b shot.blend -P lipsync_rhubarb.py -- line.tsv <start_frame> [fps]')
    tsv, start = argv[0], int(argv[1])
    fps = float(argv[2]) if len(argv) > 2 else bpy.context.scene.render.fps
    face = bpy.data.objects['Siya_Rig'].pose.bones['face_ctrl']
    cues = []
    with open(tsv, encoding='utf-8') as fh:
        for line in fh:
            parts = line.split()
            if len(parts) >= 2:
                cues.append((float(parts[0]), parts[1].strip()))
    prev, prev_f = None, None
    for t, shape in cues:
        frame = start + round(t * fps)
        target = MAP.get(shape)
        for viseme in VIS:
            if prev_f is not None and frame - 2 > prev_f:
                face['vis_' + viseme] = 1.0 if viseme == prev else 0.0
                face.keyframe_insert('["vis_%s"]' % viseme, frame=frame - 2)
            face['vis_' + viseme] = 1.0 if viseme == target else 0.0
            face.keyframe_insert('["vis_%s"]' % viseme, frame=frame)
        prev, prev_f = target, frame
    action = bpy.data.objects['Siya_Rig'].animation_data.action
    for fcu in action.fcurves:
        if fcu.data_path.startswith('pose.bones["face_ctrl"]["vis_'):
            for kp in fcu.keyframe_points:
                kp.interpolation = 'BEZIER'
    print('keyed %d cues from %s' % (len(cues), tsv))


if __name__ == '__main__':
    main()
