"""Render review frames as JPEG (the disk filled up with PNG review frames on 2026-10-28). Resumable: skips frames
that already exist and are over 2 KB.

  blender -b SCENE.blend -P review_cli.py -- OUT_DIR [--res 1280x720] [--samples 24] [--range 1 240]
"""
import os
import sys

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
out_dir, rest = args[0], args[1:]
res, samples, frange = (1280, 720), 24, None
i = 0
while i < len(rest):
    if rest[i] == "--res":
        res = tuple(int(v) for v in rest[i + 1].split("x"))
        i += 2
    elif rest[i] == "--samples":
        samples = int(rest[i + 1])
        i += 2
    elif rest[i] == "--range":
        frange = (int(rest[i + 1]), int(rest[i + 2]))
        i += 3
    else:
        raise SystemExit("unknown argument " + rest[i])

sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = res
sc.render.resolution_percentage = 100
sc.eevee.taa_render_samples = samples
s = sc.render.image_settings
s.media_type = "IMAGE"
s.file_format = "JPEG"
s.quality = 92
os.makedirs(out_dir, exist_ok=True)
f0, f1 = frange or (sc.frame_start, sc.frame_end)
for f in range(f0, f1 + 1):
    target = os.path.join(out_dir, f"f_{f:04d}.jpg")
    if os.path.exists(target) and os.path.getsize(target) > 2048:
        continue
    sc.frame_set(f)
    sc.render.filepath = target
    bpy.ops.render.render(write_still=True)
