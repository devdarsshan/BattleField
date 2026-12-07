"""Final assembly for Uri (adapted from Hydaspes edit/edit_final.py, 2026-11-23): the 43 beat clips joined with the title
card slotted in after S04, then the text overlays, a fade in/out and loudness -14 LUFS.

  python edit/edit_final.py                  # 1080p: renders/Sxx_1080p.mp4 -> final/Uri_1080p_FINAL.mp4
  python edit/edit_final.py --res=720        # 720p preview from the 720p clips -> final/Uri_720p_preview.mp4
  python edit/edit_final.py --preview 120    # only the first N seconds (quick check)

Run edit/make_overlays.py first (overlays.json; its times already include the title card). No music bed yet
(a separate sound-mix step, as Hydaspes tools/sound_mix.py). H.264 24 fps; 16 Mbps at 1080p, 6 Mbps for the preview.
Never plays anything.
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
meta = json.load(open(os.path.join(HERE, "overlays.json")))
items = meta["overlays"]
work = os.path.join(ROOT, "final", f"_work_{res}")
os.makedirs(work, exist_ok=True)

# 1. the title clip: the card for title_seconds, silent stereo audio
title = os.path.join(work, "title.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "24", "-t", str(meta["title_seconds"]),
                "-i", os.path.join(HERE, meta["title_card"]), "-f", "lavfi", "-t", str(meta["title_seconds"]),
                "-i", "anullsrc=r=48000:cl=stereo", "-vf", f"scale={w}:{h},format=yuv420p,fade=in:st=0:d=0.3,fade=out:st={meta['title_seconds'] - 0.3}:d=0.3",
                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-shortest", title], check=True)
# 2. join the beats with the title after title_after
beats = sorted(json.load(open(os.path.join(ROOT, "godot", "beats.json"))))
lst = os.path.join(work, "concat.txt")
with open(lst, "w") as fh:
    for b in beats:
        clip = os.path.join(ROOT, "renders", f"{b}_{res}p.mp4")
        if not os.path.exists(clip):
            raise SystemExit(f"missing {clip}")
        fh.write(f"file '{clip}'\n".replace("\\", "/"))
        if b == meta["title_after"]:
            fh.write(f"file '{title}'\n".replace("\\", "/"))
src = os.path.join(work, "joined.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-preset", "medium",
                "-crf", "16", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", src], check=True)
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], text=True))
# 3. overlays in batches of 10 (one ffmpeg call with ~50 looping full-frame inputs runs out of memory), then fades
# and loudness in a last pass
out = os.path.join(ROOT, "final", f"Uri_{res}p_FINAL.mp4" if res == "1080" else f"Uri_{res}p_preview.mp4")
cur = src
batch = 10
for bi in range(0, len(items), batch):
    chunk = items[bi:bi + batch]
    inputs = ["-i", cur]
    for it in chunk:
        inputs += ["-loop", "1", "-framerate", "24", "-t", f"{it['t1'] - it['t0']:.2f}", "-i", os.path.join(HERE, it["file"])]
    f = []
    last = "0:v"
    for i, it in enumerate(chunk):
        d = it["t1"] - it["t0"]
        fades = "" if it.get("nofade") else ",fade=in:st=0:d=0.5:alpha=1"
        if it.get("kind") != "claims" or it["file"].endswith("_5.png"):
            fades += f",fade=out:st={d - 0.5:.2f}:d=0.5:alpha=1"
        f.append(f"[{i + 1}:v]scale={w}:{h},format=rgba{fades},setpts=PTS+{it['t0']}/TB[o{i}]")
        f.append(f"[{last}][o{i}]overlay=0:0:eof_action=pass:enable='between(t,{it['t0']:.2f},{it['t1']:.2f})'[v{i + 1}]")
        last = f"v{i + 1}"
    script = os.path.join(work, f"filter_{bi}.txt")
    open(script, "w").write(";\n".join(f))
    nxt = os.path.join(work, f"pass_{bi}.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(f), "-map", f"[{last}]", "-map", "0:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "copy"]
    if preview:
        cmd += ["-t", str(preview)]
    subprocess.run(cmd + [nxt], check=True)
    if cur != src:
        os.remove(cur)
    cur = nxt
    print(f"overlays {bi + 1}-{bi + len(chunk)} of {len(items)}")
cmd = ["ffmpeg", "-y", "-v", "error", "-i", cur, "-vf", f"fade=in:st=0:d=0.8,fade=out:st={total - 2.5:.2f}:d=2.5",
       "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=out:st={total - 2.5:.2f}:d=2.5",
       "-c:v", "libx264", "-preset", "medium", "-b:v", "16M" if res == "1080" else "6M", "-pix_fmt", "yuv420p", "-r", "24",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart"]
subprocess.run(cmd + [out], check=True)
os.remove(cur)
print("wrote", out, f"({total:.1f} s)")
