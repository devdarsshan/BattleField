"""Review sheets for the v2 map beats: my still | closest competitor map frame | Flow still of the beat."""
from PIL import Image, ImageDraw
R="../refs/"
S={"S03":[("S03_a",93),("S03_a2",213),("S03_b",339),("S03_c",490)],
   "S04":[("S04_a",640),("S04_b",792),("S04_c",925)],
   "S06":[("S06_a",1091),("S06_b",1242),("S06_c",1372),("S06_d",1540)],
   "S07":[("S07_a",1712),("S07_b",1863),("S07_c",2041)],
   "S09":[("S09_a",2256),("S09_b",2424),("S09_c",2533),("S09_d",2623)],
   "S15":[("S15_a",2756),("S15_b",2892),("S15_c",3025),("S15_d",3135)]}
COMP={"S03":["c_640.jpg"]*4,"S04":["c_640.jpg","c_600.jpg","c_640.jpg"],"S06":["c_556.jpg","c_556.jpg","c_600.jpg","c_600.jpg"],
      "S07":["c_095.jpg","c_556.jpg","c_640.jpg"],"S09":["c_600.jpg"]*4,"S15":["c_095.jpg","c_095.jpg","c_640.jpg","c_640.jpg"]}
FLOW={"S03":["S03a","S03a","S03b","S03b"],"S04":["S04a","S04b","S04b"],"S06":["S06a","S06a","S06a","S06a"],
      "S07":["S07a","S07a","S07b"],"S09":["S09a","S09a","S09b","S09b"],"S15":["S15a","S15a","S15b","S15b"]}
W,H=640,360
for beat,shots in S.items():
    im=Image.new("RGB",(W*3,H*len(shots)),(20,20,20))
    for i,(n,f) in enumerate(shots):
        a=Image.open(f"renders/stills/map_f{f:04d}.jpg").convert("RGB").resize((W,H))
        b=Image.open(R+"competitor/"+COMP[beat][i]).convert("RGB").resize((W,H))
        c=Image.open(R+"flow/"+FLOW[beat][i]+".jpeg").convert("RGB").resize((W,H))
        for j,x in enumerate((a,b,c)):
            im.paste(x,(j*W,i*H))
        d=ImageDraw.Draw(im); d.text((6,i*H+4),f"{n}  (frame {f})   |  competitor map   |  Flow still",fill=(255,255,0))
    im.save(f"renders/compare/map_v2_{beat}.jpg",quality=88)
    print(beat,im.size)
