"""Automated 720p review render and encoding script for River Narrows (S01, S02, S05, S17).
Renders frames 1 to 1725 at 1280x720 (24 samples) via review_cli.py, then encodes to MP4 with narration audio.
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BLEND = os.path.join(HERE, "v2_narrows.blend")
TIMING = os.path.join(HERE, "renders", "timing_v2_narrows.json")
FRAMES = os.path.join(HERE, "renders", "frames_narrows_720")
MP4_OUT = os.path.join(HERE, "renders", "narrows_review_720p.mp4")
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
REVIEW_CLI = os.path.join(HERE, "review_cli.py")
ENCODE_PY = os.path.join(HERE, "encode_review.py")

os.makedirs(FRAMES, exist_ok=True)

print("=" * 60)
print("=== Starting 720p review render for River Narrows ===")
print(f"Blend: {BLEND}")
print(f"Frames target: {FRAMES}")
print(f"Output video: {MP4_OUT}")
print("=" * 60, flush=True)

t0 = time.time()

# 1. Run Blender review_cli
cmd = [
    BLENDER_EXE,
    "--factory-startup",
    "-b",
    BLEND,
    "-P",
    REVIEW_CLI,
    "--",
    FRAMES,
    "--res",
    "1280x720",
    "--samples",
    "24",
]
print(f"Launching Blender render...", flush=True)
subprocess.run(cmd, check=True)

# 2. Cleanup corrupted or zero-byte frames if any
for fname in os.listdir(FRAMES):
    fpath = os.path.join(FRAMES, fname)
    if fname.endswith(".jpg") and os.path.getsize(fpath) < 2048:
        os.remove(fpath)

valid_frames = [f for f in os.listdir(FRAMES) if f.endswith(".jpg")]
print(f"Total valid frames in directory: {len(valid_frames)} / 1725", flush=True)

# 3. Encode to MP4 with narration audio
print("Encoding frames into 720p MP4 with narration audio...", flush=True)
encode_cmd = [sys.executable, ENCODE_PY, FRAMES, TIMING, MP4_OUT]
subprocess.run(encode_cmd, check=True)

elapsed = time.time() - t0
print("=" * 60)
print(f"=== SUCCESS! Render completed in {elapsed / 60:.1f} minutes ===")
print(f"Output video saved to: {MP4_OUT}")
print("=" * 60, flush=True)

