"""Write godot/beats.json from the narration takes and the shot list (Kargil War: Tiger Hill).

For each beat: frames on screen, wav seconds, the Godot set that builds it, and its start time in the film.
Beat length = 0.8 s lead + narration + 0.6 s tail, minimum 10 s, 24 fps (same rule as Hydaspes).
The set comes from the "Set" column of Uri_Shot_List.md (first letter), mapped by SETS below.

    python tools/make_beats.py            # rewrite godot/beats.json and print the total length

Re-run whenever a take is re-recorded or a beat moves to another set. Never plays audio.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from wav_timing import analyse  # noqa: E402

# Shot-list set letter -> Godot set script (godot/scripts/film/set_<name>.gd)
# A Tiger Hill massif, B maps, C Drass valley and highway, D shepherds' pasture; E Tololing, F Point 5140 and
# G Point 4875 are re-dresses of one ridge set
SETS = {"A": "tiger", "B": "map", "C": "valley", "D": "pasture", "E": "ridge", "F": "ridge", "G": "ridge"}


def main():
    rows = {}
    for line in open(os.path.join(V, "Kargil_Shot_List.md"), encoding="utf-8"):
        m = re.match(r"\|\s*(S\d\d)\s*\|[^|]*\|[^|]*\|\s*([A-Z])", line)
        if m:
            rows[m.group(1)] = SETS[m.group(2)]
    audio = os.path.join(V, "audio")
    beats = sorted(f[:-4] for f in os.listdir(audio) if re.fullmatch(r"S\d\d\.wav", f))
    out, off = {}, 0.0
    for b in beats:
        r = analyse(os.path.join(audio, b + ".wav"))
        out[b] = {"frames": r["frames"], "wav": r["wav_seconds"], "set": rows.get(b, "tiger"),
                  "off": round(off, 2), "len": r["beat_seconds"]}
        off += r["beat_seconds"]
    with open(os.path.join(V, "godot", "beats.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    missing = [b for b in beats if b not in rows]
    print(f"{len(out)} beats, {off / 60:.2f} min; sets: {sorted(set(v['set'] for v in out.values()))}"
          + (f"; no shot-list row for {missing}" if missing else ""))


if __name__ == "__main__":
    main()
