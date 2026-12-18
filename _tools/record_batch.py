"""Record a run of beats with Gemini TTS (Algieba), 25 s apart, stopping at the first quota refusal
(tts.py moves on to the next key in ~/.flow-mcp/ first, so this stops only when every key is spent).
  python _tools/record_batch.py [--battle "3.Battle of Saraighat v4"] S41 S42 ... S50

Per-project voice (2026-12-07): an optional <project>/audio/voice.txt with lines
  voice=Algieba          Gemini voice name (default Algieba)
  style=Brisk, ...       delivery instruction passed to tts.py (default: tts.py's calm documentary style)
  tempo=1.15             speed-up after recording, pitch kept (ffmpeg atempo); the untouched take goes to audio/raw/
Projects without the file record exactly as before.
"""
import os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
battle = "1.Battle of Colachel"
if args[:1] == ["--battle"]:
    battle, args = args[1], args[2:]
sys.argv[1:] = args
AUD = os.path.join(ROOT, battle, "audio")
lines = dict(l.rstrip("\n").split("|", 1) for l in open(os.path.join(AUD, "lines.txt"), encoding="utf8") if "|" in l)
cfg = {"voice": "Algieba", "style": None, "tempo": "1"}
vp = os.path.join(AUD, "voice.txt")
if os.path.exists(vp):
    for l in open(vp, encoding="utf8"):
        if "=" in l and not l.lstrip().startswith("#"):
            k, v = l.split("=", 1)
            cfg[k.strip()] = v.strip()
tempo = float(cfg["tempo"])
print(f"voice {cfg['voice']}, tempo {tempo}" + (f", style: {cfg['style']}" if cfg["style"] else ""), flush=True)
done = []
for b in sys.argv[1:]:
    out = os.path.join(AUD, b + ".wav")
    if os.path.exists(out):
        print(b, "already final, skipped", flush=True)
        continue
    take = out if tempo == 1 else os.path.join(AUD, "raw", b + ".wav")
    os.makedirs(os.path.dirname(take), exist_ok=True)
    cmd = [sys.executable, os.path.join(ROOT, "_tools", "tts.py"), take, lines[b], "--voice", cfg["voice"]]
    if cfg["style"]:
        cmd += ["--style", cfg["style"]]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(take):
        print(b, "FAILED:", (r.stderr or r.stdout)[:300].replace("\n", " "), flush=True)
        break
    if tempo != 1:
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", take, "-af", f"atempo={tempo}", out], check=True)
    print(b, "recorded", flush=True)
    done.append(b)
    time.sleep(25)
print("RECORDED:", done, flush=True)
