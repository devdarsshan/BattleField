"""Fast draft render for judging camera, cuts, poses and timing (not lighting quality). JPEG frames, resumable.
Frame step 2 halves the time; encode with -framerate 12 (encode_review.py does this when told the step).

  bash bl.sh -b v2_SET.blend -P preview_cli.py -- OUT_DIR [--res 854x480] [--samples 2] [--step 2] [--range 1 240]
"""
import os
import sys

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
out_dir, rest = args[0], args[1:]
res, samples, step, frange = (854, 480), 2, 2, None
i = 0
while i < len(rest):
    if rest[i] == "--res":
        res = tuple(int(v) for v in rest[i + 1].split("x")); i += 2
    elif rest[i] == "--samples":
        samples = int(rest[i + 1]); i += 2
    elif rest[i] == "--step":
        step = int(rest[i + 1]); i += 2
    elif rest[i] == "--range":
        frange = (int(rest[i + 1]), int(rest[i + 2])); i += 3
    else:
        raise SystemExit("unknown argument " + rest[i])

sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = res
sc.render.resolution_percentage = 100
sc.eevee.taa_render_samples = samples
s = sc.render.image_settings
s.media_type = "IMAGE"
s.file_format = "JPEG"
s.quality = 85
os.makedirs(out_dir, exist_ok=True)
f0, f1 = frange or (sc.frame_start, sc.frame_end)
for f in range(f0, f1 + 1, step):
    target = os.path.join(out_dir, f"f_{f:04d}.jpg")
    if os.path.exists(target) and os.path.getsize(target) > 2048:
        continue
    sc.frame_set(f)
    sc.render.filepath = target
    bpy.ops.render.render(write_still=True)
