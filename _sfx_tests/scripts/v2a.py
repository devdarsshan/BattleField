# Generates files only. Nothing is played.
import os, shutil, time
from gradio_client import Client, handle_file
TOK = open(os.path.expanduser("~/.flow-mcp/hf-token"), encoding="utf-8-sig").read().strip()
c = Client("hkchengrex/MMAudio", token=TOK, verbose=False)
for vid, prompt in [("out/clip58_S48_8s_silent.mp4", "cannon fires, ocean waves, wind, battlefield"),
                    ("out/clip60-61_S50_8s_silent.mp4", "huge gunpowder explosion, fire crackling, people shouting, chaos")]:
    t=time.time()
    try:
        r = c.predict(video=handle_file(vid), prompt=prompt, negative_prompt="music, speech", duration=8, api_name="/video_to_audio")
        f = r.get("video", r) if isinstance(r, dict) else r
        out = vid.replace("_silent.mp4", "_mmaudio.mp4"); shutil.copy(f, out)
        print(f"OK {out} {time.time()-t:.0f}s", flush=True)
    except Exception as e: print("FAIL", vid, str(e)[:300], flush=True)
