"""Text overlays for the Kargil film (adapted from Uri edit/make_overlays.py, 2026-11-26): the title card, name plates,
place/date cards, the odds callouts in the first 30 s, quote cards, the three attack lines, a map key on every map beat
(India blue, Pakistan green) and the casualty panel (S39) that names each source beside its figure.
1920x1080 transparent PNGs plus overlays.json (when each is shown), timed from the narration (godot/beats.json).
Every fact on screen is from the approved script (audio/lines.txt) and Sources.md; nothing is added.

  python edit/make_overlays.py        # writes edit/overlays/*.png, edit/title_card.png, edit/overlays.json

Styles as Uri (Visual_Style.md): dark plaque, thin gold border, serif capitals, italic gloss; title card on the darkened map.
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
BLUE, GREEN, RED = (40, 90, 210), (40, 150, 60), (200, 40, 30)
TITLE_AFTER = "S05"          # the title card sits between S05 and S06 (shot list)
TITLE_SECONDS = 2.0

# people: beat, word, name, gloss, seconds
PLATES = [
    ("S02", "Yogendra Singh Yadav", "GRENADIER YOGENDRA SINGH YADAV", "18 Grenadiers, nineteen years old", 4.5),
    ("S10", "Saurabh Kalia", "CAPTAIN SAURABH KALIA", "Led the first patrol; captured and killed", 4.5),
    ("S15", "Ajay Ahuja", "SQUADRON LEADER AJAY AHUJA", "Indian Air Force; killed", 4.0),
    ("S17", "Rajesh Adhikari", "MAJOR RAJESH ADHIKARI", "18 Grenadiers; killed near the top of Tololing", 4.5),
    ("S18", "Vivek Gupta", "MAJOR VIVEK GUPTA", "2 Rajputana Rifles; killed leading the first company", 4.5),
    ("S20", "Vikram Batra", "CAPTAIN VIKRAM BATRA", "13 Jammu and Kashmir Rifles", 4.0),
    ("S23", "Bajwa", "BRIGADIER M. P. S. BAJWA", "His brigade takes over at Tiger Hill", 4.0),
    ("S23", "Kushal Thakur", "COLONEL KUSHAL THAKUR", "Commanding officer, 18 Grenadiers", 4.0),
    ("S26", "Balwan Singh", "LIEUTENANT BALWAN SINGH", "Leads the Ghatak platoon", 4.0),
    ("S33", "Karnal Sher Khan", "CAPTAIN KARNAL SHER KHAN", "Pakistani officer, killed 5 July 1999", 4.5),
    ("S35", "Nawaz Sharif", "NAWAZ SHARIF", "Prime Minister of Pakistan", 3.5),
    ("S35", "Bill Clinton", "BILL CLINTON", "President of the United States", 3.5),
]
# places and dates: beat, word (None = 1 s in), place, note, seconds
LABELS = [
    ("S01", None, "TIGER HILL, KARGIL", "Night of 3 July 1999", 5.0),
    ("S05", "Kargil War", "THE KARGIL WAR", "India and Pakistan, May to July 1999", 4.5),
    ("S08", "winter", "WINTER 1998-99", "Pakistani troops move onto the heights", 4.5),
    ("S09", "third of May", "3 MAY 1999", "Shepherds report armed men", 4.0),
    ("S12", "Lahore", "LAHORE", "A peace declaration, three months earlier", 4.0),
    ("S12", "nuclear", "1998", "Both countries test nuclear weapons", 4.0),
    ("S15", "twenty-sixth of May", "26 MAY 1999", "The Air Force joins", 3.5),
    ("S16", "Tololing", "TOLOLING, NEAR DRASS", "Attacked from 22 May 1999", 4.5),
    ("S18", "twelfth of June", "NIGHT OF 12 JUNE 1999", "2 Rajputana Rifles go in", 4.0),
    ("S19", "ten past four", "4:10 A.M., 13 JUNE 1999", "Tololing taken", 4.0),
    ("S20", "Point 5140", "POINT 5140", "A week later", 3.5),
    ("S21", "Tiger Hill rises", "TIGER HILL", "About 5,060 m, a few km from Drass", 4.5),
    ("S23", "twenty-fourth of June", "24 JUNE 1999", "18 Grenadiers get the order", 4.0),
    ("S25", "quarter past five", "5:15 P.M., 3 JULY 1999", "The guns open fire", 4.0),
    ("S30", "fourth of July", "4 JULY 1999", "India announces Tiger Hill taken", 4.0),
    ("S31", "fifth of July", "5 JULY 1999", "About 200 men of 8 Sikh on the western ridge", 4.5),
    ("S34", "eighth of July", "ABOUT 8 JULY 1999", "The top and its ridges in Indian hands", 4.5),
    ("S35", None, "WASHINGTON", "4 July 1999", 3.5),
    ("S37", "seventh of July", "POINT 4875, 7 JULY 1999", "Captain Vikram Batra is killed", 4.5),
    ("S38", "twenty-sixth of July", "26 JULY 1999", "The last positions cleared: Kargil Vijay Diwas", 5.0),
]
# callouts in the upper left: the odds in the first 30 s and the numbers and plan later on
CALLOUTS = [
    ("S01", "near-vertical", "THE NORTH-EASTERN FACE", "Near-vertical rock and snow, at night", 4.5),
    ("S02", "five thousand", "PAKISTANI BUNKERS", "On the top, about 5,000 m up", 4.0),
    ("S03", "main road", "THE HIGHWAY", "Srinagar to Ladakh, in full view", 4.0),
    ("S03", "uphill", "EVERY ATTACK SO FAR", "Uphill, in the open", 3.5),
    ("S09", "few hundred", "INDIA'S FIRST ESTIMATE", "A few hundred militants", 3.0),
    ("S09", "passes a thousand", "THREE WEEKS LATER", "More than 1,000", 3.5),
    ("S10", "hundred posts", "MORE THAN 100 POSTS", "On India's side of the line", 4.0),
    ("S14", "no Indian soldier", "THE CABINET'S ORDER", "No soldier, no aircraft crosses the Line of Control", 5.0),
    ("S24", "8 Sikh", "8 SIKH", "From the west", 3.0),
    ("S24", "Grenadiers will", "18 GRENADIERS", "From the east", 3.0),
    ("S24", "Ghatak platoon", "THE GHATAK PLATOON", "Up the north-eastern face", 4.0),
    ("S25", "twenty-two batteries", "ABOUT 22 BATTERIES", "About 13 hours of fire (reports)", 4.5),
    ("S26", "thousand feet", "ABOUT 1,000 FEET", "Near-vertical, at night, on fixed ropes", 4.5),
    ("S29", "dozen bullets", "MORE THAN A DOZEN BULLETS", "Accounts differ on the number", 4.5),
    ("S40", "Massed artillery", "1. MASSED ARTILLERY", "Smashes the bunkers first", 3.0),
    ("S40", "climbs at night", "2. NIGHT CLIMBS", "Infantry goes up in the dark", 3.0),
    ("S40", "more than one side", "3. SEVERAL DIRECTIONS", "Including the hardest faces", 3.5),
    ("S41", "stays behind", "INDIA STAYS BEHIND THE LINE", "The world's pressure lands on Pakistan", 4.5),
    ("S42", "Param Vir Chakra", "PARAM VIR CHAKRA", "India's highest award for bravery in battle", 4.5),
    ("S42", "At nineteen", "THE YOUNGEST EVER RECIPIENT", "Aged nineteen", 4.0),
]
# quotes: beat, word, who, quote, seconds
QUOTES = [
    ("S11", "freedom fighters", "PAKISTAN'S CLAIM", "\u201cKashmiri freedom fighters\u201d", 3.5),
    ("S11", "Northern Light", "IN FACT", "Mostly soldiers of the Northern Light Infantry", 4.0),
    ("S19", "Tololing Top", "THE COMMANDING OFFICER, BY RADIO", "\u201cSir, I'm on Tololing Top.\u201d", 4.5),
    ("S20", "Yeh dil", "CAPTAIN VIKRAM BATRA", "\u201cYeh dil maange more.\u201d", 4.5),
]
# map beats get a key in the lower right for the whole beat
MAP_KEY_BEATS = ["S06", "S08", "S12", "S14", "S36", "S38", "S39", "S40", "S41"]
# the casualty panel: (beat, word that reveals the row, source, figure)
CLAIMS = [
    ("S39", "five hundred", "India, official count", "527 killed, 1,300+ wounded"),
    ("S39", "four hundred and fifty", "Pakistan Army, named later", "453 dead"),
    ("S39", "four thousand", "Nawaz Sharif, later", "over 4,000"),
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
    """Upper-right panel listing the first n casualty figures, each with its source."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    head, src, fig = font("georgiab.ttf", 34), font("georgiai.ttf", 28), font("georgiab.ttf", 34)
    pw, x0, y0 = 860, W - 90 - 860, 110
    ph = 96 + 96 * len(CLAIMS)
    d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=DARK + (222,))
    d.rectangle([x0 + 6, y0 + 6, x0 + pw - 6, y0 + ph - 6], outline=GOLD + (255,), width=2)
    spaced(d, (x0 + 34, y0 + 26), "THE DEAD: WHO IS COUNTING", head, GOLD, 3)
    for i, (_, _, source, figure) in enumerate(CLAIMS[:n]):
        y = y0 + 92 + i * 96
        d.line([(x0 + 34, y - 8), (x0 + pw - 34, y - 8)], fill=(110, 95, 70), width=1)
        d.text((x0 + 34, y + 4), source, font=src, fill=CREAM)
        d.text((x0 + 34, y + 40), figure, font=fig, fill=GOLD)
    img.save(os.path.join(HERE, "overlays", name + ".png"))


def title_card():
    """Opaque 1920x1080 title card: the Kargil relief map (K05), darkened to a silhouette, under the title."""
    base = Image.open(os.path.join(ROOT, "godot", "textures", "kargil_map.jpg")).convert("L").resize((W, H))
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
        spaced(d, (cx + off, 372 + off), "KARGIL WAR", big, col, 10, anchor="m")
    spaced(d, (cx, 540), "T I G E R   H I L L", font("georgiab.ttf", 64), GOLD, 14, anchor="m")
    d.line([(cx - 470, 650), (cx + 470, 650)], fill=GOLD, width=3)
    d.text((cx, 700), "India and Pakistan in the mountains of Kargil, 1999", font=mid, fill=CREAM, anchor="mm")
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

    for i, (beat, word, name, gloss, secs) in enumerate(PLATES):
        fn = f"plate_{beat}_{i}"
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
    for i, (beat, word, who, quote, secs) in enumerate(QUOTES):
        fn = f"quote_{beat}_{i}"
        plaque([(who, "big"), (quote, "small")], fn, w_min=520, corner="ul")
        add(fn, word_time(beat, word), secs, "callout", beat)
    map_key("key_kashmir", [("INDIA", BLUE), ("PAKISTAN", GREEN)])
    for beat in MAP_KEY_BEATS:
        items.append(dict(file="overlays/key_kashmir.png", t0=round(start[beat] + 0.4, 2), t1=round(start[beat] + beats[beat]["len"] - 0.3, 2), kind="key", beat=beat))
    # the casualty panel grows one row at a time and stays up to the end of S39
    end39 = start["S39"] + beats["S39"]["len"] - 0.3
    times = [word_time(b, w) for b, w, _, _ in CLAIMS]
    for n in range(1, len(CLAIMS) + 1):
        fn = f"claims_{n}"
        claims_panel(fn, n)
        t0 = times[n - 1]
        t1 = times[n] if n < len(CLAIMS) else end39
        items.append(dict(file=f"overlays/{fn}.png", t0=round(t0, 2), t1=round(t1 + 0.05, 2), kind="claims", beat=CLAIMS[n - 1][0],
                          nofade=n > 1, last=n == len(CLAIMS)))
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
