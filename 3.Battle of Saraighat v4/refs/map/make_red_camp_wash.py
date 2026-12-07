"""Soft ragged red watercolour patch for the small Ahom area round the narrows (S04b): textures/assam_wash_red_camp.png.
Same look as the other washes (RED = crimson-coral, darker pigment pooling at the rim). Square texture; the quad
that carries it is placed and sized in map_film.py.  python make_red_camp_wash.py"""
import os

import numpy as np
from PIL import Image, ImageFilter

N = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
RED = (222, 58, 72)


def lowfreq(cell, seed):
    r = np.random.default_rng(seed)
    small = (r.random((N // cell + 3, N // cell + 3)) * 255).astype(np.uint8)
    img = Image.fromarray(small).resize((N + 3 * cell, N + 3 * cell), Image.BICUBIC)
    return np.asarray(img.crop((cell, cell, cell + N, cell + N)), np.float32) / 255.0


yy, xx = np.mgrid[:N, :N].astype(np.float32)
rr = np.hypot((xx - N / 2) / (N / 2), (yy - N / 2) / (N / 2))
n_big, n_sml = lowfreq(120, 71), lowfreq(26, 72)
edge = 0.62 + (n_big - 0.5) * 0.30 + (n_sml - 0.5) * 0.10       # ragged radius
mask = np.clip((edge - rr) * 7.0 + 0.5, 0, 1)
mask = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255.0
inner = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255.0
rim = np.clip((mask - inner) * 4.0, 0, 0.5)
n = lowfreq(40, 75) * 0.5 + lowfreq(9, 78) * 0.5
a = np.clip(mask * (0.92 + 0.30 * (n - 0.5)) + rim * 0.5, 0, 1)
col = np.array(RED, np.float32)[None, None, :] * (0.92 + 0.12 * (n[..., None] - 0.5))
rgba = np.dstack([np.clip(np.broadcast_to(col, (N, N, 3)), 0, 255), a * 255.0]).astype(np.uint8)
Image.fromarray(rgba, "RGBA").save(os.path.join(HERE, "textures", "assam_wash_red_camp.png"))
print("wrote assam_wash_red_camp.png")
