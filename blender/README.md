# Siya Bot Blender scripts

These are the scripts we use to shade and render Siya in Blender 4, on CPU, with no paid add-ons. They expect a rigged Siya scene (`Siya_Rig`, with `face_ctrl`, `hand_IK.L/R`, and materials named `Siya_*`). The official figure files are not in this repo; they are sold at [siyabot.com/siya-3d](https://siyabot.com/siya-3d/).

Needs [Blender 4.2+](https://www.blender.org/download/) on the `PATH` as `blender`. EEVEE Next, CPU only. Optional: [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync) for `lipsync_rhubarb.py`.

Run every script with Blender, not with system Python (`bpy` is Blender's):

```bash
# Materials (porcelain shell, satin bow, darker hair, brown eyes).
# Reads the open .blend and writes --out, or overwrites the open file.
blender -b siya.blend -P blender/apply_materials.py -- --out siya-shaded.blend

# Stills: front, three-quarter, face close-up, 1920x1080, 24 samples.
blender -b siya-shaded.blend -P blender/render.py -- stills 24 --out renders

# Four-view turnaround plus a close-up, 1280x720.
blender -b siya-shaded.blend -P blender/render.py -- turn 24 --out renders

# 5-second greeting: wave out of namaste and back, 60 frames at 12 fps, 720p.
# Then hold each frame twice to 24 fps:
#   ffmpeg -framerate 12 -i renders/clip/f_%04d.png -vf fps=24 -c:v libx264 -pix_fmt yuv420p renders/siya-clip.mp4
blender -b siya-shaded.blend -P blender/render.py -- clip 24 --out renders

# Preview three frames of the clip only:
CLIP_FRAMES=24,32,60 blender -b siya-shaded.blend -P blender/render.py -- clip 24 --out renders

# Mesh report and clay views of every STL in a folder.
blender -b --factory-startup -P blender/analyze_stl.py -- /path/to/stls /path/to/review

# Key the mouth from a Rhubarb TSV, starting at frame 1, 24 fps.
#   rhubarb -f tsv line.wav > line.tsv
blender -b shot.blend -P blender/lipsync_rhubarb.py -- line.tsv 1 24
```

The rest pose is namaste, as on the [Siya 3D page](https://siyabot.com/siya-3d/). Do not use an arms-down idle: the forearms cut into the flared skirt.

Canon colours (sRGB): porcelain shell `#F4F0EE`, blush `#F07F95`, tutu and bodice `#F09DB2`, bow `#F29AB1`, hair `#0E0604` to `#2A140C`, iris `#3A1E12` to `#070303`, heart `#EE7F98`, shoe letters `#B02A4E`.
