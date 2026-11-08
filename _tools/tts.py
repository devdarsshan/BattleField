"""Gemini text-to-speech, the same call Flow MCP's flow_narrate makes (use it when that
tool can't reach Google). The key is read from ~/.flow-mcp/gemini-key and never printed.

  python tts.py OUT.wav "Line to speak" [--voice Charon] [--style "calm documentary narrator"]
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

MODEL = os.environ.get("FLOW_MCP_GEMINI_TTS", "gemini-2.5-flash-preview-tts")

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("text")
ap.add_argument("--voice", default="Charon")
ap.add_argument("--style", default="Calm, clear documentary narrator, unhurried, short pauses between sentences.")
a = ap.parse_args()

def load_keys():
    """Every key found, in order: ~/.flow-mcp/gemini-key, gemini-key-2, gemini-key-3 ... and any extra lines in
    ~/.flow-mcp/gemini-keys (one key per line, # comments allowed). Each key should belong to a DIFFERENT Google
    project, because the free quota is counted per project."""
    d = os.path.expanduser("~/.flow-mcp")
    keys = []
    names = ["gemini-key"] + [f"gemini-key-{i}" for i in range(2, 10)] + ["gemini-keys"]
    for n in names:
        p = os.path.join(d, n)
        if os.path.exists(p):
            for line in open(p, encoding="utf8").read().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and line not in keys:
                    keys.append(line)
    return keys


body = json.dumps({
    "contents": [{"parts": [{"text": f"Say {a.style}: {a.text}" if a.style else a.text}]}],
    "generationConfig": {"responseModalities": ["AUDIO"],
                         "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": a.voice}}}},
}).encode()
def audio_part(resp):
    """The audio part of a reply, or None when Gemini answered without audio (it sometimes does)."""
    for c in resp.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            if p.get("inlineData", {}).get("data"):
                return p
    return None


part, last = None, ""
for n, key in enumerate(load_keys(), 1):
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        data=body, headers={"content-type": "application/json", "x-goog-api-key": key})
    for attempt in range(2):                   # one retry when the reply comes back without audio
        try:
            resp = json.load(urllib.request.urlopen(req, timeout=120))
        except urllib.error.HTTPError as e:
            last = f"Gemini TTS refused key #{n} ({e.code}): {e.read().decode()[:600]}"
            if e.code != 429:                  # only a quota refusal moves on to the next key
                sys.exit(last)
            break
        part = audio_part(resp)
        if part:
            break
        reason = [c.get("finishReason") for c in resp.get("candidates", [])] or resp.get("promptFeedback")
        last = f"Gemini TTS returned no audio on key #{n} (finish: {reason})"
    if part:
        break
if part is None:
    sys.exit(last or "no Gemini key found in ~/.flow-mcp/")

mime = part["inlineData"].get("mimeType", "")
rate = mime.split("rate=")[1].split(";")[0] if "rate=" in mime else "24000"
raw = os.path.splitext(a.out)[0] + ".pcm"
with open(raw, "wb") as f:
    f.write(base64.b64decode(part["inlineData"]["data"]))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", rate, "-ac", "1", "-i", raw,
                "-af", "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", a.out],
               check=True)
os.remove(raw)
dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.out],
                     capture_output=True, text=True).stdout.strip()
print(f"{a.out} {dur}s")
