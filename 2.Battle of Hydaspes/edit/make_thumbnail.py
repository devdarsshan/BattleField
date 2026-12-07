"""YouTube thumbnails (1280x720 JPG) for the Hydaspes video, made in Flow, one per A/B/C test title.

  python edit/make_thumbnail.py
      -> final/thumbnail_A.jpg  for "Battle of the Hydaspes: How Porus Lost the Battle but Kept His Kingdom"
      -> final/thumbnail_B.jpg  for "He Lost to Alexander the Great... Yet Won His Respect!"
      -> final/thumbnail_C.jpg  for "He Lost to Alexander the Great... But His Story Didn't End There"
      -> final/thumbnail_clean.jpg  the battlefield picture with no text

How they are made (user's decisions, 2026-11-18): the battlefield view only; Flow draws everything, text included
(overriding CLAUDE.md rule 6 for thumbnails). Base: Hydaspes-scene-23 (TH1, the elephant charge from above, no text).
Each text version is Flow's edit of that base: a few words, two small army labels, one arrow, uncluttered, and the
bottom-right corner left empty. The only thing added here is the channel logo (channel-branding/
icon_swords_transparent_800.png), small, over the spot where Flow puts its sparkle mark. Copies of the Flow images
are kept in refs/flow/thumb/. Pick the Flow variant per letter in PICK.
"""
import os
import shutil

from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
FLOW = os.path.expanduser("~/flow-mcp-out/Hydaspes")
REFS = os.path.join(ROOT, "refs", "flow", "thumb")
LOGO = os.path.join(ROOT, "..", "channel-branding", "icon_swords_transparent_800.png")
W, H = 1280, 720
PICK = {"clean": "scene-23", "A": "scene-32-v2", "B": "scene-33-v1", "C": "scene-35-v2"}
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
        src = os.path.join(FLOW, scene + ".jpeg")
        shutil.copy2(src, os.path.join(REFS, scene + ".jpeg"))
        out = os.path.join(ROOT, "final", f"thumbnail_{key}.jpg")
        logo(fit(src)).save(out, quality=93)
        print(key, scene, "->", out)


if __name__ == "__main__":
    main()
