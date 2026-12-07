"""Write godot/shorts.json: the vertical Short segments (Shorts_Plan.md staging tables, Playbook 0a) as beats the player
can render at 1080x1920, and copy each segment's narration to audio/Vxx.wav so tools/render_beat.sh lays it in.

  python tools/make_shorts_beats.py

A segment is staged by its source beat's set (src) with its own vertical camera keys (the set's _short_keys()).
Length = 0.8 s lead + narration + 0.6 s tail, no 10 s minimum. Never plays audio.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from wav_timing import analyse  # noqa: E402

# segment, narration file, source beat (staging), set
SEGMENTS = [
    ("V1a", "N1", "S01", "line"), ("V1b", "S20", "S20", "village"), ("V1c", "S21", "S21", "village"),
    ("V2a", "N2", "S26", "line"), ("V2b", "S28", "S28", "line"), ("V2c", "S29", "S29", "line"),
    ("V3a", "N3", "S25", "line"), ("V3b", "S35", "S35", "map"), ("V3c", "S36", "S36", "map"),
]


def main():
    beats = json.load(open(os.path.join(V, "godot", "beats.json")))
    out = {}
    for seg, wav, src, st in SEGMENTS:
        a = os.path.join(V, "audio", wav + ".wav")
        r = analyse(a)
        shutil.copyfile(a, os.path.join(V, "audio", seg + ".wav"))
        ln = round(0.8 + r["wav_seconds"] + 0.6, 2)
        out[seg] = {"src": src, "set": st, "narration": wav, "wav": r["wav_seconds"], "len": ln, "frames": int(round(ln * 24)),
                    "off": beats[src]["off"]}
    json.dump(out, open(os.path.join(V, "godot", "shorts.json"), "w"), indent=1)
    print(", ".join(f"{k} {v['len']} s" for k, v in out.items()))


if __name__ == "__main__":
    main()
