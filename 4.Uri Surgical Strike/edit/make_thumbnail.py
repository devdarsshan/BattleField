"""YouTube thumbnails (1280x720 JPG) for the Uri video, made in Flow, one per A/B/C test title (adapted from Hydaspes,
2026-11-26). Flow draws everything, text included; base = T1 (Uri scene-27-v1, no text). Only the channel logo is added
here, over Flow's sparkle mark. Titles in Upload_Package.md. Pick the Flow variant per letter in PICK.

  python edit/make_thumbnail.py   -> final/thumbnail_A.jpg, _B.jpg, _C.jpg, thumbnail_clean.jpg
"""
import os
import shutil

from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
FLOW = os.path.expanduser("~/flow-mcp-out/Uri")
REFS = os.path.join(ROOT, "refs", "flow", "thumb")
LOGO = os.path.join(ROOT, "..", "channel-branding", "icon_swords_transparent_800.png")
W, H = 1280, 720
PICK = {"clean": "T1_thumbnail_base", "A": "scene-29-v1", "B": "scene-30-v1", "C": "scene-31-v2"}
MARK = (1195, 628)         # centre of Flow's sparkle mark after the 1376x768 -> 1280x720 fit
LOGO_PX = 104


def fit(src):
    im = Image.open(src).convert("RGB")
    im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
    x0 = (im.width - W) // 2
    return im.crop((x0, 0, x0 + W, H))


def logo(im):
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.crop(lg.getbbox()).resize((LOGO_PX, LOGO_PX), Image.LANCZOS)
    a = lg.split()[3]
    shadow = Image.new("RGBA", lg.size, (0, 0, 0, 0))
    shadow.putalpha(a.point(lambda v: int(v * 0.7)).filter(ImageFilter.GaussianBlur(5)))
    x, y = MARK[0] - LOGO_PX // 2, MARK[1] - LOGO_PX // 2
    im.paste(shadow, (x + 3, y + 4), shadow)
    im.paste(lg, (x, y), lg)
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
