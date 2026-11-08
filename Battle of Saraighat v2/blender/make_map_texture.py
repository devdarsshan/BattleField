"""Paint the aged parchment map of the Brahmaputra valley (no text) and the colour-wash masks.

  python make_map_texture.py       -> textures/assam_map.jpg (+ assam_map_preview.jpg)
                                      textures/assam_wash_*.png, assam_border.png (RGBA overlays, same mapping)

Everything comes from assam_geo.py, so the 3D hills, river ribbon and tokens placed in Blender line up with the
painted river and tributaries. The texture covers the paper plus TABLE_PAD km of table all round.
Look target: Flow stills S03a / S07a (aged paper, torn edges, faint grid, double border, blue river).
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import assam_geo as geo

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)

SX0, SX1, SY0, SY1 = geo.SHEET
PAD = geo.TABLE_PAD
TX0, TX1, TY0, TY1 = SX0 - PAD, SX1 + PAD, SY0 - PAD, SY1 + PAD     # texture rectangle in km
W = 4096
H = round(W * (TY1 - TY0) / (TX1 - TX0))
rng = np.random.default_rng(11)
prng = random.Random(11)

PARCH = np.array([234, 205, 146], np.float32)
INK = np.array([96, 68, 42], np.float32)
RIVER_COL = np.array([88, 138, 178], np.float32)
TABLE = np.array([176, 166, 148], np.float32)


def px(x, y, w=W, h=H):
    return ((x - TX0) / (TX1 - TX0) * w, (TY1 - y) / (TY1 - TY0) * h)


def lowfreq(cell, seed, w=W, h=H):
    r = np.random.default_rng(seed)
    small = (r.random((h // cell + 3, w // cell + 3)) * 255).astype(np.uint8)
    img = Image.fromarray(small).resize((w + 3 * cell, h + 3 * cell), Image.BICUBIC)
    return np.asarray(img.crop((cell, cell, cell + w, cell + h)), np.float32) / 255.0


PXKM = W / (TX1 - TX0)          # pixels per km
print("canvas", W, "x", H, "px per km", round(PXKM, 2))

# ---------------------------------------------------------------- paper base
n1, n2, n3 = lowfreq(700, 1), lowfreq(180, 2), lowfreq(36, 3)
grain = rng.random((H, W), dtype=np.float32)
shade = 0.90 + 0.09 * n1 + 0.05 * n2 + 0.025 * n3 + 0.03 * grain
blot = lowfreq(420, 4)
shade -= np.clip(blot - 0.50, 0, None) * 0.55
# fibres: faint streaks
fib = lowfreq(10, 5)
shade += (fib - 0.5) * 0.03
# aged vignette: darker and a little more orange toward the edges
_yy, _xx = np.ogrid[:H, :W]
_ed = np.minimum(np.minimum(_xx, W - 1 - _xx) / (W * 0.5), np.minimum(_yy, H - 1 - _yy) / (H * 0.5))
vig = np.clip(1.0 - _ed * 1.5, 0, 1) ** 1.5
shade = shade * (1 - 0.28 * vig)
img = PARCH[None, None, :] * shade[..., None]
img[..., 2] *= (1 - 0.22 * vig)
img[..., 1] *= (1 - 0.06 * vig)
# foxing: brown mottled stains and blotches across the sheet
fox = np.clip(lowfreq(260, 41) * 0.6 + lowfreq(70, 42) * 0.4 - 0.52, 0, None) * 2.4
fox2 = np.clip(lowfreq(150, 43) - 0.62, 0, None) * 2.6
stain = np.clip(fox + fox2, 0, 0.55)[..., None]
img = img * (1 - stain * 0.32) + np.array([160, 114, 64], np.float32)[None, None, :] * stain * 0.32
del _yy, _xx, _ed, vig
del grain, fib

# ---------------------------------------------------------------- ink layer: grid, border, tributaries
ink = Image.new("L", (W, H), 0)
di = ImageDraw.Draw(ink)
gx0, gx1 = px(SX0 + 9, 0)[0], px(SX1 - 9, 0)[0]
gy0, gy1 = px(0, SY1 - 9)[1], px(0, SY0 + 9)[1]
step_km = 32.0
x = SX0 + 9
while x <= SX1 - 9 + 0.1:
    p, _ = px(x, 0)
    di.line([(p, gy0), (p, gy1)], fill=105, width=4)
    x += step_km
y = SY0 + 9
while y <= SY1 - 9 + 0.1:
    _, q = px(0, y)
    di.line([(gx0, q), (gx1, q)], fill=105, width=4)
    y += step_km
# double border, outer one slightly darker, with little ticks
for off, wdt, val in ((9.0, 8, 170), (6.2, 3, 120)):
    a, b = px(SX0 + off, SY1 - off), px(SX1 - off, SY0 + off)
    di.rectangle([a[0], a[1], b[0], b[1]], outline=val, width=wdt)

ink_k = np.asarray(ink, np.float32)[..., None] / 255.0
img = img * (1 - ink_k * 0.75) + INK[None, None, :] * ink_k * 0.75
del ink_k, ink

# ---------------------------------------------------------------- river (under the 3D ribbon) and tributaries
riv = Image.new("L", (W, H), 0)
dr = ImageDraw.Draw(riv)
poly = geo.RIVER
left, right = [], []
for i, (rx, ry) in enumerate(poly):
    tx, ty = geo.river_tangent(i)
    hw = geo.river_width(i) / 2 + 1.5
    left.append(px(rx - ty * hw, ry + tx * hw))
    right.append(px(rx + ty * hw, ry - tx * hw))
dr.polygon(left + right[::-1], fill=255)
trib = Image.new("L", (W, H), 0)
dt = ImageDraw.Draw(trib)
for name, pts in geo.trib_polys():
    n = len(pts)
    for k in range(n - 1):
        wpx = max(5, int((1.0 + 2.2 * k / n) * PXKM))
        dt.line([px(*pts[k]), px(*pts[k + 1])], fill=255, width=wpx)
riv_k = np.asarray(riv.filter(ImageFilter.GaussianBlur(2.0)), np.float32)[..., None] / 255.0
trib_k = np.asarray(trib.filter(ImageFilter.GaussianBlur(1.6)), np.float32)[..., None] / 255.0
img = img * (1 - trib_k * 0.55) + np.array([122, 160, 186], np.float32) * trib_k * 0.55
img = img * (1 - riv_k * 0.90) + RIVER_COL[None, None, :] * riv_k * 0.90
del riv_k, trib_k, riv, trib

# ---------------------------------------------------------------- folds, rings, stains
for cx_ in (W * 0.337,):
    k = np.exp(-((np.arange(W) - cx_) / 4.0) ** 2).astype(np.float32)
    img *= (1 - 0.09 * k)[None, :, None]
k = np.exp(-((np.arange(H) - H * 0.5) / 4.0) ** 2).astype(np.float32)
img *= (1 - 0.05 * k)[:, None, None]
yy, xx = np.ogrid[:H, :W]
for _ in range(6):
    cx_, cy_, r = prng.uniform(0, W), prng.uniform(0, H), prng.uniform(140, 380)
    ring = np.exp(-((np.sqrt((xx - cx_) ** 2 + (yy - cy_) ** 2) - r) / 10.0) ** 2).astype(np.float32)
    img *= (1 - 0.04 * ring)[..., None]

# ---------------------------------------------------------------- torn, burnt edge fading to the table
edge_px = PAD * PXKM
dx = np.minimum(xx - edge_px, (W - 1 - xx) - edge_px)
dy = np.minimum(yy - edge_px, (H - 1 - yy) - edge_px)
de = np.minimum(dx, dy).astype(np.float32)
de = de + (lowfreq(150, 9) - 0.5) * 130 + (lowfreq(40, 10) - 0.5) * 60 + (lowfreq(9, 11) - 0.5) * 22
burn = np.clip((130 - de) / 120, 0, 1) ** 1.3
img = img * (1 - 0.78 * burn[..., None]) + np.array([104, 66, 32], np.float32) * 0.78 * burn[..., None]
# the table beyond the torn edge, with a soft vignette
tab = TABLE[None, None, :] * (0.93 + 0.12 * n1[..., None])
paper_a = np.clip((de + 6) / 8.0, 0, 1)[..., None]
img = img * paper_a + tab * (1 - paper_a)

out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
out.save(os.path.join(OUT, "assam_map.jpg"), quality=92)
out.resize((W // 4, H // 4), Image.LANCZOS).save(os.path.join(OUT, "assam_map_preview.jpg"), quality=88)
print("wrote assam_map.jpg", W, H)
del img, out, tab

# ================================================================ overlays (RGBA, 2048 wide, same mapping)
OW = 2048
OH = round(OW * H / W)


def region_mask(polys_km, seed, feather=3.0, rag=0.55):
    """Soft, ragged watercolour mask from km polygons. Returns float array OHxOW in 0..1."""
    m = Image.new("L", (OW, OH), 0)
    d = ImageDraw.Draw(m)
    for p in polys_km:
        d.polygon([px(x, y, OW, OH) for x, y in p], fill=255)
    base = np.asarray(m.filter(ImageFilter.GaussianBlur(feather * OW / 700)), np.float32) / 255.0
    n_big = lowfreq(60, seed, OW, OH)
    n_sml = lowfreq(14, seed + 50, OW, OH)
    ragged = np.clip((base + (n_big - 0.5) * rag + (n_sml - 0.5) * 0.18 - 0.5) * 5.0 + 0.5, 0, 1)
    return ragged


def paper_clip():
    yy2, xx2 = np.ogrid[:OH, :OW]
    e = PAD * OW / (TX1 - TX0)
    inner = np.minimum(np.minimum(yy2 - e, (OH - 1 - yy2) - e), np.minimum(xx2 - e, (OW - 1 - xx2) - e)).astype(np.float32)
    return np.clip((inner - 14) / 10.0, 0, 1)


CLIP = paper_clip()
INS = 14.0       # km inset from the paper edge for the washes


def wash_png(name, mask, rgb, strength, seed):
    n = lowfreq(40, seed, OW, OH) * 0.5 + lowfreq(9, seed + 3, OW, OH) * 0.5
    blotch = 0.92 + 0.30 * (n - 0.5)
    # darker pigment pooling at the edge of the wash
    inner = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255.0
    rim = np.clip((mask - inner) * 4.0, 0, 0.5)
    a = np.clip(mask * strength * blotch + rim * 0.5, 0, 1) * CLIP
    col = np.array(rgb, np.float32)[None, None, :] * (0.92 + 0.12 * (n[..., None] - 0.5))
    col = np.broadcast_to(col, (OH, OW, 3))
    rgba = np.dstack([np.clip(col, 0, 255), a * 255.0]).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(OUT, name))
    print("wrote", name)


MAN = geo.border_poly(geo.MANAS_LON)
BHA = geo.border_poly(geo.BHARALI_LON, 0.8)
top, bot = SY1 - INS, SY0 + INS
left_x, right_x = SX0 + INS, SX1 - INS


def band(west, east):
    """Polygon between two north-south polylines (or sheet edges given as x numbers), clipped to the inset."""
    wl = [(max(p[0], left_x), min(max(p[1], bot), top)) for p in west] if not isinstance(west, float) else [(west, bot), (west, top)]
    el = [(min(p[0], right_x), min(max(p[1], bot), top)) for p in east] if not isinstance(east, float) else [(east, bot), (east, top)]
    return [wl + el[::-1]]


RED = (222, 58, 72)                    # crimson-coral: AgX pushes warm reds toward orange (saffron = Rajput)
GREEN = (96, 192, 78)
wash_png("assam_wash_red_east.png", region_mask(band(BHA, right_x + 4.0), 21, rag=0.5), RED, 1.0, 31)
wash_png("assam_wash_red_ceded.png", region_mask(band(MAN, BHA), 22, rag=0.4), RED, 1.0, 32)
wash_png("assam_wash_green_ceded.png", region_mask(band(MAN, BHA), 23, rag=0.4), GREEN, 1.0, 33)
wash_png("assam_wash_green_west.png", region_mask(band(left_x - 4.0, MAN), 24, rag=0.5), GREEN, 1.0, 34)

# dashed frontier at the Bharali / Kalang line (S07a), RGBA ink
bd = Image.new("L", (OW * 2, OH * 2), 0)
dd = ImageDraw.Draw(bd)
pts = [px(x, y, OW * 2, OH * 2) for x, y in BHA]
for k in range(len(pts) - 1):
    (ax, ay), (bx, by) = pts[k], pts[k + 1]
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / 30))
    for j in range(n):
        if j % 2 == 0:
            t0, t1 = j / n, (j + 0.62) / n
            dd.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1)], fill=255, width=26)
bd = bd.resize((OW, OH), Image.LANCZOS)
a = np.asarray(bd, np.float32) * CLIP
rgba = np.dstack([np.full((OH, OW), 40.0), np.full((OH, OW), 26.0), np.full((OH, OW), 16.0), a]).astype(np.uint8)
Image.fromarray(rgba, "RGBA").save(os.path.join(OUT, "assam_border.png"))
print("wrote assam_border.png")
