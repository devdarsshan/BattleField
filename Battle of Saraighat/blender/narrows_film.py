"""The narrows beats S05, S12, S16, S17 of the Battle of Saraighat as one timeline (a cut between beats, one continuous
camera move inside each beat), saved as narrows_film.blend.

S05  "But here at Guwahati, the river squeezes between hills, barely one kilometre wide. The whole war will come down to
      this one stretch of water. | So, how did an empire end up fighting for a kilometre of river? It starts with a defeat."
      S05a: high over the upstream reach, descending between the two gate hills; S05b: low over the water flying
      downstream, the light dimming to grey and rain haze ahead (the mood turn).
S12  "In November sixteen sixty-seven, Lachit's men storm the fort of Itakhuli at night. Guwahati is Ahom again. |
      A month later, the news reaches Aurangzeb. He sends an army to take it back."
      S12a: night, torch-bearing Ahom soldiers climb the stepped bluff on bamboo ladders to the wooden hilltop fort;
      on "Guwahati is Ahom again" the green flags become red and dawn breaks. S12b: the camera rises to the red banner
      and turns west down the long misty river.
S16  "Lachit knows he cannot beat Mughal cavalry on open ground. So he chooses where to fight. Now look at Guwahati. |
      Hills stand on both banks. Between them, his men raise long earthen walls, so horsemen cannot ride around."
      S16a: high glide over the Guwahati hills; S16b: down to the rampart in the pass, workers dig and carry, the wall
      with its bamboo palisade grows.
S17  "To go further, the Mughals must come up the river by boat, through the narrows at Saraighat. |
      Remember the width: barely one kilometre. The big Mughal boats carry up to sixteen cannon each. Ahom boats are
      small and fast."
      S17a: the narrows from above with the Mughal fleet massed in the gap; S17b: low across the river, a big Mughal
      boat with its gun row, small fast Ahom boats on the far side.

Headless:
  blender -b --factory-startup -P narrows_film.py                                   build + save narrows_film.blend + renders/timing_narrows.json
  blender -b --factory-startup -P narrows_film.py -- stills 100,300,auto [res=960x540 samples=16]   preview stills (renders/nf_f####.png)
Beat timings come from audio/S05.wav, S12.wav, S16.wav, S17.wav; events are keyed to the pauses found in them.
"""
import itertools
import json
import math
import os
import random
import sys
import time
import wave
from types import SimpleNamespace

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
import narrows_beats as bb                       # noqa: E402
import saraighat_look as look                    # noqa: E402
import colachel_kit as kit                       # noqa: E402

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
BEATS = ["S05", "S12", "S16", "S17"]
TEXTS = {
    "S05": ["But here at Guwahati, the river squeezes between hills, barely one kilometre wide.",
            "The whole war will come down to this one stretch of water.",
            "So, how did an empire end up fighting for a kilometre of river?",
            "It starts with a defeat."],
    "S12": ["In November sixteen sixty-seven, Lachit's men storm the fort of Itakhuli at night.",
            "Guwahati is Ahom again.",
            "A month later, the news reaches Aurangzeb.",
            "He sends an army to take it back."],
    "S16": ["Lachit knows he cannot beat Mughal cavalry on open ground.",
            "So he chooses where to fight.",
            "Now look at Guwahati.",
            "Hills stand on both banks.",
            "Between them, his men raise long earthen walls, so horsemen cannot ride around."],
    "S17": ["To go further, the Mughals must come up the river by boat, through the narrows at Saraighat.",
            "Remember the width: barely one kilometre.",
            "The big Mughal boats carry up to sixteen cannon each.",
            "Ahom boats are small and fast."],
}
HALF_AFTER = {"S05": 2, "S12": 2, "S16": 3, "S17": 1}      # the a/b split falls after this many sentences
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")


# ------------------------------------------------------------------ audio timing
def read_wav(path):
    with wave.open(path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    return sr, x


def analyse(path, thr=0.03):
    """(speech_start, speech_end, pauses [(a, b)]) in seconds from the start of the wav (pauses closer than 0.2 s merge)."""
    sr, x = read_wav(path)
    hop = int(sr * 0.01)
    m = (len(x) // hop) * hop
    rms = np.sqrt((x[:m].reshape(-1, hop) ** 2).mean(1))
    sil = rms < thr * rms.max()
    idx = np.where(~sil)[0]
    t0, t1 = idx[0] * 0.01, (idx[-1] + 1) * 0.01
    out, i = [], int(idx[0])
    while i <= idx[-1]:
        if sil[i]:
            j = i
            while j <= idx[-1] and sil[j]:
                j += 1
            if (j - i) * 0.01 >= 0.1:
                out.append([i * 0.01, j * 0.01])
            i = j
        else:
            i += 1
    mg = []
    for a, b in out:
        if mg and a - mg[-1][1] < 0.2:
            mg[-1][1] = b
        else:
            mg.append([a, b])
    return t0, t1, [(a, b) for a, b in mg if b - a >= 0.25], len(x) / sr


def wav_seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


class Beat:
    def __init__(self, name, f0, f1, wav, secs):
        self.name, self.f0, self.f1, self.wav, self.secs = name, f0, f1, wav, secs
        t0, t1, ps, _ = analyse(wav)
        texts = TEXTS[name]
        need = len(texts) - 1
        picks = sorted(sorted(ps, key=lambda p: p[0] - p[1])[:need])
        if len(picks) < need:                                   # fallback: proportional split by characters
            tot = sum(len(t) for t in texts)
            cum, picks = 0, []
            for t in texts[:-1]:
                cum += len(t)
                tt = t0 + (t1 - t0) * cum / tot
                picks.append((tt - 0.2, tt + 0.2))
        self.starts = [t0] + [p[1] for p in picks]               # sentence start / end, seconds in the wav
        self.ends = [p[0] for p in picks] + [t1]
        self.texts = texts
        h = picks[HALF_AFTER[name] - 1]
        self.half_t = (h[0] + h[1]) / 2                          # wav seconds of the a/b split
        self.f_half = f0 + round((LEAD + self.half_t) * FPS)

    def sec(self, k, frac=0.0):
        """Beat-relative seconds (lead included) at fraction `frac` through sentence k (0-based)."""
        a, b = self.starts[k], self.ends[k]
        return LEAD + a + (b - a) * frac

    def frame(self, k, frac=0.0):
        return self.f0 + round(self.sec(k, frac) * FPS)

    def sub(self, k, word_chars):
        """fraction through sentence k at which the text `word_chars` (a substring) begins."""
        t = self.texts[k]
        return t.index(word_chars) / len(t)

    @property
    def n(self):
        return self.f1 - self.f0 + 1

    @property
    def dur(self):
        return self.n / FPS


def timed_beats():
    out, f0 = [], 1
    for name in BEATS:
        wav = os.path.join(AUDIO, f"{name}.wav")
        secs = wav_seconds(wav)
        n = max(MIN_CLIP, math.ceil((LEAD + secs + TAIL) * FPS))
        out.append(Beat(name, f0, f0 + n - 1, wav, secs))
        f0 += n
    return out


# ------------------------------------------------------------------ camera
def aim(pos, bearing, pitch):
    """Unit direction from compass bearing (degrees WEST of north) and pitch (negative = down)."""
    br, pr = math.radians(bearing), math.radians(pitch)
    return Vector((-math.sin(br) * math.cos(pr), math.cos(br) * math.cos(pr), math.sin(pr)))


def to_dir(pos, look):
    """A key's look may be a point (Vector) or an already-unit direction tagged as ('d', Vector)."""
    if isinstance(look, tuple) and look and look[0] == "d":
        return look[1].normalized()
    return (look - pos).normalized()


def hermite(keys_t, keys_v, t):
    n = len(keys_t)
    if t <= keys_t[0]:
        return keys_v[0].copy() if hasattr(keys_v[0], "copy") else keys_v[0]
    if t >= keys_t[-1]:
        return keys_v[-1].copy() if hasattr(keys_v[-1], "copy") else keys_v[-1]
    for i in range(n - 1):
        if keys_t[i] <= t <= keys_t[i + 1]:
            break
    ta, tb = keys_t[i], keys_t[i + 1]
    h = tb - ta
    u = (t - ta) / h

    def tang(j):
        if j == 0:
            return (keys_v[1] - keys_v[0]) / (keys_t[1] - keys_t[0])
        if j == n - 1:
            return (keys_v[-1] - keys_v[-2]) / (keys_t[-1] - keys_t[-2])
        return (keys_v[j + 1] - keys_v[j - 1]) / (keys_t[j + 1] - keys_t[j - 1])
    pa, pb = keys_v[i], keys_v[i + 1]
    ma, mb_ = tang(i) * h, tang(i + 1) * h
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1
    h10 = u ** 3 - 2 * u ** 2 + u
    h01 = -2 * u ** 3 + 3 * u ** 2
    h11 = u ** 3 - u ** 2
    return pa * h00 + ma * h10 + pb * h01 + mb_ * h11


def sample_path(keys, n_frames, step=3, clear=115.0):
    """keys [(t seconds from beat start, pos, look-or-dir, lens)] -> [(frame offset, pos, target, lens)] every `step`
    frames. Positions over land are kept `clear` metres above the terrain (smoothed so the path never kinks)."""
    ts = [k[0] for k in keys]
    ps = [k[1] for k in keys]
    ds = [to_dir(k[1], k[2]) for k in keys]
    ls = [k[3] for k in keys]
    frames = list(range(0, n_frames, step))
    if frames[-1] != n_frames - 1:
        frames.append(n_frames - 1)
    pos, dirs, lens = [], [], []
    for f in frames:
        t = f / FPS
        pos.append(hermite(ts, ps, t))
        d = hermite(ts, ds, t)
        dirs.append(d.normalized())
        lens.append(float(hermite(ts, [Vector((l, 0, 0)) for l in ls], t).x))
    # ground clearance
    lifted = []
    for p in pos:
        h = nw.height(p.x, p.y)
        z = p.z
        if h > 5.0:
            z = max(z, h + (clear(p.x, p.y) if callable(clear) else clear))
        else:
            z = max(z, 6.0)
        lifted.append(z)
    sm_z = lifted[:]
    for _ in range(4):
        sm_z = [lifted[0]] + [0.25 * sm_z[i - 1] + 0.5 * sm_z[i] + 0.25 * sm_z[i + 1] for i in range(1, len(sm_z) - 1)] + [lifted[-1]]
    zs = [max(a, b) for a, b in zip(sm_z, lifted)]
    out = []
    for f, p, d, ln, z in zip(frames, pos, dirs, lens, zs):
        q = Vector((p.x, p.y, z))
        out.append((f, q, q + d * 600.0, ln))
    return out


def make_beat_camera(sc, beat, keys, clear=115.0, step=3):
    cd = bpy.data.cameras.new(f"Cam_{beat.name}")
    cd.clip_start, cd.clip_end = 0.5, 150000.0
    cam = bpy.data.objects.new(f"Cam_{beat.name}", cd)
    sc.collection.objects.link(cam)
    tgt = bpy.data.objects.new(f"Cam_{beat.name}_T", None)
    sc.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    samples = sample_path(keys, beat.n, step=step, clear=clear)
    try:
        for f, pos, look_pt, lens in samples:
            gf = beat.f0 + f
            cam.location, tgt.location, cd.lens = pos, look_pt, lens
            cam.keyframe_insert("location", frame=gf)
            tgt.keyframe_insert("location", frame=gf)
            cd.keyframe_insert("lens", frame=gf)
    finally:
        prefs.keyframe_new_interpolation_type = old
    m = sc.timeline_markers.new(beat.name, frame=beat.f0)
    m.camera = cam
    return cam, samples


def cy(x):
    return nw.river_cy(x)


HERO_X0 = 300.0                                   # S17: the hero Mughal boat (south lane), x at the start of the beat
HERO_LANE = -72.0
HERO_V = 11.0


def hero_xy(t):
    x = HERO_X0 + HERO_V * t
    return x, nw.river_cy(x) + HERO_LANE * 0.92


def camera_plan(B):
    """All camera keys, by beat: [(t seconds from the beat's first frame, position, look point or ('d', direction), lens mm)]."""
    P = {}
    # ---------------- S05: descend between the gate hills (a), then fly low downstream into the rain (b)
    b = B["S05"]
    th = (b.f_half - b.f0) / FPS
    te = (b.f1 - b.f0) / FPS
    P["S05"] = [
        (0.0, Vector((1020.0, cy(1020.0) + 90.0, 520.0)), Vector((-150.0, cy(-150.0), 150.0)), 28),
        (th * 0.5, Vector((860.0, cy(860.0) + 50.0, 360.0)), Vector((-300.0, cy(-300.0), 140.0)), 28),
        (th, Vector((700.0, cy(700.0) + 20.0, 150.0)), Vector((-400.0, cy(-400.0), 110.0)), 26),
        (th + (te - th) * 0.5, Vector((300.0, cy(300.0), 52.0)), Vector((-700.0, cy(-700.0), 130.0)), 24),
        (te, Vector((-150.0, cy(-150.0), 42.0)), Vector((-1500.0, cy(-1500.0) - 20.0, 150.0)), 24),
    ]
    # ---------------- S12: climb with the soldiers, then rise to the banner and turn west
    b = B["S12"]
    th = (b.f_half - b.f0) / FPS
    te = (b.f1 - b.f0) / FPS
    c = bb.centre()
    zt = c.z

    def L(r, s, z):
        p = bb.lf(r, s)
        return Vector((p.x, p.y, z))
    banner = Vector((c.x, c.y, zt + 44.0))
    P["S12"] = [
        (0.0, L(330.0, -130.0, zt - 30.0), L(105.0, 0.0, zt - 62.0), 24),
        (th * 0.5, L(300.0, -105.0, zt - 14.0), L(98.0, 5.0, zt - 44.0), 24),
        (th, L(262.0, -80.0, zt + 8.0), L(78.0, 5.0, zt - 20.0), 24),
        (th + 2.2, L(205.0, -35.0, zt + 12.0), banner, 24),
        (te - 3.2, L(180.0, -15.0, zt + 38.0), banner, 24),
        (te - 1.7, L(176.0, -12.0, zt + 95.0), ("d", aim(c, 14.0, -10.0)), 24),
        (te, L(172.0, -10.0, zt + 120.0), ("d", aim(c, 66.0, -9.0)), 24),
    ]
    # ---------------- S16: high glide over the hills, down to the rampart in the pass
    b = B["S16"]
    th = (b.f_half - b.f0) / FPS
    te = (b.f1 - b.f0) / FPS
    wx = bb.VAL_XC
    wy = bb.bank_y(wx) - 175.0
    def wall_cam(x, back, up, look_x, look_up):
        px, py, nm = bb.wall_at(x)
        qx, qy, _ = bb.wall_at(look_x)
        return (Vector((px + nm.x * back, py + nm.y * back, up)), Vector((qx, qy, look_up)))
    c1, l1 = wall_cam(-1030.0, 78.0, 62.0, -1110.0, 14.0)
    c2, l2 = wall_cam(-1130.0, 62.0, 42.0, -1200.0, 14.0)
    P["S16"] = [
        (0.0, Vector((2300.0, cy(2300.0) - 90.0, 1350.0)), Vector((-600.0, cy(-600.0), 120.0)), 26),
        (th * 0.5, Vector((900.0, 80.0, 900.0)), Vector((-500.0, -700.0, 80.0)), 26),
        (th * 0.78, Vector((-60.0, 20.0, 700.0)), Vector((-700.0, -800.0, 60.0)), 26),
        (th, Vector((-700.0, -480.0, 330.0)), Vector((wx, wy, 40.0)), 27),
        (th + 2.4, c1, l1, 28),
        (te, c2, l2, 28),
    ]
    # ---------------- S17: down onto the massed fleet (a), low across the river to the hero boat and the Ahom boats (b)
    b = B["S17"]
    th = (b.f_half - b.f0) / FPS
    te = (b.f1 - b.f0) / FPS
    h0, h1, h2, h3, h4 = (hero_xy(t) for t in (th, th + 3.9, th + 6.3, th + 9.7, te))
    P["S17"] = [
        (0.0, Vector((1180.0, cy(1180.0) + 100.0, 580.0)), Vector((-200.0, cy(-200.0), 200.0)), 28),
        (th * 0.55, Vector((820.0, cy(820.0) - 60.0, 300.0)), Vector((200.0, cy(200.0) - 20.0, 40.0)), 27),
        (th, Vector((h0[0] - 10.0, h0[1] - 180.0, 52.0)), Vector((h0[0] + 90.0, h0[1] + 40.0, 26.0)), 24),
        (th + 3.9, Vector((h1[0] + 10.0, h1[1] - 180.0, 46.0)), Vector((h1[0] + 110.0, h1[1] + 50.0, 24.0)), 24),
        (th + 6.3, Vector((h2[0] - 25.0, h2[1] - 140.0, 32.0)), Vector((h2[0] + 10.0, h2[1] + 0.0, 20.0)), 28),
        (th + 9.7, Vector((h3[0] + 60.0, h3[1] - 170.0, 34.0)), Vector((h3[0] + 250.0, h3[1] + 100.0, 22.0)), 30),
        (te, Vector((h4[0] + 100.0, h4[1] - 170.0, 36.0)), Vector((h4[0] + 360.0, h4[1] + 110.0, 22.0)), 32),
    ]
    return P


# ------------------------------------------------------------------ lighting per beat
def key_grade(frame, mode):
    """Key the compositor grade (saturation / contrast from saraighat_look.LOOKS) so a night beat takes the night values."""
    L = look.LOOKS[mode]
    ng = bpy.data.node_groups.get("SaraighatGrade")
    if ng is None:
        return
    try:
        for n in ng.nodes:
            if n.bl_idname == "CompositorNodeHueSat":
                s = next(i for i in n.inputs if i.name == "Saturation")
                s.default_value = L["sat"]
                s.keyframe_insert("default_value", frame=frame)
            elif n.bl_idname == "CompositorNodeBrightContrast":
                s = next(i for i in n.inputs if i.name == "Contrast")
                s.default_value = L["contrast"]
                s.keyframe_insert("default_value", frame=frame)
    except Exception as e:                                          # noqa: BLE001
        print("GRADE key failed:", e)


def tuned(L, rough, spec):
    """A lighting state with calmer water (matte, no sun glare), like the Flow river."""
    L = dict(L)
    L["water_rough"], L["water_spec"] = rough, spec
    return L


def key_lighting(B, T12):
    day = tuned(nw.full_state("day"), 0.8, 0.04)
    rain = nw.full_state("rain")
    b = B["S05"]
    f_s3 = b.frame(2, 0.0)
    f_s3e = b.frame(2, 1.0)
    f_s4 = b.frame(3, 0.0)
    states = [
        (b.f0, day, "outdoor"), (f_s3, day, "outdoor"),
        (f_s3e, nw.full_state("rain", mix=0.4, base=day), "outdoor"),
        (f_s4, nw.full_state("rain", mix=0.4, base=day), "outdoor"),
        (b.f1, rain, "rain"),
    ]
    b = B["S12"]
    night, dawn = nw.full_state("night"), tuned(nw.full_state("dawn"), 0.75, 0.06)
    states += [(b.f0, night, "night"), (T12.f_swap, night, "night"), (T12.f_dawn_end, dawn, "outdoor"), (b.f1, dawn, "outdoor")]
    b = B["S16"]
    states += [(b.f0, day, "outdoor"), (b.f1, day, "outdoor")]
    b = B["S17"]
    states += [(b.f0, day, "outdoor"), (b.f1, day, "outdoor")]
    for f, L, gm in states:
        nw.apply_state(L, frame=f)
        key_grade(f, gm)


# ------------------------------------------------------------------ main
def pick_frames(B, fr=(0.2, 0.72)):
    """Two stills per clip half (a / b), at the given fractions of the half."""
    out, names = [], {}
    for b in B.values():
        a0, a1 = b.f0, b.f_half - 1
        b0, b1 = b.f_half, b.f1
        for tag, (x0, x1) in (("a", (a0, a1)), ("b", (b0, b1))):
            for q in fr:
                f = x0 + int((x1 - x0) * q)
                out.append(f)
                names[f] = b.name + tag
    return out, names


def site_clear(x, y):
    """Clearance over the cleared rampart site is lower (no forest there)."""
    tb = bb.bank_y(x) - y
    return 38.0 if (-1410.0 < x < -905.0 and 90.0 < tb < 340.0) else 115.0


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = args[args.index("stills") + 1].split(",")
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1920x1080").split("x"))
    samples = int(opts.get("samples", 16 if stills else 32))

    beats = timed_beats()
    B = {b.name: b for b in beats}
    end = beats[-1].f1
    bb.install_patches()
    P = camera_plan(B)
    T12 = SimpleNamespace(f0=B["S12"].f0, f1=B["S12"].f1, f_half=B["S12"].f_half,
                          f_swap=B["S12"].frame(1, 0.0), f_dawn_end=B["S12"].frame(2, 0.0) + 6)
    print("BEATS", [(b.name, b.f0, b.f1, b.f_half, round(b.secs, 2)) for b in beats])
    for b in beats:
        print(b.name, "starts", [round(LEAD + s, 2) for s in b.starts], "half", round(LEAD + b.half_t, 2))

    # cloud keep-out lines from the camera plans of the high views
    clear = []
    for nm in ("S05", "S16", "S17"):
        ks = P[nm]
        for (t0, p0, l0, _), (t1, p1, l1, _) in zip(ks, ks[1:]):
            lp0 = l0 if not isinstance(l0, tuple) else p0 + l0[1] * 600
            clear += [(tuple(p0), tuple(lp0)), (tuple(p0), tuple(p1))]
    t0 = time.time()
    info = nw.build("day", frames=end, samples=samples, res=(w, h), clear_lines=clear)
    sc = bpy.context.scene
    try:
        sc.eevee.shadow_pool_size = "2048"
    except Exception as e:                                          # noqa: BLE001
        print("shadow pool:", e)
    n_c, n_d = bb.restyle_bluff_terrain()
    bb.restyle_huts()
    bb.calm_river()
    t_set = time.time() - t0
    rng = random.Random(41)

    coll_s12 = kit.new_collection("S12_all")
    coll_s12n = kit.new_collection("S12_night")
    coll_s12d = kit.new_collection("S12_dawn")
    coll_green = kit.new_collection("S12_green")
    coll_red = kit.new_collection("S12_red")
    coll_mist = kit.new_collection("S12_mist")
    coll_stars = kit.new_collection("S12_sky")
    coll_s16 = kit.new_collection("S16_site")
    coll_s17 = kit.new_collection("S17_fleet")
    coll_sky = kit.new_collection("SkyExtra")

    # ---- sky wisps for the high views (S05a / S17a start views)
    wisps = [(900, cy(900) - 300, 300, 1.0), (640, cy(640) + 260, 230, 0.9), (1100, cy(1100) + 190, 430, 1.1)]
    bb.build_sky_extras(coll_sky, rng, wisps)

    s12 = bb.build_s12(coll_s12, coll_s12n, coll_s12d, coll_green, coll_red, info, T12, rng)
    d12 = aim_vec_from_camera(P["S12"][0], 26.0, 12.0)
    moon, stars = bb.build_moon_stars(coll_stars, rng, d12)
    bb.build_mist(coll_mist, rng, end)

    b16 = B["S16"]
    T16 = SimpleNamespace(f0=b16.f0, f1=b16.f1, f_b=b16.f_half, f_grow0=b16.frame(4, 0.45))
    s16 = bb.build_s16(coll_s16, info, T16, rng, None)
    bb.restyle_earth()

    b17 = B["S17"]
    T17 = SimpleNamespace(f0=b17.f0, f1=b17.f1, f_b=b17.f_half, f_guns=b17.frame(2, b17.sub(2, "sixteen")),
                          f_fast=b17.frame(3, b17.sub(3, "small")), hero=(HERO_X0, HERO_LANE, HERO_V))
    s17 = bb.build_s17(coll_s17, info, T17, rng)

    t_all = time.time() - t0
    print("BUILD seconds: set", round(t_set, 1), " + beats", round(t_all - t_set, 1), "terrain restyle", n_c, n_d)

    # ---- visibility per beat
    r12 = [(B["S12"].f0, B["S12"].f1)]
    cx_, cy_ = nw.peak_centre("itakhuli")
    for o in bpy.data.objects:                                       # instances do not inherit the source's no-shadow flag
        if o.name.startswith(("Puff", "SkyWisp", "Wisp")):
            o.visible_shadow = False
    near = [o for o in bpy.data.objects if o.name.startswith("Puff") and math.hypot(o.location.x - cx_, o.location.y - cy_) < 560.0]
    bb.key_vis(near, [(1, B["S12"].f0 - 1), (B["S12"].f1 + 1, end)])
    bb.key_vis([o for r_, _ in s17["ahom"] for o in [r_] + list(r_.children_recursive)], [(b17.f_half, b17.f1)])
    for root, samples, lane, rank, keep in s17["fleet"]:                # only the hero and the boats well behind it stay for S17b
        if not keep:
            bb.key_vis([root] + list(root.children_recursive), [(b17.f0, b17.f_half - 1)])
    bb.key_vis(coll_s12, r12)
    bb.key_vis(coll_s12n, [(B["S12"].f0, B["S12"].f_half - 1)])
    bb.key_vis(coll_s12d, [(B["S12"].f_half, B["S12"].f1)])
    bb.key_vis(coll_green, [(B["S12"].f0, T12.f_swap)])
    bb.key_vis(coll_red, [(T12.f_swap + 1, B["S12"].f1)])
    bb.key_vis(coll_mist, [(T12.f_swap + 6, B["S12"].f1)])
    bb.key_vis(coll_stars, [(B["S12"].f0, T12.f_dawn_end - 8)])
    bb.key_vis(coll_s16, [(b16.f0, b16.f1)])
    bb.key_vis(coll_s17, [(b17.f0, b17.f1)])
    wet = [bpy.data.objects[n] for n in ("RainStreaks", "RainCurtain") if n in bpy.data.objects]
    s05 = B["S05"]
    bb.key_vis(wet, [(s05.frame(2, 0.0), s05.f1)])
    if opts.get("light"):                                   # debug: one fixed lighting state, no per-beat keys
        nw.apply_state(nw.full_state(opts["light"]))
        look.apply(sc, {"night": "night", "rain": "rain"}.get(opts["light"], "outdoor"))
    else:
        key_lighting(B, T12)

    cams = {}
    for beat in beats:
        cl = {"S12": 62.0, "S16": site_clear}.get(beat.name, 115.0)
        cams[beat.name] = make_beat_camera(sc, beat, P[beat.name], clear=cl)
    sc.camera = cams["S05"][0]
    dbg = None
    if opts.get("dbgcam"):                                  # debug: x,y,z;tx,ty,tz;lens
        a_, b_, c_ = opts["dbgcam"].split(";")
        pos, tg = Vector([float(v) for v in a_.split(",")]), Vector([float(v) for v in b_.split(",")])
        cd = bpy.data.cameras.new("Dbg")
        cd.lens, cd.clip_start, cd.clip_end = float(c_), 0.5, 150000.0
        dbg = bpy.data.objects.new("Dbg", cd)
        sc.collection.objects.link(dbg)
        dbg.location = pos
        dbg.rotation_euler = (tg - pos).to_track_quat("-Z", "Y").to_euler()
        for m_ in list(sc.timeline_markers):
            sc.timeline_markers.remove(m_)
    sc.frame_start, sc.frame_end = 1, end
    report_clearance(beats, cams)
    bpy.context.view_layer.update()
    os.makedirs(OUT, exist_ok=True)

    if stills:
        frames = []
        for s_ in stills:
            if s_ == "auto":
                pf, names = pick_frames(B)
                frames += pf
                with open(os.path.join(OUT, "nf_picks.json"), "w") as fh:
                    json.dump({str(k): v for k, v in names.items()}, fh)
            elif s_.startswith("b") and s_[1:].isdigit():
                pass
            else:
                frames.append(int(s_))
        sc.render.image_settings.file_format = "PNG"
        for f in frames:
            beat = next(b for b in beats if b.f0 <= f <= b.f1)
            sc.camera = dbg if dbg else cams[beat.name][0]
            sc.frame_set(f)
            if opts.get("probe"):
                sb_ = bpy.data.materials["Sea"].node_tree.nodes["Principled BSDF"]
                print("PROBE", f, "rough", round(sb_.inputs["Roughness"].default_value, 3), "spec", round(sb_.inputs["Specular IOR Level"].default_value, 3),
                      "sun", round(bpy.data.objects["Sun"].data.energy, 2), "exp", round(sc.view_settings.exposure, 2))
            sc.render.filepath = os.path.join(OUT, f"nf_f{f:04d}.png")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, beat.name, round(time.time() - t1, 1), "s")
        return

    sc.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "narrows_film.blend"), compress=True)
    write_timing(beats)
    print("narrows film built:", end, "frames", len(bpy.data.objects), "objects")


def aim_vec_from_camera(key, yaw_left, elev):
    """Unit vector from the scene toward a sky point `yaw_left` degrees left of a camera key's view direction, `elev` up."""
    t, pos, look_pt, lens = key
    d = to_dir(pos, look_pt)
    ang = math.atan2(d.y, d.x) + math.radians(yaw_left)
    e = math.radians(elev)
    return Vector((math.cos(ang) * math.cos(e), math.sin(ang) * math.cos(e), math.sin(e)))


def report_clearance(beats, cams):
    sc = bpy.context.scene
    for beat in beats:
        worst = []
        for f in range(beat.f0, beat.f1 + 1, 6):
            sc.frame_set(f)
            cam = cams[beat.name][0]
            x, y, z = cam.location
            worst.append((round(z - max(nw.height(x, y), 0.0)), f, round(x), round(y), round(z)))
        worst.sort()
        print("CAMERA", beat.name, "lowest clearance above ground (m, frame, x, y, z):", worst[:3])
    sc.frame_set(1)


def write_timing(beats):
    clips = []
    for b in beats:
        clips.append(dict(clip=b.name, beat=b.name, first=b.f0, last=b.f1, wav=b.wav, seconds=round(b.secs, 2), placeholder=False,
                          halves=dict(a=[b.f0, b.f_half - 1], b=[b.f_half, b.f1])))
    story = {}
    for b in beats:
        for k in range(len(b.starts)):
            story[f"{b.name.lower()}_s{k + 1}"] = round((b.f0 - 1) / FPS + LEAD + b.starts[k], 2)
        story[f"{b.name.lower()}_half"] = round((b.f_half - 1) / FPS, 2)
    with open(os.path.join(OUT, "timing_narrows.json"), "w") as fh:
        json.dump({"fps": FPS, "lead": LEAD, "story_seconds": story, "clips": clips}, fh, indent=1)


main()
