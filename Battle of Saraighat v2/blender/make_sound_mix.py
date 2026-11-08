"""Add music and sound effects to the joined S01-S21 video (picture and narration untouched).

  python make_sound_mix.py            # writes renders/Saraighat_v2_S01-S21_720p_sound.mp4

Sources (all licensed for the channel, see _sfx_tests/README.md): Freesound CC0 recordings and Lyria RealTime beds in
_sfx_tests/. Music is ducked under the narration with a sidechain compressor; effects are placed on the story beats
(offsets are seconds into the beat, taken from the shot frames in the film scripts). Loudness is set to -16 LUFS.
Edit BEDS / SFX below to change anything.
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "renders")
SFX_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "_sfx_tests"))
FS = os.path.join(SFX_DIR, "freesound_cc0")
LY = os.path.join(SFX_DIR, "lyria_realtime")
SRC = os.path.join(R, "Saraighat_v2_S01-S21_720p.mp4")
OUT = os.path.join(R, "Saraighat_v2_S01-S21_720p_sound.mp4")
FPS = 24

CALM, DRUMS, STORM = (os.path.join(LY, n) for n in ("lyria_rt_calm_bed.wav", "lyria_rt_war_drums.wav", "lyria_rt_ocean_storm.wav"))
# (first beat, last beat, bed file, gain before ducking)
BEDS = [
    (1, 2, DRUMS, 0.50),     # hook: low war drums
    (3, 11, CALM, 0.60),     # map and court
    (12, 12, DRUMS, 0.50),   # night assault
    (13, 16, CALM, 0.60),
    (17, 17, DRUMS, 0.50),   # the fleets meet
    (18, 19, CALM, 0.55),
    (20, 21, DRUMS, 0.55),   # Alaboi
]
# (beat, seconds into beat, file, length s, gain, fade s)
SFX = [
    (1, 0.0, os.path.join(FS, "fs_ocean_waves_beach.mp3"), 21.0, 0.18, 2.0),
    (2, 0.0, os.path.join(FS, "fs_wooden_ship_creaking.mp3"), 11.0, 0.35, 1.0),
    (5, 0.0, os.path.join(FS, "fs_ocean_waves_beach.mp3"), 21.5, 0.16, 2.0),
    (8, 10.5, os.path.join(FS, "fs_thunder_storm_rain.mp3"), 7.5, 0.45, 1.0),          # rain shot
    (10, 0.0, os.path.join(FS, "fs_fire_crackling_large.mp3"), 19.0, 0.14, 1.5),        # hall torches
    (11, 0.0, os.path.join(FS, "fs_fire_crackling_large.mp3"), 19.5, 0.14, 1.5),
    (12, 0.0, os.path.join(FS, "fs_fire_crackling_large.mp3"), 17.0, 0.18, 1.5),        # torches on the hill
    (14, 0.0, os.path.join(FS, "fs_fire_crackling_large.mp3"), 14.5, 0.10, 1.0),        # lamp in the tent
    (14, 14.5, os.path.join(FS, "fs_thunder_storm_rain.mp3"), 7.0, 0.40, 1.0),          # rain at the door
    (17, 1.0, os.path.join(FS, "fs_wooden_ship_creaking.mp3"), 11.0, 0.30, 1.0),
    (17, 12.2, os.path.join(FS, "fs_cannon_shot.mp3"), 2.4, 0.85, 0.3),                 # the volley
    (17, 12.55, os.path.join(FS, "fs_cannon_shot.mp3"), 2.4, 0.70, 0.3),
    (17, 12.9, os.path.join(FS, "fs_cannon_shot.mp3"), 2.4, 0.60, 0.3),
    (18, 0.0, os.path.join(FS, "fs_fire_crackling_large.mp3"), 14.5, 0.16, 1.0),        # torchlight on the wall
    (20, 0.0, os.path.join(FS, "fs_war_drums.mp3"), 5.6, 0.45, 0.5),
    (21, 0.0, os.path.join(FS, "fs_war_drums.mp3"), 5.6, 0.55, 0.3),
    (21, 1.0, os.path.join(FS, "fs_musket_volley.mp3"), 10.0, 0.55, 1.0),
    (21, 3.5, os.path.join(FS, "fs_crowd_battle_shouting.mp3"), 14.0, 0.45, 3.0),       # the charge hits the line
]

# beat -> (set, first frame, last frame) from the timing files, in story order
beats = {}
for name in ("narrows", "map", "court", "walls", "camp", "plain"):
    for c in json.load(open(os.path.join(R, f"timing_v2_{name}.json")))["clips"]:
        beats[int(str(c["beat"]).lstrip("S"))] = (c["first"], c["last"])
start, t = {}, 0.0
for b in sorted(beats):
    f, l = beats[b]
    start[b] = t
    t += (l - f + 1) / FPS
    beats[b] = (start[b], t)
total = t


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


nar = os.path.join(R, "_nar.wav")
ff("-i", SRC, "-vn", "-ac", "2", "-ar", "48000", nar)

inputs = ["-i", nar]
chains = []
labels_mus = []
n = 1
for b0, b1, bed, gain in BEDS:
    s, e = beats[b0][0], beats[b1][1]
    ln = e - s + 1.5
    inputs += ["-stream_loop", "-1", "-i", bed]
    ms = int(s * 1000)
    chains.append(f"[{n}:a]atrim=0:{ln:.2f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                  f"afade=t=in:st=0:d=1.5,afade=t=out:st={ln - 1.5:.2f}:d=1.5,volume={gain},adelay={ms}|{ms}[mu{n}]")
    labels_mus.append(f"[mu{n}]")
    n += 1
chains.append("".join(labels_mus) + f"amix=inputs={len(labels_mus)}:duration=longest:normalize=0[music]")
chains.append("[0:a]asplit=2[nar_a][nar_b]")
chains.append("[music][nar_b]sidechaincompress=threshold=0.015:ratio=10:attack=15:release=500:makeup=1[musicd]")

labels_sfx = []
for b, off, f, ln, gain, fo in SFX:
    inputs += ["-i", f]
    ms = int((start[b] + off) * 1000)
    chains.append(f"[{n}:a]atrim=0:{ln:.2f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                  f"afade=t=in:st=0:d=0.05,afade=t=out:st={max(ln - fo, 0):.2f}:d={fo},volume={gain},adelay={ms}|{ms}[sx{n}]")
    labels_sfx.append(f"[sx{n}]")
    n += 1
allin = "[nar_a][musicd]" + "".join(labels_sfx)
chains.append(f"{allin}amix=inputs={2 + len(labels_sfx)}:duration=longest:normalize=0,"
              f"atrim=0:{total:.2f},loudnorm=I=-16:TP=-1.5:LRA=11[aout]")

ff(*inputs, "-i", SRC, "-filter_complex", ";".join(chains), "-map", f"{n}:v", "-map", "[aout]",
   "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT)
os.remove(nar)
print("wrote", OUT, "%.1f s" % total)
