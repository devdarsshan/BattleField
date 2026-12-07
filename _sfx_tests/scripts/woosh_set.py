# Generates files only. Nothing is played.
import shutil, time
from gradio_client import Client
c = Client("teamup-tech/Woosh-DFlow", verbose=False)
for name, p in [("musket_volley","a volley of many flintlock muskets firing at once, outdoors"),
                ("ocean_waves","calm ocean waves washing onto a sandy beach, gentle wind"),
                ("war_drums","large war drums beating a steady marching rhythm outdoors"),
                ("explosion_fire","huge gunpowder explosion followed by roaring fire crackling"),
                ("crowd_battle","crowd of soldiers shouting and charging in battle, metal clashing"),
                ("ship_creak","wooden sailing ship creaking at sea, ropes straining, water lapping")]:
    t=time.time()
    try:
        f = c.predict(input_0=p, input_1=4.5, input_2=-1, api_name="/process")
        shutil.copy(f, f"out/woosh_{name}.wav"); print(f"OK woosh_{name} {time.time()-t:.0f}s")
    except Exception as e: print("FAIL", name, str(e)[:200])
