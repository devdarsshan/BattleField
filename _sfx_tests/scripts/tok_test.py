# Generates files only. Nothing is played.
import os, shutil, time
from gradio_client import Client, handle_file
TOK = open(os.path.expanduser("~/.flow-mcp/hf-token"), encoding="utf-8-sig").read().strip()
P = "A single 18th-century cannon firing outdoors on a beach, loud boom with echo"
def run(name, space, **kw):
    t=time.time()
    try:
        r = Client(space, token=TOK, verbose=False).predict(**kw)
        f = r[0] if isinstance(r,(list,tuple)) else r
        f = f.get("video", f.get("path", f)) if isinstance(f, dict) else f
        out = f"out/{name}.{f.rsplit('.',1)[-1]}"; shutil.copy(f, out)
        print(f"OK {out} {time.time()-t:.0f}s", flush=True)
    except Exception as e: print("FAIL", name, f"{time.time()-t:.0f}s", str(e)[:300], flush=True)
run("moss_cannon", "OpenMOSS-Team/MOSS-SoundEffect-v2.0", prompt=P, seconds=6, steps=30, api_name="/run_inference")
run("hunyuan_S50_8s", "tencent/HunyuanVideo-Foley", video_file={"video": handle_file("out/clip60-61_S50_8s_silent.mp4"), "subtitles": None},
    text_prompt="huge gunpowder explosion, fire crackling, people shouting", neg_prompt="music, speech", inference_steps=30, sample_nums=1, api_name="/process_inference")
