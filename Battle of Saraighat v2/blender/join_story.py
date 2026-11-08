"""Cut every beat out of the six set review videos and join S01-S21 in story order -> renders/Saraighat_v2_S01-S21_720p.mp4"""
import json, os, subprocess
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders"); os.chdir(R)
os.makedirs("seg_tmp", exist_ok=True); fps = 24; segs = []
for n in ["narrows", "map", "court", "walls", "camp", "plain"]:
    for c in json.load(open(f"timing_v2_{n}.json"))["clips"]:
        segs.append((int(str(c["beat"]).lstrip("S")), n, c["first"], c["last"]))
segs.sort(); lst = []
for b, n, f, l in segs:
    out = f"seg_tmp/S{b:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(f-1)/fps:.4f}", "-i", f"v2_{n}_review_720p.mp4", "-t", f"{(l-f+1)/fps:.4f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out], check=True)
    lst.append("file '" + os.path.abspath(out).replace("\\", "/") + "'")
open("seg_tmp/list.txt", "w").write("\n".join(lst))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg_tmp/list.txt", "-c", "copy", "-movflags", "+faststart", "Saraighat_v2_S01-S21_720p.mp4"], check=True)
print("joined")
