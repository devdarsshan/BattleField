"""YouTube thumbnails (1280x720 JPG) for the Kargil video, made in Flow, one per A/B/C test title (adapted from Hydaspes,
2026-11-26). Flow draws everything, text included; base = T1 (refs/flow/thumb, no text); A/B/C = three different scenes for a real test: A plan view on T1 (scene-29-v1), B night cliff on K14 (scene-30-v1), C summit bunkers on K02 (scene-31-v1), 2026-11-26. Flow's sparkle mark is found in each image,
painted out, and the channel logo is centred over that spot. Titles in Upload_Package.md. Pick the Flow variant per letter in PICK.

  python edit/make_thumbnail.py   -> final/thumbnail_A.jpg, _B.jpg, _C.jpg, thumbnail_clean.jpg
"""
import os
import shutil

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
FLOW = os.path.expanduser("~/flow-mcp-out/Kargil")
REFS = os.path.join(ROOT, "refs", "flow", "thumb")
LOGO = os.path.join(ROOT, "..", "channel-branding", "icon_swords_transparent_800.png")
W, H = 1280, 720
PICK = {"clean": "T1_thumbnail_base", "A": "scene-29-v1", "B": "scene-30-v1", "C": "scene-31-v1"}
MARK = (1195, 628)         # fallback only: where Flow's sparkle sat on Hydaspes/Uri stills after the 1376x768 -> 1280x720 fit
SEARCH = (1060, 500, 1275, 715)   # Flow's sparkle mark is somewhere in this bottom-right box; its place varies per image
KNOWN = [(1194, 628), (1164, 600)]   # Flow mark centres seen so far: older/T1 stills, and edits made on a reference image
STAR_R = 26                # half-width of the 4-point sparkle at 1280x720 (about 50 px across)
LOGO_PX = 120


def fit(src):
    im = Image.open(src).convert("RGB")
    im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
    x0 = (im.width - W) // 2
    return im.crop((x0, 0, x0 + W, H))


def _star(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (np.sqrt(np.abs(xx) / r) + np.sqrt(np.abs(yy) / r) <= 1.0).astype(np.float32)


def find_mark(im):
    """Centre of Flow's sparkle mark. It is a pale, half-transparent 4-point star, so look for the star shape in the
    high-pass luminance of the bottom-right box (2026-11-26: on the Kargil stills it sat ~(1163, 600), not at MARK)."""
    g = np.asarray(im.convert("L"), dtype=np.float32)
    hp = g - np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(14)), dtype=np.float32)
    x0, y0, x1, y1 = SEARCH
    reg = hp[y0:y1, x0:x1]
    t = _star(STAR_R)
    t = (t - t.mean()) / t.std()
    win = np.lib.stride_tricks.sliding_window_view(reg, t.shape)
    score = (win * t).mean(axis=(2, 3))
    def at(x, y):
        return float(score[y - y0 - STAR_R, x - x0 - STAR_R])
    # Flow's known spots first (busy scenery can out-score the faint star elsewhere): best one within 6 px of each
    best = None
    for kx, ky in KNOWN:
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                v = at(kx + dx, ky + dy)
                if best is None or v > best[2]:
                    best = (kx + dx, ky + dy, v)
    if best[2] >= 5.0:
        return best
    j, i = np.unravel_index(np.argmax(score), score.shape)
    return x0 + i + STAR_R, y0 + j + STAR_R, float(score[j, i])


def _gblur(a, sigma=9.0):
    k = np.exp(-0.5 * (np.arange(-3 * int(sigma), 3 * int(sigma) + 1) / sigma) ** 2)
    k /= k.sum()
    a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, len(k) // 2, mode="edge"), k, "valid"), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, len(k) // 2, mode="edge"), k, "valid"), 1, a)


def erase_mark(im, c):
    """Paint the sparkle out: fill a slightly grown star with the surrounding colours (normalised blur that ignores
    the star pixels), so nothing shows even where the logo does not cover it."""
    r = STAR_R + 5
    x, y = c
    box = (x - 3 * r, y - 3 * r, x + 3 * r, y + 3 * r)
    patch = np.asarray(im.crop(box), dtype=np.float32)
    m = np.zeros(patch.shape[:2], np.float32)
    st = _star(r)
    m[2 * r:4 * r + 1, 2 * r:4 * r + 1] = st
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)), np.float32) / 255
    keep = 1 - m
    blur = _gblur
    w = blur(keep)
    fill = np.stack([blur(patch[..., k] * keep) for k in range(3)], -1) / np.maximum(w, 1e-3)[..., None]
    soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
    out = patch * (1 - soft) + fill * soft
    im.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), box[:2])
    return im


def logo(im):
    x, y, sc = find_mark(im)
    if sc < 1.0:               # no clear star found: fall back to the old spot
        x, y = MARK
    im = erase_mark(im, (x, y))
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.crop(lg.getbbox()).resize((LOGO_PX, LOGO_PX), Image.LANCZOS)
    a = lg.split()[3]
    shadow = Image.new("RGBA", lg.size, (0, 0, 0, 0))
    shadow.putalpha(a.point(lambda v: int(v * 0.7)).filter(ImageFilter.GaussianBlur(5)))
    px, py = x - LOGO_PX // 2, y - LOGO_PX // 2
    im.paste(shadow, (px + 3, py + 4), shadow)
    im.paste(lg, (px, py), lg)
    print(f"  mark at ({x}, {y}) score {sc:.2f}")
    return im

def main():
    os.makedirs(REFS, exist_ok=True)
    for key, scene in PICK.items():
        src = next(p for p in (os.path.join(FLOW, scene + ".png"), os.path.join(REFS, scene + ".jpeg"), os.path.join(REFS, scene + ".png")) if os.path.exists(p))
        if not src.startswith(REFS):
            shutil.copy2(src, os.path.join(REFS, os.path.basename(src)))
        out = os.path.join(ROOT, "final", f"thumbnail_{key}.jpg")
        logo(fit(src)).save(out, quality=93)
        print(key, scene, "->", out)


if __name__ == "__main__":
    main()
