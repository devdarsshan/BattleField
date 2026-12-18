"""Edit one Kargil PVC Short (2026-12-07): overlays, end card and the music/sfx mix over renders/<S>_clean_1080x1920.mp4
(the vertical picture from tools/render_short.sh with the one voice take laid at 0.2 s).

    python edit/make_pvc_short.py P3 --preview    stills with the overlays on: final/preview/<S>_overlays.jpg
    python edit/make_pvc_short.py P3              final/<S>_<name>_1080x1920.mp4

Reuses the Kargil Shorts look and mixer (5.Kargil Tiger Hill/edit/make_vertical_shorts.py and sound_mix.py): hook text in
the top band for 3 s, captions above the bottom 25%, name plates, one claim card, a 2.5 s end card; music bed at -22 LUFS
under the -14 LUFS voice with mild ducking. Captions are timed from the take's own pauses (one sentence per span).
Every word on screen is from the approved script (PVC_Shorts_Script.md). Never plays anything.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
KE = os.path.abspath(os.path.join(ROOT, "..", "5.Kargil Tiger Hill", "edit"))
sys.path.insert(0, KE)
import make_vertical_shorts as mv   # noqa: E402
import sound_mix as sm              # noqa: E402
from PIL import Image               # noqa: E402

OUT = os.path.join(ROOT, "final")
WORK = os.path.join(OUT, "_work")
LEAD = 0.2                          # the take starts 0.2 s into the picture

SHORTS = {
    "P3": {"name": "sanjay_kumar",
           "hook": ["FROM DELHI TAXI DRIVER", "TO INDIA'S HIGHEST MEDAL"],
           # (sentence number from 0, name, gloss): shown 4 s from the start of that sentence
           "plates": [(2, "RIFLEMAN SANJAY KUMAR", "13 JAK Rifles, 23 years old"),
                      (8, "CAPTAIN VIKRAM BATRA", "13 JAK Rifles, killed 7 July 1999")],
           # (sentence, small line, big line): to the end of the picture
           "card": (9, "Same battalion, same mountain", "2 PARAM VIR CHAKRAS"),
           "end": ["FULL 3D BREAKDOWN", "KARGIL WAR: TIGER HILL", "linked below"],
           # music bed (file, start in track, gain) and effects (t in the Short, file, length, gain, fade, loop, extra filter)
           "bed": (sm.CLASH, 0.0, 0.085),
           "sfx": [(5.1, sm.WIND, 10.9, 0.30, 1.0, True, ""), (16.0, sm.MG, 4.9, 0.35, 0.05, True, sm.FAR if hasattr(sm, "FAR") else ""),
                   (20.9, sm.GRENADE, 3.0, 0.45, 0.05, False, ""), (28.6, sm.MG, 3.3, 0.45, 0.05, True, ""),
                   (31.9, sm.WIND, 10.1, 0.30, 1.5, True, "")]},
}


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], text=True))


def sentences(s):
    line = next(l.split("|", 1)[1].strip() for l in open(os.path.join(ROOT, "audio", "lines.txt"), encoding="utf8") if l.startswith(s + "|"))
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", line) if x.strip()]


def spans(s, n):
    """Speech spans of the take split at its n-1 longest pauses (sentence breaks), in Short time."""
    wav = os.path.join(ROOT, "audio", s + ".wav")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "silencedetect=n=-35dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    total = dur(wav)
    pauses = list(zip(st, en + [total] * (len(st) - len(en))))
    end = pauses[-1][0] if pauses and pauses[-1][1] >= total - 0.05 else total
    inner = [p for p in pauses if p[1] < total - 0.05]
    cut = sorted(sorted(inner, key=lambda p: p[0] - p[1])[: n - 1])
    out, a = [], 0.0
    for p in cut:
        out.append((a + LEAD, p[0] + LEAD))
        a = p[1]
    out.append((a + LEAD, end + LEAD))
    return out


def plan(s):
    cfg = SHORTS[s]
    sen = sentences(s)
    sp = spans(s, len(sen))
    os.makedirs(WORK, exist_ok=True)
    items = []
    hp = os.path.join(WORK, f"{s}_hook.png")
    mv.hook_png(hp, cfg["hook"])
    items.append((hp, 0.0, 3.0))
    n = 0
    for (a0, a1), line in zip(sp, sen):
        ps = mv.chunks(line)
        tot = sum(len(p) for p in ps)
        acc = 0
        for p in ps:
            a = a0 + acc / tot * (a1 - a0)
            acc += len(p)
            z = a0 + acc / tot * (a1 - a0)
            cp = os.path.join(WORK, f"{s}_cap{n:02d}.png")
            mv.caption_png(cp, p)
            items.append((cp, round(a, 2), round(z + (0.25 if acc == tot else 0.0), 2)))   # the sentence's last piece stays into the pause
            n += 1
    for k, nm, gl in cfg["plates"]:
        pp = os.path.join(WORK, f"{s}_plate{k}.png")
        mv.plate_png(pp, nm, gl)
        items.append((pp, round(sp[k][0], 2), round(sp[k][0] + 4.0, 2)))
    k, small, big = cfg["card"]
    cp = os.path.join(WORK, f"{s}_card.png")
    mv.claim_png(cp, small, big, None)
    return items, sp, cp, sp[k][0]


def end_png(path, lines):
    mv.END[:] = lines
    mv.end_png(path)


def preview(s):
    items, sp, card, tc = plan(s)
    look = os.path.join(ROOT, "review", f"{s}_stills")
    offs = {"a": 0.0, "b": 5.1, "c": 16.0, "d": 22.4, "e": 31.9}
    frames = []
    for f in sorted(os.listdir(look)):
        m = re.match(rf"{s}([a-e])_t([\d.]+)\.jpg", f)
        if not m:
            continue
        t = offs[m.group(1)] + float(m.group(2))
        im = Image.open(os.path.join(look, f)).convert("RGBA")
        for png, a, z in items + [(card, tc, 99.0)]:
            if a <= t <= z:
                im.alpha_composite(Image.open(png))
        frames.append(im.convert("RGB").resize((360, 640)))
    e = os.path.join(WORK, f"{s}_end.png")
    end_png(e, SHORTS[s]["end"])
    frames.append(Image.open(e).resize((360, 640)))
    sheet = Image.new("RGB", (len(frames) * 370, 640), "white")
    for i, im in enumerate(frames):
        sheet.paste(im, (i * 370, 0))
    os.makedirs(os.path.join(OUT, "preview"), exist_ok=True)
    p = os.path.join(OUT, "preview", f"{s}_overlays.jpg")
    sheet.save(p, quality=88)
    print(p, [(round(a, 1), round(b, 1)) for a, b in sp])


def build(s):
    cfg = SHORTS[s]
    items, sp, card, tc = plan(s)
    src = os.path.join(ROOT, "renders", f"{s}_clean_1080x1920.mp4")
    total = dur(src)
    items = items + [(card, round(tc, 2), round(total, 2))]
    cur = src
    for bi in range(0, len(items), 10):
        chunk = items[bi:bi + 10]
        inputs, fl, last = ["-i", cur], [], "0:v"
        for i, (png, a, z) in enumerate(chunk):
            inputs += ["-loop", "1", "-framerate", "24", "-t", f"{z - a:.2f}", "-i", png]
            fl.append(f"[{i + 1}:v]format=rgba,fade=in:st=0:d=0.15:alpha=1,setpts=PTS+{a}/TB[o{i}]")
            fl.append(f"[{last}][o{i}]overlay=0:0:eof_action=pass:enable='between(t,{a:.2f},{z:.2f})'[v{i + 1}]")
            last = f"v{i + 1}"
        nxt = os.path.join(WORK, f"{s}_p{bi}.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(fl), "-map", f"[{last}]", "-map", "0:a",
                        "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "copy", nxt], check=True)
        if cur != src:
            os.remove(cur)
        cur = nxt
    e = os.path.join(WORK, f"{s}_end.png")
    end_png(e, cfg["end"])
    endclip = os.path.join(WORK, f"{s}_end.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "24", "-t", str(mv.END_SECONDS), "-i", e, "-f", "lavfi",
                    "-t", str(mv.END_SECONDS), "-i", "anullsrc=r=48000:cl=stereo", "-vf", "format=yuv420p,fade=in:st=0:d=0.3",
                    "-c:v", "libx264", "-crf", "15", "-r", "24", "-c:a", "aac", "-ar", "48000", "-shortest", endclip], check=True)
    lst = os.path.join(WORK, f"{s}.txt")
    with open(lst, "w") as fh:
        fh.write(f"file '{cur}'\nfile '{endclip}'\n".replace("\\", "/"))
    joined = os.path.join(WORK, f"{s}_joined.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-preset", "medium", "-b:v", "12M",
                    "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", joined], check=True)
    # music and effects (Kargil mixer): one bed under the whole Short, effects at their times
    tl = [(s, 0.0, dur(joined), cfg["sfx"], cfg["bed"])]
    tl[0] = (s, 0.0, tl[0][2], [(t, f, ln, g, fd, lp, ex) for (t, f, ln, g, fd, lp, ex) in cfg["sfx"]], cfg["bed"])
    out = os.path.join(OUT, f"{s}_{cfg['name']}_1080x1920.mp4")
    sm.mix(joined, out, tl, check=True)
    for p in (cur, endclip, lst, joined):
        os.remove(p)
    print(out, f"{dur(out):.1f} s")


if __name__ == "__main__":
    s = sys.argv[1]
    preview(s) if "--preview" in sys.argv else build(s)
