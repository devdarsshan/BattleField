# ElevenLabs tests. Generates files only. Nothing is played. Key never printed.
import json, os, sys, urllib.request, urllib.error
KEY = open(os.path.expanduser("~/.flow-mcp/elevenlabs-key1"), encoding="utf-8-sig").read().strip()
def call(path, body=None):
    req = urllib.request.Request("https://api.elevenlabs.io" + path, data=json.dumps(body).encode() if body else None,
                                 headers={"xi-api-key": KEY, "content-type": "application/json"}, method="POST" if body else "GET")
    try: return urllib.request.urlopen(req, timeout=300)
    except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code} on {path}: {e.read().decode()[:500]}")
cmd = sys.argv[1]
if cmd == "sub":
    d = json.load(call("/v1/user/subscription"))
    print({k: d.get(k) for k in ["tier","character_count","character_limit","next_character_count_reset_unix","status"]})
elif cmd == "sfx":
    out, text, dur = sys.argv[2], sys.argv[3], sys.argv[4]
    body = {"text": text, "prompt_influence": 0.5}
    if dur != "auto": body["duration_seconds"] = float(dur)
    r = call("/v1/sound-generation?output_format=mp3_44100_128", body)
    open(out, "wb").write(r.read()); print("saved", out, "| cost header:", r.headers.get("character-cost") or r.headers.get("x-character-count"))
elif cmd == "music":
    out, text, ms = sys.argv[2], sys.argv[3], int(sys.argv[4])
    r = call("/v1/music?output_format=mp3_44100_128", {"prompt": text, "music_length_ms": ms, "force_instrumental": True})
    open(out, "wb").write(r.read()); print("saved", out)
