"""Side-by-side sheets: Flow still (left) and our two stills of that clip (right) -> renders/cmp_narrows_film_<tag>_<n>.jpg
   python narrows_film_compare.py v1 [rows_per_sheet=4]   (reads renders/nf_picks.json written by narrows_film.py -- stills auto)"""
import json
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.normpath(os.path.join(HERE, "..", "frames"))
R = os.path.join(HERE, "renders")
tag = sys.argv[1] if len(sys.argv) > 1 else "v1"
per = int(sys.argv[2]) if len(sys.argv) > 2 else 4
picks = json.load(open(os.path.join(R, "nf_picks.json")))
clips = {}
for f, c in picks.items():
    clips.setdefault(c, []).append(int(f))
order = ["S05a", "S05b", "S12a", "S12b", "S16a", "S16b", "S17a", "S17b"]
H = 300
rows = []
for c in order:
    ref = Image.open(os.path.join(FRAMES, c + ".jpeg")).convert("RGB")
    ref = ref.resize((int(ref.width * H / ref.height), H))
    ims = [ref]
    for f in sorted(clips.get(c, [])):
        p = os.path.join(R, f"nf_f{f:04d}.png")
        im = Image.open(p).convert("RGB") if os.path.exists(p) else Image.new("RGB", (16 * H // 9, H), (60, 0, 0))
        im = im.resize((int(im.width * H / im.height), H))
        d = ImageDraw.Draw(im)
        d.text((6, 4), f"{c} f{f}", fill=(255, 255, 0))
        ims.append(im)
    rows.append(ims)
n = 0
for i in range(0, len(rows), per):
    chunk = rows[i:i + per]
    W = max(sum(im.width for im in r) + 4 * (len(r) - 1) for r in chunk)
    sheet = Image.new("RGB", (W, H * len(chunk) + 4 * (len(chunk) - 1)), (20, 20, 20))
    y = 0
    for r in chunk:
        x = 0
        for im in r:
            sheet.paste(im, (x, y))
            x += im.width + 4
        y += H + 4
    n += 1
    out = os.path.join(R, f"cmp_narrows_film_{tag}_{n}.jpg")
    sheet.save(out, quality=88)
    print("saved", out)
