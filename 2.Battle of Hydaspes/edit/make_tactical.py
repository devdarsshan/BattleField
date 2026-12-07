"""Tactical overlays that follow the camera: army labels, movement arrows and short callouts on map and formation shots.

  python edit/make_tactical.py S20 [--res=1080]     # renders/S20_<res>p.mp4 -> renders/S20_<res>p_tac.mp4

Screen positions come from edit/anchors/Sxx.json, exported by Godot (godot/scripts/tools/anchors.gd, written after the
1080p render so the render never sees a changed scene): {"frames": N, "w": 1920, "h": 1080,
"anchors": {"name": [[x, y, on_screen], ...one per frame]}}. Coordinates are pixels at w x h.
SPEC below says what to draw per beat; times are words in the narration (same timing as the film's t_word).
No text is ever rendered in Godot; it is all drawn here. Never plays anything.
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
FONTS = "C:/Windows/Fonts/"
FPS = 24
GOLD_SIDE = (240, 176, 40)      # Porus / Indian side (the gold of the maps)
BLUE_SIDE = (60, 120, 230)      # Alexander / Macedonian side
NEUTRAL = (235, 225, 200)

# Per beat: list of items. label: anchor, text, side, from-word, to-word (None = end). arrow: anchor path (list of anchors
# or one anchor sampled over time), side, from-word, grow seconds. callout: fixed corner text.
SPEC = {
    "S05": [("label", "pella", "PELLA", NEUTRAL, None, None), ("label", "babylon", "BABYLON", NEUTRAL, "Persian", None),
            ("label", "taxila", "TAXILA", NEUTRAL, "down from", None), ("label", "hindukush", "HINDU KUSH", NEUTRAL, "down from", None)],
    "S07": [("label", "gold_land", "KINGDOM OF PORUS", GOLD_SIDE, "Meet Porus", None), ("label", "jhelum", "JHELUM (HYDASPES)", NEUTRAL, "Jhelum", None),
            ("label", "chenab", "CHENAB", NEUTRAL, "next river", None)],
    "S08": [("label", "gold_land", "PORUS", GOLD_SIDE, None, None), ("label", "blue_land", "ALEXANDER AND TAXILES", BLUE_SIDE, "blue", None)],
    "S11": [("callout", "THE BLUFF 1: GRAIN FOR A LONG WAIT", "Make Porus think he will wait for winter", "grain", None)],
    "S12": [("callout", "THE BLUFF 2: FEINTS EVERY NIGHT", "Until Porus stops answering them", "Then", None)],
    "S13": [("callout", "THE BLUFF 3: A DOUBLE IN THE CAMP", "Attalus, dressed as the king (Curtius only)", "Attalus", None)],
    "S20": [("label", "eles", "ELEPHANTS", GOLD_SIDE, "elephants", "Behind"), ("label", "foot", "INFANTRY", GOLD_SIDE, "infantry", "Other writers"),
            ("label", "wingR", "CAVALRY AND CHARIOTS", GOLD_SIDE, "Horsemen", None)],
    "S21": [("label", "alexcav", "ALEXANDER'S CAVALRY", BLUE_SIDE, None, None), ("label", "icavR", "INDIAN CAVALRY", GOLD_SIDE, None, None),
            ("arrow", "coenus", BLUE_SIDE, "Coenus", 5.0), ("label", "coenus", "COENUS", BLUE_SIDE, "Coenus", None)],
    "S22": [("label", "phalanx", "PHALANX", BLUE_SIDE, None, None)],
    "S24": [("arrow", "crossing", BLUE_SIDE, "Then the Greek camp", 3.0), ("label", "crossing", "THE CAMP CROSSES", BLUE_SIDE, "Then the Greek camp", None)],
    "S32": [("label", "beas", "HYPHASIS (BEAS)", NEUTRAL, "Hyphasis", None), ("label", "blocks", "ALEXANDER AND PORUS", BLUE_SIDE, None, None)],
    "S34": [("callout", "THE ARMY REFUSES", "Coenus speaks for the men", "refuse", None)],
    "S39": [("label", "gold2", "PORUS'S KINGDOM", GOLD_SIDE, "kept his crown", None)],
    "S40": [("label", "purple", "MAURYA EMPIRE", (176, 96, 210), "Chandragupta", None)],
}


def font(name, size):
    return ImageFont.truetype(FONTS + name, size)


def word_time(beat, word):
    if word is None:
        return 0.0
    timing = json.load(open(os.path.join(HERE, "wav_timing.json")))[beat]
    txt = next(l.split("|", 1)[1] for l in open(os.path.join(ROOT, "audio", "lines.txt"), encoding="utf-8") if l.startswith(beat + "|"))
    i = txt.find(word)
    return 0.0 if i < 0 else 0.8 + i / len(txt) * timing["wav_seconds"] * 0.97


def chip(d, x, y, text, side, alpha, scale):
    """A small label: dark rounded chip with a coloured bar, serif capitals, and a thin leader line down to the point."""
    f = font("georgiab.ttf", int(28 * scale))
    tw = d.textlength(text, font=f)
    pad, bar = int(14 * scale), int(6 * scale)
    bw, bh = tw + pad * 2 + bar, int(46 * scale)
    bx, by = x - bw / 2, y - bh - int(40 * scale)
    W, H = d.im.size
    bx = min(max(bx, 20 * scale), W - bw - 20 * scale)       # keep the chip inside the frame; the leader still points home
    by = max(by, 20 * scale)
    a = int(255 * alpha)
    d.line([(x, y), (x, by + bh)], fill=side + (a,), width=max(2, int(3 * scale)))
    d.ellipse([x - 6 * scale, y - 6 * scale, x + 6 * scale, y + 6 * scale], fill=side + (a,))
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=int(8 * scale), fill=(22, 18, 14, int(215 * alpha)))
    d.rectangle([bx, by, bx + bar, by + bh], fill=side + (a,))
    d.text((bx + bar + pad, by + bh / 2), text, font=f, fill=(245, 233, 205, a), anchor="lm")


def arrow(d, pts, side, alpha, scale):
    """A thick arrow along a list of screen points with a head at the end."""
    if len(pts) < 2:
        return
    a = int(255 * alpha)
    wd = max(4, int(10 * scale))
    d.line(pts, fill=(20, 16, 12, int(160 * alpha)), width=wd + 6, joint="curve")
    d.line(pts, fill=side + (a,), width=wd, joint="curve")
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 34 * scale
    head = [(x2 + math.cos(ang) * L * 0.6, y2 + math.sin(ang) * L * 0.6),
            (x2 + math.cos(ang + 2.5) * L, y2 + math.sin(ang + 2.5) * L),
            (x2 + math.cos(ang - 2.5) * L, y2 + math.sin(ang - 2.5) * L)]
    d.polygon(head, fill=side + (a,))


def callout_box(d, title, line, alpha, scale, w):
    big, small = font("georgiab.ttf", int(40 * scale)), font("georgiai.ttf", int(28 * scale))
    tw = max(d.textlength(title, font=big), d.textlength(line, font=small))
    x0, y0 = w - tw - int(170 * scale), int(80 * scale)
    a = int(255 * alpha)
    d.rectangle([x0, y0, x0 + tw + int(70 * scale), y0 + int(118 * scale)], fill=(24, 19, 15, int(222 * alpha)))
    d.rectangle([x0 + 6, y0 + 6, x0 + tw + int(70 * scale) - 6, y0 + int(118 * scale) - 6], outline=(214, 176, 78, a), width=2)
    d.text((x0 + int(35 * scale), y0 + int(18 * scale)), title, font=big, fill=(214, 176, 78, a))
    d.text((x0 + int(35 * scale), y0 + int(70 * scale)), line, font=small, fill=(245, 233, 205, a))


def fade(t, t0, t1, dur):
    k = min(1.0, max(0.0, (t - t0) / 0.5))
    if t1 is not None:
        k *= min(1.0, max(0.0, (t1 - t) / 0.5))
    return min(k, min(1.0, max(0.0, (dur - t) / 0.5)))


def choose(beat, spec, anc, dur):
    """A label whose anchor name has candidates (name0, name1, ... in the anchors file) uses the candidate that stays
    in the middle of the frame while the label is shown and, among those, is nearest the lens."""
    pick = {}
    A, aw, ah = anc["anchors"], anc.get("w", 1920), anc.get("h", 1080)
    for it in spec:
        if it[0] != "label" or it[1] in A:
            continue
        cands = [k for k in A if k.startswith(it[1]) and k[len(it[1]):].isdigit()]
        if not cands:
            continue
        f0 = int(word_time(beat, it[4]) * FPS)
        f1 = int((word_time(beat, it[5]) if it[5] else dur) * FPS)

        def score(k):
            tr = A[k][f0:f1] or A[k][-1:]
            good = [p for p in tr if p[2] and 0.2 * aw < p[0] < 0.8 * aw and 0.25 * ah < p[1] < 0.85 * ah]
            sweep = abs(tr[-1][0] - tr[0][0]) if good else 0.0       # parallax: nearer things cross more of the screen
            return (len(good) >= 0.9 * len(tr), sweep)
        pick[it[1]] = max(cands, key=score)
    if pick:
        print(beat, "anchors chosen:", pick)
    return pick


def build(beat, res):
    spec = SPEC.get(beat)
    if not spec:
        raise SystemExit(f"{beat}: nothing to draw")
    clip = os.path.join(ROOT, "renders", f"{beat}_{res}p.mp4")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip], text=True))
    w, h = (1920, 1080) if res == "1080" else (1280, 720)
    scale = w / 1920
    ap = os.path.join(HERE, "anchors", f"{beat}.json")
    anc = json.load(open(ap)) if os.path.exists(ap) else {"anchors": {}, "w": w, "h": h}
    sx, sy = w / anc.get("w", w), h / anc.get("h", h)
    pick = choose(beat, spec, anc, dur)
    tmp = os.path.join(ROOT, "renders", f"tac_{beat}")
    os.makedirs(tmp, exist_ok=True)
    n = int(round(dur * FPS))
    for fi in range(n):
        t = fi / FPS
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for it in spec:
            kind = it[0]
            if kind == "callout":
                _, title, line, w0, w1 = it
                t0 = word_time(beat, w0)
                al = fade(t, t0, word_time(beat, w1) if w1 else None, dur)
                if al > 0:
                    callout_box(d, title, line, al, scale, w)
            elif kind == "label":
                _, name, text, side, w0, w1 = it
                track = anc["anchors"].get(pick.get(name, name))
                if not track:
                    continue
                x, y, on = track[min(fi, len(track) - 1)]
                aw, ah = anc.get("w", w), anc.get("h", h)
                on = on and 0.05 * aw < x < 0.95 * aw and 0.1 * ah < y < 0.97 * ah
                al = fade(t, word_time(beat, w0), word_time(beat, w1) if w1 else None, dur)
                if on and al > 0:
                    chip(d, x * sx, y * sy, text, side, al, scale)
            elif kind == "arrow":
                _, name, side, w0, grow = it
                track = anc["anchors"].get(name)
                if not track:
                    continue
                t0 = word_time(beat, w0)
                al = fade(t, t0, None, dur)
                if al <= 0:
                    continue
                # the arrow is the anchor's own path from t0 up to now, as it would be seen from the current camera:
                # use the path recorded in "<name>_path" (screen points of the whole route in this frame) when exported
                path = anc["anchors"].get(name + "_path")
                if path:
                    pts = [(p[0] * sx, p[1] * sy) for p in path[min(fi, len(path) - 1)] if p[0] > -1000]
                    k = min(1.0, (t - t0) / grow)
                    pts = pts[: max(2, int(len(pts) * k))]
                    if pts and 0 < pts[0][0] < w and 0 < pts[0][1] < h:      # only while its start is in the picture
                        arrow(d, pts, side, al, scale)
        img.save(os.path.join(tmp, f"o{fi:05d}.png"))
    out = os.path.join(ROOT, "renders", f"{beat}_{res}p_tac.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-framerate", str(FPS), "-i", os.path.join(tmp, "o%05d.png"),
                    "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass[v]", "-map", "[v]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "copy", out], check=True)
    for fn in os.listdir(tmp):
        if fn.startswith("o") and fn.endswith(".png"):
            os.remove(os.path.join(tmp, fn))
    print("DONE", out)


if __name__ == "__main__":
    res = next((a.split("=")[1] for a in sys.argv if a.startswith("--res=")), "1080")
    for b in [a for a in sys.argv[1:] if not a.startswith("--")]:
        build(b, res)
