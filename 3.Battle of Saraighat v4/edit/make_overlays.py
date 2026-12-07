"""Static text overlays for the Hydaspes film: title card, name plates, source plates, place/date labels and the two
odds callouts. 1920x1080 transparent PNGs plus overlays.json (when each is shown), timed from the narration.
Nothing here touches the Godot scenes. Tactical overlays that follow the moving camera are a separate step.

  python edit/make_overlays.py         # writes edit/overlays/*.png, edit/title_card.png, edit/overlays.json

Styles follow _channel-context/Visual_Style.md (plates: dark plaque, thin gold border, serif capitals, italic gloss;
title card: dark map silhouette, spaced "THE BATTLE OF", large gold serif title, sides and date, gold rules, small red star).
Facts on plates come from Sources.md: Arrian c. 130-150 CE, Plutarch c. 100 CE, Curtius 1st century CE, Diodorus c. 30 BCE.
Times are (beat, word in that beat's narration), so they follow the real clip lengths.
"""
import json
import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
FONTS = "C:/Windows/Fonts/"
W, H = 1920, 1080
GOLD, CREAM, DARK = (214, 176, 78), (245, 233, 205), (24, 19, 15)
TITLE_AFTER = "S02"          # the title card sits between S02 and S03 (shot list)
TITLE_SECONDS = 1.8          # under 2 s

# beat, word at which the plate appears (None = 1.2 s into the clip), name, gloss, seconds shown
PLATES = [
    ("S03", "King Porus", "PORUS", "Indian king east of the Jhelum", 4.0),
    ("S04", "Alexander", "ALEXANDER III OF MACEDON", "Aged twenty-nine", 4.0),
    ("S06", "Taxiles", "TAXILES", "King of Taxila (Omphis in Curtius)", 4.0),
    ("S13", "Attalus", "ATTALUS", "Alexander's double, in Curtius only", 3.5),
    ("S15", "Ptolemy", "PTOLEMY", "General, eyewitness, later king of Egypt", 4.0),
    ("S17", "his son", "THE SON OF PORUS", "Leads the chariots", 3.5),
    ("S21", "Coenus", "COENUS", "Macedonian cavalry commander", 3.5),
    ("S25", "Darius", "DARIUS III", "Persian king Alexander beat twice", 3.5),
    ("S27", "Meroes", "MEROES", "An old friend of Porus", 3.5),
    ("S31", "Bucephalus", "BUCEPHALUS", "Alexander's horse since boyhood", 3.5),
    ("S40", "Chandragupta", "CHANDRAGUPTA MAURYA", "Founder of the Maurya Empire", 4.0),
]
# source plates, the first time each ancient writer is named (shot list: show how late the sources are)
SOURCES = [
    ("S09", "Curtius", "QUINTUS CURTIUS RUFUS", "Roman writer, 1st century CE: about 400 years later"),
    ("S20", "Arrian", "ARRIAN", "Greek writer, c. 130-150 CE: about 450 years later"),
    ("S22", "Diodorus", "DIODORUS OF SICILY", "Greek writer, c. 30 BCE: about 300 years later"),
    ("S26", "Plutarch", "PLUTARCH", "Greek writer, c. 100 CE: about 425 years later"),
]
# beat, word (None = start), place, note, seconds
LABELS = [
    ("S03", None, "THE HYDASPES (JHELUM), PUNJAB", "Early summer, 326 BC", 4.5),
    ("S06", "Taxila", "TAXILA", "", 3.0),
    ("S14", None, "ABOUT 17 MILES UPSTREAM", "The night crossing", 4.0),
    ("S31", "two cities", "BUCEPHALA AND NICAEA", "Founded on the battlefield", 4.0),
    ("S32", "Hyphasis", "THE HYPHASIS (BEAS)", "Where the march ends", 4.0),
]
# the odds on screen in the first 30 s (script header), upper-left callouts
CALLOUTS = [
    ("S03", "eighty-five", "PORUS", "85 to 200 war elephants", 5.0),
    ("S04", "never lost", "ALEXANDER", "Has never lost a battle", 4.5),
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


def title_card():
    """Opaque 1920x1080 title card: the campaign's relief map, darkened to a silhouette, under the title."""
    base = Image.open(os.path.join(ROOT, "godot", "textures", "world_relief.jpg")).convert("L").resize((W, H))
    base = base.point(lambda v: int(v * 0.32))
    img = Image.merge("RGB", (base.point(lambda v: int(v * 1.05) + 14), base.point(lambda v: int(v * 0.9) + 11), base.point(lambda v: int(v * 0.75) + 9)))
    vig = Image.radial_gradient("L").resize((W, H)).filter(ImageFilter.GaussianBlur(40))
    img = Image.composite(Image.new("RGB", (W, H), (20, 16, 13)), img, vig)
    d = ImageDraw.Draw(img)
    cx = W // 2
    small, big, mid = font("georgia.ttf", 34), font("georgiab.ttf", 170), font("georgiai.ttf", 40)
    spaced(d, (cx, 300), "T H E   B A T T L E   O F   T H E", small, CREAM, 8, anchor="m")
    d.line([(cx - 380, 365), (cx + 380, 365)], fill=GOLD, width=3)
    for off, col in ((5, (70, 52, 20)), (0, GOLD)):
        spaced(d, (cx + off, 405 + off), "HYDASPES", big, col, 12, anchor="m")
    d.line([(cx - 380, 630), (cx + 380, 630)], fill=GOLD, width=3)
    d.text((cx, 680), "Porus vs Alexander of Macedon, 326 BC", font=mid, fill=CREAM, anchor="mm")
    star = [(cx + (22 if i % 2 == 0 else 9) * math.sin(i * math.pi / 5), 770 - (22 if i % 2 == 0 else 9) * math.cos(i * math.pi / 5)) for i in range(10)]
    d.polygon(star, fill=(190, 40, 34))
    img.save(os.path.join(HERE, "title_card.png"))


def timeline():
    """Beat start times in the final film (title card inserted after TITLE_AFTER) and a word-time function."""
    timing = json.load(open(os.path.join(HERE, "wav_timing.json")))
    lines = {}
    for l in open(os.path.join(ROOT, "audio", "lines.txt"), encoding="utf-8"):
        if "|" in l:
            k, v = l.split("|", 1)
            lines[k.strip()] = v.strip()
    start, t = {}, 0.0
    for i in range(1, 42):
        b = "S%02d" % i
        start[b] = t
        t += timing[b]["beat_seconds"]
        if b == TITLE_AFTER:
            t += TITLE_SECONDS

    def word_time(beat, word):
        txt = lines[beat]
        idx = txt.find(word)
        if idx < 0:
            raise SystemExit(f"{beat}: '{word}' not in the narration")
        return start[beat] + 0.8 + idx / len(txt) * timing[beat]["wav_seconds"] * 0.97

    return start, word_time, t


def build():
    os.makedirs(os.path.join(HERE, "overlays"), exist_ok=True)
    start, word_time, total = timeline()
    items = []
    for beat, word, name, gloss, secs in PLATES:
        fn = f"plate_{beat}"
        plaque([(name, "big"), (gloss, "small")], fn)
        t = word_time(beat, word) if word else start[beat] + 1.2
        items.append(dict(file=f"overlays/{fn}.png", t0=round(t, 2), t1=round(t + secs, 2), kind="plate", beat=beat))
    for beat, word, name, gloss in SOURCES:
        fn = f"source_{beat}"
        plaque([(name, "big"), (gloss, "small")], fn)
        t = word_time(beat, word)
        items.append(dict(file=f"overlays/{fn}.png", t0=round(t, 2), t1=round(t + 4.0, 2), kind="source", beat=beat))
    for beat, word, place, note, secs in LABELS:
        fn = f"label_{beat}"
        plaque([(place, "big")] + ([(note, "small")] if note else []), fn, w_min=420)
        t = word_time(beat, word) if word else start[beat] + 1.0
        items.append(dict(file=f"overlays/{fn}.png", t0=round(t, 2), t1=round(t + secs, 2), kind="label", beat=beat))
    for beat, word, who, what, secs in CALLOUTS:
        fn = f"callout_{beat}"
        plaque([(who, "big"), (what, "small")], fn, w_min=420, corner="ul")
        t = word_time(beat, word)
        items.append(dict(file=f"overlays/{fn}.png", t0=round(t, 2), t1=round(t + secs, 2), kind="callout", beat=beat))
    title_card()
    # never two lower-left plates at once: push a later one back until the first has gone
    items.sort(key=lambda i: i["t0"])
    last_end = {"ll": -1.0, "ul": -1.0}
    for it in items:
        corner = "ul" if it["kind"] == "callout" else "ll"
        if it["t0"] < last_end[corner] + 0.3:
            shift = last_end[corner] + 0.3 - it["t0"]
            it["t0"] = round(it["t0"] + shift, 2)
            it["t1"] = round(it["t1"] + shift, 2)
        last_end[corner] = it["t1"]
    title_t = start[TITLE_AFTER] + json.load(open(os.path.join(HERE, "wav_timing.json")))[TITLE_AFTER]["beat_seconds"]
    json.dump(dict(title_card="title_card.png", title_at=round(title_t, 3), title_seconds=TITLE_SECONDS, overlays=items),
              open(os.path.join(HERE, "overlays.json"), "w"), indent=2)
    print(f"{len(items)} overlays; title card at {title_t:.1f} s for {TITLE_SECONDS} s; film about {total:.0f} s")


if __name__ == "__main__":
    build()
