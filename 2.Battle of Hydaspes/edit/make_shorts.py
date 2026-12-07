"""YouTube Shorts (1080x1920, 9:16) cut from the Hydaspes 1080p beats. Same layout as the Colachel Shorts.

  python edit/make_shorts.py 1_king        # -> final/shorts/short_1_king.mp4 (+ preview frames)
  python edit/make_shorts.py all

Picture: a 1080x1080 crop of the clean beat clip (renders/Sxx_1080p.mp4, no tactical labels, which a square crop would cut)
over a blurred copy of itself. Sound: the finished mix (final/Hydaspes_1080p_mix.mp4: voice, music, effects) cut at the
same moments, then -14 LUFS. Captions are timed at the voice's real pauses (make_package.beat_cues). A hook line for the
first seconds, an end card for the last. Never plays anything.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_package import LEAD, beat_cues, lines, timeline  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "final", "shorts")
MIX = os.path.join(ROOT, "final", "Hydaspes_1080p_mix.mp4")
F = "C:/Windows/Fonts/"
W, H = 1080, 1920
GOLD = (255, 205, 70)
END = ["FULL BATTLE IN 3D", "ALEXANDER vs PORUS", "linked below"]

# segments: beat, x = left edge of the 1080 crop in the 1920 frame (420 = centre)
SHORTS = {
    "1_king": dict(hook=["ALEXANDER ASKED THE", "DEFEATED KING ONE QUESTION"], hook_secs=3.2,
                   segments=[dict(beat="S28", x=380), dict(beat="S29", x=360)]),
    "2_elephants": dict(hook=["UP TO 200 WAR ELEPHANTS", "VS ALEXANDER'S PHALANX"], hook_secs=3.2,
                        segments=[dict(beat="S23", x=440, t0=2.0, t1=4.6, sfx="elephant_angry.mp3"), dict(beat="S22", x=840), dict(beat="S23", x=440), dict(beat="S24", x=420)]),
    "3_beas": dict(hook=["UNDEFEATED FOR 8 YEARS.", "THEN HIS OWN MEN SAID NO."], hook_secs=3.2,
                   segments=[dict(beat="S34", x=250), dict(beat="S35", x=420)]),
    "4_storm": dict(hook=["ABOUT 11,000 MEN.", "ONE STORM. ONE FLOODED RIVER."], hook_secs=3.2,
                    segments=[dict(beat="S14", x=420), dict(beat="S15", x=420), dict(beat="S16", x=420)]),
}


def font(n, s):
    return ImageFont.truetype(F + n, s)


def outlined(d, xy, t, f, fill, sw=8, anchor="ma"):
    d.text(xy, t, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))


def chunks(text, n=6):
    out, cur = [], []
    for w in text.split():
        cur.append(w)
        if len(cur) >= n or w.endswith((".", "?", "!", ",", ":")):
            out.append(" ".join(cur))
            cur = []
    if cur:
        out.append(" ".join(cur))
    return out


def png_caption(text, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("arialbd.ttf", 70)
    rows, cur = [], ""
    for w in text.upper().split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > W - 140 and cur:
            rows.append(cur)
            cur = w
        else:
            cur = t
    rows.append(cur)
    y = 1540
    for r in rows:
        outlined(d, (W // 2, y), r, f, (255, 255, 255), 9)
        y += 88
    img.save(path)


def png_hook(rows, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = 170
    for i, r in enumerate(rows):
        size = 96
        while d.textlength(r, font=font("impact.ttf", size)) > W - 80:
            size -= 4
        outlined(d, (W // 2, y), r, font("impact.ttf", size), GOLD if i == len(rows) - 1 else (255, 255, 255), 10)
        y += 120
    img.save(path)


def png_end(rows, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1525, W, 1850], fill=(0, 0, 0, 175))
    outlined(d, (W // 2, 1560), rows[0], font("arialbd.ttf", 54), GOLD, 4)
    outlined(d, (W // 2, 1640), rows[1], font("impact.ttf", 84), (255, 255, 255), 6)
    outlined(d, (W // 2, 1765), rows[2], font("arial.ttf", 50), (235, 235, 235), 3)
    img.save(path)


def build(key, start, text):
    cfg = SHORTS[key]
    tmp = os.path.join(OUT, "_tmp_" + key)
    os.makedirs(tmp, exist_ok=True)
    segs, t = [], 0.0
    for s in cfg["segments"]:
        if "sfx" in s:      # a silent-voice teaser: picture from the beat, an effect for sound, no captions
            cues, t0, t1 = [], s["t0"], s["t1"]
        else:
            cues = beat_cues(s["beat"], text)
            t0, t1 = LEAD - 0.25, cues[-1][1] + 0.45
        segs.append(dict(s, t0=t0, t1=t1, at=t, cues=cues))
        t += t1 - t0
    total = t
    end_secs = 2.6
    ov = []
    png_hook(cfg["hook"], os.path.join(tmp, "hook.png"))
    ov.append(("hook.png", 0.0, cfg["hook_secs"]))
    k = 0
    for s in segs:
        for a, z, p in s["cues"]:
            cs = chunks(p)
            tot = sum(len(c) for c in cs)
            pos = 0
            for c in cs:
                on = s["at"] + (a - s["t0"]) + (z - a) * pos / tot
                pos += len(c)
                off = min(s["at"] + (a - s["t0"]) + (z - a) * pos / tot, total - end_secs)
                if off > on:
                    png_caption(c, os.path.join(tmp, f"c{k}.png"))
                    ov.append((f"c{k}.png", on, off))
                    k += 1
    png_end(END, os.path.join(tmp, "end.png"))
    ov.append(("end.png", total - end_secs, total))

    ins, fc = [], []
    n = len(segs)
    for i, s in enumerate(segs):
        ins += ["-ss", f"{s['t0']:.3f}", "-t", f"{s['t1'] - s['t0']:.3f}", "-i", os.path.join(ROOT, "renders", f"{s['beat']}_1080p.mp4")]
    for i, s in enumerate(segs):
        if "sfx" in s:
            ins += ["-t", f"{s['t1'] - s['t0']:.3f}", "-i", os.path.join(ROOT, "audio", "sfx", s["sfx"])]
        else:
            ins += ["-ss", f"{start[s['beat']] + s['t0']:.3f}", "-t", f"{s['t1'] - s['t0']:.3f}", "-i", MIX]
    for i, s in enumerate(segs):
        fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=24,split=2[a{i}][b{i}]")
        fc.append(f"[a{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:6,eq=brightness=-0.12[bg{i}]")
        fc.append(f"[b{i}]crop=1080:1080:{s['x']}:0[fg{i}]")
        fc.append(f"[bg{i}][fg{i}]overlay=0:(H-h)/2[v{i}]")
        fc.append(f"[{n + i}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={s['t1'] - s['t0']:.3f},afade=in:d=0.08,afade=out:st={s['t1'] - s['t0'] - 0.12:.3f}:d=0.12[au{i}]")
    fc.append("".join(f"[v{i}][au{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca]")
    last = "cv"
    for j, (png, on, off) in enumerate(ov):
        ins += ["-loop", "1", "-framerate", "24", "-i", os.path.join(tmp, png)]
        fc.append(f"[{last}][{2 * n + j}:v]overlay=0:0:shortest=1:enable='between(t,{on:.2f},{off:.2f})'[o{j}]")
        last = f"o{j}"
    fc.append("[ca]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")
    out = os.path.join(OUT, f"short_{key}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[aout]",
                    "-t", f"{total:.2f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    for tt in (1.5, total * 0.5, total - 1.2):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", out, "-frames:v", "1", "-vf", "scale=360:640",
                        os.path.join(OUT, f"prev_{key}_{int(tt * 10):04d}.jpg")], check=True)
    print(f"{out}  {total:.1f} s")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    start, _ = timeline()
    text = lines()
    for k in (SHORTS if sys.argv[1:] == ["all"] else sys.argv[1:]):
        build(k, start, text)
