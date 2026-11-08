"""Side-by-side compare images: Flow still (left) and narrows render (right) -> renders/cmp_narrows_<shot>.jpg"""
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.normpath(os.path.join(HERE, "..", "frames"))
shots = sys.argv[1:] or ["S05a", "S05b", "S16a"]
for sh in shots:
    ref = Image.open(os.path.join(FRAMES, sh + ".jpeg")).convert("RGB")
    mine = Image.open(os.path.join(HERE, "renders", f"narrows_{sh}.png")).convert("RGB")
    h = 540
    ref = ref.resize((int(ref.width * h / ref.height), h))
    mine = mine.resize((int(mine.width * h / mine.height), h))
    out = Image.new("RGB", (ref.width + mine.width + 8, h), (20, 20, 20))
    out.paste(ref, (0, 0))
    out.paste(mine, (ref.width + 8, 0))
    out.save(os.path.join(HERE, "renders", f"cmp_narrows_{sh}.jpg"), quality=90)
    print("saved", sh)
