"""Dashed frontier at the Manas line (the 1662 border, S07): textures/assam_border_manas.png, same mapping as the other
overlays. Run with system Python (PIL, numpy). The existing assam_border.png is the later Bharali line."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import assam_geo as geo

HERE = os.path.dirname(os.path.abspath(__file__))
SX0, SX1, SY0, SY1 = geo.SHEET
PAD = geo.TABLE_PAD
TX0, TX1, TY0, TY1 = SX0 - PAD, SX1 + PAD, SY0 - PAD, SY1 + PAD
W = 4096
H = round(W * (TY1 - TY0) / (TX1 - TX0))
OW = 2048
OH = round(OW * H / W)


def px(x, y):
    return ((x - TX0) / (TX1 - TX0) * OW, (TY1 - y) / (TY1 - TY0) * OH)


yy, xx = np.ogrid[:OH, :OW]
e = PAD * OW / (TX1 - TX0)
inner = np.minimum(np.minimum(yy - e, (OH - 1 - yy) - e), np.minimum(xx - e, (OW - 1 - xx) - e)).astype(np.float32)
CLIP = np.clip((inner - 14) / 10.0, 0, 1)

MAN = geo.border_poly(geo.MANAS_LON)
bd = Image.new("L", (OW * 2, OH * 2), 0)
dd = ImageDraw.Draw(bd)
pts = [((x - TX0) / (TX1 - TX0) * OW * 2, (TY1 - y) / (TY1 - TY0) * OH * 2) for x, y in MAN]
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
Image.fromarray(rgba, "RGBA").save(os.path.join(HERE, "textures", "assam_border_manas.png"))
print("wrote assam_border_manas.png")
