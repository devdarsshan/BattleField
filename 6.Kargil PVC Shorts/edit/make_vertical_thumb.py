"""Finish a 9:16 Flow thumbnail for a Short (2026-12-07): fit to 1080x1920, find Flow's sparkle mark per image, paint it
out and put the channel logo on it. Same mark finder and eraser as 5.Kargil Tiger Hill/edit/make_thumbnail.py, with the
search box and sizes set for the tall frame.

    python edit/make_vertical_thumb.py IN.png OUT.jpg
"""
import importlib.util
import os
import sys

from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "5.Kargil Tiger Hill", "edit", "make_thumbnail.py")
spec = importlib.util.spec_from_file_location("make_thumbnail", SRC)
mt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mt)

W, H = 1080, 1920
mt.SEARCH = (760, 1640, 1075, 1915)   # the sparkle sits somewhere in this bottom-right box (768x1376 stills scaled up);
                                       # kept below y 1640 so scenery edges above it (P3 sandbags) can't win
mt.KNOWN = [(898, 1748)]               # centre seen on all four P3 thumbnails
mt.MARK = (898, 1748)
mt.STAR_R = 32                         # about 64 px across at 1080 wide
LOGO_PX = 140
PAD = 24                               # room for the soft shadow, so it never ends in a hard square edge on light ground


def fit(src):
    im = Image.open(src).convert("RGB")
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    y0 = (im.height - H) // 2
    return im.crop((0, y0, W, y0 + H))


def logo(im):
    x, y, sc = mt.find_mark(im)
    if sc < 1.0:
        x, y = mt.MARK
    im = mt.erase_mark(im, (x, y))
    lg = Image.open(mt.LOGO).convert("RGBA")
    lg = lg.crop(lg.getbbox()).resize((LOGO_PX, LOGO_PX), Image.LANCZOS)
    big = Image.new("L", (LOGO_PX + 2 * PAD, LOGO_PX + 2 * PAD), 0)
    big.paste(lg.split()[3].point(lambda v: int(v * 0.6)), (PAD, PAD))
    shadow = Image.new("RGBA", big.size, (0, 0, 0, 0))
    shadow.putalpha(big.filter(ImageFilter.GaussianBlur(5)))
    px, py = x - LOGO_PX // 2, y - LOGO_PX // 2
    im.paste(shadow, (px - PAD + 3, py - PAD + 4), shadow)
    im.paste(lg, (px, py), lg)
    print(f"  mark at ({x}, {y}) score {sc:.2f}")
    return im


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    logo(fit(src)).save(out, quality=93)
    print("->", out)
