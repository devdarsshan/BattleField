"""Join each map render with its Flow still (system Python, PIL):  python map_compare.py [S03a S07a ...]

Writes renders/cmp_map_<clip>.jpg: the Flow still on the left, the Blender render on the right, same height.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(os.path.dirname(HERE), "frames")
R = os.path.join(HERE, "renders")
clips = sys.argv[1:] or ["S03a", "S06a", "S03b", "S04a", "S04b", "S07a", "S07b", "S09a", "S09b", "S15a", "S15b"]
for c in ([] if clips[:1] == ["film"] else clips):
    ref = os.path.join(FRAMES, c + ".jpeg")
    mine = os.path.join(R, f"map_{c}.png")
    if not (os.path.exists(mine)):
        continue
    b = Image.open(mine).convert("RGB")
    if os.path.exists(ref):
        a = Image.open(ref).convert("RGB")
        a = a.resize((round(a.width * b.height / a.height), b.height), Image.LANCZOS)
    else:
        a = Image.new("RGB", (b.width, b.height), (60, 60, 60))
    sheet = Image.new("RGB", (a.width + b.width + 6, b.height), (255, 255, 255))
    sheet.paste(a, (0, 0))
    sheet.paste(b, (a.width + 6, 0))
    ImageDraw.Draw(sheet).text((6, 4), "Flow " + c, fill=(255, 255, 255))
    ImageDraw.Draw(sheet).text((a.width + 12, 4), "Blender " + c, fill=(255, 255, 255))
    sheet.save(os.path.join(R, f"cmp_map_{c}.jpg"), quality=88)
    print("wrote", f"cmp_map_{c}.jpg")


# stacked review sheet: Flow left, Blender right, one row per clip
rows = [] if clips[:1] == ["film"] else [x for x in ["S03a", "S04b", "S07a", "S09b", "S15b"] if os.path.exists(os.path.join(R, f"cmp_map_{x}.jpg"))]
if rows:
    ims = [Image.open(os.path.join(R, f"cmp_map_{x}.jpg")).convert("RGB") for x in rows]
    w = max(i.width for i in ims)
    sheet = Image.new("RGB", (w, sum(i.height for i in ims)), (255, 255, 255))
    y = 0
    for i in ims:
        sheet.paste(i, (0, y))
        y += i.height
    sheet.save(os.path.join(R, "cmp_map_review2.jpg"), quality=86)
    print("wrote cmp_map_review2.jpg")


# ---- film stills: python map_compare.py film vN   -> renders/cmp_map_film_vN_1.jpg and _2.jpg
# One row per clip: the Flow still, then our early and late stills (frames listed in renders/timing_map.json).
if clips and clips[0] == "film":
    import json
    tag = clips[1] if len(clips) > 1 else "v1"
    rv = json.load(open(os.path.join(R, "timing_map.json")))["review_frames"]
    order = ["S03a", "S03b", "S04a", "S04b", "S06a", "S06b", "S07a", "S07b", "S09a", "S09b", "S15a", "S15b"]
    TW, TH = 560, 315
    rows = []
    for c in order:
        row = Image.new("RGB", (TW * 3 + 12, TH), (255, 255, 255))
        ref = os.path.join(FRAMES, c + ".jpeg")
        if os.path.exists(ref):
            row.paste(Image.open(ref).convert("RGB").resize((TW, TH), Image.LANCZOS), (0, 0))
        else:
            row.paste(Image.new("RGB", (TW, TH), (60, 60, 60)), (0, 0))
            ImageDraw.Draw(row).text((TW // 2 - 60, TH // 2), "no Flow still yet (pending)", fill=(255, 255, 255))
        for k, f in enumerate(rv[c]):
            p = os.path.join(R, f"map_f{f:04d}.png")
            if os.path.exists(p):
                row.paste(Image.open(p).convert("RGB").resize((TW, TH), Image.LANCZOS), ((k + 1) * (TW + 6), 0))
        d = ImageDraw.Draw(row)
        d.text((6, 4), "Flow " + c, fill=(255, 255, 255))
        d.text((TW + 12, 4), f"ours {c} frame {rv[c][0]}", fill=(255, 255, 255))
        d.text((2 * TW + 18, 4), f"ours {c} frame {rv[c][1]}", fill=(255, 255, 255))
        rows.append(row)
    for part, chunk in enumerate((rows[:6], rows[6:]), 1):
        sheet = Image.new("RGB", (chunk[0].width, sum(r.height for r in chunk) + 6 * (len(chunk) - 1)), (255, 255, 255))
        y = 0
        for r in chunk:
            sheet.paste(r, (0, y))
            y += r.height + 6
        sheet.save(os.path.join(R, f"cmp_map_film_{tag}_{part}.jpg"), quality=88)
        print("wrote", f"cmp_map_film_{tag}_{part}.jpg")
    sys.exit(0)
