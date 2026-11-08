import sys, os
from PIL import Image, ImageStat
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.normpath(os.path.join(HERE, "..", "frames"))
def lum(p):
    im = Image.open(p).convert("L")
    return ImageStat.Stat(im).mean[0]
for a in sys.argv[1:]:
    ref, img = a.split(":")
    r = lum(os.path.join(FR, ref + ".jpeg"))
    o = lum(img if os.path.isabs(img) else os.path.join(HERE, "renders", img))
    print(f"{ref}: flow {r:.1f}  ours {o:.1f}  ratio {o / r:.2f}")
