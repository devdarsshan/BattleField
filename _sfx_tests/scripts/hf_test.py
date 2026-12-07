# Generates files only. Nothing is played.
import sys, shutil, time, traceback
from gradio_client import Client
P = "A single 18th-century cannon firing outdoors on a beach, loud boom with echo"
tests = {
 "mmaudio":  ("hkchengrex/MMAudio", dict(prompt=P, negative_prompt="music", duration=6, api_name="/text_to_audio")),
 "sa3_sfx":  ("stabilityai/stable-audio-3", dict(variant_key="small-sfx", prompt=P, duration=6, api_name="/infer")),
 "moss":     ("OpenMOSS-Team/MOSS-SoundEffect-v2.0", dict(prompt=P, seconds=6, api_name="/run_inference")),
 "tangoflux":("declare-lab/TangoFlux", dict(prompt=P, duration=6, api_name="/predict")),
 "woosh":    ("teamup-tech/Woosh-DFlow", dict(input_0=P, api_name="/process")),
}
for name in sys.argv[1:] or tests:
    sp, kw = tests[name]; t=time.time()
    try:
        r = Client(sp, verbose=False).predict(**kw)
        f = r[0] if isinstance(r,(list,tuple)) else r
        f = f.get("path", f) if isinstance(f, dict) else f
        ext = f.rsplit(".",1)[-1]
        shutil.copy(f, f"out/{name}_cannon.{ext}")
        print(f"OK   {name} {time.time()-t:.0f}s -> out/{name}_cannon.{ext}")
    except Exception as e:
        print(f"FAIL {name} {time.time()-t:.0f}s: {str(e)[:300]}")
