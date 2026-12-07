"""Upload text for the long video, timed from the real 1080p clips: English subtitles (SRT) and YouTube chapters.

  python edit/make_package.py        # writes final/Hydaspes_EN.srt and edit/chapters.txt

Beat starts = the lengths of the clips the mix used (renders/Sxx_1080p[_tac].mp4) with the title card after S02.
Narration starts 0.8 s into each clip. Inside a beat, captions are cut at sentences (and long sentences at commas),
and each cut is snapped to the nearest real pause in that beat's voice take (edit/wav_timing.json), so the captions
change when the voice actually breathes. Never plays anything.
"""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
LEAD = 0.8
CHAPTERS = [("S01", "Who really won?"), ("S05", "Two kings"), ("S10", "The bluff"), ("S14", "The storm crossing"),
            ("S19", "The wall of elephants"), ("S22", "The elephants charge"), ("S25", "The king who stayed"),
            ("S28", "\"Treat me like a king\""), ("S32", "The river he never crossed"), ("S36", "Myths that don't hold up"),
            ("S38", "The verdict")]


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], text=True))


def timeline():
    r = os.path.join(ROOT, "renders")
    start, t = {}, 0.0
    for i in range(1, 42):
        b = "S%02d" % i
        start[b] = t
        tac = os.path.join(r, f"{b}_1080p_tac.mp4")
        t += dur(tac if os.path.exists(tac) else os.path.join(r, f"{b}_1080p.mp4"))
        if b == "S02":
            t += dur(os.path.join(r, "TITLE_1080p.mp4"))
    return start, t


def lines():
    d = {}
    for ln in open(os.path.join(ROOT, "audio", "lines.txt"), encoding="utf-8"):
        if "|" in ln:
            k, v = ln.split("|", 1)
            # the voice reads years as words; captions show them as numbers
            d[k.strip()] = v.strip().replace("three twenty-six BC", "326 BC").replace("three twenty-three BC", "323 BC")
    return d


def pieces(text, limit=84):
    out = []
    for s in [s for s in re.split(r"(?<=[.!?])\s+", text) if s]:
        if len(s) <= limit:
            out.append(s)
            continue
        cur = ""
        for p in re.split(r"(?<=[,:;])\s+", s):
            if cur and len(cur) + len(p) > limit:
                out.append(cur)
                cur = p
            else:
                cur = (cur + " " + p).strip()
        if cur:
            out.append(cur)
    return out


def wrap(line, width=42):
    if len(line) <= width:
        return line
    mid = len(line) // 2
    cuts = [i for i, c in enumerate(line) if c == " "]
    cut = min(cuts, key=lambda i: abs(i - mid))
    return line[:cut] + "\n" + line[cut + 1:]


def ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def beat_cues(b, text=None, timing=None):
    """(on, off, text) for one beat, in seconds from the start of its clip, cut at the voice's real pauses."""
    text = text or lines()
    timing = timing or json.load(open(os.path.join(HERE, "wav_timing.json")))
    ps = pieces(text[b])
    wav = timing[b]["wav_seconds"]
    pauses = [(a + z) / 2 for a, z in timing[b].get("pauses", [])]
    tot = sum(len(p) for p in ps)
    bounds, acc = [0.0], 0
    for p in ps[:-1]:
        acc += len(p)
        guess = wav * acc / tot
        near = min(pauses, key=lambda x: abs(x - guess)) if pauses else guess
        bounds.append(near if abs(near - guess) < 1.6 and near > bounds[-1] + 0.6 else guess)
    bounds.append(wav)
    return [(LEAD + a + 0.05, LEAD + z - 0.05, p) for p, a, z in zip(ps, bounds, bounds[1:])]


def main():
    start, total = timeline()
    timing = json.load(open(os.path.join(HERE, "wav_timing.json")))
    text = lines()
    cues = []
    for i in range(1, 42):
        b = "S%02d" % i
        for a, z, p in beat_cues(b, text, timing):
            cues.append((start[b] + a, start[b] + z, wrap(p)))
    os.makedirs(os.path.join(ROOT, "final"), exist_ok=True)
    srt = os.path.join(ROOT, "final", "Hydaspes_EN.srt")
    with open(srt, "w", encoding="utf-8") as f:
        for n, (a, z, p) in enumerate(cues, 1):
            f.write(f"{n}\n{ts(a)} --> {ts(z)}\n{p}\n\n")
    ch = []
    for b, name in CHAPTERS:
        s = 0 if b == "S01" else start[b]
        ch.append(f"{int(s // 60)}:{int(s % 60):02d} {name}")
    open(os.path.join(HERE, "chapters.txt"), "w", encoding="utf-8").write("\n".join(ch) + "\n")
    print(f"{len(cues)} captions -> {srt}  (film {total:.1f} s)")
    print("\n".join(ch))


if __name__ == "__main__":
    main()
