"""Vertical Shorts for Uri (Playbook 0a, Shorts_Plan.md): overlays redesigned for 1080x1920 and the final assembly from the
segments rendered vertical in Godot (V1a..V3c, tools/make_shorts_beats.py + RES=1080x1920 tools/render_beat.sh).

  python edit/make_vertical_shorts.py --preview      # stills of every segment with the overlays on: final/shorts/preview/
  python edit/make_vertical_shorts.py                # final/shorts/Uri_Short_<n>_<name>.mp4 from renders/Vxx_1920p.mp4

Overlays: the hook line in the top band for the first 3 s; burned-in captions timed to the voice (chunks at commas and
full stops, timed by their place in the line); name plates; Short 3's claim cards one per screen in the upper middle and,
at the end, all six stacked with a 0-50 bar; a 2.5 s end card. Safe zones: nothing important in the top 15% after the hook,
captions above the bottom 25%, key text left of 85% of the width. Every fact is from the approved script. Never plays anything.
"""
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "final", "shorts")
WORK = os.path.join(OUT, "_vwork")
F = "C:/Windows/Fonts/"
W, H = 1080, 1920
GOLD, CREAM, DARK = (214, 176, 78), (245, 233, 205), (24, 19, 15)

SHORTS = {
    "1_leopard": {"segs": ["V1a", "V1b", "V1c"], "hook": ["WHY INDIAN COMMANDOS", "CARRIED LEOPARD URINE"],
                  "plates": [("V1b", "Rajendra Nimbhorkar", "RAJENDRA NIMBHORKAR", "Indian Army general")]},
    "2_the_way_back": {"segs": ["V2a", "V2b", "V2c"], "hook": ["THE HARDEST PART:", "GETTING HOME BEFORE DAWN"],
                       "plates": [("V2a", "team leader", "MAJOR MIKE TANGO", "Team leader, known only by this name")]},
    "3_the_numbers": {"segs": ["V3a", "V3b", "V3c"], "hook": ["HOW MANY DIED IN THE", "URI SURGICAL STRIKE?"], "plates": []},
}
# Short 3 claims: segment, word, source, figure, (lo, hi) for the bar (None = no figure)
CLAIMS = [
    ("V3b", "never gave", "Indian Army", "no number", None),
    ("V3b", "thirty-five", "Indian news channels", "35 to 50", (35, 50)),
    ("V3b", "about twenty", "Indian Army, ten days later", "about 20", (20, 20)),
    ("V3c", "eight to ten", "Indian newspaper, via people across the line", "8 to 10, two sites", (8, 10)),
    ("V3c", "dozen", "Some analysts", "a dozen or fewer", (0, 12)),
    ("V3c", "none", "Pakistan", "none", (0, 0)),
]
END = ["FULL 3D BREAKDOWN", "THE URI SURGICAL STRIKE", "linked below"]
END_SECONDS = 2.5


def font(name, size):
    return ImageFont.truetype(F + name, size)


def seg_table():
    return json.load(open(os.path.join(ROOT, "godot", "shorts.json")))


def texts():
    out = {}
    for fn in ("lines.txt", "shorts_lines.txt"):
        for l in open(os.path.join(ROOT, "audio", fn), encoding="utf-8"):
            if "|" in l:
                k, v = l.split("|", 1)
                out[k.strip()] = v.strip()
    return out


def word_time(seg, word, segs, txt):
    s = segs[seg]
    line = txt[s["narration"]]
    i = line.find(word)
    if i < 0:
        raise SystemExit(f"{seg}: '{word}' not in the line")
    return 0.8 + i / len(line) * s["wav"] * 0.97


def chunks(line):
    """Caption pieces: split at sentence ends and commas, then keep each to about 6 words."""
    parts = [p.strip() for p in re.split(r"(?<=[.,;:?!])\s+", line) if p.strip()]
    out = []
    for p in parts:
        w = p.split()
        while len(w) > 7:
            out.append(" ".join(w[:5]))
            w = w[5:]
        out.append(" ".join(w))
    return out


def outlined(d, xy, text, fnt, fill, anchor="mm", stroke=6):
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def wrap(d, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def caption_png(path, text):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("arialbd.ttf", 64)
    ls = wrap(d, text, f, 900)
    y = 1330 - (len(ls) - 1) * 40
    for l in ls:
        outlined(d, (W // 2, y), l, f, (255, 255, 255))
        y += 80
    img.save(path)


def hook_png(path, lines):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 120, W, 330], fill=(15, 12, 10, 200))
    d.line([(80, 128), (W - 80, 128)], fill=GOLD, width=3)
    d.line([(80, 322), (W - 80, 322)], fill=GOLD, width=3)
    size = 68
    while max(d.textlength(l, font=font("georgiab.ttf", size)) for l in lines) > W - 120:
        size -= 2
    f = font("georgiab.ttf", size)
    for i, l in enumerate(lines):
        outlined(d, (W // 2, 180 + i * 88), l, f, GOLD if i == 1 else CREAM, stroke=3)
    img.save(path)


def plate_png(path, name, gloss):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    big, small = font("georgiab.ttf", 48), font("georgiai.ttf", 32)
    tw = max(d.textlength(name, font=big), d.textlength(gloss, font=small)) + 80
    x0, y0 = 70, 1040
    d.rectangle([x0, y0, x0 + tw, y0 + 140], fill=DARK + (225,))
    d.rectangle([x0 + 6, y0 + 6, x0 + tw - 6, y0 + 134], outline=GOLD + (255,), width=2)
    d.text((x0 + 40, y0 + 22), name, font=big, fill=GOLD)
    d.text((x0 + 40, y0 + 84), gloss, font=small, fill=CREAM)
    img.save(path)


def claim_png(path, source, figure, bar):
    """One claim per screen, large, in the upper middle."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1 = 90, 420, W - 170
    d.rectangle([x0, y0, x1, y0 + 330], fill=DARK + (228,))
    d.rectangle([x0 + 7, y0 + 7, x1 - 7, y0 + 323], outline=GOLD + (255,), width=3)
    sf = font("georgiai.ttf", 40)
    ls = wrap(d, source, sf, x1 - x0 - 80)
    for i, l in enumerate(ls):
        d.text((x0 + 40, y0 + 30 + i * 48), l, font=sf, fill=CREAM)
    size = 72
    while d.textlength(figure.upper(), font=font("georgiab.ttf", size)) > x1 - x0 - 80:
        size -= 2
    d.text((x0 + 40, y0 + 140), figure.upper(), font=font("georgiab.ttf", size), fill=GOLD)
    if bar is not None:
        bx, bw = x0 + 40, x1 - x0 - 80
        d.rectangle([bx, y0 + 250, bx + bw, y0 + 290], outline=(140, 125, 95), width=2)
        lo, hi = bar
        if lo > 0:
            d.rectangle([bx, y0 + 252, bx + bw * lo / 50, y0 + 288], fill=(200, 40, 30))
        if hi > lo:
            d.rectangle([bx + bw * lo / 50, y0 + 252, bx + bw * hi / 50, y0 + 288], fill=(235, 150, 140))
        d.text((bx + bw, y0 + 296), "0 to 50", font=font("georgiai.ttf", 24), fill=(190, 175, 150), anchor="ra")
    img.save(path)


def claims_column_png(path):
    """All six claims stacked, each with its 0-50 bar."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1 = 70, 300, W - 150
    rows = len(CLAIMS)
    d.rectangle([x0, y0, x1, y0 + 120 + rows * 118], fill=DARK + (232,))
    d.rectangle([x0 + 6, y0 + 6, x1 - 6, y0 + 114 + rows * 118], outline=GOLD + (255,), width=3)
    d.text((x0 + 34, y0 + 30), "MILITANTS KILLED: THE CLAIMS", font=font("georgiab.ttf", 40), fill=GOLD)
    for i, (_, _, src, fig, bar) in enumerate(CLAIMS):
        y = y0 + 100 + i * 118
        d.text((x0 + 34, y), src, font=font("georgiai.ttf", 28), fill=CREAM)
        d.text((x1 - 34, y + 34), fig, font=font("georgiab.ttf", 34), fill=GOLD, anchor="ra")
        bx, bw = x0 + 34, (x1 - x0) * 0.5
        d.rectangle([bx, y + 46, bx + bw, y + 74], outline=(120, 105, 80), width=1)
        if bar:
            lo, hi = bar
            if lo > 0:
                d.rectangle([bx, y + 47, bx + bw * lo / 50, y + 73], fill=(200, 40, 30))
            if hi > lo:
                d.rectangle([bx + bw * lo / 50, y + 47, bx + bw * hi / 50, y + 73], fill=(235, 150, 140))
    img.save(path)


def end_png(path):
    img = Image.new("RGB", (W, H), (18, 15, 13))
    try:
        base = Image.open(os.path.join(ROOT, "godot", "textures", "kashmir_map.jpg")).convert("L").resize((int(H * 1376 / 768), H))
        base = base.crop(((base.width - W) // 2, 0, (base.width - W) // 2 + W, H)).point(lambda v: int(v * 0.28))
        img = Image.merge("RGB", (base.point(lambda v: v + 12), base.point(lambda v: v + 10), base.point(lambda v: v + 9)))
    except OSError:
        pass
    d = ImageDraw.Draw(img)
    d.line([(160, 760), (W - 160, 760)], fill=GOLD, width=3)
    outlined(d, (W // 2, 840), END[0], font("georgiab.ttf", 70), GOLD, stroke=2)
    outlined(d, (W // 2, 940), END[1], font("georgiab.ttf", 56), CREAM, stroke=2)
    d.line([(160, 1010), (W - 160, 1010)], fill=GOLD, width=3)
    outlined(d, (W // 2, 1080), END[2], font("georgiai.ttf", 48), CREAM, stroke=2)
    img.save(path)


def plan(name):
    """[(png, t0, t1)] for one Short, times from the start of the Short; plus its length."""
    segs, txt = seg_table(), texts()
    s = SHORTS[name]
    os.makedirs(WORK, exist_ok=True)
    items, start = [], {}
    t = 0.0
    for seg in s["segs"]:
        start[seg] = t
        t += segs[seg]["len"]
    total = t
    hp = os.path.join(WORK, f"{name}_hook.png")
    hook_png(hp, s["hook"])
    items.append((hp, 0.0, 3.0))
    n = 0
    for seg in s["segs"]:
        sg = segs[seg]
        line = txt[sg["narration"]]
        ps = chunks(line)
        tot = sum(len(p) for p in ps)
        acc = 0
        for p in ps:
            a = start[seg] + 0.8 + acc / tot * sg["wav"] * 0.97
            acc += len(p)
            z = start[seg] + 0.8 + acc / tot * sg["wav"] * 0.97
            cp = os.path.join(WORK, f"{name}_cap{n:02d}.png")
            caption_png(cp, p)
            items.append((cp, round(a, 2), round(z - 0.04, 2)))
            n += 1
    for seg, word, nm, gloss in s["plates"]:
        pp = os.path.join(WORK, f"{name}_plate_{seg}.png")
        plate_png(pp, nm, gloss)
        t0 = start[seg] + word_time(seg, word, segs, txt)
        items.append((pp, round(t0, 2), round(t0 + 4.0, 2)))
    if name == "3_the_numbers":
        times = [start[c[0]] + word_time(c[0], c[1], segs, txt) for c in CLAIMS]
        for i, (seg, word, src, fig, bar) in enumerate(CLAIMS):
            cp = os.path.join(WORK, f"{name}_claim{i}.png")
            claim_png(cp, src, fig, bar)
            t1 = times[i + 1] if i + 1 < len(CLAIMS) else times[i] + 1.4
            items.append((cp, round(times[i], 2), round(t1, 2)))
        col = os.path.join(WORK, f"{name}_column.png")
        claims_column_png(col)
        items.append((col, round(times[-1] + 1.4, 2), round(total, 2)))
    return items, total, start


def preview():
    pdir = os.path.join(OUT, "preview")
    os.makedirs(pdir, exist_ok=True)
    stills = sys.argv[sys.argv.index("--preview") + 1] if len(sys.argv) > sys.argv.index("--preview") + 1 else None
    for name, s in SHORTS.items():
        items, total, start = plan(name)
        frames = []
        for f in sorted(os.listdir(stills)):
            seg = f.split("_")[0]
            if seg not in s["segs"]:
                continue
            tl = float(re.search(r"_t([\d.]+)\.jpg", f).group(1))
            t = start[seg] + tl
            im = Image.open(os.path.join(stills, f)).convert("RGBA")
            for png, a, z in items:
                if a <= t <= z or (png.endswith("_hook.png") and seg == s["segs"][0] and tl < 3.0):
                    im.alpha_composite(Image.open(png))
            frames.append(im.convert("RGB").resize((360, 640)))
        e = os.path.join(WORK, "end.png")
        end_png(e)
        frames.append(Image.open(e).resize((360, 640)))
        sheet = Image.new("RGB", (len(frames) * 370, 640), "white")
        for i, im in enumerate(frames):
            sheet.paste(im, (i * 370, 0))
        sheet.save(os.path.join(pdir, f"Short_{name}.jpg"), quality=88)
        print(name, f"{total:.1f} s +{END_SECONDS} s end card")


def build(res="1920"):
    """Assemble each Short from renders/Vxx_<res>p.mp4 (+ overlays in batches) and the end card."""
    os.makedirs(WORK, exist_ok=True)
    e = os.path.join(WORK, "end.png")
    end_png(e)
    for name, s in SHORTS.items():
        items, total, _ = plan(name)
        lst = os.path.join(WORK, f"{name}.txt")
        endclip = os.path.join(WORK, f"{name}_end.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "24", "-t", str(END_SECONDS), "-i", e, "-f", "lavfi",
                        "-t", str(END_SECONDS), "-i", "anullsrc=r=48000:cl=stereo", "-vf", "format=yuv420p,fade=in:st=0:d=0.3",
                        "-c:v", "libx264", "-crf", "16", "-r", "24", "-c:a", "aac", "-ar", "48000", "-shortest", endclip], check=True)
        with open(lst, "w") as fh:
            for seg in s["segs"]:
                fh.write(f"file '{os.path.join(ROOT, 'renders', seg + '_' + res + 'p.mp4')}'\n".replace("\\", "/"))
        cur = os.path.join(WORK, f"{name}_joined.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "15",
                        "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", cur], check=True)
        for bi in range(0, len(items), 10):
            chunk = items[bi:bi + 10]
            inputs, fl, last = ["-i", cur], [], "0:v"
            for i, (png, a, z) in enumerate(chunk):
                inputs += ["-loop", "1", "-framerate", "24", "-t", f"{z - a:.2f}", "-i", png]
                fl.append(f"[{i + 1}:v]format=rgba,fade=in:st=0:d=0.15:alpha=1,setpts=PTS+{a}/TB[o{i}]")
                fl.append(f"[{last}][o{i}]overlay=0:0:eof_action=pass:enable='between(t,{a:.2f},{z:.2f})'[v{i + 1}]")
                last = f"v{i + 1}"
            nxt = os.path.join(WORK, f"{name}_p{bi}.mp4")
            subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(fl), "-map", f"[{last}]", "-map", "0:a",
                            "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "copy", nxt], check=True)
            os.remove(cur)
            cur = nxt
        lst2 = os.path.join(WORK, f"{name}_2.txt")
        with open(lst2, "w") as fh:
            fh.write(f"file '{cur}'\nfile '{endclip}'\n".replace("\\", "/"))
        out = os.path.join(OUT, f"Uri_Short_{name}.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst2, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                        "-c:v", "libx264", "-preset", "medium", "-b:v", "12M", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k",
                        "-ar", "48000", "-movflags", "+faststart", out], check=True)
        for p in (cur, endclip, lst, lst2):
            os.remove(p)
        print(out)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview()
    else:
        build()
