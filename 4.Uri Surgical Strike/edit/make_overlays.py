"""Text overlays for the Uri film (adapted from Hydaspes edit/make_overlays.py, 2026-11-23): the title card, name plates,
place/date labels, the odds callouts in the first 30 s, quote cards, a map key on every map beat (India blue, Pakistan
green; Myanmar orange on S14) and the casualty-claims panel (S35-S36) that names each source beside its figure.
1920x1080 transparent PNGs plus overlays.json (when each is shown), timed from the narration (godot/beats.json).
Every fact on screen is from the approved script (audio/lines.txt) and Sources.md; nothing is added.

  python edit/make_overlays.py        # writes edit/overlays/*.png, edit/title_card.png, edit/overlays.json

Styles follow _channel-context/Visual_Style.md (plates: dark plaque, thin gold border, serif capitals, italic gloss;
title card: dark map silhouette, spaced "THE", large gold serif title, sides and date, gold rules, small red star).
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
FONTS = "C:/Windows/Fonts/"
W, H = 1920, 1080
GOLD, CREAM, DARK = (214, 176, 78), (245, 233, 205), (24, 19, 15)
BLUE, GREEN, ORANGE, RED = (40, 90, 210), (40, 150, 60), (235, 140, 50), (200, 40, 30)
TITLE_AFTER = "S04"          # the title card sits between S04 and S05 (shot list)
TITLE_SECONDS = 2.0

# people: beat, word, name, gloss, seconds
PLATES = [
    ("S02", "Mike Tango", "MAJOR MIKE TANGO", "Team leader, known only by this name", 4.0),
    ("S13", "Hooda", "LT GEN D. S. HOODA", "In charge of the Army's northern front", 4.0),
    ("S20", "Rajendra Nimbhorkar", "RAJENDRA NIMBHORKAR", "Indian Army general; his own account", 4.0),
    ("S30", "Ranbir Singh", "LT GEN RANBIR SINGH", "Director General of Military Operations", 4.5),
    ("S33", "Nawaz Sharif", "NAWAZ SHARIF", "Prime Minister of Pakistan", 4.0),
]
# places and dates: beat, word (None = 1 s in), place, note, seconds
LABELS = [
    ("S01", None, "THE LINE OF CONTROL, KASHMIR", "Just after midnight, 29 September 2016", 5.0),
    ("S05", None, "URI, KASHMIR", "Indian Army brigade headquarters", 4.5),
    ("S08", "September", "URI CAMP, SEPTEMBER 2016", "A battalion changeover, soldiers in tents", 4.5),
    ("S09", "five thirty", "18 SEPTEMBER 2016", "About 5:30 a.m.", 4.0),
    ("S12", "Pathankot", "PATHANKOT AIR BASE", "Attacked in January 2016", 4.0),
    ("S14", "Manipur", "MANIPUR, JUNE 2015", "Army convoy ambushed: 18 soldiers killed", 4.5),
    ("S14", "Five days", "INTO MYANMAR", "Five days later, on foot", 4.0),
    ("S16", None, "A LAUNCH PAD", "A staging camp near the Line of Control", 4.5),
    ("S18", "4 Para", "KUPWARA: 4 PARA", "Crosses in the north", 3.5),
    ("S18", "9 Para", "POONCH: 9 PARA", "Much further south", 3.5),
    ("S20", None, "A VILLAGE NEAR THE LINE", "", 3.0),
    ("S22", None, "NIGHT OF 28 SEPTEMBER 2016", "The teams move out", 4.0),
    ("S24", "two in the morning", "ABOUT 2 A.M.", "At the targets (one report)", 4.0),
    ("S28", None, "BEFORE DAWN", "Crossing open ground in pairs", 3.5),
    ("S30", None, "NEW DELHI", "A few hours later", 3.5),
    ("S34", None, "TWO DAYS LATER", "Foreign reporters at the line, on Pakistan's tour", 4.5),
    ("S41", "Pulwama", "PULWAMA, FEBRUARY 2019", "40 Indian paramilitary police killed", 4.5),
    ("S41", "Balakot", "BALAKOT", "Indian fighter jets cross", 3.5),
]
# the odds in the first 30 s (shot list), upper left
CALLOUTS = [
    ("S02", "two militant", "THE TARGETS", "Two militant camps, about 500 m apart", 4.5),
    ("S03", "no helicopters", "NO HELICOPTERS", "On foot, over mined ground", 4.0),
    ("S03", "first light", "BACK BEFORE FIRST LIGHT", "", 3.5),
    ("S04", "nineteen", "URI, 18 SEPTEMBER 2016", "19 Indian soldiers killed", 4.5),
]
# quotes: beat, word, who, quote, seconds
QUOTES = [
    ("S12", "own choosing", "INDIAN ARMY", "\u201cAt the time and place of our own choosing\u201d", 5.0),
    ("S31", "surgical", "THE DGMO'S STATEMENT", "\u201cSurgical strikes\u201d \u00b7 casualties \u201csignificant\u201d \u00b7 no questions", 6.0),
    ("S33", "naked aggression", "NAWAZ SHARIF", "\u201cNaked aggression\u201d", 4.0),
    ("S39", "josh", "URI: THE SURGICAL STRIKE (2019 FILM)", "\u201cHow's the josh?\u201d", 4.5),
]
# map beats get a key in the lower right for the whole beat
MAP_KEY_BEATS = ["S06", "S07", "S12", "S13", "S15", "S18", "S32", "S33", "S35", "S36", "S41", "S42"]
# the claims panel: (beat, word that reveals the row, source, figure)
CLAIMS = [
    ("S35", "thirty-five", "Indian news channels", "35 to 50"),
    ("S35", "about twenty", "Indian Army, ten days later", "about 20"),
    ("S36", "eight to ten", "Indian newspaper, via people across the line", "8 to 10, two sites"),
    ("S36", "dozen", "Some analysts", "a dozen or fewer"),
    ("S36", "none", "Pakistan", "none"),
]


def font(name, size):
    return ImageFont.truetype(FONTS + name, size)


def spaced(draw, xy, text, fnt, fill, spacing, anchor="l"):
    widths = [draw.textlength(c, font=fnt) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor == "m":
        x -= total / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=fnt, fill=fill)
        x += w + spacing
    return total


def plaque(lines, name, w_min=520, corner="ll"):
    """A plate: dark plaque, thin gold border, serif capitals, italic gloss. corner ll = lower left, ul = upper left."""
    big, small = font("georgiab.ttf", 46), font("georgiai.ttf", 30)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = max([spaced(probe, (0, 0), t, big if k == "big" else small, CREAM, 4 if k == "big" else 0) for t, k in lines] + [w_min - 80])
    pw, ph = int(tw + 80), 36 + sum(60 if k == "big" else 44 for _, k in lines)
    x0, y0 = (110, H - 130 - ph) if corner == "ll" else (110, 90)
    d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=DARK + (222,))
    d.rectangle([x0 + 6, y0 + 6, x0 + pw - 6, y0 + ph - 6], outline=GOLD + (255,), width=2)
    y = y0 + 20
    for t, k in lines:
        if k == "big":
            spaced(d, (x0 + 40, y), t, big, GOLD, 4)
            y += 60
        else:
            d.text((x0 + 40, y), t, font=small, fill=CREAM)
            y += 44
    img.save(os.path.join(HERE, "overlays", name + ".png"))


def map_key(name, rows):
    """Lower-right key: coloured swatches with the side's name."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("georgiab.ttf", 30)
    pw, ph = 300, 30 + 50 * len(rows)
    x0, y0 = W - 110 - pw, H - 110 - ph
    d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=DARK + (215,))
    d.rectangle([x0 + 5, y0 + 5, x0 + pw - 5, y0 + ph - 5], outline=GOLD + (255,), width=2)
    for i, (label, col) in enumerate(rows):
        y = y0 + 22 + i * 50
        d.rectangle([x0 + 28, y + 4, x0 + 64, y + 34], fill=col + (255,), outline=CREAM + (255,), width=2)
        spaced(d, (x0 + 84, y), label, f, CREAM, 3)
    img.save(os.path.join(HERE, "overlays", name + ".png"))


def claims_panel(name, n):
    """Right-hand panel listing the first n claims: source in italic, figure in bold gold, a red bar to the figure."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    head, src, fig = font("georgiab.ttf", 34), font("georgiai.ttf", 26), font("georgiab.ttf", 30)
    pw, x0, y0 = 900, W - 90 - 900, 140
    ph = 90 + 112 * len(CLAIMS)
    d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=DARK + (222,))
    d.rectangle([x0 + 6, y0 + 6, x0 + pw - 6, y0 + ph - 6], outline=GOLD + (255,), width=2)
    spaced(d, (x0 + 34, y0 + 26), "MILITANTS KILLED: THE CLAIMS", head, GOLD, 3)
    hi = {"35 to 50": (35, 50), "about 20": (20, 20), "8 to 10, two sites": (8, 10), "a dozen or fewer": (0, 12), "none": (0, 0)}
    bar_x, bar_w = x0 + 34, pw - 68
    for i, (_, _, source, figure) in enumerate(CLAIMS[:n]):
        y = y0 + 86 + i * 112
        d.text((x0 + 34, y), source, font=src, fill=CREAM)
        d.text((x0 + pw - 34, y - 4), figure, font=fig, fill=GOLD, anchor="ra")
        lo, up = hi[figure]
        d.rectangle([bar_x, y + 48, bar_x + bar_w, y + 70], outline=(120, 105, 80), width=1)
        if lo > 0:
            d.rectangle([bar_x, y + 49, bar_x + bar_w * lo / 50, y + 69], fill=RED + (255,))
        if up > lo:
            d.rectangle([bar_x + bar_w * lo / 50, y + 49, bar_x + bar_w * up / 50, y + 69], fill=(235, 150, 140, 255))
        if up == 0:
            d.text((bar_x + 10, y + 46), "0", font=src, fill=CREAM)
    d.text((x0 + pw - 34, y0 + ph - 36), "bar scale: 0 to 50", font=font("georgiai.ttf", 20), fill=(190, 175, 150), anchor="ra")
    img.save(os.path.join(HERE, "overlays", name + ".png"))


def title_card():
    """Opaque 1920x1080 title card: the Kashmir relief map (K07), darkened to a silhouette, under the title."""
    base = Image.open(os.path.join(ROOT, "godot", "textures", "kashmir_map.jpg")).convert("L").resize((W, H))
    base = base.point(lambda v: int(v * 0.3))
    img = Image.merge("RGB", (base.point(lambda v: int(v * 1.05) + 12), base.point(lambda v: int(v * 0.92) + 10), base.point(lambda v: int(v * 0.8) + 9)))
    vig = Image.radial_gradient("L").resize((W, H)).filter(ImageFilter.GaussianBlur(40))
    img = Image.composite(Image.new("RGB", (W, H), (18, 15, 13)), img, vig)
    d = ImageDraw.Draw(img)
    cx = W // 2
    small, big, mid = font("georgia.ttf", 36), font("georgiab.ttf", 150), font("georgiai.ttf", 40)
    spaced(d, (cx, 280), "T H E", small, CREAM, 10, anchor="m")
    d.line([(cx - 470, 345), (cx + 470, 345)], fill=GOLD, width=3)
    for off, col in ((5, (70, 52, 20)), (0, GOLD)):
        spaced(d, (cx + off, 372 + off), "URI SURGICAL", big, col, 10, anchor="m")
    spaced(d, (cx, 540), "S T R I K E", font("georgiab.ttf", 64), GOLD, 14, anchor="m")
    d.line([(cx - 470, 650), (cx + 470, 650)], fill=GOLD, width=3)
    d.text((cx, 700), "India across the Line of Control, 29 September 2016", font=mid, fill=CREAM, anchor="mm")
    star = [(cx + (22 if i % 2 == 0 else 9) * math.sin(i * math.pi / 5), 790 - (22 if i % 2 == 0 else 9) * math.cos(i * math.pi / 5)) for i in range(10)]
    d.polygon(star, fill=(190, 40, 34))
    img.save(os.path.join(HERE, "title_card.png"))


def timeline():
    """Beat start times in the final film (title card inserted after TITLE_AFTER) and a word-time function."""
    beats = json.load(open(os.path.join(ROOT, "godot", "beats.json")))
    lines = {}
    for l in open(os.path.join(ROOT, "audio", "lines.txt"), encoding="utf-8"):
        if "|" in l:
            k, v = l.split("|", 1)
            lines[k.strip()] = v.strip()
    start, t = {}, 0.0
    for b in sorted(beats):
        start[b] = t
        t += beats[b]["len"]
        if b == TITLE_AFTER:
            t += TITLE_SECONDS

    def word_time(beat, word):
        txt = lines[beat]
        idx = txt.find(word)
        if idx < 0:
            raise SystemExit(f"{beat}: '{word}' not in the narration")
        return start[beat] + 0.8 + idx / len(txt) * beats[beat]["wav"] * 0.97

    return start, word_time, t, beats


def build():
    os.makedirs(os.path.join(HERE, "overlays"), exist_ok=True)
    start, word_time, total, beats = timeline()
    items = []

    def add(fn, t0, secs, kind, beat):
        items.append(dict(file=f"overlays/{fn}.png", t0=round(t0, 2), t1=round(t0 + secs, 2), kind=kind, beat=beat))

    for beat, word, name, gloss, secs in PLATES:
        fn = f"plate_{beat}"
        plaque([(name, "big"), (gloss, "small")], fn)
        add(fn, word_time(beat, word), secs, "plate", beat)
    for i, (beat, word, place, note, secs) in enumerate(LABELS):
        fn = f"label_{beat}_{i}"
        plaque([(place, "big")] + ([(note, "small")] if note else []), fn, w_min=420)
        add(fn, word_time(beat, word) if word else start[beat] + 1.0, secs, "label", beat)
    for i, (beat, word, who, what, secs) in enumerate(CALLOUTS):
        fn = f"callout_{beat}_{i}"
        plaque([(who, "big")] + ([(what, "small")] if what else []), fn, w_min=420, corner="ul")
        add(fn, word_time(beat, word), secs, "callout", beat)
    for beat, word, who, quote, secs in QUOTES:
        fn = f"quote_{beat}"
        plaque([(who, "big"), (quote, "small")], fn, w_min=520, corner="ul")
        add(fn, word_time(beat, word), secs, "callout", beat)
    map_key("key_kashmir", [("INDIA", BLUE), ("PAKISTAN", GREEN)])
    map_key("key_myanmar", [("INDIA", BLUE), ("MYANMAR", ORANGE)])
    for beat in MAP_KEY_BEATS:
        items.append(dict(file="overlays/key_kashmir.png", t0=round(start[beat] + 0.4, 2), t1=round(start[beat] + beats[beat]["len"] - 0.3, 2), kind="key", beat=beat))
    items.append(dict(file="overlays/key_myanmar.png", t0=round(start["S14"] + 0.4, 2), t1=round(start["S14"] + beats["S14"]["len"] - 0.3, 2), kind="key", beat="S14"))
    # the claims panel grows one row at a time and stays up to the end of S36
    end36 = start["S36"] + beats["S36"]["len"] - 0.3
    times = [word_time(b, w) for b, w, _, _ in CLAIMS]
    for n in range(1, len(CLAIMS) + 1):
        fn = f"claims_{n}"
        claims_panel(fn, n)
        t0 = times[n - 1]
        t1 = times[n] if n < len(CLAIMS) else end36
        items.append(dict(file=f"overlays/{fn}.png", t0=round(t0, 2), t1=round(t1 + 0.05, 2), kind="claims", beat=CLAIMS[n - 1][0], nofade=n > 1))
    title_card()
    # never two plates in the same corner at once: push a later one back until the first has gone
    items.sort(key=lambda i: i["t0"])
    last_end = {"ll": -1.0, "ul": -1.0}
    for it in items:
        if it["kind"] in ("key", "claims"):
            continue
        corner = "ul" if it["kind"] == "callout" else "ll"
        if it["t0"] < last_end[corner] + 0.3:
            shift = last_end[corner] + 0.3 - it["t0"]
            it["t0"] = round(it["t0"] + shift, 2)
            it["t1"] = round(it["t1"] + shift, 2)
        last_end[corner] = it["t1"]
    title_t = start[TITLE_AFTER] + beats[TITLE_AFTER]["len"]
    json.dump(dict(title_card="title_card.png", title_after=TITLE_AFTER, title_at=round(title_t, 3), title_seconds=TITLE_SECONDS,
                   overlays=items), open(os.path.join(HERE, "overlays.json"), "w"), indent=2)
    print(f"{len(items)} overlays; title card at {title_t:.1f} s for {TITLE_SECONDS} s; film about {total:.0f} s")


if __name__ == "__main__":
    build()
