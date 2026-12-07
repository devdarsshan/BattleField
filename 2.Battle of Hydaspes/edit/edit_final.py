"""Final assembly: the mixed film (tools/sound_mix.py --all) + text overlays + fade in/out + loudness -14 LUFS.

  python edit/edit_final.py                  # 1080p: final/Hydaspes_1080p_mix.mp4 -> final/Hydaspes_1080p_FINAL.mp4
  python edit/edit_final.py --res=720        # 720p preview from the 720p clips
  python edit/edit_final.py --preview 120    # only the first N seconds (quick check)

Run edit/make_overlays.py first (it writes overlays.json with times that already include the title card).
H.264 24 fps; 16 Mbps at 1080p (YouTube upload), 6 Mbps for the 720p preview. Never plays anything.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
res = next((a.split("=")[1] for a in sys.argv if a.startswith("--res=")), "1080")
preview = float(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else None
w, h = (1920, 1080) if res == "1080" else (1280, 720)
src = os.path.join(ROOT, "final", f"Hydaspes_{res}p_mix.mp4")
out = os.path.join(ROOT, "final", f"Hydaspes_{res}p_FINAL.mp4" if res == "1080" else f"Hydaspes_{res}p_preview.mp4")
meta = json.load(open(os.path.join(HERE, "overlays.json")))
items = meta["overlays"]
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], text=True))

inputs = ["-i", src]
for it in items:
    inputs += ["-loop", "1", "-framerate", "24", "-t", f"{it['t1'] - it['t0']:.2f}", "-i", os.path.join(HERE, it["file"])]
f = ["[0:v]fade=in:st=0:d=0.8[v0]"]
last = "v0"
for i, it in enumerate(items):
    n = 1 + i
    d = it["t1"] - it["t0"]
    f.append(f"[{n}:v]scale={w}:{h},format=rgba,fade=in:st=0:d=0.5:alpha=1,fade=out:st={d - 0.5:.2f}:d=0.5:alpha=1,setpts=PTS+{it['t0']}/TB[o{i}]")
    f.append(f"[{last}][o{i}]overlay=0:0:eof_action=pass:enable='between(t,{it['t0']:.2f},{it['t1']:.2f})'[v{i + 1}]")
    last = f"v{i + 1}"
f.append(f"[{last}]fade=out:st={total - 2.5:.2f}:d=2.5[vout]")
f.append(f"[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,afade=out:st={total - 2.5:.2f}:d=2.5[aout]")
cmd = ["ffmpeg", "-y", "-v", "error", "-stats"] + inputs + ["-filter_complex", ";".join(f), "-map", "[vout]", "-map", "[aout]",
       "-c:v", "libx264", "-preset", "medium", "-b:v", "16M" if res == "1080" else "6M", "-pix_fmt", "yuv420p", "-r", "24",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart"]
if preview:
    cmd += ["-t", str(preview)]
subprocess.run(cmd + [out], check=True)
print("wrote", out, f"({total:.1f} s)")
