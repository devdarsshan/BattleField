"""Music and sound effects under the finished Kargil film and Shorts (adapted from Uri's edit/sound_mix.py, 2026-11-26).
The picture is copied untouched; the film's own audio (the narration) stays on top and the music is ducked under it with a
sidechain compressor. Loudness -14 LUFS, true peak -1.5 dB. Never plays anything.

    python edit/sound_mix.py film           final/Kargil_1080p_FINAL.mp4 -> final/Kargil_1080p_FINAL_MIX.mp4
    python edit/sound_mix.py shorts         final/shorts/Kargil_Short_*.mp4 -> final/shorts/Kargil_Short_*_MIX.mp4
    python edit/sound_mix.py film --check   also prints the loudness of the narration and of the background alone

Sources, all cleared for publishing (credits in the description):
  music  audio/music/   Kevin MacLeod (incompetech.com), CC BY 4.0
  sfx    audio/sfx/     Freesound CC0 (audio/sfx/credits.txt)
Times are seconds into the beat (or Short segment). P(beat, i) = just after the i-th pause in the voice, so a loud
accent never covers a word.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
M = os.path.join(ROOT, "audio", "music")
X = os.path.join(ROOT, "audio", "sfx")

GLOOM, HITMAN, HOPE = os.path.join(M, "Oppressive_Gloom.mp3"), os.path.join(M, "Hitman.mp3"), os.path.join(M, "Eternal_Hope.mp3")
CLASH, HEROIC = os.path.join(M, "Clash_Defiant.mp3"), os.path.join(M, "Heroic_Age.mp3")


def S(n):
    return os.path.join(X, n + ".mp3")


CRICKETS, WIND, ARTY, BLASTS, GRENADE = S("crickets_night"), S("wind_howl"), S("artillery_guns"), S("artillery_blasts"), S("grenade")
MG, AK, GUNS_FAR, DOGS, CAT = S("mg_burst"), S("ak_burst"), S("gunfire_distant"), S("dogs_distant"), S("big_cat_growl")
STATIC, SQUELCH, SHUTTER, MURMUR = S("radio_static"), S("radio_squelch"), S("camera_shutter"), S("room_murmur")
JETS, STEPS, FIRE = S("jets_overhead"), S("footsteps_gravel"), S("fire_large")

_T = {}
for _f in ("wav_timing.json", "wav_timing_shorts.json"):
    _p = os.path.join(HERE, _f)
    if os.path.exists(_p):
        _T.update({k: v["pauses"] for k, v in json.load(open(_p)).items()})


def P(beat, i=0):
    ps = _T.get(beat, [])
    if not ps:
        return 1.0
    return ps[min(i, len(ps) - 1)][0] + 0.85


FAR = "lowpass=f=3200,aecho=0.8:0.6:80:0.3"
SOFT = "lowpass=f=4000,highpass=f=120"
WINDF = "lowpass=f=1800"
NIGHT = [(0.0, CRICKETS, None, 0.22, 2.0, True, SOFT), (0.0, WIND, None, 0.12, 2.0, True, WINDF)]


def night(k=1.0):
    return [(o, f, ln, g * k, fd, lp, ex) for (o, f, ln, g, fd, lp, ex) in NIGHT]


# beat -> music bed (file, start inside the track in s, gain before ducking). Runs of the same file play as one piece
# (looped if the run is longer than the track). Hitman for the night climb (hook), Gloom for the intrusion, Hitman for
# Delhi's choice and the air war, Clash Defiant for Tololing, Gloom for the build-up to Tiger Hill, Clash Defiant for
# the assault, Gloom for the counter-attacks and Sher Khan, Hitman for Washington, Eternal Hope for the cost, Heroic Age
# for the close.
BEDS = {}
for _bs, _bed in ((range(1, 6), (HITMAN, 0.0, 0.26)), (range(6, 12), (GLOOM, 0.0, 0.28)), (range(12, 16), (HITMAN, 70.0, 0.22)),
                  (range(16, 21), (CLASH, 0.0, 0.085)), (range(21, 25), (GLOOM, 90.0, 0.30)), (range(25, 30), (CLASH, 120.0, 0.085)),
                  (range(30, 35), (GLOOM, 40.0, 0.30)), (range(35, 37), (HITMAN, 150.0, 0.20)), (range(37, 40), (HOPE, 0.0, 0.30)),
                  (range(40, 44), (HEROIC, 0.0, 0.30))):
    for _i in _bs:
        BEDS["S%02d" % _i] = _bed
BEDS["TITLE"] = BEDS["S05"]

MOUNTAIN = [(0.0, WIND, None, 0.14, 2.0, True, WINDF)]


def mountain(k=1.0):
    return [(o, f, ln, g * k, fd, lp, ex) for (o, f, ln, g, fd, lp, ex) in MOUNTAIN]


ARTY_FAR = (0.0, ARTY, None, 0.16, 2.0, True, FAR)

# beat -> [(seconds into beat, file, length or None = rest of beat, gain, fade, loop, extra ffmpeg filter)]
SFX = {
    "S01": mountain() + [ARTY_FAR],
    "S02": mountain() + [(0.0, ARTY, None, 0.12, 2.0, True, FAR)],
    "S03": mountain() + [(P("S03", 0), GUNS_FAR, 6.0, 0.18, 1.0, False, FAR)],
    "S04": mountain(0.9),
    "S05": mountain(0.8),
    "S07": [(0.0, WIND, None, 0.08, 2.0, True, WINDF)],
    "S08": mountain(0.8),
    "S09": mountain() + [(P("S09", 1), GUNS_FAR, 5.0, 0.16, 1.0, False, FAR)],
    "S10": mountain() + [(0.0, STEPS, None, 0.16, 1.5, True, "lowpass=f=5000")],
    "S11": mountain(0.8),
    "S13": mountain() + [(0.0, STEPS, None, 0.14, 1.5, True, "lowpass=f=5000"), (P("S13", 1), MG, 1.6, 0.25, 0.02, False, FAR)],
    "S15": [(P("S15", 0), JETS, 12.0, 0.45, 1.0, False, ""), (P("S15", 1), BLASTS, 5.0, 0.22, 0.3, False, FAR)],
    "S16": [(0.0, ARTY, None, 0.22, 1.5, True, FAR), (P("S16", 1), MG, 1.6, 0.30, 0.02, False, FAR)],
    "S17": [(0.0, GUNS_FAR, None, 0.28, 1.0, True, ""), (P("S17", 0), GRENADE, 4.0, 0.35, 0.05, False, FAR)],
    "S18": [(0.0, ARTY, None, 0.28, 1.5, True, ""), (P("S18", 1), MG, 1.6, 0.32, 0.02, False, FAR)],
    "S19": [(0.0, WIND, None, 0.10, 2.0, True, WINDF), (0.4, SQUELCH, 1.2, 0.35, 0.02, False, ""), (P("S19", 0), STATIC, 2.0, 0.12, 0.2, False, "")],
    "S20": [(0.0, GUNS_FAR, None, 0.20, 1.0, True, FAR), (P("S20", 0), SQUELCH, 1.2, 0.30, 0.02, False, "")],
    "S21": mountain(),
    "S22": mountain() + [(P("S22", 0), GUNS_FAR, 6.0, 0.18, 1.0, False, FAR)],
    "S23": mountain() + [(0.0, STEPS, None, 0.16, 1.5, True, "lowpass=f=5000")],
    "S24": mountain(0.8),
    "S25": [(0.0, JETS, 12.0, 0.35, 1.0, False, ""), (P("S25", 0), BLASTS, 6.0, 0.30, 0.3, False, ""), (P("S25", 1), ARTY, None, 0.30, 1.0, True, "")],
    "S26": mountain() + [(0.0, ARTY, None, 0.20, 1.5, True, FAR)],
    "S27": mountain() + [(0.0, ARTY, None, 0.12, 1.5, True, FAR)],
    "S28": mountain(0.7) + [(P("S28", 0), MG, 1.6, 0.40, 0.02, False, ""), (P("S28", 0) + 1.2, AK, 1.6, 0.32, 0.02, False, ""),
                            (P("S28", 1), GRENADE, 4.0, 0.38, 0.05, False, FAR), (P("S28", 1) + 1.5, MG, 1.6, 0.35, 0.02, False, "")],
    "S29": mountain(0.7) + [(P("S29", 1), GRENADE, 4.0, 0.50, 0.05, False, ""), (P("S29", 2), AK, 1.6, 0.32, 0.02, False, "")],
    "S30": mountain(0.9),
    "S31": [(0.0, GUNS_FAR, None, 0.30, 1.0, True, ""), (P("S31", 0), MG, 1.6, 0.30, 0.02, False, FAR), (P("S31", 1), AK, 1.6, 0.28, 0.02, False, FAR)],
    "S32": mountain(1.2) + [(0.0, GUNS_FAR, None, 0.14, 1.5, True, FAR)],
    "S33": mountain(0.8) + [(0.0, GUNS_FAR, None, 0.20, 1.0, True, FAR), (P("S33", 1), GRENADE, 4.0, 0.30, 0.05, False, FAR)],
    "S34": mountain(),
    "S35": [(0.0, MURMUR, None, 0.08, 1.5, True, "lowpass=f=5000")],
    "S37": mountain() + [(P("S37", 0), GUNS_FAR, 6.0, 0.14, 1.0, False, FAR)],
    "S42": [(0.0, MURMUR, None, 0.05, 2.0, True, "lowpass=f=3000")],
    "S43": mountain() + [(0.0, ARTY, None, 0.08, 2.0, True, FAR)],
}

# vertical Shorts: each segment reuses its source beat's effects; the openers (N1-N3) get their own
SHORT_SFX = {
    "V1a": mountain() + [(0.0, ARTY, None, 0.16, 0.5, True, FAR), (0.15, MG, 1.6, 0.30, 0.02, False, FAR)],
    "V1c": [(0.0, MURMUR, None, 0.05, 2.0, True, "lowpass=f=3000")],
    "V2a": [(0.0, GUNS_FAR, None, 0.32, 0.5, True, ""), (0.15, MG, 1.6, 0.35, 0.02, False, FAR), (P("N2", 1), AK, 1.6, 0.28, 0.02, False, FAR)],
    "V3a": [(0.0, ARTY, None, 0.28, 0.5, True, ""), (0.1, GRENADE, 4.0, 0.40, 0.05, False, FAR)],
}
SHORT_BEDS = {"1_the_medal": (CLASH, 120.0, 0.085), "2_the_note": (GLOOM, 40.0, 0.30), "3_tololing": (CLASH, 0.0, 0.085)}
SHORT_ORDER = {"1_the_medal": ["V1a", "V1b", "V1c"], "2_the_note": ["V2a", "V2b", "V2c"], "3_tololing": ["V3a", "V3b", "V3c"]}

# Mild ducking (user, 2026-11-26): the music dips only a few dB under the voice instead of going silent, and the whole
# background sits BG_TARGET LUFS, about 8 dB under the -14 LUFS voice, so both are heard.
DUCK = "sidechaincompress=threshold=0.06:ratio=2.5:attack=80:release=900:makeup=1"
BG_TARGET = -22.0


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], text=True))


def film_timeline():
    meta = json.load(open(os.path.join(HERE, "overlays.json")))
    out, t = [], 0.0
    for i in range(1, 44):
        b = "S%02d" % i
        ln = dur(os.path.join(ROOT, "renders", f"{b}_1080p.mp4"))
        out.append((b, t, ln, SFX.get(b, []), BEDS.get(b)))
        t += ln
        if b == meta["title_after"]:
            out.append(("TITLE", t, meta["title_seconds"], [], BEDS["TITLE"]))
            t += meta["title_seconds"]
    return out


def short_timeline(name):
    segs = json.load(open(os.path.join(ROOT, "godot", "shorts.json")))
    order = SHORT_ORDER[name]
    out, t = [], 0.0
    for v in order:
        ln = dur(os.path.join(ROOT, "renders", f"{v}_1920p.mp4"))
        fx = SHORT_SFX.get(v, SFX.get(segs[v]["src"], []))
        out.append((v, t, ln, fx, SHORT_BEDS[name]))
        t += ln
    return out


def mix(src, out, tl, check=False):
    total = dur(src)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src]
    fc = ["[0:a]aresample=48000,asplit=2[nar][sc]"]
    idx, beds, fx = 1, [], []
    i = 0
    while i < len(tl):
        bed = tl[i][4]
        if not bed:
            i += 1
            continue
        j = i
        while j + 1 < len(tl) and tl[j + 1][4] and tl[j + 1][4][0] == bed[0]:
            j += 1
        t0 = tl[i][1]
        t1 = total if j == len(tl) - 1 else tl[j][1] + tl[j][2]
        cmd += ["-stream_loop", "-1", "-ss", str(bed[1]), "-t", f"{t1 - t0:.3f}", "-i", bed[0]]
        fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={bed[2]},afade=t=in:d=1.5,afade=t=out:st={t1 - t0 - 2.5:.2f}:d=2.5,"
                  f"adelay={int(t0 * 1000)}:all=1,apad[m{idx}]")
        beds.append(f"[m{idx}]")
        idx += 1
        i = j + 1
    fc.append("".join(beds) + (f"amix=inputs={len(beds)}:normalize=0[mus]" if len(beds) > 1 else "anull[mus]"))
    fc.append(f"[mus][sc]{DUCK}[musd]")
    for (name, st, ln, effects, _) in tl:
        for (off, f, length, gain, fade, loop, extra) in effects:
            length = min(length or (ln - off), total - st - off)
            if length <= 0.2:
                continue
            if loop:
                cmd += ["-stream_loop", "-1"]
            cmd += ["-t", f"{length:.3f}", "-i", f]
            fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,{extra + ',' if extra else ''}volume={gain},afade=t=in:d={fade},"
                      f"afade=t=out:st={max(0.0, length - fade):.2f}:d={fade},adelay={int((st + off) * 1000)}:all=1,apad[x{idx}]")
            fx.append(f"[x{idx}]")
            idx += 1
    fc.append("".join(fx) + (f"amix=inputs={len(fx)}:normalize=0[sfx]" if len(fx) > 1 else "anull[sfx]"))
    # level match: measure the background alone, then set it BG_TARGET LUFS (about 8 dB under the -14 LUFS voice)
    g0 = fc + [f"[musd][sfx]amix=inputs=2:normalize=0,atrim=0:{total:.3f}[bg0]", "[nar]anullsink", "[bg0]ebur128[o]"]
    pr = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y"] + cmd[4:] + ["-filter_complex", ";".join(g0), "-map", "[o]", "-f", "null", "-"],
                        capture_output=True, text=True)
    lv = [l.strip() for l in pr.stderr.splitlines() if l.strip().startswith("I:")]
    i_bg = float(lv[-1].split()[1]) if lv else BG_TARGET
    gain = min(4.0, max(0.25, 10 ** ((BG_TARGET - i_bg) / 20)))
    print(f"  background measured {i_bg:.1f} LUFS, gain x{gain:.2f}")
    fc.append(f"[musd][sfx]amix=inputs=2:normalize=0,volume={gain:.3f},atrim=0:{total:.3f},afade=t=out:st={total - 2.5:.2f}:d=2.5[bg]")
    final = fc + [f"[nar][bg]amix=inputs=2:normalize=0,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[a]"]
    subprocess.run(cmd + ["-filter_complex", ";".join(final), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                          "-ar", "48000", "-movflags", "+faststart", out], check=True)
    print("wrote", out, f"({total:.1f} s, {len(beds)} music runs, {len(fx)} effects)")
    if check:
        base = ["ffmpeg", "-hide_banner", "-nostats", "-y"] + cmd[3:]
        for label, keep, drop in (("narration ", "[nar]", "[bg]"), ("background", "[bg]", "[nar]")):
            g = fc + [f"{drop}anullsink", f"{keep}ebur128[o]"]
            pr = subprocess.run(base + ["-filter_complex", ";".join(g), "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True)
            ls = [l.strip() for l in pr.stderr.splitlines() if l.strip().startswith("I:")]
            print("  ", label, ls[-1] if ls else pr.stderr[-300:])


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "film"
    check = "--check" in sys.argv
    fin = os.path.join(ROOT, "final")
    if what == "film":
        mix(os.path.join(fin, "Kargil_1080p_FINAL.mp4"), os.path.join(fin, "Kargil_1080p_FINAL_MIX.mp4"), film_timeline(), check)
    else:
        for name in tuple(SHORT_ORDER):
            mix(os.path.join(fin, "shorts", f"Kargil_Short_{name}.mp4"), os.path.join(fin, "shorts", f"Kargil_Short_{name}_MIX.mp4"), short_timeline(name), check)


if __name__ == "__main__":
    main()
