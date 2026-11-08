"""The S01-S02 hook of the Battle of Saraighat as one timeline (one continuous camera, no cuts), saved as hook.blend.

S01  "A commander lies sick with a fever, on a hill above a great river. Below him, his own war boats are turning and
      rowing away. Behind them comes the war fleet of the Mughal Empire."
      under the thatched shelter on Itakhuli (Lachit on his mat, attendants, the river far below) -> the camera
      drifts out through the open side, rises over the plateau rim past the Ahom soldiers pointing, and looks down
      on the Ahom boats turning and rowing upstream; on "Behind them comes the war fleet" it turns downstream and the
      Mughal fleet is revealed coming up the river.
S02  "Only a handful of boats are still near him. So, what can one sick commander with a handful of boats do against
      an empire?"
      the camera descends over the hill to the south bank: seven Ahom boats waiting at the foot of the hill, the
      Mughal fleet looming behind them.

Headless:
  blender -b --factory-startup -P hook_film.py                               build + save hook.blend + renders/timing_hook.json
  blender -b --factory-startup -P hook_film.py -- stills 30,150,260 [res=960x540 samples=16]    preview stills only
Beat timings come from audio/S01.wav and S02.wav; every visual event is keyed to the pauses found in them, so a
re-recorded take re-times the film.
"""
import json
import math
import os
import sys
import time
import wave

import numpy as np

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy                                       # noqa: E402
from mathutils import Vector                     # noqa: E402

import narrows_world as nw                       # noqa: E402
import hook_world as hw                          # noqa: E402

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240             # same rules as film.py: 0.8 s lead, 0.6 s tail, 10 s minimum
BEATS = ["S01", "S02"]
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")


# ------------------------------------------------------------------ audio timing
def wav_seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def pauses(path, min_len=0.6):
    """Internal silences of a narration take: [(start, end)] in seconds from the start of the wav."""
    with wave.open(path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    hop = int(sr * 0.01)
    m = (len(x) // hop) * hop
    rms = np.sqrt((x[:m].reshape(-1, hop) ** 2).mean(1))
    sil = rms < 0.03 * rms.max()
    out, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            if (j - i) * 0.01 >= min_len and i > 0 and j < len(sil):
                out.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return out


def timed_clips():
    out, f0 = [], 1
    for beat in BEATS:
        wav = os.path.join(AUDIO, f"{beat}.wav")
        secs = wav_seconds(wav)
        n = max(MIN_CLIP, math.ceil((LEAD + secs + TAIL) * FPS))
        out.append((beat, f0, f0 + n - 1, wav, secs))
        f0 += n
    return out


def story_times(clips):
    """Global seconds (from frame 1) of the sentence starts, found from the pauses in the takes."""
    T = {}
    (b1, f01, f11, w1, s1), (b2, f02, f12, w2, s2) = clips
    p1, p2 = pauses(w1), pauses(w2)
    t01, t02 = (f01 - 1) / FPS, (f02 - 1) / FPS
    # S01: three sentences; the two longest internal pauses separate them (fallback: proportional split)
    if len(p1) >= 2:
        p1 = sorted(sorted(p1, key=lambda p: p[0] - p[1])[:2])
        T["s01_s1_end"], T["s01_s2"] = t01 + LEAD + p1[0][0], t01 + LEAD + p1[0][1]
        T["s01_s2_end"], T["s01_s3"] = t01 + LEAD + p1[1][0], t01 + LEAD + p1[1][1]
    else:
        T["s01_s1_end"], T["s01_s2"] = t01 + LEAD + s1 * 0.31, t01 + LEAD + s1 * 0.42
        T["s01_s2_end"], T["s01_s3"] = t01 + LEAD + s1 * 0.68, t01 + LEAD + s1 * 0.76
    if p2:
        pp = max(p2, key=lambda p: p[1] - p[0])
        T["s02_s1_end"], T["s02_s2"] = t02 + LEAD + pp[0], t02 + LEAD + pp[1]
    else:
        T["s02_s1_end"], T["s02_s2"] = t02 + LEAD + s2 * 0.3, t02 + LEAD + s2 * 0.4
    T["s02_start"], T["end"] = t02, (f12 - 1) / FPS
    T["s01_end"] = t02
    return T


# ------------------------------------------------------------------ camera
def L(x, y, z):
    """Shelter-local point (kit metres) -> world."""
    return hw.local_to_world((x, y, z))


def W(x, y, z):
    return Vector((x, y, z))


def PT(dx, dy, dz):
    """A point dz metres above the plateau TOP level at (dx, dy) from the plateau centre (stays level over the cliff edge)."""
    cx, cy = nw.peak_centre("itakhuli")
    return Vector((cx + dx, cy + dy, nw.height(cx, cy) + dz))


def PL(dx, dy, dz):
    """A point dz metres above the Itakhuli plateau, (dx, dy) metres from its centre."""
    cx, cy = nw.peak_centre("itakhuli")
    return Vector((cx + dx, cy + dy, nw.height(cx + dx, cy + dy) + dz))


def AIM(pos, bearing, pitch, dist=1000.0):
    """Point `dist` m from pos, along a compass bearing (degrees WEST of north) and a pitch (negative = looking down)."""
    br, pr = math.radians(bearing), math.radians(pitch)
    return pos + Vector((-math.sin(br) * math.cos(pr), math.cos(br) * math.cos(pr), math.sin(pr))) * dist


def camera_keys(T):
    """[(global seconds, camera position, look-at point, lens mm)].  Times hang on the story times.  The shelter faces
    bearing 51.6 deg W of N (THETA); the river runs WSW-ENE below, the Mughals come from the west."""
    a, b, c = T["s01_s1_end"], T["s01_s2"], T["s01_s2_end"]
    d, e = T["s01_s3"], T["s01_end"]
    s2, s2b, s2c, end = T["s02_start"], T["s02_s1_end"], T["s02_s2"], T["end"]

    def K_(t, pos, bearing, pitch, lens):
        return (t, pos, AIM(pos, bearing, pitch), lens)
    base = [
        K_(0.0,           L(0.0, -3.4, 1.9),   -62, -16, 24),           # S01a: high 3/4 view over Lachit, roof fringe on top
        K_(a * 0.8,       L(0.4, -3.0, 2.0),   -61, -17, 25),
        K_(a + 0.3,       L(0.5, -2.6, 2.0),   -60, -18, 25),           # push forward: low over Lachit and the mat
        K_(b,             L(0.6, 0.6, 1.7),    -58, -18, 25),
        K_(b + 1.4,       L(0.9, 3.3, 1.55),   -54, -20, 25),           # out through the open front, under the fringe, over the lip
        K_(b + 2.0,       PT(68, 20, 30),      -50, -22, 24),           # out along the lip, outside the roof
        K_(b + 2.9,       PT(62, 2, 36),       -42, -22, 24),
        K_(b + 3.9,       PT(46, -16, 26),     -34, -23, 24),           # the S01b composition: shelter at left, soldiers pointing, flotilla beyond
        K_(d + 0.4,       PT(44, -22, 26),     -28, -23, 24),           # slow drift to "Behind them"
        K_(d + 1.3,       PT(50, 28, 120),     -18, -30, 25),           # "Behind them comes the war fleet": rise over the lip
        K_(d + 3.0,       W(115, -740, 620),   -3, -36, 26),            # ... and look down on the Mughal mass
        K_(e - 0.3,       W(135, -690, 570),   10, -30, 27),
        (s2 + 0.3,        W(150, -650, 540),   AIM(W(150, -650, 540), 10, -28), 27),   # S02: descend toward the bank
        (s2b,             W(210, -440, 300),   AIM(W(210, -440, 300), 60, -16), 28),
        (s2c + 0.3,       W(180, -300, 180),   AIM(W(180, -300, 180), 82, -12), 28),
        (end - 3.0,       W(150, -215, 60),    AIM(W(150, -215, 60), 96, -6), 29),
        (end - 1.4,       W(130, -168, 22),    AIM(W(130, -168, 22), 92, -4), 29),
        (end,             W(112, -150, 6.5),   AIM(W(112, -150, 6.5), 88, -3), 28),
    ]
    return densify(base, d + 1.3, end)


def densify(keys, t0, t1, step=0.6, clear=90.0):
    """Resample the path after t0 into dense keys and lift each one to `clear` m above the terrain (trees are ~60 m
    tall) wherever it is over land, so the descent never cuts through the hill or the forest."""
    def ease(u):
        return u * u * (3 - 2 * u)

    def at(t):
        for (ta, pa, la, na), (tb, pb, lb, nb) in zip(keys, keys[1:]):
            if ta <= t <= tb:
                u = ease((t - ta) / (tb - ta)) if tb > ta else 1.0
                return pa.lerp(pb, u), la.lerp(lb, u), na + (nb - na) * u
        return keys[-1][1], keys[-1][2], keys[-1][3]
    out = [k for k in keys if k[0] < t0]
    t = t0
    while t < t1 - 1e-6:
        pos, look, lens = at(t)
        pos = pos.copy()
        h = nw.height(pos.x, pos.y)
        if h > 5.0:
            pos.z = max(pos.z, h + clear)
        out.append((t, pos, look, lens))
        t += step
    pos, look, lens = keys[-1][1], keys[-1][2], keys[-1][3]
    out.append((t1, pos, look, lens))
    return out


def make_camera(sc, keys, end):
    cd = bpy.data.cameras.new("HookCam")
    cd.clip_start, cd.clip_end = 0.5, 150000.0
    cam = bpy.data.objects.new("HookCam", cd)
    sc.collection.objects.link(cam)
    tgt = bpy.data.objects.new("HookCamTarget", None)
    sc.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    for t, pos, look, lens in keys:
        f = 1 + round(t * FPS)
        f = min(f, end)
        cam.location, tgt.location, cd.lens = pos, look, lens
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
        cd.keyframe_insert("lens", frame=f)
    return cam, tgt


def report_clearance(cam, end):
    """Height of the camera above the terrain along the path (the forest tops out ~30 m above the ground)."""
    worst = []
    sc = bpy.context.scene
    for f in range(1, end + 1, 8):
        sc.frame_set(f)
        x, y, z = cam.location
        worst.append((z - nw.height(x, y), f, round(x), round(y), round(z)))
    worst.sort()
    print("CAMERA lowest clearances (height above ground, frame, x, y, z):", worst[:6])
    sc.frame_set(1)
    for f in (460, 480, 520, 560, 600, 640, 680, 718):
        sc.frame_set(min(f, end))
        print("CAM", f, [round(v) for v in cam.location], "ground", round(nw.height(cam.location.x, cam.location.y)))
    low = [w for w in worst if w[0] < 75 and w[1] > 140 and nw.height(w[2], w[3]) > 3]
    print("CAMERA over land closer than 75 m to the ground (the forest tops are ~50-60 m):", low[:12])


# ------------------------------------------------------------------ main
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = [int(v) for v in args[args.index("stills") + 1].split(",")]
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1920x1080").split("x"))
    samples = int(opts.get("samples", 16 if stills else 32))

    clips = timed_clips()
    end = clips[-1][2]
    T = story_times(clips)
    hw.install_notch()
    keys = camera_keys(T)
    print("CLIPS", [(c[0], c[1], c[2], round(c[4], 2)) for c in clips])
    print("STORY", {k: round(v, 2) for k, v in T.items()})
    clear = []
    for (t0, p0, l0, _), (t1, p1, l1, _) in zip(keys, keys[1:]):
        clear += [(tuple(p0), tuple(l0)), (tuple(p0), tuple(p1))]
    clear += [(tuple(keys[-1][1]), tuple(keys[-1][2]))]

    t0 = time.time()
    hw.install_notch()
    hw.install_keepouts()
    info = nw.build("day", frames=end, samples=samples, res=(w, h), clear_lines=clear)
    t_set = time.time() - t0
    hw.build_hook(info, end, t_reveal=T["s01_s3"])
    hw.set_afternoon_sun()                       # after set_lighting (which nw.build calls): the low warm late sun
    t_all = time.time() - t0
    print("BUILD seconds: set", round(t_set, 1), " + hook", round(t_all - t_set, 1))
    sc = bpy.context.scene
    cam, tgt = make_camera(sc, keys, end)
    sc.camera = cam
    for beat, f0, f1, wav, secs in clips:
        sc.timeline_markers.new(beat, frame=f0)
    report_clearance(cam, end)
    bpy.context.view_layer.update()
    os.makedirs(OUT, exist_ok=True)

    if stills:
        sc.render.image_settings.file_format = "PNG"
        for f in stills:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, f"hook_f{f:04d}.png")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s")
        return

    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "hook.blend"), compress=True)
    with open(os.path.join(OUT, "timing_hook.json"), "w") as fh:
        json.dump({"fps": FPS, "lead": LEAD,
                   "story_seconds": {k: round(v, 2) for k, v in T.items()},
                   "clips": [dict(clip=b, beat=b, first=f0, last=f1, wav=wav, seconds=round(s, 2), placeholder=False)
                             for b, f0, f1, wav, s in clips]}, fh, indent=1)
    print("hook film built:", end, "frames", len(bpy.data.objects), "objects")


main()
