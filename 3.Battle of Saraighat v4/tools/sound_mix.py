"""
SARAIGHAT v4 NOTE (2026-11-18): copied from Hydaspes. The BEDS and SFX tables below still hold Hydaspes beats (S01-S41);
replace each entry as the Saraighat beat is built. Paths point at this folder's audio/.
"""
"""Join rendered beats and add music and sound effects (picture and narration untouched). Never plays anything.

    python tools/sound_mix.py S01 S02            -> renders/S01-S02_720p_sound.mp4
    python tools/sound_mix.py S01 S02 --check    also prints loudness numbers (silent check)
    python tools/sound_mix.py --all --res=1080   the whole film -> final/Saraighat_1080p_mix.mp4

Sources, all cleared for publishing:
  music  audio/music/  Kevin MacLeod, CC BY 4.0 (credit him in the video description; credits.txt there)
  sfx    ../_sfx_tests/freesound_cc0/            Freesound CC0 recordings
The music is ducked under the narration with a sidechain compressor. The final mix is set to -16 LUFS.
Edit BEDS / SFX below. Times are seconds into the beat.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
H = os.path.normpath(os.path.join(HERE, ".."))
R = os.path.join(H, "renders")
MUSIC = os.path.join(H, "audio", "music")  # all six Kevin MacLeod tracks (credits.txt)
FS = os.path.normpath(os.path.join(H, "..", "_sfx_tests", "freesound_cc0"))

GLOOM = os.path.join(MUSIC, "Oppressive_Gloom.mp3")
RAIN = os.path.join(FS, "fs_thunder_storm_rain.mp3")
WATER = os.path.join(FS, "fs_ocean_waves_beach.mp3")
DRUMS = os.path.join(FS, "fs_war_drums.mp3")
FIRE = os.path.join(FS, "fs_fire_crackling_large.mp3")

CLASH = os.path.join(MUSIC, "Clash_Defiant.mp3")
ASIAN = os.path.join(MUSIC, "Asian_Drums.mp3")

LOCAL_MUSIC = os.path.join(H, "audio", "music")      # downloaded 2026-11-16 from incompetech.com (credits.txt there)
SFXD = os.path.join(H, "audio", "sfx")               # Freesound CC0 (credits.txt there)
HEROIC = os.path.join(LOCAL_MUSIC, "Heroic_Age.mp3")
HITMAN = os.path.join(LOCAL_MUSIC, "Hitman.mp3")
HOPE = os.path.join(LOCAL_MUSIC, "Eternal_Hope.mp3")
RAIN_SOFT = os.path.join(SFXD, "rain_soft_loop.mp3")
ELE_SHORT = os.path.join(SFXD, "elephant_trumpet_short.mp3")
ELE_LONG = os.path.join(SFXD, "elephant_trumpeting.mp3")
HORSE = os.path.join(SFXD, "horse_whinny.mp3")

ELE_ANGRY = os.path.join(SFXD, "elephant_angry.mp3")
CROWD = os.path.join(FS, "fs_crowd_battle_shouting.mp3")
import json as _json
_PAUSES = {}
_pj = os.path.join(H, "edit", "wav_timing.json")
if os.path.exists(_pj):
    _PAUSES = {k: v["pauses"] for k, v in _json.load(open(_pj)).items()}


def P(beat, i=0):
    """Seconds into the beat of the i-th pause in its narration (+0.8 s lead-in), so an accent never covers the voice."""
    ps = _PAUSES.get(beat, [])
    if not ps:
        return 1.0
    return ps[min(i, len(ps) - 1)][0] + 0.85


# Full-film mix v4 (2026-11-18). Music follows the story: Heroic Age opening, Eternal Hope for the journey and the maps,
# Asian Drums for Porus, Oppressive Gloom for the waiting and the night crossing, Clash Defiant for the battle, Hitman for
# the wounding, Eternal Hope for the meeting and the verdict, Heroic Age to close. Voice stays clean (ducked bed).
# beat -> music bed (file, start inside the track in s, gain before ducking). A bed runs on while the next beat names the same file.
BEDS = {}
BEDS["TITLE"] = (HEROIC, 0.0, 0.32)
for _bs, _bed in ((range(1, 5), (HEROIC, 0.0, 0.32)), (range(5, 7), (HOPE, 0.0, 0.26)), (range(7, 9), (ASIAN, 0.0, 0.24)),
                  (range(9, 17), (GLOOM, 0.0, 0.34)), (range(17, 26), (CLASH, 0.0, 0.28)), (range(26, 28), (HITMAN, 0.0, 0.24)),
                  (range(28, 32), (HOPE, 20.0, 0.26)), (range(32, 36), (GLOOM, 60.0, 0.30)), (range(36, 41), (HOPE, 60.0, 0.22)),
                  (range(41, 42), (HEROIC, 30.0, 0.36))):
    for _i in _bs:
        BEDS["S%02d" % _i] = _bed
# beat -> list of (seconds into beat, file, length s or None for the whole beat, gain, fade s, loop, extra ffmpeg filter or "")
BG_GAIN = 1.0        # whole background (music + effects) against the voice; loud sections are scaled in LOUD below
FAR = "lowpass=f=3500,aecho=0.8:0.6:60:0.25"          # a little distance
SOFTRAIN = "lowpass=f=3000,highpass=f=150"
RIVER = "lowpass=f=900"                                 # the beach-wave recording read as a heavy river
SFX = {
    "S01": [(0.0, RAIN_SOFT, None, 0.2, 2.0, True, SOFTRAIN), (5.15, ELE_SHORT, 2.0, 0.8, 0.05, False, FAR),
            (11.2, HORSE, 17.0, 0.55, 0.05, False, "atrim=start=10.4:end=12.4,asetpts=PTS-STARTPTS," + FAR)],
    "S02": [(0.0, RAIN_SOFT, None, 0.16, 2.0, True, SOFTRAIN), (4.9, ELE_LONG, 6.5, 2.2, 0.05, False, "atrim=start=3.6,asetpts=PTS-STARTPTS," + FAR)],
    "S03": [(0.0, RAIN_SOFT, None, 0.14, 2.0, True, SOFTRAIN), (0.0, WATER, None, 0.16, 2.0, True, RIVER), (P("S03", 1), ELE_SHORT, 2.0, 0.6, 0.05, False, FAR)],
    "S04": [(0.0, RAIN_SOFT, None, 0.14, 2.0, True, SOFTRAIN), (0.0, WATER, None, 0.14, 2.0, True, RIVER), (P("S04", 1), HORSE, 2.2, 0.7, 0.05, False, "atrim=start=10.4:end=12.6,asetpts=PTS-STARTPTS")],
    "S06": [(P("S06", 1), ELE_SHORT, 2.0, 0.5, 0.05, False, FAR)],
    "S07": [(P("S07", 0), ELE_LONG, 3.0, 1.2, 0.05, False, "atrim=start=3.6,asetpts=PTS-STARTPTS," + FAR)],
    "S09": [(0.0, RAIN_SOFT, None, 0.12, 2.0, True, SOFTRAIN), (P("S09", 0), HORSE, 2.0, 0.5, 0.05, False, "atrim=start=10.4:end=12.4,asetpts=PTS-STARTPTS," + FAR)],
    "S10": [(0.0, WATER, None, 0.22, 2.0, True, RIVER), (0.0, RAIN_SOFT, None, 0.12, 2.0, True, SOFTRAIN), (P("S10", 2), ELE_LONG, 3.0, 1.0, 0.05, False, "atrim=start=3.6,asetpts=PTS-STARTPTS," + FAR)],
    "S11": [(0.0, RAIN_SOFT, None, 0.1, 2.0, True, SOFTRAIN), (0.0, WATER, None, 0.12, 2.0, True, RIVER)],
    "S12": [(0.0, CROWD, None, 0.14, 1.5, True, FAR), (P("S12", 0), HORSE, 2.0, 0.6, 0.05, False, "atrim=start=10.4:end=12.4,asetpts=PTS-STARTPTS"),
            (P("S12", 1), ELE_SHORT, 2.0, 0.7, 0.05, False, FAR)],
    "S13": [(0.0, FIRE, None, 0.22, 2.0, True, "lowpass=f=5000")],
    "S14": [(0.0, RAIN, None, 0.32, 2.0, True, "")],
    "S15": [(0.0, RAIN_SOFT, None, 0.12, 2.0, True, SOFTRAIN), (0.0, WATER, None, 0.2, 2.0, True, RIVER)],
    "S16": [(0.0, WATER, None, 0.26, 2.0, True, RIVER), (P("S16", 0), HORSE, 2.0, 0.45, 0.05, False, "atrim=start=10.4:end=12.4,asetpts=PTS-STARTPTS")],
    "S17": [(0.0, DRUMS, None, 0.18, 2.0, True, ""), (P("S17", 0), HORSE, 2.0, 0.6, 0.05, False, "atrim=start=10.4:end=12.4,asetpts=PTS-STARTPTS")],
    "S18": [(0.0, CROWD, None, 0.2, 1.0, True, ""), (P("S18", 1), HORSE, 2.0, 0.6, 0.05, False, "atrim=start=10.4:end=12.4,asetpts=PTS-STARTPTS")],
    "S19": [(0.0, DRUMS, None, 0.2, 2.0, True, "")],
    "S20": [(0.0, DRUMS, None, 0.26, 2.0, True, ""), (P("S20", 0), ELE_LONG, 3.0, 1.1, 0.05, False, "atrim=start=3.6,asetpts=PTS-STARTPTS")],
    "S21": [(0.0, CROWD, None, 0.2, 1.5, True, ""), (P("S21", 0), HORSE, 2.0, 0.6, 0.05, False, "atrim=start=10.4:end=12.4,asetpts=PTS-STARTPTS")],
    "S22": [(0.0, CROWD, None, 0.3, 1.0, True, ""), (1.0, ELE_ANGRY, 3.0, 0.9, 0.05, False, ""), (P("S22", 1), ELE_LONG, 3.0, 1.1, 0.05, False, "atrim=start=3.6,asetpts=PTS-STARTPTS")],
    "S23": [(0.0, CROWD, None, 0.3, 1.0, True, ""), (P("S23", 0), ELE_ANGRY, 3.0, 0.8, 0.05, False, "")],
    "S24": [(0.0, CROWD, None, 0.28, 1.0, True, ""), (P("S24", 0), ELE_ANGRY, 3.0, 0.9, 0.05, False, ""), (P("S24", 2), ELE_SHORT, 2.0, 0.7, 0.05, False, FAR)],
    "S25": [(0.0, CROWD, None, 0.22, 1.0, True, "")],
    "S26": [(0.0, CROWD, None, 0.14, 1.5, True, FAR), (P("S26", 1), ELE_SHORT, 2.0, 0.7, 0.05, False, "")],
    "S28": [(P("S28", 0), HORSE, 2.0, 0.35, 0.05, False, "atrim=start=10.4:end=12.4,asetpts=PTS-STARTPTS")],
    "S30": [(0.0, FIRE, None, 0.1, 2.0, True, "lowpass=f=3000")],
    "S33": [(0.0, RAIN_SOFT, None, 0.2, 2.0, True, SOFTRAIN)],
    "S34": [(0.0, RAIN_SOFT, None, 0.16, 2.0, True, SOFTRAIN)],
    "S35": [(0.0, RAIN_SOFT, None, 0.12, 2.0, True, SOFTRAIN), (0.0, WATER, None, 0.12, 2.0, True, RIVER)],
    "S37": [(0.0, FIRE, None, 0.1, 2.0, True, "lowpass=f=4000")],
    "S41": [(0.0, WATER, None, 0.16, 2.0, True, RIVER), (P("S41", 0), ELE_LONG, 3.0, 1.0, 0.05, False, "atrim=start=3.6,asetpts=PTS-STARTPTS," + FAR)],
}
# The battle layers (crowd, drums, angry elephants, Clash Defiant) are much denser than the quiet scenes: scale them so the
# background stays about 12 dB under the voice (measured with --check, 2026-11-18)
LOUD = {"S12": 0.4, "S17": 0.3, "S18": 0.3, "S19": 0.3, "S20": 0.3, "S21": 0.3, "S22": 0.3, "S23": 0.3, "S24": 0.3, "S25": 0.3, "S26": 0.4}
for _b, _k in LOUD.items():
    SFX[_b] = [(o, f, ln, g * _k, fd, lp, ex) for (o, f, ln, g, fd, lp, ex) in SFX.get(_b, [])]
for _b in [b for b, v in BEDS.items() if v[0] == CLASH]:
    BEDS[_b] = (CLASH, 0.0, 0.28 * 0.3)


def _title_clip(res):
    """renders/TITLE_<res>p.mp4: edit/title_card.png held for its length (edit/overlays.json), silent, faded in and out."""
    meta = _json.load(open(os.path.join(H, "edit", "overlays.json")))
    secs = meta["title_seconds"]
    wh = "1920:1080" if res == "1080" else "1280:720"
    out = os.path.join(R, f"TITLE_{res}p.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "24", "-t", str(secs), "-i", os.path.join(H, "edit", meta["title_card"]),
                    "-f", "lavfi", "-t", str(secs), "-i", "anullsrc=r=48000:cl=stereo",
                    "-vf", f"scale={wh},format=yuv420p,fade=in:st=0:d=0.3,fade=out:st={secs - 0.3:.2f}:d=0.3",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", out], check=True)


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(out.stdout.strip())


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    res = next((a.split("=")[1] for a in sys.argv if a.startswith("--res=")), "720")
    beats = ["S%02d" % i for i in range(1, 42)] if "--all" in sys.argv else (args or ["S01", "S02"])
    if "--all" in sys.argv:
        beats.insert(2, "TITLE")              # the title card sits between S02 and S03; the opening music runs on under it
        _title_clip(res)
    # a beat with tactical overlays (edit/make_tactical.py) uses its _tac clip; same length, same narration track
    clips = [os.path.join(R, f"{b}_{res}p_tac.mp4") if os.path.exists(os.path.join(R, f"{b}_{res}p_tac.mp4")) else os.path.join(R, f"{b}_{res}p.mp4") for b in beats]
    print("tactical:", [b for b, c in zip(beats, clips) if c.endswith("_tac.mp4")])
    lens = [dur(c) for c in clips]
    starts = [sum(lens[:i]) for i in range(len(lens))]
    total = sum(lens)
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for c in clips:
        cmd += ["-i", c]
    n = len(clips)
    fc = ["".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][nar0]", "[nar0]asplit=2[nar][sc]"]
    idx = n
    layers = []
    # music beds: merge runs of the same file
    i = 0
    while i < n:
        bed = BEDS.get(beats[i])
        if not bed:
            i += 1
            continue
        j = i
        while j + 1 < n and BEDS.get(beats[j + 1], (None,))[0] == bed[0]:
            j += 1
        t0, t1 = starts[i], starts[j] + lens[j]
        cmd += ["-ss", str(bed[1]), "-t", str(t1 - t0), "-i", bed[0]]
        fc.append(f"[{idx}:a]aresample=48000,volume={bed[2]},afade=t=in:d=1.2,afade=t=out:st={t1 - t0 - 2.0:.2f}:d=2.0,adelay={int(t0 * 1000)}:all=1,apad[m{idx}]")
        layers.append(f"[m{idx}]")
        idx += 1
        i = j + 1
    fc.append("".join(layers) + f"amix=inputs={len(layers)}:normalize=0[mus]" if len(layers) > 1 else f"{layers[0]}anull[mus]")
    fc.append("[mus][sc]sidechaincompress=threshold=0.012:ratio=14:attack=20:release=450:makeup=1[musd]")
    fx = []
    for bi, b in enumerate(beats):
        for (off, f, length, gain, fade, loop, extra) in SFX.get(b, []):
            length = length or (lens[bi] - off)
            if loop:
                cmd += ["-stream_loop", "-1"]
            cmd += ["-t", str(length), "-i", f]
            st = starts[bi] + off
            fc.append(f"[{idx}:a]aresample=48000,{extra + ',' if extra else ''}volume={gain},afade=t=in:d={fade},afade=t=out:st={max(0.0, length - fade):.2f}:d={fade},adelay={int(st * 1000)}:all=1,apad[x{idx}]")
            fx.append(f"[x{idx}]")
            idx += 1
    fc.append("".join(fx) + f"amix=inputs={len(fx)}:normalize=0[sfx]" if len(fx) > 1 else f"{fx[0]}anull[sfx]")
    bgg = float(next((a.split("=")[1] for a in sys.argv if a.startswith("--bg=")), BG_GAIN))
    fc.append(f"[musd][sfx]amix=inputs=2:normalize=0,volume={bgg},atrim=0:{total:.3f}[bg]")
    name = f"{beats[0]}-{beats[-1]}" if n > 1 else beats[0]
    tag = next((a.split("=")[1] for a in sys.argv if a.startswith("--tag=")), "sound")
    out = os.path.join(R, f"{name}_{res}p_{tag}.mp4")
    if "--all" in sys.argv:
        out = os.path.join(H, "final", f"Saraighat_{res}p_mix.mp4")
    final = fc + [f"[nar][bg]amix=inputs=2:normalize=0,atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[a]"]
    run = cmd + ["-filter_complex", ";".join(final), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                 "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out]
    subprocess.run(run, check=True)
    print("DONE", out, f"({total:.2f} s)")
    if check:
        # silent level check: narration alone against background alone (integrated loudness, LUFS)
        info = ["ffmpeg", "-hide_banner", "-nostats", "-y"] + cmd[4:]
        for label, tag, sink in (("narration ", "[nar]", "[bg]"), ("background", "[bg]", "[nar]")):
            g = fc + [f"{sink}anullsink", "[v]nullsink", f"{tag}ebur128[o]"]
            pr = subprocess.run(info + ["-filter_complex", ";".join(g), "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True)
            lines = [l for l in pr.stderr.splitlines() if l.strip().startswith("I:")]
            print(label, lines[-1].strip() if lines else pr.stderr[-400:])


if __name__ == "__main__":
    main()
