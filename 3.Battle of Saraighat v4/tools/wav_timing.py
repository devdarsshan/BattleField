"""Beat timing from the narration takes (Saraighat v4; same tool as Hydaspes).

For each beat: wav length, the beat length on screen (0.8 s lead + narration + 0.6 s tail, minimum 10 s, at 24 fps) and the
pauses inside the take, which are where shots should cut (sentence breaks are the long ones).

    python tools/wav_timing.py                 # all beats
    python tools/wav_timing.py S22 S23 S24     # some beats
    python tools/wav_timing.py --json out.json # also write a machine-readable table

Read-only; never plays audio (project rule 8).
"""
import array
import json
import os
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(HERE, "..", "audio")
FPS, LEAD, TAIL, MIN_BEAT = 24, 0.8, 0.6, 10.0


def analyse(path, win=0.05, rel=0.04, min_gap=0.3):
    with wave.open(path) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        data = w.readframes(n)
    if sw != 2:
        raise SystemExit(f"{path}: expected 16-bit audio")
    a = array.array("h", data)[::ch]
    step = int(sr * win)
    rms = [(sum(x * x for x in a[i:i + step]) / step) ** 0.5 for i in range(0, len(a) - step, step)]
    th = max(rms) * rel
    gaps, start = [], None
    for i, r in enumerate(rms):
        t = i * win
        if r < th and start is None:
            start = t
        elif r >= th and start is not None:
            if t - start >= min_gap and start > 0.2:
                gaps.append([round(start, 2), round(t, 2)])
            start = None
    secs = n / sr
    beat = max(LEAD + secs + TAIL, MIN_BEAT)
    return {"wav_seconds": round(secs, 2), "beat_seconds": round(beat, 2), "frames": int(round(beat * FPS)),
            "pauses": gaps}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out_json = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if out_json in args:
        args.remove(out_json)
    beats = args or sorted(f[:-4] for f in os.listdir(AUDIO) if f.startswith("S") and f.endswith(".wav"))
    table, total = {}, 0.0
    for b in beats:
        r = analyse(os.path.join(AUDIO, b + ".wav"))
        table[b] = r
        total += r["beat_seconds"]
        print(f"{b}  wav {r['wav_seconds']:5.2f}s  beat {r['beat_seconds']:5.2f}s ({r['frames']} f)  pauses {r['pauses']}")
    print(f"total {total / 60:.1f} min for {len(beats)} beats")
    if out_json:
        json.dump(table, open(out_json, "w"), indent=1)


if __name__ == "__main__":
    main()
