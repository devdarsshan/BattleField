"""Saraighat v2: Raja Ram Singh's Mughal camp (S13) and his tent at dusk (S14), plus the helpers the camp and plain
film scripts share (terrain, trees, sky and sun, cameras with depth of field, audio timing).

Everything is built at HUMAN scale (a man is 1.8 m): tents 5 m wide, trees 8-14 m, hills 40-100 m high. Surroundings stay
simple: one heightfield (flat khaki-straw camp ground with soft patches and dirt tracks, big faceted forest hills on the
horizon), a few tree clumps, tents in rows, horse lines. All the detail goes into the people.

  build_camp(coll, F)       -> info   the camp at the origin (S13)
  build_tent(coll, F)       -> info   Ram Singh's tent and the dusk view from its door at x = TX (S14)
  terrain, scatter, make_cam, set_dof, timing helpers ...  (shared with v2_plain_world.py)
"""
import math
import os
import random
import sys
import wave

import bpy
import numpy as np
from mathutils import Matrix, Vector

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import saraighat_kit as sk                       # noqa: E402
import colachel_kit as kit                       # noqa: E402
import colachel_world as cw                      # noqa: E402
import saraighat_look as look                    # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz    # noqa: E402

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")
TX = 3000.0                                       # the tent set stands here (far from the camp)

# ------------------------------------------------------------------ palette
V2_COLOURS = {
    "cg_straw":   (0.72, 0.66, 0.42),      # camp ground: khaki straw (saffron, green and white all stand out on it)
    "cg_straw2":  (0.66, 0.62, 0.38),
    "cg_green":   (0.58, 0.62, 0.34),
    "cg_dirt":    (0.64, 0.49, 0.31),
    "cg_dirt_dk": (0.55, 0.41, 0.26),
    "hill_a":     (0.40, 0.50, 0.20),      # forest hills: near, mid, far (aerial perspective in the material)
    "hill_b":     (0.34, 0.45, 0.19),
    "hill_c":     (0.48, 0.58, 0.28),
    "hill_mid":   (0.54, 0.64, 0.44),
    "hill_far":   (0.60, 0.71, 0.62),
    "hill_far2":  (0.66, 0.77, 0.74),
    "tent_white": (0.92, 0.89, 0.80),
    "tent_white2": (0.84, 0.80, 0.70),
    "tent_green": (0.12, 0.40, 0.18),
    "tent_green2": (0.09, 0.32, 0.14),
    "horse_black": (0.17, 0.13, 0.12),
    "horse_chest": (0.55, 0.30, 0.15),
    "horse_grey":  (0.62, 0.60, 0.58),
    "smoke_lt":   (0.78, 0.78, 0.80),
    "fire_rock":  (0.52, 0.50, 0.47),
    "ember":      (1.0, 0.55, 0.12),
    "rain_streak": (0.78, 0.86, 0.95),
    "dust":       (0.80, 0.68, 0.46),
    "dusk_ground": (0.30, 0.33, 0.30),
    "dusk_grass":  (0.30, 0.38, 0.28),
    "dusk_hill_a": (0.20, 0.28, 0.30),
    "dusk_hill_b": (0.26, 0.35, 0.40),
    "dusk_hill_c": (0.34, 0.43, 0.52),
    "dusk_far":    (0.48, 0.55, 0.68),
    "tent_in":    (0.34, 0.28, 0.21),      # tent canvas seen from inside
    "tent_in_dk": (0.24, 0.20, 0.16),
    "tent_floor": (0.26, 0.21, 0.17),
    "wood_tent":  (0.42, 0.27, 0.16),
    "wood_tent_dk": (0.30, 0.19, 0.12),
    "chest":      (0.30, 0.20, 0.13),
    "bedroll":    (0.64, 0.30, 0.18),
    "paper":      (0.92, 0.86, 0.70),
}


def register_colours():
    sk.register_palette()
    sk.register_court_palette()
    import assam_flora as fl
    fl.register_palette()
    for k, v in V2_COLOURS.items():
        kit.PALETTE.setdefault(k, v)


# ------------------------------------------------------------------ audio timing (shared by every v2 film script)
def wav_seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def pauses(path, min_len=0.2):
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


def longest_pauses(path, n):
    """The n longest internal pauses in time order (= sentence breaks)."""
    p = pauses(path)
    return sorted(sorted(p, key=lambda q: q[0] - q[1])[:n])


def timed_clips(beats):
    out, f0 = [], 1
    for beat in beats:
        wav = os.path.join(AUDIO, f"{beat}.wav")
        secs = wav_seconds(wav)
        n = max(MIN_CLIP, math.ceil((LEAD + secs + TAIL) * FPS))
        out.append((beat, f0, f0 + n - 1, wav, secs))
        f0 += n
    return out


def fr(t):
    return 1 + int(round(t * FPS))


# ------------------------------------------------------------------ keyframe helpers
def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


def set_interp(idb, kind="LINEAR", frames=None):
    for fc in fcurves(idb):
        for kp in fc.keyframe_points:
            if frames is None or round(kp.co[0]) in frames:
                kp.interpolation = kind


def cycle(idb, data_path=None):
    """Make every F-curve of the object repeat forever (loops of bobbing, flicker, sway)."""
    for fc in fcurves(idb):
        if data_path is None or fc.data_path == data_path:
            fc.modifiers.new("CYCLES")


# ------------------------------------------------------------------ noise and terrain
def fbm(X, Y, seed=0, octaves=4, base=60.0):
    """Smooth value noise in [-1, 1] from sums of random-direction sines (cheap, deterministic, numpy)."""
    rng = np.random.RandomState(seed)
    tot, amp, norm = np.zeros_like(X, dtype=float), 1.0, 0.0
    for o in range(octaves):
        for k in range(3):
            th, ph = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
            f = (1.0 / base) * (2.1 ** o) * math.tau * rng.uniform(0.8, 1.25)
            tot += amp * np.sin(f * (X * math.cos(th) + Y * math.sin(th)) + ph)
            norm += amp
        amp *= 0.5
    return tot / norm * 1.6


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def axis(cx, near_half, far_half, step_near=2.5, growth=1.09):
    pts, s, p = [0.0], step_near, 0.0
    while p < far_half:
        p += s
        pts.append(p)
        if p > near_half:
            s *= growth
    pts = np.array(pts)
    return np.concatenate([cx - pts[:0:-1], cx + pts])


def make_terrain(coll, name, xs, ys, hfn, cfn, mats, seed=1, jitter=0.35):
    """Faceted heightfield mesh over the grid lines xs, ys: z = hfn(X, Y), material = mats[cfn(cx, cy, cz, nz)] per face.
    The grid is jittered a little and split on alternating diagonals so the facets look hand-made."""
    rng = np.random.RandomState(seed)
    X, Y = np.meshgrid(xs, ys)
    dx = np.diff(xs).min() * jitter
    dy = np.diff(ys).min() * jitter
    Xj = X + rng.uniform(-1, 1, X.shape) * np.minimum(dx, np.gradient(X, axis=1) * 0.25)
    Yj = Y + rng.uniform(-1, 1, Y.shape) * np.minimum(dy, np.gradient(Y, axis=0) * 0.25)
    Z = hfn(Xj, Yj)
    ny, nx = X.shape
    verts = np.stack([Xj, Yj, Z], -1).reshape(-1, 3)
    idx = np.arange(nx * ny).reshape(ny, nx)
    a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
    ii, jj = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1))
    chk = ((ii + jj) % 2 == 0)
    t1 = np.where(chk[..., None], np.stack([a, b, c], -1), np.stack([a, b, d], -1))
    t2 = np.where(chk[..., None], np.stack([a, c, d], -1), np.stack([b, c, d], -1))
    tris = np.concatenate([t1.reshape(-1, 3), t2.reshape(-1, 3)])
    P = verts[tris]
    cen = P.mean(1)
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    mi = np.asarray(cfn(cen[:, 0], cen[:, 1], cen[:, 2], n[:, 2]), dtype=np.int32)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], tris.tolist())
    me.update()
    for m in mats:
        me.materials.append(kit.mat(m))
    me.polygons.foreach_set("material_index", mi)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


# ------------------------------------------------------------------ trees
def make_tree_v(name, coll, seed=0, h=9.0, pal=None):
    """Human-scale broadleaf: short trunk, 3-5 faceted blobs, darker low and lighter on top. Origin on the ground."""
    rng = random.Random(seed)
    mb = MB()
    pal = pal or (("leaf_a", "leaf_b"), ("leaf_c", "leaf_a"), ("leaf_a", "leaf_d"), ("leaf_b", "leaf_d"))[seed % 4]
    mb.seg((0, 0, -0.3), (0, 0, h * 0.55), h * 0.035, h * 0.022, "bark", sides=5)
    spec = [(Vector((0, 0, h * 0.72)), h * 0.30, pal[0])]
    a = rng.uniform(0, 6)
    for k in range(3):
        a += math.tau / 3 + rng.uniform(-0.4, 0.4)
        off = Vector((math.cos(a), math.sin(a), 0)) * h * rng.uniform(0.14, 0.2)
        spec.append((off + Vector((0, 0, h * rng.uniform(0.55, 0.72))), h * rng.uniform(0.2, 0.26),
                     pal[0] if rng.random() < 0.55 else pal[1]))
    spec.append((Vector((0, 0, h * 0.92)), h * 0.19, pal[1]))
    for c, r, m in spec:
        mb.ico(T(c) @ S(1, 1, 0.84) @ Rz(rng.uniform(0, 3)), m, r=r, sub=1, jitter=0.14, rng=rng)
    return mb.obj(name, coll)


def make_rock_v(name, coll, seed=0, size=1.0):
    rng = random.Random(seed)
    mb = MB()
    mb.ico(T(0, 0, size * 0.25) @ S(1.0, 0.8, 0.55), "fire_rock", r=size, sub=1, jitter=0.2, rng=rng)
    return mb.obj(name, coll)


def tree_library(coll, n=6, h=9.0):
    lib = []
    for i in range(n):
        ob = make_tree_v(f"LibTree{i}", coll, seed=i, h=h * (0.85 + 0.06 * i))
        kit.hide_source(ob)
        lib.append(ob)
    return lib


def scatter_clumps(coll, lib, hfn, centres, rng, per=(6, 14), spacing=(5.5, 9.0), radius=(14, 28), scale=(1.0, 1.4),
                   prefix="Tree", exclude=None):
    """Tree clumps: each centre gets 6-14 trees spread over a radius. exclude(x, y) -> True skips a spot."""
    out = []
    for ci, (cx, cy) in enumerate(centres):
        n = rng.randint(*per)
        r0 = rng.uniform(*radius)
        placed = []
        tries = 0
        while len(placed) < n and tries < n * 12:
            tries += 1
            a, r = rng.uniform(0, math.tau), r0 * math.sqrt(rng.random())
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
            if exclude and exclude(x, y):
                continue
            if any((x - px) ** 2 + (y - py) ** 2 < spacing[0] ** 2 for px, py in placed):
                continue
            placed.append((x, y))
            z = float(hfn(np.array([x]), np.array([y]))[0])
            sc = rng.uniform(*scale)
            ob = kit.instance(rng.choice(lib), f"{prefix}{ci}_{len(placed)}", coll, (x, y, z - 0.1),
                              rot_z=rng.uniform(0, 6.28), scale=sc)
            out.append(ob)
    return out


# ------------------------------------------------------------------ sky, sun, cameras
def setup_sky_and_sun(rig_c, sun_dir=(0.55, 0.62, -0.5), energy=7.0):
    """The film's sky (colachel_world.setup_world with the clear Saraighat ramp) and one warm soft sun. No haze volume."""
    cw.setup_world()
    sun = cw.add_sun(rig_c, direction=sun_dir, energy=energy, color=(1.0, 0.82, 0.58), angle=6.0)
    w = bpy.context.scene.world.node_tree
    ramp = next(n for n in w.nodes if n.bl_idname == "ShaderNodeValToRGB").color_ramp
    ramp.elements[0].color = (*kit.srgb_to_linear((0.97, 0.94, 0.88)), 1)
    ramp.elements[1].color = (*kit.srgb_to_linear(look.SKY_DAY), 1)
    ramp.elements[2].color = (*kit.srgb_to_linear((0.60, 0.77, 0.96)), 1)
    return sun


def set_dof(cam, target, fstop):
    look.dof(cam, target=target, fstop=fstop)


def make_cam(sc, name, keys, lens=35.0, fstop=2.8, linear=True, sensor=36.0):
    """One camera for one shot. keys = [(frame, cam_pos, look_at_pos)] (optionally a 4th item: lens mm). The camera follows a
    keyed target empty (TRACK_TO) and focuses on it, so depth of field always sits on the subject."""
    cd = bpy.data.cameras.new(name)
    cd.clip_start, cd.clip_end = 0.1, 4000.0
    cd.sensor_width = sensor
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_T", None)
    tgt.empty_display_size = 0.3
    sc.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    foc = None
    for k in keys:
        f, pos, at = k[0], k[1], k[2]
        cam.location, tgt.location = pos, at
        cd.lens = k[3] if len(k) > 3 and k[3] else lens
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
        cd.keyframe_insert("lens", frame=f)
        if len(k) > 4 and k[4] is not None:                      # a separate focus point (else focus on the look-at point)
            if foc is None:
                foc = bpy.data.objects.new(name + "_F", None)
                foc.empty_display_size = 0.2
                sc.collection.objects.link(foc)
            foc.location = k[4]
            foc.keyframe_insert("location", frame=f)
    objs = (cam, tgt, cd) + ((foc,) if foc else ())
    if linear:
        for o in objs:
            set_interp(o, "LINEAR")
    else:
        for o in objs:
            set_interp(o, "BEZIER")
    set_dof(cam, foc or tgt, fstop)
    return cam, tgt


def add_cut(sc, name, frame, cam):
    m = sc.timeline_markers.new(name, frame=frame)
    m.camera = cam
    return m


# ------------------------------------------------------------------ movement helpers
def ease(t):
    return t * t * (3 - 2 * t)


def path_point(pts, s):
    """Point at distance s along a polyline, and its direction."""
    for a, b in zip(pts, pts[1:]):
        L = (b - a).length
        if s <= L or b is pts[-1]:
            u = min(1.0, s / L) if L else 0.0
            return a.lerp(b, u), (b - a).normalized()
        s -= L
    return pts[-1], (pts[-1] - pts[-2]).normalized()


def path_len(pts):
    return sum((b - a).length for a, b in zip(pts, pts[1:]))


def key_ride(ob, pts, f0, f1, ground, speed=None, bob=0.04, bob_hz=1.9, pitch=0.02, roll=0.012, step=2, face_off=0.0,
             ease_ends=False, phase=0.0):
    """Move a (mounted) figure along a polyline, facing along it, with a walking/trotting rock: a bob, a pitch and a roll
    (the horse is one mesh, so the gait is suggested by the body motion). Constant speed over f0..f1 unless speed is given.
    Heading is smoothed so turns are gentle. Models face +Y at rest."""
    pts = [Vector(p) for p in pts]
    total = path_len(pts)
    prev_h = None
    for f in range(f0, f1 + step, step):
        f = min(f, f1)
        u = (f - f0) / max(1, f1 - f0)
        if ease_ends:
            u = ease(u)
        s = u * total if speed is None else min(total, (f - f0) / FPS * speed)
        p, d = path_point(pts, s)
        h = math.atan2(d.y, d.x) - math.pi / 2 + face_off
        if prev_h is not None:
            while h - prev_h > math.pi:
                h -= math.tau
            while h - prev_h < -math.pi:
                h += math.tau
            h = prev_h + (h - prev_h) * 0.35
        prev_h = h
        t = (f - f0) / FPS
        ph = math.tau * bob_hz * t + phase
        ob.location = (p.x, p.y, ground(p.x, p.y) + bob * abs(math.sin(ph)))
        ob.rotation_euler = (pitch * math.sin(ph * 2), roll * math.sin(ph), h)
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)
        if f >= f1:
            break
    set_interp(ob, "LINEAR")


def key_sway(ob, f0, f1, rng, amp=0.03, every=(36, 70)):
    """Slow idle sway of a standing figure (instances need this so a crowd never looks frozen)."""
    f = f0 + rng.randint(0, 25)
    base = ob.rotation_euler.copy()
    ob.keyframe_insert("rotation_euler", frame=f0)
    while f <= f1:
        ob.rotation_euler = (base.x + rng.uniform(-amt(amp), amt(amp)), base.y + rng.uniform(-amt(amp), amt(amp)),
                             base.z + rng.uniform(-2 * amt(amp), 2 * amt(amp)))
        ob.keyframe_insert("rotation_euler", frame=f)
        f += rng.randint(*every)
    ob.rotation_euler = base


def amt(a):
    return a


def make_dust(name, coll, seed=0):
    """One faceted dust puff (radius 1, semi-transparent tan)."""
    rng = random.Random(seed)
    mb = MB()
    mb.ico(S(1.0, 1.0, 0.7) @ Rz(rng.uniform(0, 3)), "dust", r=1.0, sub=1, jitter=0.18, rng=rng)
    ob = mb.obj(name, coll)
    import crowd
    m2 = ob.data.materials[0].copy()
    m2.name = 'dust_soft'
    crowd._soft_material(m2)
    ob.data.materials[0] = m2
    ob.visible_shadow = False
    return ob


def key_puff(ob, born, p0, vel, s0, s1, life, end=None):
    """A puff born at `born`: starts small at p0, drifts with vel (m/s), swells to s1 and shrinks away over `life` frames."""
    steps = 6
    ob.scale = (0, 0, 0)
    ob.location = p0
    ob.keyframe_insert("scale", frame=max(1, born - 1))
    ob.keyframe_insert("location", frame=max(1, born - 1))
    for k in range(steps + 1):
        u = k / steps
        f = born + int(u * life)
        s = s0 + (s1 - s0) * math.sqrt(u)
        if u > 0.55:
            s *= max(0.0, 1 - (u - 0.55) / 0.45)
        ob.location = (p0[0] + vel[0] * u * life / FPS, p0[1] + vel[1] * u * life / FPS, p0[2] + vel[2] * u * life / FPS)
        ob.scale = (s, s, s)
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("scale", frame=f)
    set_interp(ob, "LINEAR")


def domes(X, Y, specs):
    """Sum of smooth domed hills: specs = [(cx, cy, radius, height)] (flat-topped bumps, the narrows' olive domes)."""
    h = np.zeros_like(X, dtype=float)
    for cx, cy, R, H in specs:
        h += H * np.exp(-((np.hypot(X - cx, Y - cy) / R) ** 3.2))
    return h


def ring_domes(cx, cy, r0, r1, n, rng, hmin, hmax, rmin, rmax, skip=None):
    out = []
    for i in range(n):
        a = math.tau * (i + rng.uniform(-0.3, 0.3)) / n
        r = rng.uniform(r0, r1)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.85
        if skip and skip(x, y):
            continue
        out.append((x, y, rng.uniform(rmin, rmax), rng.uniform(hmin, hmax)))
    return out


# ================================================================== the camp (S13)
CAMP_C = Vector((0.0, 45.0))


_CAMP_DOMES = None


def camp_height(X, Y):
    """Camp ground: flat with a very gentle roll; big olive domed hills close the horizon."""
    global _CAMP_DOMES
    if _CAMP_DOMES is None:
        rng = random.Random(9)
        _CAMP_DOMES = (ring_domes(CAMP_C.x, CAMP_C.y, 170, 220, 11, rng, 16, 30, 48, 70)
                       + ring_domes(CAMP_C.x, CAMP_C.y, 250, 330, 12, rng, 34, 62, 70, 105)
                       + ring_domes(CAMP_C.x, CAMP_C.y, 420, 560, 10, rng, 40, 70, 100, 140))
    r = np.hypot(X - CAMP_C.x, (Y - CAMP_C.y) * 0.8)
    roll = fbm(X, Y, 3, 3, 90.0) * 0.4 * (0.3 + smooth(30, 90, r))
    return roll + domes(X, Y, _CAMP_DOMES) * smooth(70, 130, r)


def camp_ground(x, y):
    return float(camp_height(np.array([x]), np.array([y]))[0])


ROADS = [((-80, 2), (80, 2)), ((0, -30), (0, 100)), ((-60, 58), (60, 58))]


def _dist_to_roads(X, Y):
    d = np.full_like(X, 1e9)
    for (x0, y0), (x1, y1) in ROADS:
        vx, vy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * vx + (Y - y0) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.minimum(d, np.hypot(X - (x0 + t * vx), Y - (y0 + t * vy)))
    return d


def camp_colour(X, Y, Z, NZ):
    r = np.hypot(X - CAMP_C.x, (Y - CAMP_C.y) * 0.8)
    n1 = fbm(X, Y, 21, 3, 30.0)
    n2 = fbm(X, Y, 22, 2, 14.0)
    ground = np.where(n1 > 0.35, 2, np.where(n2 > 0.1, 1, 0))               # straw, straw2, green patches
    ground = np.where(n1 < -0.55, 2, ground)
    dr = _dist_to_roads(X, Y)
    ground = np.where(dr < 2.6, 3, ground)                                   # dirt tracks
    ground = np.where((dr < 4.0) & (dr >= 2.6) & (n2 > 0.3), 4, ground)
    hill = np.where(Z > 30, 5, 5)                    # near hills: olive, darker, lighter on top
    hill = np.where(r > 210, 8, hill)                                        # mid distance
    hill = np.where(r > 320, 9, hill)                                        # far
    hill = np.where(r > 440, 10, hill)
    return np.where(r < 105, ground, np.where(r < 125, 5, hill))


CAMP_MATS = ["cg_straw", "cg_straw2", "cg_green", "cg_dirt", "cg_dirt_dk", "hill_a", "hill_b", "hill_c", "hill_mid",
             "hill_far", "hill_far2"]


def make_camp_tent(name, coll, w=5.0, l=6.0, wall_h=1.7, ridge_h=3.4, seed=0, style="ridge"):
    """Green-and-white canvas tent. 'ridge': rectangular with a green roof, cream walls, a dark door in the gable (+Y), gold
    finials. 'pyramid': square hip roof with a cream skirt (the conical tents of the Flow still). Origin at the centre on the
    ground; the door faces +Y."""
    rng = random.Random(seed)
    mb = MB()
    wl = "tent_white" if seed % 2 == 0 else "tent_white2"
    gr, gr2 = "tent_green", "tent_green2"
    if style == "pyramid":
        r = w / 2
        mb.box(T(0, 0, wall_h / 2) @ S(w, w, wall_h), wl)
        for sx in (-1, 1):                                                       # a green band round the skirt
            mb.box(T(sx * (r + 0.01), 0, wall_h * 0.78) @ S(0.06, w + 0.04, 0.34), gr2)
            mb.box(T(0, sx * (r + 0.01), wall_h * 0.78) @ S(w + 0.04, 0.06, 0.34), gr2)
        mb.cone(T(0, 0, wall_h + (ridge_h - wall_h) / 2) @ Rz(math.pi / 4), gr, segments=4, r1=r * 1.5, r2=0.04,
                depth=ridge_h - wall_h)
        mb.cone(T(0, 0, wall_h + 0.08) @ Rz(math.pi / 4), gr2, segments=4, r1=r * 1.52, r2=r * 1.45, depth=0.16)
        mb.seg((0, 0, ridge_h - 0.1), (0, 0, ridge_h + 0.55), 0.05, 0.03, "gold", sides=5)
        mb.ico(T(0, 0, ridge_h + 0.62), "gold", r=0.12, sub=1)
        mb.box(T(0, r + 0.02, wall_h * 0.5) @ S(0.95, 0.06, wall_h * 0.95), "dark")
        return mb.obj(name, coll)
    # ridge tent: walls, two roof slopes, gable ends
    mb.box(T(0, 0, wall_h / 2) @ S(w, l, wall_h), wl)
    for sx in (-1, 1):
        quad = [(sx * w / 2 * 1.12, -l / 2 * 1.04, wall_h - 0.12), (sx * w / 2 * 1.12, l / 2 * 1.04, wall_h - 0.12),
                (0, l / 2 * 1.04, ridge_h), (0, -l / 2 * 1.04, ridge_h)]
        quad = quad if sx > 0 else quad[::-1]
        mb.face([mb.bm.verts.new(p) for p in quad], gr)
        mb.face([mb.bm.verts.new(p) for p in quad[::-1]], gr2)
        mb.box(T(sx * w / 2 * 1.06, 0, wall_h - 0.1) @ S(0.12, l * 1.06, 0.2), gr2)          # eave band
    for yy in (-1, 1):
        tri = [(-w / 2 * 1.0, yy * l / 2 * 1.04, wall_h - 0.12), (w / 2 * 1.0, yy * l / 2 * 1.04, wall_h - 0.12),
               (0, yy * l / 2 * 1.04, ridge_h)]
        tri = tri if yy > 0 else tri[::-1]
        mb.face([mb.bm.verts.new(p) for p in tri], wl)
    mb.box(T(0, l / 2 + 0.02, wall_h * 0.5) @ S(1.0, 0.06, wall_h * 0.95), "dark")
    mb.box(T(0, l / 2 + 0.03, wall_h + 0.35) @ S(0.55, 0.05, 0.45), "dark")
    for yy in (-1, 1):
        mb.seg((0, yy * l / 2 * 1.04, ridge_h - 0.05), (0, yy * l / 2 * 1.04, ridge_h + 0.6), 0.05, 0.03, "gold", sides=5)
        mb.ico(T(0, yy * l / 2 * 1.04, ridge_h + 0.66), "gold", r=0.12, sub=1)
    for sx in (-1, 1):                                                           # guy ropes
        for yy in (-1, 1):
            mb.seg((sx * w / 2 * 1.1, yy * l / 2 * 0.9, wall_h - 0.1), (sx * (w / 2 + 1.7), yy * (l / 2 + 0.6), 0.0),
                   0.014, 0.014, "post", sides=3)
    return mb.obj(name, coll)


def make_campfire(name, coll, seed=0):
    rng = random.Random(seed)
    mb = MB()
    for k in range(7):
        a = k * math.tau / 7
        mb.ico(T(math.cos(a) * 0.45, math.sin(a) * 0.45, 0.1) @ S(1.0, 1.0, 0.7), "fire_rock", r=0.17, sub=0, jitter=0.2,
               rng=rng)
    mb.seg((-0.3, -0.1, 0.12), (0.3, 0.12, 0.2), 0.06, 0.05, "wood_tent_dk", sides=5)
    mb.seg((-0.1, 0.3, 0.12), (0.12, -0.3, 0.2), 0.06, 0.05, "wood_tent_dk", sides=5)
    ob = mb.obj(name, coll)
    kit.mat_emit("fire_glow", (1.0, 0.5, 0.1), strength=9.0)
    fl = MB()
    fl.ico(T(0, 0, 0.35) @ S(0.8, 0.8, 1.3), "fire_glow", r=0.22, sub=1)
    fl.cone(T(0.03, 0, 0.62), "fire_glow", segments=5, r1=0.13, r2=0.0, depth=0.4)
    fo = fl.obj(name + "_Flame", coll, parent=ob)
    fo.visible_shadow = False
    return ob


def make_horse_posts(name, coll, length=14.0, n=5, rope_z=1.15):
    """A horse line: posts with a rope along the +Y-facing row (origin at the centre; row runs along X)."""
    mb = MB()
    xs = [(-length / 2 + length * i / (n - 1)) for i in range(n)]
    for x in xs:
        mb.seg((x, 0, 0), (x, 0, rope_z + 0.25), 0.09, 0.07, "post", sides=5)
    for a, b in zip(xs, xs[1:]):
        mb.seg((a, 0, rope_z), (b, 0, rope_z - 0.05), 0.025, 0.025, "boot", sides=4)
    return mb.obj(name, coll)


def make_hay(name, coll, seed=0):
    rng = random.Random(seed)
    mb = MB()
    mb.ico(T(0, 0, 0.45) @ S(1.5, 1.0, 0.6), "reed_dry", r=0.8, sub=1, jitter=0.12, rng=rng)
    return mb.obj(name, coll)


class _Lib:
    pass


def register_poses():
    """Camp-only pose: seated cross-legged at a low desk, leaning in, both hands on the papers, head bowed a little."""
    if "desk_bow" in kit.POSES:
        return
    kit.POSES["desk_bow"] = sk._mk(0.14, 0.26, {"armL": (0.95, 0.12, (0.55, 0.0)), "armR": (0.95, 0.12, (0.55, 0.0))},
                                    "cross", legx=0.09, nod=0.2)


def build_camp(coll, F, rig_c=None):
    """Ram Singh's camp. F: dict with 'start', 'end' (frames of the camp timeline) and the ride/walk key frames:
       ride0, ride1 (Ram Singh enters), walk frames. Returns info with the objects the film script needs."""
    register_colours()
    rng = random.Random(13)
    info = {}
    f0, f1 = F["start"], F["end"]
    # -------- ground and hills
    xs = axis(0.0, 90.0, 800.0, 2.5, 1.085)
    ys = axis(45.0, 90.0, 800.0, 2.5, 1.085)
    ter = make_terrain(coll, "CampGround", xs, ys, camp_height, camp_colour, CAMP_MATS, seed=4)
    info["terrain"] = ter
    gz = camp_ground
    # -------- tree clumps on the hills (and a couple near the camp edge) and rocks
    lib = tree_library(coll, 6, h=10.0)
    centres = []
    for _ in range(46):                                                                  # forested foothills and hills
        a = rng.uniform(0, math.tau)
        r = rng.uniform(125, 300)
        centres.append((CAMP_C.x + math.cos(a) * r * 1.0, CAMP_C.y + math.sin(a) * r * 0.9 / 0.8 * 0.8))
    scatter_clumps(coll, lib, camp_height, centres, rng, per=(7, 14), spacing=(6.5, 10.0), radius=(20, 40),
                   scale=(1.4, 2.2), prefix="Forest")
    near = [(-92, 60), (96, 56), (-46, 128), (52, 132)]
    scatter_clumps(coll, lib, camp_height, near, rng, per=(4, 8), spacing=(7.0, 10), radius=(9, 16), scale=(0.9, 1.25),
                   prefix="CampTree")
    for i in range(14):
        x, y = rng.uniform(-70, 70), rng.uniform(-18, 100)
        if abs(y - 2) < 5 or abs(x) < 4:
            continue
        r = make_rock_v(f"Rock{i}", coll, seed=i, size=rng.uniform(0.4, 1.0))
        r.location = (x, y, gz(x, y))
        r.rotation_euler[2] = rng.uniform(0, 6)
    # -------- tents in rows
    tl = {}
    for key, (style, w, l, wh, rh) in {"ridge_a": ("ridge", 5.0, 6.4, 1.8, 3.6), "ridge_b": ("ridge", 4.2, 5.2, 1.6, 3.2),
                                       "pyr_a": ("pyramid", 4.0, 4.0, 1.6, 4.0), "pyr_b": ("pyramid", 3.4, 3.4, 1.5, 3.5)}.items():
        o = make_camp_tent(f"LibTent_{key}", coll, w=w, l=l, wall_h=wh, ridge_h=rh, seed=len(tl), style=style)
        kit.hide_source(o)
        tl[key] = o
    tents = []
    rows = [(13, ["ridge_a", "pyr_a", "ridge_b", "pyr_b"] * 3), (27, ["pyr_b", "ridge_b", "pyr_a", "ridge_a"] * 3),
            (44, ["ridge_b", "pyr_a", "ridge_a", "pyr_b"] * 3), (64, ["pyr_a", "ridge_b", "pyr_b", "ridge_a"] * 3),
            (86, ["ridge_a", "pyr_b", "pyr_a", "ridge_b"] * 3)]
    for ri, (y, kinds) in enumerate(rows):
        n = len(kinds)
        for i, k in enumerate(kinds):
            x = -66 + i * (132 / (n - 1)) + rng.uniform(-1.2, 1.2)
            if abs(x) < 6.5:                      # the central road
                x += 9 * (1 if x >= 0 else -1)
            yy = y + rng.uniform(-1.0, 1.0)
            t = kit.instance(tl[k], f"Tent{ri}_{i}", coll, (x, yy, gz(x, yy)), rot_z=math.radians(rng.uniform(-6, 6)))
            tents.append(t)
    # the commander's big tent at the end of the central road, with a banner on either side
    big = make_camp_tent("TentCommander", coll, w=7.4, l=9.0, wall_h=2.3, ridge_h=5.0, seed=2, style="ridge")
    big.location = (0, 106, gz(0, 106))
    # -------- banners (tall green poles); a few waving
    banners = []
    for i, (x, y) in enumerate([(-9, 106), (9, 106), (-44, 19), (44, 19), (-30, 55), (30, 55), (-14, 6.5), (20, 6.5)]):
        b = sk.make_banner_pole(f"Banner{i}", coll, colour="flag_green", h=9.0 if i < 2 else 7.5, w=1.4, bh=3.6, seed=i)
        b.location = (x, y, gz(x, y))
        b.rotation_euler[2] = math.radians(rng.uniform(-20, 20))
        banners.append(b)
        base = b.rotation_euler[2]
        for f in range(f0, f1 + 40, 36):
            b.rotation_euler[2] = base + math.radians(7 * math.sin(f * 0.2 + i))
            b.keyframe_insert("rotation_euler", frame=f)
    # -------- fires with smoke
    puff_src = [kit.make_puff(f"LibPuff{i}", coll, seed=i, m="smoke_lt") for i in range(3)]
    for p in puff_src:
        kit.hide_source(p)
    fire_pts = [(-22, 20), (30, 34), (16, 20), (-38, 54), (8, 75), (-18, 96), (44, 20)]
    for i, (x, y) in enumerate(fire_pts):
        fo = make_campfire(f"Fire{i}", coll, seed=i)
        fo.location = (x, y, gz(x, y))
        for c in range(0, f1 - f0 + 80, 40):
            pf = kit.instance(puff_src[(i + c) % 3], f"Smoke{i}_{c}", coll, (x, y, gz(x, y) + 0.9))
            key_puff(pf, f0 + c - i * 7, (x, y, gz(x, y) + 0.9), (0.5, 0.2, 2.0), 0.35, 1.6, 120)
        # flicker the flame
    # -------- horse lines with tethered horses and grooms
    coats = ["horse_brown", "horse_white", "horse_black", "horse_chest", "horse_grey"]
    horses = [sk.make_horse(f"LibHorse{i}", coll, coat=c, seed=i, blanket="saffron" if i % 2 else "mughal_green")
              for i, c in enumerate(coats)]
    for h in horses:
        kit.hide_source(h)
    groom = sk.make_figure("LibGroom", coll, "mughal", seed=3, pose="stand", armed=False)
    kit.hide_source(groom)
    lines = [(-34, 20, 0.0), (34, 20, 0.0), (-40, 36, 0.0), (40, 54, 0.0), (-34, 75, 0.0)]
    for li, (lx, ly, ang) in enumerate(lines):
        hp = make_horse_posts(f"HorseLine{li}", coll, length=14.0, n=5)
        hp.location = (lx, ly, gz(lx, ly))
        hp.rotation_euler[2] = ang
        for k in range(4):
            hx = lx - 5.2 + k * 3.5 + rng.uniform(-0.2, 0.2)
            hy = ly - 0.1
            ho = kit.instance(horses[(li + k) % 5], f"TH{li}_{k}", coll, (hx, hy, gz(hx, hy)),
                              rot_z=math.pi + rng.uniform(-0.15, 0.15))
            ho.rotation_euler[2] = math.pi + rng.uniform(-0.12, 0.12)
            ho.rotation_euler[0] = 0
            key_sway(ho, f0, f1 + 40, rng, amp=0.025)
        if li % 2 == 0:
            go = kit.instance(groom, f"Groom{li}", coll, (lx + 6.5, ly - 2.0, gz(lx + 6.5, ly - 2.0)),
                              rot_z=rng.uniform(-1, 1))
            key_sway(go, f0, f1 + 40, rng, amp=0.04)
    # -------- hay, crates in the foreground and between tents
    for i in range(6):
        x, y = rng.uniform(-50, 50), rng.uniform(26, 62)
        h = make_hay(f"Hay{i}", coll, seed=i)
        h.location = (x, y, gz(x, y))
        h.rotation_euler[2] = rng.uniform(0, 3)
    # -------- people: standing Mughal sentries and cooks, Rajput riders, walkers
    sentry = sk.make_figure("LibSentry", coll, "mughal", seed=5, pose="stand", armed=True)
    kit.hide_source(sentry)
    spots = [(-12, 7), (13, 7), (-14, 40), (14, 44), (-5, 66), (5, 70), (-25, 20), (26, 52), (-50, 40), (50, 40),
             (-8, 96), (8, 96), (-20, 7), (-30, 7), (28, 7)]
    for i, (x, y) in enumerate(spots):
        so = kit.instance(sentry, f"Sentry{i}", coll, (x, y, gz(x, y)), rot_z=rng.uniform(-3, 3))
        key_sway(so, f0, f1 + 40, rng, amp=0.035)
    walkers = []
    wpaths = [[(-30, 8), (10, 8)], [(30, 20), (-26, 20)], [(3, 30), (3, 90)], [(-14, 70), (-14, 30)],
              [(20, 60), (-20, 60)], [(-50, 52), (-20, 52)], [(40, 33), (10, 33)], [(-3, 100), (-3, 30)]]
    for i, wp in enumerate(wpaths):
        kind = "mughal" if i % 3 else "rajput"
        root, parts = sk.make_walker_as(f"Walker{i}", coll, kind, seed=i, armed=(i % 2 == 0))
        kit.animate_walk(root, parts, wp, lambda x, y: gz(x, y), start=f0, end=f1 + 30, stride_frames=15, swing=0.45,
                         speed=1.25 + 0.1 * (i % 3))
        walkers.append(root)
    # Rajput cavalry: two crowd blocks (west group walks east, east group walks west), saffron riders under green banners
    import crowd
    cav1 = crowd.formation(coll, "rajput_cav", rows=3, cols=6, spacing=(3.4, 4.2), origin=(-46, -13, 0), heading=-math.pi / 2,
                           jitter=0.3, seed=4, action="trot", scale=1.0, banners=0.0)
    crowd.move_formation(cav1, [(-46, -13), (40, -13)], f0, f1 + 40, ground=gz, stride=None)
    info["riders"] = [cav1]
    # -------- Raja Ram Singh on his white horse (rig: the horse's legs walk), two Rajput escorts behind
    rs = sk.make_ram_singh("RamSingh", coll, mounted=True, coat="horse_white", rig=True)
    path = [(-22.0, -1.0), (-8.0, 0.6), (-2.0, 3.0), (0.2, 12.0)]
    sk.animate_walk_path(rs, path, F["ride0"], F["ride1"], action="walk", ground=gz)
    info["ram"] = rs
    info["ram_path"] = path
    for j, (dx, dy) in enumerate([(-7.0, -2.0), (-9.5, 1.4)]):
        eo = sk.make_rajput_horseman(f"Escort{j}", coll, coat=["horse_brown", "horse_black"][j], rig=True)
        sk.animate_walk_path(eo, [(x + dx, y + dy) for x, y in path], F["ride0"], F["ride1"], action="walk", ground=gz,
                             phase=0.3 * (j + 1))
    info["gz"] = gz
    return info


# ================================================================== Ram Singh's tent at dusk (S14)
TW, TL, TWALL, TRIDGE = 7.0, 6.0, 2.2, 4.0          # tent interior: width (x), depth (y), wall height, ridge height


def tent_height(X, Y):
    """The dusk landscape seen through the tent door (+Y): meadow, a river-valley forest, misty hills beyond."""
    dx, dy = X - TX, Y
    r = np.hypot(dx, dy * 0.9)
    roll = fbm(X, Y, 31, 3, 60.0) * 0.4
    hills = smooth(70, 150, np.hypot(dx * 0.7, dy)) * (22 + 26 * (fbm(X, Y, 33, 4, 80.0) * 0.5 + 0.5))
    far = smooth(210, 330, np.hypot(dx * 0.6, dy)) * (50 + 30 * (fbm(X, Y, 35, 3, 120.0) * 0.5 + 0.5))
    return roll + hills + far


def tent_colour(X, Y, Z, NZ):
    r = np.hypot(X - TX, Y)
    n1 = fbm(X, Y, 41, 3, 25.0)
    g = np.where(n1 > 0.2, 1, 0)
    hill = np.where(r > 260, 5, np.where(r > 160, 4, np.where(n1 > 0, 3, 2)))
    return np.where(r < 60, g, hill)


TENT_MATS = ["dusk_ground", "dusk_grass", "dusk_hill_a", "dusk_hill_b", "dusk_hill_c", "dusk_far"]


def build_tent(coll, F, rig_c=None):
    """The inside of Ram Singh's tent (x from TX - 4.5 to TX + 4.5, y from 0 to 8), the lit lamp, and the view out the door
    at y = 8: meadow, dark forest hills, bamboo, mist. Ram Singh sits cross-legged at a low desk, head down."""
    register_colours()
    rng = random.Random(77)
    info = {}
    f0, f1 = F["start"], F["end"]
    gx = lambda x, y: float(tent_height(np.array([x]), np.array([y]))[0])
    xs = axis(TX, 60.0, 700.0, 2.5, 1.09)
    ys = axis(0.0, 60.0, 700.0, 2.5, 1.09)
    ter = make_terrain(coll, "TentGround", xs, ys, tent_height, tent_colour, TENT_MATS, seed=9)
    # -------- tent shell: two canvas walls, back wall, roof; the front (+Y) is open with the flaps tied back
    mb = MB()
    wl, ro = "tent_in", "tent_in_dk"
    hw = TW / 2
    # floor mat (rug) is separate; shell:
    for sx in (-1, 1):
        mb.box(T(TX + sx * hw, TL / 2, TWALL / 2) @ S(0.08, TL, TWALL), wl)
    mb.box(T(TX, 0.0, TWALL / 2) @ S(TW, 0.08, TWALL), wl)                                # back wall (y = 0)
    for sx in (-1, 1):                                                                   # roof slopes
        quad = [(TX + sx * hw, 0, TWALL), (TX + sx * hw, TL, TWALL), (TX, TL, TRIDGE), (TX, 0, TRIDGE)]
        quad = quad if sx > 0 else quad[::-1]
        mb.face([mb.bm.verts.new(p) for p in quad], ro)
        mb.face([mb.bm.verts.new(p) for p in quad[::-1]], ro)
    tri = [(TX - hw, 0, TWALL), (TX + hw, 0, TWALL), (TX, 0, TRIDGE)]
    mb.face([mb.bm.verts.new(p) for p in tri], wl)
    mb.face([mb.bm.verts.new(p) for p in tri[::-1]], wl)
    # front wall pieces either side of the opening (door width 3.2 m, centred at x = TX + 0.8) and flaps swept aside
    dx0, dx1 = TX - 0.6, TX + 1.8
    for (a, b) in ((TX - hw, dx0), (dx1, TX + hw)):
        mb.box(T((a + b) / 2, TL, TWALL / 2) @ S(b - a, 0.08, TWALL), wl)
    top = [(TX - hw, TL, TWALL), (TX + hw, TL, TWALL), (TX, TL, TRIDGE)]
    mb.face([mb.bm.verts.new(p) for p in top], wl)
    mb.face([mb.bm.verts.new(p) for p in top[::-1]], wl)
    mb.box(T((dx0 + dx1) / 2, TL, TWALL + 0.15) @ S(dx1 - dx0 + 0.1, 0.1, 0.3), ro)        # lintel above the opening
    # flaps: the canvas gathered to each side of the door, hanging as a slanted drape in front of the wall
    for sgn, xa in ((-1, dx0), (1, dx1)):
        quad = [(xa, TL + 0.06, TWALL + 0.28), (xa + sgn * 1.3, TL + 0.06, TWALL + 0.28), (xa + sgn * 1.7, TL + 0.2, 0.0),
                (xa + sgn * 0.2, TL + 0.3, 0.0)]
        mb.face([mb.bm.verts.new(p) for p in quad], ro)
        mb.face([mb.bm.verts.new(p) for p in quad[::-1]], ro)
    shell = mb.obj("TentShell", coll)
    # posts, rope ties and the ridge pole
    mb = MB()
    for px in (TX - 0.0,):
        for py in (1.0, TL - 0.2):
            mb.seg((px, py, 0), (px, py, TRIDGE + 0.1), 0.09, 0.08, "wood_tent", sides=6)
    mb.seg((TX, 1.0, TRIDGE - 0.02), (TX, TL - 0.2, TRIDGE - 0.02), 0.07, 0.07, "wood_tent", sides=5)
    for sx in (-1, 1):
        for py in (1.4, 3.0, 4.6):
            mb.seg((TX + sx * (hw - 0.05), py, 0), (TX + sx * (hw - 0.05), py, TWALL + 0.4), 0.06, 0.06, "wood_tent_dk", sides=5)
    for (px, py) in ((dx0 - 0.1, TL - 0.1), (dx1 + 0.1, TL - 0.1)):                    # door posts
        mb.seg((px, py, 0), (px, py, TWALL + 0.2), 0.08, 0.07, "wood_tent", sides=6)
    # rope bands where the posts meet the ridge
    mb.cone(T(TX, 1.0, TRIDGE - 0.35), "boot", segments=6, r1=0.11, r2=0.11, depth=0.12)
    mb.cone(T(TX, TL - 0.2, TRIDGE - 0.35), "boot", segments=6, r1=0.11, r2=0.11, depth=0.12)
    posts = mb.obj("TentPosts", coll)
    fm = MB()
    fm.box(T(TX, TL / 2, 0.01) @ S(TW, TL, 0.04), "tent_floor")
    fm.obj("TentFloor", coll)
    # floor: rugs
    rug = sk.make_carpet("Rug", coll, w=4.6, d=3.2)
    rug.location = (TX - 0.4, 3.2, 0.02)
    rug2 = sk.make_carpet("Rug2", coll, w=2.4, d=1.7, main="carpet_brown", border="carpet_ochre", band="carpet_cream")
    rug2.location = (TX + 2.3, 4.6, 0.02)
    rug2.rotation_euler[2] = 0.25
    # back wall hanging (the Flow still's patterned cloth) and a side one
    hang = sk.make_wall_hanging("Hang", coll, w=2.4, h=2.0, colour="carpet_brown")
    hang.location = (TX - hw + 0.1, 3.4, 2.2)
    hang.rotation_euler[2] = -math.pi / 2
    # the desk: low table with a lamp, scrolls and a book, Ram Singh sitting behind it (he faces +X toward his desk)
    DX, DY = TX - 0.1, 3.4
    mb = MB()
    mb.box(T(DX, DY, 0.42) @ S(1.5, 0.8, 0.07), "wood_tent")
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box(T(DX + sx * 0.66, DY + sy * 0.32, 0.2) @ S(0.08, 0.08, 0.4), "wood_tent_dk")
    mb.box(T(DX, DY, 0.37) @ S(1.4, 0.7, 0.05), "wood_tent_dk")
    desk = mb.obj("Desk", coll)
    # scroll, papers, lamp
    mb = MB()
    mb.box(T(DX - 0.15, DY - 0.05, 0.47) @ Rz(0.15) @ S(0.5, 0.36, 0.01), "paper")
    mb.cone(T(DX + 0.25, DY + 0.2, 0.5) @ Ry(math.pi / 2) @ Rz(0.3), "paper", segments=8, r1=0.04, r2=0.04, depth=0.34)
    mb.cone(T(DX + 0.1, DY - 0.28, 0.48) @ Ry(math.pi / 2) @ Rz(-0.2), "paper", segments=8, r1=0.035, r2=0.035, depth=0.3)
    mb.cone(T(DX + 0.6, DY - 0.18, 0.5), "brass", segments=10, r1=0.09, r2=0.065, depth=0.06)             # lamp dish
    mb.cone(T(DX + 0.6, DY - 0.18, 0.535), "brass", segments=10, r1=0.07, r2=0.07, depth=0.015)
    props = mb.obj("DeskProps", coll)
    kit.mat_emit("lamp_flame", (1.0, 0.72, 0.28), strength=22.0)
    fl = MB()
    fl.ico(T(DX + 0.6, DY - 0.18, 0.6) @ S(0.7, 0.7, 1.4), "lamp_flame", r=0.045, sub=1)
    fo = fl.obj("LampFlame", coll)
    fo.visible_shadow = False
    ld = bpy.data.lights.new("LampLight", "POINT")
    ld.energy = 380.0
    ld.color = (1.0, 0.62, 0.30)
    ld.shadow_soft_size = 0.15
    ld.use_shadow = True
    lamp = bpy.data.objects.new("LampLight", ld)
    coll.objects.link(lamp)
    lamp.location = (DX + 0.6, DY - 0.18, 0.75)
    info["lamp"] = lamp
    # a lantern-ish second glow hanging near the front of the tent so the door flaps read warmly
    ld2 = bpy.data.lights.new("TentFill", "POINT")
    ld2.energy = 260.0
    ld2.color = (1.0, 0.72, 0.45)
    ld2.shadow_soft_size = 1.2
    ld2.use_shadow = False
    fill = bpy.data.objects.new("TentFill", ld2)
    coll.objects.link(fill)
    fill.location = (TX - 1.4, 1.2, 2.9)
    info["fill"] = fill
    # the cool dusk light coming in at the door
    ld3 = bpy.data.lights.new("DoorDusk", "AREA")
    ld3.shape = "RECTANGLE"
    ld3.size, ld3.size_y = 3.2, 2.4
    ld3.energy = 900.0
    ld3.color = (0.45, 0.55, 1.0)
    door_l = bpy.data.objects.new("DoorDusk", ld3)
    coll.objects.link(door_l)
    door_l.location = (TX + 0.6, TL + 0.8, 1.3)
    door_l.rotation_euler = (-math.pi / 2, 0, math.pi)          # points back into the tent (-Y)
    info["door_light"] = door_l
    # Ram Singh: sits cross-legged on a cushion at the desk, head bowed over the papers (a seat pose with a forward lean)
    cush = MB()
    cush.box(T(0, 0, 0.05) @ S(0.9, 0.9, 0.1), "bedroll")
    cu = cush.obj("Cushion", coll)
    cu.location = (DX - 1.0, DY, 0.0)
    register_poses()
    rs = sk.make_ram_singh("RamSinghDesk", coll, mounted=False, pose="desk_bow", armed=False, hero=True, face="neutral")
    rs.location = (DX - 1.0, DY, 0.06)
    rs.scale = (-1, 1, 1)                                     # mirrored so his shield is on the far side from the camera
    rs.rotation_euler[2] = -math.pi / 2                       # faces +X, toward the desk
    info["ram"] = rs
    # chests, rolled bedding, shield and sword beside him, a water pot
    def box_chest(name, x, y, rot, w=1.1, d=0.65, h=0.65):
        m = MB()
        m.box(T(0, 0, h / 2) @ S(w, d, h), "chest")
        m.box(T(0, 0, h + 0.04) @ S(w + 0.04, d + 0.04, 0.08), "wood_tent_dk")
        m.box(T(0, d / 2 + 0.02, h * 0.62) @ S(0.16, 0.04, 0.12), "brass")
        o = m.obj(name, coll)
        o.location = (x, y, 0.0)
        o.rotation_euler[2] = rot
        return o
    box_chest("Chest1", TX + 2.7, TL - 0.8, 0.1)
    box_chest("Chest2", TX + 2.8, TL - 1.8, -0.05, w=0.95, d=0.6, h=0.5)
    box_chest("Chest3", TX - 2.9, 1.9, math.pi / 2 + 0.1, w=1.0, d=0.6, h=0.55)
    m = MB()
    m.cone(T(0, 0, 0.28) @ Ry(math.pi / 2), "bedroll", segments=8, r1=0.28, r2=0.28, depth=1.1)
    m.cone(T(0, 0, 0.28) @ Ry(math.pi / 2), "tent_in", segments=8, r1=0.29, r2=0.29, depth=0.2)
    br = m.obj("Bedroll", coll)
    br.location = (TX + 2.6, 1.4, 0.0)
    br.rotation_euler[2] = 0.3
    sh = sk.make_round_shield("Shield", coll, r=0.4)
    sh.rotation_euler = (math.pi / 2 + 0.2, 0.0, 0.0)
    sh.rotation_euler = (0.0, -0.25, 0.0)
    sh.location = (TX - 2.4, DY - 1.2, 0.1)
    sh.rotation_euler = (0, math.pi / 2, 0)
    sw = sk.make_hengdang("Sword", coll)
    sw.location = (TX - 2.2, DY + 0.1, 0.05)
    sw.rotation_euler = (0, 0, math.radians(75))
    pot = kit.make_barrel("Pot", coll, h=0.7, r=0.3)
    pot.location = (TX - 2.8, TL - 1.0, 0.0)
    # outside the door: bamboo clumps and trees (dusk silhouettes), fires far across the meadow
    import assam_flora as fl_
    lib = tree_library(coll, 6, h=11.0)
    rng2 = random.Random(5)
    dusk_trees = [(TX - 36, 30), (TX - 30, 56), (TX + 30, 40), (TX + 44, 62), (TX - 52, 80), (TX + 58, 94),
                  (TX - 70, 100), (TX + 80, 120), (TX - 90, 140)]
    scatter_clumps(coll, lib, tent_height, dusk_trees, rng2, per=(5, 10), spacing=(6, 9), radius=(10, 20), scale=(1.2, 2.0),
                   prefix="DuskTree")
    dusk_mats = {"bamboo": (0.20, 0.30, 0.16), "bamboo_dk": (0.15, 0.24, 0.13), "bamboo_leaf": (0.17, 0.30, 0.16),
                 "bamboo_leaf2": (0.14, 0.25, 0.14)}
    for i, (bx, by) in enumerate([(TX + 9.0, 30), (TX + 12.5, 35), (TX - 12.0, 38)]):
        bo = fl_.make_bamboo_clump(f"Bamboo{i}", coll, seed=i, culms=9, height=9.0, radius=1.5)
        bo.location = (bx, by, gx(bx, by))
        for si, m in enumerate(bo.data.materials):
            if m is not None and m.name in dusk_mats:
                bo.data.materials[si] = kit.mat("dusk_" + m.name, dusk_mats[m.name])
    info["f_fires"] = []
    for i, (fx, fy) in enumerate([(TX - 30, 26), (TX + 22, 34), (TX - 6, 44)]):
        fo = make_campfire(f"DuskFire{i}", coll, seed=i)
        fo.location = (fx, fy, gx(fx, fy))
    # distant Mughal tents in the meadow (small dark shapes)
    for i, (tx, ty) in enumerate([(TX - 34, 30), (TX - 27, 33), (TX + 18, 38), (TX + 26, 36), (TX - 2, 48)]):
        t = make_camp_tent(f"FarTent{i}", coll, w=4.4, l=5.4, wall_h=1.7, ridge_h=3.4, seed=i, style="ridge" if i % 2 else "pyramid")
        t.location = (tx, ty, gx(tx, ty))
        t.rotation_euler[2] = math.radians(rng2.uniform(-15, 15) + 180) if False else math.radians(rng2.uniform(-15, 15))
    # rain streaks: a looping field outside the door, falling 6 m every 6 frames (period of the pattern = 6 m)
    rain = make_rain_field("Rain", coll, centre=(TX + 0.8, 24.0), half=(10.0, 13.0), count=900, period=6.0, rng=rng2)
    rain.hide_render = True                                  # shown by the film script during the rain shot
    info["rain"] = rain
    # mist: a bounded haze box over the valley outside the door, shown only in the rain shot
    hz = bpy.data.materials.new("TentMist")
    hz.use_nodes = True
    nt = hz.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*kit.srgb_to_linear((0.62, 0.70, 0.82)), 1)
    vol.inputs["Density"].default_value = 0.0035
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    mbm = MB()
    mbm.box(T(TX, 215.0, 60.0) @ S(900.0, 400.0, 120.0), "tent_floor")
    mist = mbm.obj("TentMist", coll)
    mist.data.materials[0] = hz
    mist.visible_shadow = False
    mist.hide_render = True
    info["mist"] = mist
    info["gx"] = gx
    return info


def make_rain_field(name, coll, centre, half, count, period, rng, z0=0.0, tilt=0.12):
    mb = MB()
    pts = [(rng.uniform(-half[0], half[0]), rng.uniform(-half[1], half[1]), rng.uniform(0, period)) for _ in range(count)]
    for rep in range(4):
        for x, y, z in pts:
            mb.box(T(centre[0] + x, centre[1] + y, z0 + z + rep * period) @ Rx(tilt) @ S(0.025, 0.025, 0.8), "rain_streak")
    ob = mb.obj(name, coll)
    ob.visible_shadow = False
    return ob


def key_rain(rain, f0, f1, period=6.0, frames_per_period=6):
    """Scroll the rain field down by one pattern period every frames_per_period frames, looping (seamless)."""
    z0 = rain.location.z
    rain.location.z = z0
    rain.keyframe_insert("location", index=2, frame=f0)
    rain.location.z = z0 - period
    rain.keyframe_insert("location", index=2, frame=f0 + frames_per_period)
    set_interp(rain, "LINEAR")
    cycle(rain)
