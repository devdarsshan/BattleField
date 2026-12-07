"""Write godot/shorts.json: the vertical Short segments (Shorts_Plan.md staging tables, Playbook 0a) as beats the player
can render at 1080x1920, and copy each segment's narration to audio/Vxx.wav so tools/render_beat.sh lays it in.

  python tools/make_shorts_beats.py

A segment is staged by its source beat's set (src) with its own vertical camera keys (the set's short_keys()).
Length = 0.8 s lead + narration + 0.6 s tail, no 10 s minimum. Never plays audio.
S42 is trimmed for Short 1 to start at its second sentence (the opening question is cut at the pause after it).
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from wav_timing import analyse  # noqa: E402

# segment, narration file, source beat (staging), set, trim start (s)
SEGMENTS = [
    ("V1a", "N1", "S27", "tiger", 0.0), ("V1b", "S29", "S29", "tiger", 0.0), ("V1c", "S42", "S42", "tiger", 2.55),
    ("V2a", "N2", "S31", "tiger", 0.0), ("V2b", "S33", "S33", "tiger", 0.0), ("V2c", "S34", "S34", "tiger", 0.0),
    ("V3a", "N3", "S17", "ridge", 0.0), ("V3b", "S18", "S18", "ridge", 0.0), ("V3c", "S19", "S19", "ridge", 0.0),
]


def main():
    beats = json.load(open(os.path.join(V, "godot", "beats.json")))
    out = {}
    for seg, wav, src, st, trim in SEGMENTS:
        a = os.path.join(V, "audio", wav + ".wav")
        dst = os.path.join(V, "audio", seg + ".wav")
        if trim > 0:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(trim), "-i", a, dst], check=True)
        else:
            shutil.copyfile(a, dst)
        r = analyse(dst)
        ln = round(0.8 + r["wav_seconds"] + 0.6, 2)
        out[seg] = {"src": src, "set": st, "narration": wav, "trim": trim, "wav": r["wav_seconds"], "len": ln,
                    "frames": int(round(ln * 24)), "off": beats[src]["off"]}
    json.dump(out, open(os.path.join(V, "godot", "shorts.json"), "w"), indent=1)
    print(", ".join(f"{k} {v['len']} s" for k, v in out.items()))
    for n in "123":
        print(f"Short {n}: {sum(v['len'] for k, v in out.items() if k[1] == n):.1f} s")


if __name__ == "__main__":
    main()
