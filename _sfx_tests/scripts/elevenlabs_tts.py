# ElevenLabs narration test. Generates files only. Nothing is played. Key never printed.
#   python elevenlabs_tts.py LINES_TXT OUT_DIR BEAT[,BEAT] VOICE_ID:label [VOICE_ID:label ...]
import json, os, sys, urllib.request, urllib.error
KEY = open(os.path.expanduser("~/.flow-mcp/elevenlabs-key1"), encoding="utf-8-sig").read().strip()
MODEL = os.environ.get("EL_MODEL", "eleven_v4")
lines = dict(l.rstrip("\n").split("|", 1) for l in open(sys.argv[1], encoding="utf8") if "|" in l)
out_dir, beats, voices = sys.argv[2], sys.argv[3].split(","), [v.split(":", 1) for v in sys.argv[4:]]
for vid, label in voices:
    for b in beats:
        body = {"text": lines[b], "model_id": MODEL,
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}}
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                                     data=json.dumps(body).encode(), headers={"xi-api-key": KEY, "content-type": "application/json"})
        try:
            r = urllib.request.urlopen(req, timeout=180)
            out = os.path.join(out_dir, f"{b}_{label}_{MODEL}.mp3"); open(out, "wb").write(r.read())
            print("OK", out, "| credits:", r.headers.get("character-cost") or r.headers.get("x-character-count"), flush=True)
        except urllib.error.HTTPError as e:
            print("FAIL", b, label, e.code, e.read().decode()[:300], flush=True)
