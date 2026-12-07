"""Three vertical Shorts for Uri (Shorts_Plan.md), 1080x1920, 24 fps, -14 LUFS. Never plays anything.

  python edit/make_shorts.py [--res=720]     # from renders/Sxx_720p.mp4 (default) or _1080p -> final/shorts/

Each Short = its new opening line (audio/N1-N3.wav, Algieba) laid over picture from another beat, then the long video's
beats with their own narration. The 16:9 picture sits centred on a blurred, darkened copy of itself (as the Hydaspes
Shorts). Not yet: burned-in captions and the end card (edit stage).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
res = next((a.split("=")[1] for a in sys.argv if a.startswith("--res=")), "720")
OUT = os.path.join(ROOT, "final", "shorts")
WORK = os.path.join(OUT, "_work")
os.makedirs(WORK, exist_ok=True)

# name, opener line, beat whose picture runs under the opener (and from which second), beats that follow
SHORTS = [
    ("1_leopard", "N1", "S01", 1.0, ["S20", "S21"]),
    ("2_the_way_back", "N2", "S26", 0.0, ["S28", "S29"]),
    ("3_the_numbers", "N3", "S25", 2.0, ["S35", "S36"]),
]
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], text=True))


def clip(beat):
    return os.path.join(ROOT, "renders", f"{beat}_{res}p.mp4")


for name, line, under, ss, beats in SHORTS:
    wav = os.path.join(ROOT, "audio", f"{line}.wav")
    d = dur(wav) + 1.2                                     # 0.4 s lead, 0.8 s tail, as the beats
    opener = os.path.join(WORK, f"{name}_opener.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", f"{d:.2f}", "-i", clip(under), "-i", wav,
                    "-filter_complex", f"[1:a]adelay=400|400,apad,atrim=0:{d:.2f}[a]", "-map", "0:v", "-map", "[a]"] + ENC + [opener], check=True)
    lst = os.path.join(WORK, f"{name}.txt")
    with open(lst, "w") as fh:
        for p in [opener] + [clip(b) for b in beats]:
            fh.write(f"file '{p}'\n".replace("\\", "/"))
    joined = os.path.join(WORK, f"{name}_joined.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst] + ENC + [joined], check=True)
    out = os.path.join(OUT, f"Uri_Short_{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", joined, "-filter_complex",
                    "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.08[bg];"
                    "[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2-120,setsar=1[v]",
                    "-map", "[v]", "-map", "0:a", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11"] + ENC[:-6] + ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    os.remove(opener)
    os.remove(joined)
    os.remove(lst)
    print(f"{out}: {dur(out):.1f} s")
