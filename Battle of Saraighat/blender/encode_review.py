"""Encode a folder of PNG frames (f_0001.jpg ...) into an mp4 and lay each clip's narration `lead` s into its clip.

  python encode_review.py FRAMES_DIR renders/timing_xxx.json OUT.mp4
"""
import json
import subprocess
import sys

frames, timing, out = sys.argv[1:4]
t = json.load(open(timing))
fps, lead = t["fps"], t["lead"]
cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", frames + "/f_%04d.jpg"]
filters, labels = [], []
for i, c in enumerate(t["clips"]):
    cmd += ["-i", c["wav"]]
    ms = int(((c["first"] - 1) / fps + lead) * 1000)
    filters.append(f"[{i + 1}:a]adelay={ms}|{ms}[a{i}]")
    labels.append(f"[a{i}]")
filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,apad[aout]")
cmd += ["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow",
        "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print("wrote", out)
