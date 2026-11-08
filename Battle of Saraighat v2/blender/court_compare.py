"""Side-by-side sheets for the court film: Flow reference left, our still right.
python court_compare.py OUT.jpg S08a:1 S08b:330 S10a:480 ...   (ref name : frame number of renders/cf_fNNNN.png)"""
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.normpath(os.path.join(HERE, "..", "frames"))
RN = os.path.join(HERE, "renders")
out = sys.argv[1]
rows = []
for a in sys.argv[2:]:
    ref, f = a.split(":")
    ims = Image.open(os.path.join(FR, ref + ".jpeg")).convert("RGB").resize((640, 360))
    mine = Image.open(os.path.join(RN, f"cf_f{int(f):04d}.png")).convert("RGB").resize((640, 360))
    row = Image.new("RGB", (1290, 380), "white")
    row.paste(ims, (0, 20))
    row.paste(mine, (650, 20))
    ImageDraw.Draw(row).text((4, 4), f"Flow {ref}", fill="black")
    ImageDraw.Draw(row).text((654, 4), f"ours frame {f}", fill="black")
    rows.append(row)
sheet = Image.new("RGB", (1290, 380 * len(rows)), "white")
for i, r in enumerate(rows):
    sheet.paste(r, (0, i * 380))
sheet.save(os.path.join(RN, out), quality=88)
print("saved", out)
