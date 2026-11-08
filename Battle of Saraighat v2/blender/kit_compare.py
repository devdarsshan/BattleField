"""Comparison sheets for the kit (plain python + PIL, no Blender).

  python kit_compare.py NAME  stillA stillB ... -- refpath refpath ...  [--cols 3] [--cell 640x360]

Our stills are names from renders/stills (kit_<name>.jpg) or paths; refs are paths relative to ../refs (e.g. cast/Lachit_Borphukan.jpeg,
competitor/c_410.jpg). Everything is scaled to one cell size (default 640x360, the size the audience sees) with a label, and written to
renders/compare/kit_lineup_<NAME>.jpg. Reference portraits are letterboxed, not cropped.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.normpath(os.path.join(HERE, "..", "refs"))
OUT = os.path.join(HERE, "renders", "compare")


def load(p, ours):
    cand = [p, os.path.join(HERE, "renders", "stills", f"kit_{p}.jpg"), os.path.join(HERE, "renders", "stills", p),
            os.path.join(REFS, p)]
    for c in cand:
        if os.path.exists(c):
            return Image.open(c).convert("RGB")
    raise SystemExit(f"not found: {p}")


def fit(im, cw, ch, bg=(24, 24, 24)):
    r = min(cw / im.width, ch / im.height)
    im2 = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    cell = Image.new("RGB", (cw, ch), bg)
    cell.paste(im2, ((cw - im2.width) // 2, (ch - im2.height) // 2))
    return cell


def main():
    a = sys.argv[1:]
    name = a[0]
    cols, cell = 3, (640, 360)
    if "--cols" in a:
        i = a.index("--cols")
        cols = int(a[i + 1])
        del a[i:i + 2]
    if "--cell" in a:
        i = a.index("--cell")
        cell = tuple(int(v) for v in a[i + 1].split("x"))
        del a[i:i + 2]
    rest = a[1:]
    ours, refs = (rest[:rest.index("--")], rest[rest.index("--") + 1:]) if "--" in rest else (rest, [])
    items = [(load(p, True), "ours: " + os.path.basename(p)) for p in ours] + [(load(p, False), "ref: " + os.path.basename(p)) for p in refs]
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell[0], rows * cell[1]), (24, 24, 24))
    for i, (im, label) in enumerate(items):
        c = fit(im, *cell)
        d = ImageDraw.Draw(c)
        d.rectangle((0, 0, 8 + 7 * len(label), 16), fill=(0, 0, 0))
        d.text((4, 2), label, fill=(255, 255, 0))
        sheet.paste(c, ((i % cols) * cell[0], (i // cols) * cell[1]))
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, f"kit_lineup_{name}.jpg")
    sheet.save(out, quality=90)
    print(out)


if __name__ == "__main__":
    main()
