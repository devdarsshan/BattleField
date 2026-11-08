"""v2 walls film: beats S12, S16, S18, S19 of the Battle of Saraighat as one timeline with cuts (v2 shot grammar).

S12  night assault on Itakhuli (G) / the Mughal-held fort with converging torches (H) / dawn, the red banner rises (G)
     / turn west down the river (H)
S16  the Guwahati hills and the long earth walls going up (H) / close: digging, carrying, setting stakes (G, G) /
     glide along the wall line (H)
S18  night, torchlit unfinished stretch; Lachit meets his uncle; the sword rises, the camera turns away (4 x G)
S19  dawn, the wall finished, workers resting (G, G) / rise along the finished wall (H)

Headless:
  blender -b --factory-startup -P v2_walls_film.py                        build + save v2_walls.blend + renders/timing_v2_walls.json
  blender -b --factory-startup -P v2_walls_film.py -- stills 30,150,shots [res=960x540 samples=16]   stills to renders/stills/walls_fNNNN.jpg
('shots' renders the middle frame of every shot.) Run it through `bash bl.sh`.
"""
import json
import math
import os
import random
import sys
import time
import wave

import numpy as np

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy                                       # noqa: E402
from mathutils import Matrix, Vector             # noqa: E402

import v2_walls_world as ww                      # noqa: E402
import saraighat_kit as sk                       # noqa: E402
import saraighat_look as look                    # noqa: E402

kit = sk.kit
H = ww.height
PI = math.pi
FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
FIG_S = 1.25                                      # figures a touch bigger than life so they read in the H shots
BEATS = ["S12", "S16", "S18", "S19"]
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")


# ------------------------------------------------------------------ audio timing
def wav_seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def pauses(path, min_len=0.25):
    """Internal silences of a narration take: [(start, end)] seconds from the start of the wav."""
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
        out.append(dict(beat=beat, first=f0, last=f0 + n - 1, wav=wav, seconds=secs, pauses=pauses(wav)))
        f0 += n
    return out


def mid(p):
    return (p[0] + p[1]) / 2


def cut_times(beat, P, secs):
    """Beat-relative seconds where the shots start (after the first). Cuts hang on the sentence pauses of the wav."""
    def pp(i, fallback):
        return LEAD + (mid(P[i]) if len(P) > i else fallback * secs)
    if beat == "S12":
        return [LEAD + (P[0][1] if P else 0.2 * secs), pp(1, 0.45), pp(2, 0.65)]
    if beat == "S16":
        return [pp(1, 0.4), 11.2, 14.9]
    if beat == "S18":
        return [pp(0, 0.25), pp(1, 0.55), pp(2, 0.8)]
    if beat == "S19":
        return [pp(0, 0.25), 9.0, 99.0]       # the third entry unused (three shots)
    raise KeyError(beat)


# ------------------------------------------------------------------ wall geometry (for placing workers)
SEGLEN = (ww.WALL_X1 - ww.WALL_X0) / 3.0
SEG_C = [ww.WALL_X0 + SEGLEN * (i + 0.5) for i in range(3)]
KL = SEGLEN / ww.WALL_S + 4.4
GAPS = [(SEG_C[i + 1] - g1 * ww.WALL_S, SEG_C[i + 1] - g0 * ww.WALL_S) for i, (g0, g1) in enumerate(ww.GAP_LOCAL)]
S_ = ww.WALL_S


def e_at(x, finished):
    if finished:
        return 1.0
    e = 1.0
    for g0, g1 in GAPS:
        if g0 <= x <= g1:
            return ww.GAP_E
        d = min(abs(x - g0), abs(x - g1)) / S_
        e_kit = 0.22 + 0.78 * min(1.0, d / 2.5)
        e_fill = ww.GAP_E * max(0.0, 1.0 - d / 1.4)
        e = min(e, max(e_kit, e_fill))
    return e


def wall_z(x, y, finished=False):
    """Walkable surface height of the earth wall at world (x, y)."""
    xl = (y - ww.WALL_Y) / S_
    e = e_at(x, finished)
    hh = 2.6 * e
    tw = 4.6 * (0.6 + 0.4 * e) / 2
    bw = 8.0 * (0.7 + 0.3 * e) / 2
    a = abs(xl)
    if a <= tw:
        z = hh
    elif a <= bw:
        z = hh * (1 - (a - tw) / (bw - tw))
    else:
        z = 0.0
    return ww.GROUND0 + z * S_


def face(dx, dy):
    return math.atan2(dy, dx) - PI / 2


# ------------------------------------------------------------------ actor library
class Actors:
    def __init__(self, W):
        self.W = W
        self.coll = W["c_act"]
        self.lib = W["c_lib"]
        self.rng = random.Random(21)
        self.n = 0
        self.static = {}
        for tool, k in (("hoe", 3), ("basket", 3), ("rest", 1), ("stand", 2)):
            self.static[tool] = [self._hide(sk.make_worker(f"LibW_{tool}{i}", self.lib, tool=tool, seed=100 + i * 7)) for i in range(k)]
        self.sol = [self._hide(sk.make_figure(f"LibSol{i}", self.lib, "ahom", seed=200 + i, pose="point_as", armed=False)) for i in range(3)]
        self.sol_s = [self._hide(sk.make_figure(f"LibSolS{i}", self.lib, "ahom", seed=210 + i, pose="stand_as", armed=True)) for i in range(3)]
        self.mug = [self._hide(sk.make_figure(f"LibMug{i}", self.lib, "mughal", seed=300 + i, pose="stand_as", armed=True)) for i in range(2)]
        self.torch_src = sk.make_torch("LibTorch", self.lib, lit=True)
        fm = bpy.data.materials.get("torch_flame")
        if fm and fm.node_tree.nodes.get("Principled BSDF"):
            fm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.6
            fm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*kit.srgb_to_linear((1.0, 0.42, 0.08)), 1)
        self.torch_flame = self.torch_src.children[0] if self.torch_src.children else None
        self._hide(self.torch_src)
        self.hand = sk.hand_point("point_as", "armR")
        self.rigs = {}

    @staticmethod
    def _hide(ob):
        kit.hide_source(ob)
        for c in ob.children:
            c.hide_render = True
            c.hide_viewport = True
        return ob

    def name(self, base):
        self.n += 1
        return f"{base}{self.n}"

    def worker_static(self, tool, x, y, z, rz, seed=None):
        src = self.rng.choice(self.static[tool])
        ob = kit.instance(src, self.name("Wk"), self.coll, (x, y, z), rot_z=rz, scale=FIG_S)
        return ob

    def soldier_static(self, x, y, z, rz, torch=True, lit=False, armed=False):
        src = self.rng.choice(self.sol if torch else self.sol_s)
        ob = kit.instance(src, self.name("So"), self.coll, (x, y, z), rot_z=rz, scale=FIG_S)
        kids = []
        if torch:
            t = self.torch_child(ob, (self.hand.x, self.hand.y + 0.02, self.hand.z - 0.18), 1.5, lit=lit)
            kids += t
        return ob, kids

    def torch_child(self, parent, loc, scale, lit=False, rot=(0, 0, 0), energy=900.0, cutoff=14.0):
        """Torch (and its flame) instanced as a child of `parent`. Returns the objects created."""
        t = bpy.data.objects.new(self.name("Tc"), self.torch_src.data)
        self.coll.objects.link(t)
        t.parent = parent
        t.location = loc
        t.rotation_euler = rot
        t.scale = (scale,) * 3
        out = [t]
        if self.torch_flame is not None:
            f = bpy.data.objects.new(self.name("Tf"), self.torch_flame.data)
            self.coll.objects.link(f)
            f.parent = t
            f.visible_shadow = False
            out.append(f)
        if lit:
            ld = bpy.data.lights.new(self.name("TL"), "POINT")
            ld.energy = energy
            ld.color = (1.0, 0.60, 0.26)
            ld.shadow_soft_size = 0.3
            ld.use_shadow = False
            ld.use_custom_distance = True
            ld.cutoff_distance = cutoff
            lo = bpy.data.objects.new(ld.name, ld)
            self.coll.objects.link(lo)
            lo.parent = t
            lo.location = (0, 0, 1.3)
            out.append(lo)
            ww.flicker(lo, 1, self.rng)
        return out

    def rig(self, kind, seed=0, armed=False, tag="Rg"):
        r = ww.Rig(self.name(tag), self.coll, kind, seed=seed, armed=armed)
        r.root.scale = (FIG_S,) * 3
        return r

    def clone(self, rig, tag="Rc"):
        return ww.rig_mesh_clone(rig, self.name(tag), self.coll)

    def torch_rig(self, rig, lit=True, arm=1, angle=2.35, energy=900.0):
        """Raise a rig's arm and put a torch in its hand. Returns the created objects."""
        a = rig.arms[arm]
        a.rotation_euler = (angle, 0, 0)
        return self.torch_child(a, (0.0, 0.06, -0.62), 1.5, lit=lit, rot=(-angle, 0, 0), energy=energy)


# ------------------------------------------------------------------ small construction helpers
def ladder(W, name, base, top, width=1.3):
    """A kit ladder (4.5 m along +Z) stretched and leaned from `base` to `top` (leaning north)."""
    src = bpy.data.objects.get("LibLadder")
    if src is None:
        src = sk.make_ladder("LibLadder", W["c_lib"])
        kit.hide_source(src)
    d = Vector(top) - Vector(base)
    L = d.length
    ob = bpy.data.objects.new(name, src.data)
    W["c_works"].objects.link(ob)
    ob.matrix_world = Matrix.Translation(base) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ \
        Matrix.Diagonal((width / 0.5, 1.0, L / 4.5, 1.0))
    return ob


def point_on(base, top, u):
    return Vector(base).lerp(Vector(top), u)


def torch_ground(A, W, x, y, lit=True, energy=700.0):
    """A torch stuck in the ground."""
    p = bpy.data.objects.new(A.name("Gt"), None)
    A.coll.objects.link(p)
    p.location = (x, y, H(x, y))
    kids = A.torch_child(p, (0, 0, 0), 1.7, lit=lit, energy=energy)
    return [p] + kids


# ------------------------------------------------------------------ cameras
def make_shot_camera(W, name, fa, fb, p0, l0, p1=None, l1=None, lens0=30.0, lens1=None, fstop=3.0, hold=0.0):
    """One camera per shot: moves p0 -> p1 and looks l0 -> l1 between frames fa..fb. Bound to a timeline marker."""
    p1 = p1 or p0
    l1 = l1 or l0
    lens1 = lens1 or lens0
    if fstop > 1.0:
        p0 = (p0[0], p0[1], max(p0[2], H(p0[0], p0[1]) + 1.3))
        p1 = (p1[0], p1[1], max(p1[2], H(p1[0], p1[1]) + 1.3))
    lk = [(fa, l0), (fb, l1)] if not hold else [(fa, l0), (fa + int(hold * (fb - fa)), l0), (fb, l1)]
    cam, tgt = ww.make_camera(name, W["c_rig"], [(fa, p0), (fb, p1)], lk, [(fa, lens0), (fb, lens1)], fstop=fstop)
    sc = W["sc"]
    mk = sc.timeline_markers.new(name, frame=fa)
    mk.camera = cam
    return cam


# ------------------------------------------------------------------ S12
LAD_X = (-13.0, -1.0, 11.0)
# (base, top) of the ladders on each riser, per x: A = bank -> ledge 2, B = ledge 2 -> ledge 1, C = ledge 1 -> plateau
def ladder_spec(x, level):
    if level == "A":
        return (x, -17.5, H(x, -17.5)), (x, -11.0, H(x, -11.0) + 0.3)
    if level == "B":
        return (x, -6.6, H(x, -6.6)), (x, -0.6, H(x, -0.6) + 0.3)
    return (x, 4.0, H(x, 4.0)), (x, 10.0, H(x, 10.0) + 0.3)


def build_s12(W, A, clip, cuts, st):
    f0, f1 = clip["first"], clip["last"]
    c1, c2, c3 = (f0 + round(t * FPS) for t in cuts)
    rng = random.Random(12)
    L = W["light"]
    night, dawn = [(f0, c2 - 1)], [(c2, f1)]
    L.key("night", f0)
    L.key("dawn", c2)
    # forts: green at night, bare then red at dawn; the dawn banner rises in the G dawn shot
    ww.only_in([W["moon"]], night, f1)
    ww.only_in([W["forts"]["green"]], night, f1)
    ww.only_in([W["forts"]["none"]], [(c2, c3 - 1)], f1)
    red = sk.make_hill_fort("Fort_red", W["c_works"], w=16.0, d=12.0, wall_h=2.7, flag="red", seed=4)
    red.location, red.scale = ww.FORT_C, (ww.FORT_S,) * 3
    ww.only_in([red], [(c3, f1)], f1)
    W["forts"]["red"] = red
    # the banner mast with a large red banner rises behind the south wall during the dawn G shot
    mast = sk.make_banner_pole("DawnBanner", W["c_act"], colour="flag_red", h=5.0, w=0.95, bh=2.3)
    mast.scale = (3.0, 3.0, 3.0)
    mast.location = (0.0, 21.0, ww.Z_TOP - 14.0)
    mast.keyframe_insert("location", frame=c2)
    mast.location = (0.0, 21.0, ww.Z_TOP - 14.0)
    mast.keyframe_insert("location", frame=c2 + 14)
    mast.location = (0.0, 21.0, ww.Z_TOP + 0.4)
    mast.keyframe_insert("location", frame=c2 + 66)
    ww.only_in([mast], [(c2, c3 - 1)], f1)
    # ladders
    lads = []
    for lv in "ABC":
        for x in LAD_X:
            b, t = ladder_spec(x + (3.0 if lv == "B" else -2.0 if lv == "C" else 0.0), lv)
            lads.append((lv, x, ladder(W, f"Lad{lv}{x:.0f}", b, t), b, t))
    # Mughal defenders on the south towers (night), Ahom on the walls (dawn)
    tz = ww.Z_TOP + 3.4 * ww.FORT_S
    defenders = []
    for sx in (-1, 1):
        for k in range(2):
            m = kit.instance(A.mug[k], A.name("Df"), A.coll, (sx * 12.0 + 0.5 * k - 0.3, 14.0 + 0.4 * k, tz + 0.1), rot_z=PI + 0.3 * sx, scale=FIG_S)
            defenders.append(m)
    ww.only_in(defenders, night, f1)
    soldiers_on_wall = []
    for sx in (-1, 1):
        for k in range(2):
            m = kit.instance(A.sol_s[k], A.name("Aw"), A.coll, (sx * 12.0 + 0.5 * k - 0.3, 14.0 + 0.4 * k, tz + 0.1), rot_z=PI + 0.3 * sx)
            soldiers_on_wall.append(m)
    ww.only_in(soldiers_on_wall, [(c2 + 40, f1)], f1)
    # fort brazier glow (so the Mughal fort reads at night)
    for sx in (-6.0, 6.0):
        ld = bpy.data.lights.new(A.name("Fb"), "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = 6000.0, (1.0, 0.62, 0.30), 1.0
        ld.use_shadow = False
        lo = bpy.data.objects.new(ld.name, ld)
        A.coll.objects.link(lo)
        lo.location = (sx, 17.0, ww.Z_TOP + 7.0)
        ww.only_in([lo], night, f1)
    # ----- climbers and waiting soldiers (rigs, near the G night camera)
    night_objs = []
    climb_plan = [("A", 1, 0.30, True), ("A", 0, 0.55, False), ("A", 0, 0.15, True), ("B", 0, 0.35, True),
                  ("B", 1, 0.10, False), ("B", 2, 0.50, True), ("A", 2, 0.45, False), ("C", 1, 0.2, True), ("C", 0, 0.45, False)]
    for k, (lv, xi, u0, tch) in enumerate(climb_plan):
        x = LAD_X[xi] + (3.0 if lv == "B" else -2.0 if lv == "C" else 0.0)
        b, t = ladder_spec(x, lv)
        r = A.rig("ahom", seed=40 + k, armed=not tch, tag="Cl")
        objs = list(r.parts)
        if tch:
            objs += A.torch_rig(r, lit=True, arm=1, energy=700.0)
            r.arms[0].rotation_euler = (1.2, 0, 0)
        else:
            r.arms[1].rotation_euler = (1.5, 0, 0)
        ww.act_climb(r, f0, stride=16, phase=k * 3)
        if tch:                                  # the torch arm stays up: drop its climb keys
            r.arms[1].animation_data_clear()
            r.arms[1].rotation_euler = (2.35, 0, 0)
        p0 = point_on(b, t, u0) + Vector((0, -0.30, 0))
        p1 = point_on(b, t, min(0.97, u0 + 0.38)) + Vector((0, -0.30, 0))
        ww.travel(r.root, f0, c2 - 1, p0, p1, face=0.0)
        r.torso.rotation_euler = (-0.18, 0, 0)
        night_objs += objs
    # soldiers standing at the foot of the ladders (rigs), idle, torches up
    foot = [(-17.0, -22.0), (-12.5, -21.5), (7.0, -22.0), (11.0, -21.0), (16.0, -22.5), (-14.0, -24.5), (4.5, -24.0)]
    for k, (x, y) in enumerate(foot):
        r = A.rig("ahom", seed=60 + k, armed=(k % 2 == 1), tag="Fs")
        objs = list(r.parts)
        if k % 2 == 0:
            objs += A.torch_rig(r, lit=True, arm=1, energy=700.0)
        r.root.location = (x, y, H(x, y))
        r.root.rotation_euler = (0, 0, face(0.3 * (k - 3), 1.0))
        ww.act_idle(r, f0, rng, amp=0.03)
        night_objs += objs
    ww.only_in(night_objs, night, f1)
    # ----- converging statics with torches (H night shot)
    stat = []
    targets = [(x, -19.0) for x in LAD_X] + [(x + 3.0, -8.0) for x in LAD_X]
    for k in range(34):
        side = -1 if k % 2 == 0 else 1
        sx = side * rng.uniform(34.0, 78.0)
        sy = rng.uniform(-33.0, -24.0)
        tx, ty = targets[k % len(targets)]
        tx += rng.uniform(-3.0, 3.0)
        ty += rng.uniform(-2.5, 0.5)
        ob, kids = A.soldier_static(sx, sy, H(sx, sy), face(tx - sx, ty - sy), torch=True, lit=(k % 5 == 0), armed=False)
        t_end = c2 - 1
        t_start = f0 + rng.randint(0, 24)
        ww.travel(ob, t_start, t_end, (sx, sy, H(sx, sy)), (tx, ty, H(tx, ty)))
        ww.bob_static(ob, f0, period=12, amp=0.06, phase=k)
        stat += [ob] + kids
    # a second column that climbs the east and west flanks onto the ledges
    for k in range(14):
        a = k % 2
        x0 = (-30.0 if a == 0 else 30.0) + rng.uniform(-4, 4)
        y0 = -24.0 + rng.uniform(-2, 2)
        x1 = (-22.0 if a == 0 else 22.0) + rng.uniform(-3, 3)
        y1 = 1.0 + rng.uniform(-2, 2)
        ob, kids = A.soldier_static(x0, y0, H(x0, y0), face(x1 - x0, y1 - y0), torch=True, lit=(k % 4 == 0))
        ww.travel(ob, f0 + k * 5, c2 - 1, (x0, y0, H(x0, y0)), (x1, y1, H(x1, y1) + 0.2))
        ww.bob_static(ob, f0, period=12, amp=0.06, phase=k)
        stat += [ob] + kids
    ww.only_in(stat, night, f1)
    # ----- dawn: soldiers on the ledges looking up at the fort, pointing (rigs) + statics all over the slope
    dawn_objs = []
    for k, (x, y) in enumerate([(-3.2, 2.6), (1.2, 3.6), (4.4, 2.0), (-7.0, 3.2), (7.8, 3.0), (-1.2, -1.8)]):
        zz = H(x, y)
        r = A.rig("ahom", seed=70 + k, armed=(k % 3 != 0), tag="Dw")
        r.root.location = (x, y, zz)
        r.root.rotation_euler = (0, 0, face(0.0 - x, 22.0 - y))
        if k in (0, 2):
            r.arms[1].rotation_euler = (1.45, 0, 0)       # pointing up at the fort
        if k == 1:
            r.arms[1].rotation_euler = (2.7, 0, 0)         # fist raised
        ww.act_idle(r, f0, rng, amp=0.03)
        dawn_objs += r.parts
    # a ladder with a soldier still climbing in the foreground at dawn
    for k, (xx, lv) in enumerate(((-3.0, "C"), (9.0, "C"))):
        b, t = ladder_spec(xx, lv)
        r = A.rig("ahom", seed=90 + k, armed=True, tag="Dc")
        ww.act_climb(r, c2, stride=18, phase=k * 5)
        r.arms[0].animation_data_clear()
        r.arms[0].rotation_euler = (2.3, 0, 0)
        p0 = point_on(b, t, 0.35 + 0.1 * k) + Vector((0, -0.3, 0))
        p1 = point_on(b, t, 0.85) + Vector((0, -0.3, 0))
        ww.travel(r.root, c2, c3 - 1, p0, p1, face=0.0)
        r.torso.rotation_euler = (-0.18, 0, 0)
        dawn_objs += r.parts
    for k in range(40):
        x = rng.uniform(-26, 26)
        d = rng.choice((8.0, 13.0, 18.0, 23.0))
        y = 10 - d + rng.uniform(-1, 1)
        ob = kit.instance(rng.choice(A.sol_s), A.name("Ds"), A.coll, (x, y, H(x, y)), rot_z=rng.uniform(0, 6.28))
        ww.bob_static(ob, f0, period=26, amp=0.02, phase=k)
        dawn_objs.append(ob)
    ww.only_in(dawn_objs, dawn, f1)
    # the Ahom ladders at night are hidden in dawn? keep them all night; the original ladders stay in dawn
    # ----- cameras (beat-relative targets)
    shots = []
    d = lambda p: Vector(p)
    shots.append(("S12_G_night", f0, c1 - 1, make_shot_camera(
        W, "S12_cam1", f0, c1 - 1, (-3.6, -22.0, 2.3), (-1.0, -14.5, 5.2), (-3.0, -21.0, 2.6), (-1.0, -12.5, 7.8),
        lens0=30.0, lens1=32.0, fstop=2.4)))
    shots.append(("S12_H_night", c1, c2 - 1, make_shot_camera(
        W, "S12_cam2", c1, c2 - 1, (-30.0, -62.0, 42.0), (2.0, 6.0, 12.0), (-18.0, -60.0, 40.0), (2.0, 10.0, 14.0),
        lens0=32.0, lens1=34.0, fstop=0.03)))
    shots.append(("S12_G_dawn", c2, c3 - 1, make_shot_camera(
        W, "S12_cam3", c2, c3 - 1, (6.5, -4.0, 18.8), (0.0, 21.0, 31.0), (4.0, -4.5, 19.8), (0.0, 21.0, 33.5),
        lens0=24.0, lens1=24.0, fstop=2.8)))
    shots.append(("S12_H_dawn", c3, f1, make_shot_camera(
        W, "S12_cam4", c3, f1, (16.0, -2.0, 46.0), (0.0, 22.0, 32.0), (-30.0, -40.0, 96.0), (-700.0, -90.0, 14.0),
        lens0=30.0, lens1=36.0, fstop=0.02)))
    return shots


# ------------------------------------------------------------------ shared wall-site pieces
def lib_extras(A):
    """Basket, hoe and stake sources (set-only props)."""
    if hasattr(A, "basket"):
        return
    mb = kit.MB()
    mb.cone(kit.T(0, 0, 0.0), "bamboo_dk", segments=8, r1=0.26, r2=0.36, depth=0.26)
    mb.cone(kit.T(0, 0, 0.14), "earth", segments=8, r1=0.32, r2=0.22, depth=0.1)
    mb.ico(kit.T(0, 0, 0.24) @ kit.S(1, 1, 0.6), "earth", r=0.24, sub=1)
    A.basket = mb.obj("LibBasket", A.lib)
    kit.hide_source(A.basket)
    mb = kit.MB()
    mb.seg((0, 0.22, 0.12), (0, 1.1, -0.62), 0.032, 0.03, "post", sides=5)
    mb.box(kit.T(0, 1.13, -0.66) @ kit.Rx(-0.55) @ kit.S(0.24, 0.05, 0.2), "iron")
    A.hoe = mb.obj("LibHoe", A.lib)
    kit.hide_source(A.hoe)
    mb = kit.MB()
    mb.seg((0, 0, 0), (0, 0, 2.4), 0.085, 0.08, "palisade", sides=5)
    mb.cone(kit.T(0, 0, 2.55), "palisade", segments=5, r1=0.08, r2=0.015, depth=0.32)
    A.stake = mb.obj("LibStake", A.lib)
    kit.hide_source(A.stake)


def child(A, src, parent, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    o = bpy.data.objects.new(A.name("Ch"), src.data)
    A.coll.objects.link(o)
    o.parent = parent
    o.location, o.rotation_euler = loc, rot
    o.scale = (scale,) * 3
    return o


def rig_digger(A, x, y, z, rz, f0, seed, phase=0, lean=0.8, stroke=0.3):
    lib_extras(A)
    r = A.rig("ahom", seed=seed, armed=False, tag="Dg")
    r.root.location, r.root.rotation_euler = (x, y, z), (0, 0, rz)
    ww.act_dig(r, f0, stride=22, phase=phase, lean=lean, stroke=stroke)
    h = child(A, A.hoe, r.torso)
    return r, r.parts + [h]


def rig_carrier(A, p0, p1, f0, f1, seed, phase=0):
    lib_extras(A)
    r = A.rig("ahom", seed=seed, armed=False, tag="Cr")
    ww.act_walk(r, f0, stride=14, swing=0.5, arms_up=((2.9, 0.0, 0.3), (2.9, 0.0, -0.3)), phase=phase)
    b = child(A, A.basket, r.torso, loc=(0, 0.0, 1.10))
    d = Vector(p1) - Vector(p0)
    T_ = max(8, int(d.length / 1.1 * FPS))
    rz = face(d.x, d.y)
    keys = [(0, p0, rz), (T_, p1, rz), (T_ + 4, p1, rz + PI), (2 * T_ + 4, p0, rz + PI), (2 * T_ + 8, p0, rz + 2 * PI)]
    for dt, p, rr in keys:
        r.root.location, r.root.rotation_euler = p, (0, 0, rr)
        r.root.keyframe_insert("location", frame=f0 + dt)
        r.root.keyframe_insert("rotation_euler", frame=f0 + dt)
    ww.key_lin(r.root)
    ww.add_cycle(r.root)
    return r, r.parts + [b]


def rig_idle(A, kind, x, y, z, rz, f0, seed, armed=False, rng=None, amp=0.03):
    r = A.rig(kind, seed=seed, armed=armed, tag="Id")
    r.root.location, r.root.rotation_euler = (x, y, z), (0, 0, rz)
    ww.act_idle(r, f0, rng or A.rng, amp=amp)
    return r, list(r.parts)


def wall_crowd(A, W, f0, f1, finished, rng, x0=36.0, x1=128.0, density=1.0, rest_only=False, excl=None):
    """Statics along the wall: diggers, carriers, standers, resters. Returns the object list."""
    lib_extras(A)
    objs = []
    x = x0
    k = 0
    while x < x1:
        x += rng.uniform(0.9, 1.9) / density
        e = e_at(x, finished)
        gap = e < 0.6
        r = rng.random()
        if rest_only:
            row, tool = ("slope", "rest") if r < 0.7 else ("toe", "rest")
        elif gap or r < 0.34:
            row, tool = "crest", rng.choice(("hoe", "hoe", "stand", "rest"))
        elif r < 0.68:
            row, tool = "slope", rng.choice(("hoe", "hoe", "rest", "stand"))
        else:
            row, tool = "toe", rng.choice(("basket", "basket", "stand", "rest"))
        xl = {"crest": rng.uniform(-1.8, 1.0), "slope": -rng.uniform(2.6, 3.5), "toe": -rng.uniform(4.6, 6.2)}[row]
        if excl and excl[0] < x < excl[1] and row != "crest":
            continue
        y = ww.WALL_Y + xl * S_
        z = wall_z(x, y, finished)
        rz = PI + rng.uniform(-0.7, 0.7) if rng.random() < 0.65 else rng.choice((PI / 2, -PI / 2, 0.0)) + rng.uniform(-0.3, 0.3)
        if tool == "basket":
            ob = A.worker_static("basket", x, y, z, rz)
            ln = rng.uniform(8, 16)
            ww.shuttle(ob, f0 + rng.randint(0, 40), (x, y, z), (x + ln * rng.choice((-1, 1)), y, z), speed=1.1)
            ww.bob_static(ob, f0, period=14, amp=0.05, phase=k)
        else:
            ob = A.worker_static(tool, x, y, z, rz)
            if tool == "hoe":
                ww.sway_static(ob, f0, rx=0.22, period=rng.choice((18, 20, 22, 24)), phase=rng.randint(0, 20))
            elif tool == "rest":
                ww.sway_static(ob, f0, rx=0.03, period=60, phase=rng.randint(0, 40))
            else:
                ww.sway_static(ob, f0, rx=0.03, period=50, phase=rng.randint(0, 40))
        objs.append(ob)
        k += 1
    return objs


def plant_stakes(A, W, x_from, x_to, f0, f_end, finished=False, step=0.33):
    """Palisade stakes planted one after the other across the gap (scale up from the ground)."""
    lib_extras(A)
    out = []
    n = max(1, int((x_to - x_from) / step))
    for i in range(n):
        x = x_from + i * step
        y = ww.WALL_Y + 2.05 * S_
        z = wall_z(x, y, finished) - 0.05
        o = kit.instance(A.stake, A.name("St"), A.coll, (x, y, z), rot_z=0.0)
        t_pl = f0 + int((f_end - f0) * (i / n))
        o.scale = (1, 1, 0.01)
        o.keyframe_insert("scale", frame=max(1, t_pl - 1))
        o.scale = (1, 1, 1.0)
        o.keyframe_insert("scale", frame=t_pl + 10)
        out.append(o)
    return out


# ------------------------------------------------------------------ S16
def build_s16(W, A, clip, cuts, st):
    f0, f1 = clip["first"], clip["last"]
    c1, c2, c3 = (f0 + round(t * FPS) for t in cuts)
    rng = random.Random(16)
    W["light"].key("day", f0)
    allr = [(f0, f1)]
    crowd = wall_crowd(A, W, f0, f1, False, rng, density=1.15, excl=(94.0, 114.0))
    # dense block of animated diggers on the back slope (crowd.formation: one object, hundreds of tris per figure)
    import crowd as crowd_mod
    pts = []
    xx = 36.0
    while xx < 128.0:
        xx += rng.uniform(0.9, 1.5)
        pts.append((xx, ww.WALL_Y - rng.uniform(2.9, 3.6) * S_))
    blk = crowd_mod.formation(W["c_act"], "worker", points=pts, origin=(0, 0, 0), heading=PI, jitter=0.25, seed=5,
                              action="dig", f0=f0, f1=f1, name="DigBlock", ground=lambda x, y: wall_z(x, y, False), scale=FIG_S)
    pts2 = [(x, ww.WALL_Y + rng.uniform(-1.5, 0.6) * S_) for x in [38 + 1.3 * i for i in range(70)]]
    blk2 = crowd_mod.formation(W["c_act"], "worker", points=pts2, origin=(0, 0, 0), heading=PI, jitter=0.25, seed=6,
                               action="dig", f0=f0, f1=f1, name="DigBlockCrest", ground=lambda x, y: wall_z(x, y, False), scale=FIG_S)
    ww.only_in([blk, blk2] + crowd, allr, f1)
    g1 = []
    Y = ww.WALL_Y
    spots = [(62.5, Y - 3.0 * S_, 0.0), (65.5, Y - 2.8 * S_, 0.3), (68.0, Y - 3.1 * S_, -0.2), (71.0, Y - 3.3 * S_, 0.2),
             (73.8, Y - 3.0 * S_, -0.3), (78.0, Y - 0.5 * S_, 0.1)]
    for k, (x, y, dr) in enumerate(spots):
        z = wall_z(x, y, False)
        r, objs = rig_digger(A, x, y, z, PI + dr, f0, seed=120 + k, phase=k * 4)
        g1 += objs
    for k, (xa, xb, y) in enumerate(((60.0, 78.0, -12.0), (80.0, 66.0, -13.0), (62.0, 72.0, -14.2))):
        r, objs = rig_carrier(A, (xa, y, H(xa, y)), (xb, y, H(xb, y)), f0, f1, seed=140 + k, phase=k * 3)
        g1 += objs
    for k, (x, y) in enumerate(((61.5, Y - 5.2 * S_), (70.2, Y - 0.8 * S_), (74.5, -2.2))):
        z = wall_z(x, y, False)
        r, objs = rig_idle(A, "ahom", x, y, z, PI + 0.3 * (k - 1), f0, seed=160 + k, armed=(k == 1))
        g1 += objs
    ww.only_in(g1, allr, f1)
    g2 = []
    # planters bent to the stake line, stake lifters, bundle carriers and watchers: staggered, mixed facings
    for k, (x, dy, rz) in enumerate(((100.6, 1.2, 0.1), (104.6, 1.5, -0.6), (108.4, 1.0, 0.5))):
        y = Y + dy * S_
        r, objs = rig_digger(A, x, y, wall_z(x, y, False), rz, f0, seed=180 + k, phase=k * 7, lean=0.85, stroke=0.2)
        g2 += objs
    for k, (x, dy, rz) in enumerate(((102.6, 0.1, PI + 0.5), (106.4, -0.6, PI - 0.7), (109.2, -1.2, PI + 0.2))):
        y = Y + dy * S_
        r = A.rig("ahom", seed=190 + k, armed=False, tag="Sl")
        r.root.location, r.root.rotation_euler = (x, y, wall_z(x, y, False)), (0, 0, rz)
        ww.act_dig(r, f0, stride=40, phase=k * 9, lean=0.5, stroke=0.12)     # bent over, lifting the stake slowly
        lib_extras(A)
        st_ = child(A, A.stake, r.torso, loc=(0.0, 0.5, -0.88), rot=(-0.06, 0, 0))
        g2 += list(r.parts) + [st_]
    for k, (xa, xb, y) in enumerate(((97.0, 111.0, -12.0), (112.0, 98.0, -14.2), (99.0, 110.0, -9.9))):
        r, objs = rig_carrier(A, (xa, y, H(xa, y)), (xb, y, H(xb, y)), f0, f1, seed=200 + k, phase=k * 5)
        g2 += objs
    for k, (x, y, rz) in enumerate(((111.6, Y - 3.0 * S_, PI - 0.4), (110.4, Y - 4.4 * S_, PI + 0.2))):
        r, objs = rig_idle(A, "ahom", x, y, wall_z(x, y, False), rz, f0, seed=210 + k)
        g2 += objs
    g2 += plant_stakes(A, W, GAPS[1][0], GAPS[1][1], c2, c3 + 30)
    ww.only_in(g2, allr, f1)
    shots = []
    shots.append(("S16_H_hills", f0, c1 - 1, make_shot_camera(
        W, "S16_cam1", f0, c1 - 1, (58.0, -58.0, 42.0), (86.0, -4.0, 4.0), (72.0, -54.0, 38.0), (92.0, -4.0, 4.0),
        lens0=24.0, lens1=24.0, fstop=0.02)))
    shots.append(("S16_G_dig", c1, c2 - 1, make_shot_camera(
        W, "S16_cam2", c1, c2 - 1, (60.0, -19.5, 2.3), (69.0, -3.0, 4.4), (68.0, -19.0, 2.5), (77.0, -3.0, 4.2),
        lens0=28.0, lens1=28.0, fstop=2.0)))
    shots.append(("S16_G_stakes", c2, c3 - 1, make_shot_camera(
        W, "S16_cam3", c2, c3 - 1, (99.0, -17.5, 5.0), (104.0, -0.5, 3.3), (105.0, -17.0, 4.8), (106.5, -0.5, 3.3),
        lens0=30.0, lens1=30.0, fstop=3.0)))
    shots.append(("S16_H_glide", c3, f1, make_shot_camera(
        W, "S16_cam4", c3, f1, (36.0, -38.0, 15.0), (66.0, -3.0, 4.0), (92.0, -34.0, 14.0), (122.0, -2.0, 5.0),
        lens0=34.0, lens1=34.0, fstop=0.05)))
    return shots


# ------------------------------------------------------------------ S18
GAP_X = (GAPS[0][0] + GAPS[0][1]) / 2


def torch_post(A, x, y, energy=1100.0):
    p = bpy.data.objects.new(A.name("Gt"), None)
    A.coll.objects.link(p)
    p.location = (x, y, H(x, y))
    return [p] + A.torch_child(p, (0, 0, 0), 2.0, lit=True, energy=energy, cutoff=9.0)


def build_s18(W, A, clip, cuts, st):
    f0, f1 = clip["first"], clip["last"]
    c1, c2, c3 = (f0 + round(t * FPS) for t in cuts)
    rng = random.Random(18)
    W["light"].key("night", f0)
    allr = [(f0, f1)]
    objs = []
    bg = []                                  # workers: hidden from the sword shot on, so the last view of the wall is clean
    E = 140.0
    for x, y in ((70.0, -12.5), (74.5, -8.6), (88.5, -8.2), (95.0, -13.0), (64.0, -14.0), (101.0, -14.5), (78.0, -7.4), (84.2, -7.4), (80.9, -7.7), (77.4, -8.8)):
        objs += torch_post(A, x, y, energy=E)
    bg += wall_crowd(A, W, f0, f1, False, rng, x0=56.0, x1=110.0, density=0.7, excl=(70.0, 96.0))
    # a few workers frozen on the unfinished stretch, watching
    for k, (x, y, rz) in enumerate(((77.0, -4.8, PI + 0.3), (79.6, -4.2, PI), (83.6, -4.6, PI - 0.2), (85.4, -5.8, PI - 0.4))):
        ob = A.worker_static("stand", x, y, wall_z(x, y, False), rz)
        ww.sway_static(ob, f0, rx=0.015, period=80, phase=k * 11)
        bg.append(ob)
    for k, (x, y, rz) in enumerate(((68.0, -12.0, 1.0), (71.5, -14.5, 0.3), (99.0, -12.5, 2.2), (102.0, -15.0, 2.8))):
        r, o = rig_idle(A, "ahom", x, y, H(x, y), rz, f0, seed=230 + k, armed=(k % 2 == 0))
        if k % 2 == 1:
            o += A.torch_rig(r, lit=True, arm=1, energy=90.0)
        bg += o
    lach = sk.make_lachit("Lachit", A.coll, rig=True, hero=True, face="stern")
    unc = sk.make_uncle("Uncle", A.coll, rig=True, hero=True, face="pleading")
    for r_ in (lach, unc):
        r_.root.scale = (FIG_S,) * 3
    lx, ly = 82.6, -10.5              # the two men face each other in profile in front of the unfinished gap
    ux, uy = 79.2, -10.5
    # the uncle: older and stooped, a grey shawl over his shoulders
    unc.root.location, unc.root.rotation_euler = (ux, uy, H(ux, uy)), (0, 0, face(1, 0))
    sk.animate_action(unc, "argue", c2, f1, amp=0.7)
    # shot 2: Lachit walks in along the wall toe from the east; at the end of it he turns to face his uncle
    lach.root.location, lach.root.rotation_euler = (96.0, ly, H(96.0, ly)), (0, 0, face(-1.0, 0.0))
    sk.animate_walk_path(lach, [(96.0, ly), (lx, ly)], c1, c2 - 2, action="walk", ground=H)
    sk.animate_action(lach, "raise_sword", c3 + 4, c3 + 44)
    u_objs = [o for o in [unc.root, *unc.root.children_recursive]]
    l_objs = [o for o in [lach.root, *lach.root.children_recursive]]
    ww.only_in(u_objs, [(c2, f1)], f1)
    objs += l_objs
    # warm torchlight on both faces (from the camera side), kept low and close
    for fx, fy, en in ((82.0, -14.2, 200.0), (79.6, -14.0, 130.0), (80.9, -7.6, 150.0)):
        ld = bpy.data.lights.new(A.name("Ff"), "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = en, (1.0, 0.66, 0.42), 0.6
        ld.use_shadow = False
        ld.use_custom_distance = True
        ld.cutoff_distance = 8.0
        lo = bpy.data.objects.new(ld.name, ld)
        A.coll.objects.link(lo)
        lo.location = (fx, fy, 2.3)
        objs.append(lo)
    ww.only_in(objs, allr, f1)
    ww.only_in(bg, [(f0, c3 - 1)], f1)
    shots = []
    shots.append(("S18_G_wall", f0, c1 - 1, make_shot_camera(
        W, "S18_cam1", f0, c1 - 1, (60.0, -19.0, 2.4), (82.0, -5.0, 3.2), (66.0, -18.0, 2.6), (84.0, -5.0, 3.2),
        lens0=24.0, lens1=24.0, fstop=2.0)))
    shots.append(("S18_G_walk", c1, c2 - 1, make_shot_camera(
        W, "S18_cam2", c1, c2 - 1, (78.6, -13.4, 2.5), (90.0, -10.6, 2.9), (80.2, -13.0, 2.5), (84.0, -10.6, 2.9),
        lens0=40.0, lens1=40.0, fstop=3.0)))
    shots.append(("S18_G_uncle", c2, c3 - 1, make_shot_camera(
        W, "S18_cam3", c2, c3 - 1, (81.0, -16.4, 2.5), (80.9, -10.5, 2.3), (81.0, -14.9, 2.5), (80.9, -10.5, 2.35),
        lens0=40.0, lens1=40.0, fstop=3.0)))
    shots.append(("S18_G_sword", c3, f1, make_shot_camera(
        W, "S18_cam4", c3, f1, (77.2, -14.4, 2.6), (82.0, -10.5, 3.0), (74.6, -8.6, 2.5), (84.5, -3.2, 3.6),
        lens0=35.0, lens1=30.0, fstop=3.0, hold=0.45)))
    return shots


# ------------------------------------------------------------------ S19
def build_s19(W, A, clip, cuts, st):
    f0, f1 = clip["first"], clip["last"]
    c1, c2 = (f0 + round(t * FPS) for t in cuts[:2])
    rng = random.Random(19)
    W["light"].key("dawn", f0)
    allr = [(f0, f1)]
    objs = wall_crowd(A, W, f0, f1, True, rng, x0=34.0, x1=130.0, density=0.9, rest_only=True)
    for k, (x, y, rz) in enumerate(((46.0, -12.0, 3.4), (50.5, -13.5, 2.8), (54.0, -11.2, 3.5), (57.0, -13.0, 2.9),
                                    (110.0, -12.5, 3.3), (106.5, -11.0, 2.9))):
        r, o = rig_idle(A, "ahom", x, y, H(x, y), rz, f0, seed=260 + k, armed=(k % 2 == 0), amp=0.035)
        objs += o
    for k, (xa, xb, y) in enumerate(((120.0, 40.0, -23.0), (45.0, 118.0, -25.0))):
        r, o = rig_carrier(A, (xa, y, H(xa, y)), (xb, y, H(xb, y)), f0, f1, seed=280 + k, phase=k * 5)
        objs += o
    ww.only_in(objs, allr, f1)
    shots = []
    shots.append(("S19_G_rest", f0, c1 - 1, make_shot_camera(
        W, "S19_cam1", f0, c1 - 1, (40.0, -17.0, 2.0), (52.0, -9.0, 2.4), (47.0, -16.5, 2.1), (58.0, -9.0, 2.4),
        lens0=28.0, lens1=28.0, fstop=2.0)))
    shots.append(("S19_G_wall", c1, c2 - 1, make_shot_camera(
        W, "S19_cam2", c1, c2 - 1, (118.0, -19.0, 2.2), (96.0, -6.0, 3.0), (110.0, -18.0, 2.3), (88.0, -6.0, 3.2),
        lens0=26.0, lens1=26.0, fstop=2.0)))
    shots.append(("S19_H_rise", c2, f1, make_shot_camera(
        W, "S19_cam3", c2, f1, (28.0, -34.0, 6.0), (60.0, -3.0, 4.0), (92.0, -98.0, 70.0), (88.0, 0.0, 4.0),
        lens0=28.0, lens1=30.0, fstop=0.04)))
    return shots


# ------------------------------------------------------------------ main
BUILDERS = {"S12": build_s12, "S16": build_s16, "S18": build_s18, "S19": build_s19}


def finish_constant(W):
    sc = W["sc"]
    L = W["light"]
    for idb in (L.sun.data, L.sun, sc.world.node_tree, L.haze.data.materials[0].node_tree, sc.compositing_node_group, sc.view_settings):
        try:
            ww.set_constant(idb)
        except Exception as e:                                   # animation_data missing on some blocks
            print("constant skip", idb, e)
    # view_settings keys live on the scene's animation data
    ww.set_constant(sc)
    ad = sc.world.node_tree.animation_data
    for blk in (sc.world.node_tree, L.haze.data.materials[0].node_tree, sc.compositing_node_group):
        if blk is not None and blk.animation_data and blk.animation_data.action:
            ww.set_constant(blk)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = args[args.index("stills") + 1].split(",")
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1280x720").split("x"))
    samples = int(opts.get("samples", 16 if stills else 24))
    only = [b for b in opts.get("beats", "").split("+") if b]

    clips = timed_clips()
    end = clips[-1]["last"]
    t0 = time.time()
    W = ww.build(res=(w, h), samples=samples, frames=end)
    A = Actors(W)
    all_shots = []
    for clip in clips:
        b = clip["beat"]
        cuts = cut_times(b, clip["pauses"], clip["seconds"])
        fn = BUILDERS.get(b)
        if fn and (not only or b in only):
            all_shots += fn(W, A, clip, cuts, clips)
    # wall states
    by = {c["beat"]: c for c in clips}
    ww.only_in(W["wall_unfinished"], [(by["S16"]["first"], by["S18"]["last"])], end)
    ww.only_in(W["wall_finished"], [(by["S19"]["first"], end)], end)
    look.apply(W["sc"], "outdoor")
    finish_constant(W)
    print("BUILD seconds", round(time.time() - t0, 1), "objects", len(bpy.data.objects))
    print("CLIPS", [(c["beat"], c["first"], c["last"], round(c["seconds"], 2)) for c in clips])
    print("SHOTS", [(n, a, b) for n, a, b, _ in all_shots])
    sc = W["sc"]
    sc.camera = all_shots[0][3]
    os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
    bpy.context.view_layer.update()
    if stills:
        frames = []
        for s_ in stills:
            if s_ == "shots":
                frames += [(a + b) // 2 for n, a, b, _ in all_shots]
            elif s_.startswith("shot:"):
                key = s_[5:]
                for n, a, b, _ in all_shots:
                    if key in n:
                        frames += [int(a + (b - a) * 0.5)]
            elif s_.startswith("early:"):
                key = s_[6:]
                for n, a, b, _ in all_shots:
                    if key in n:
                        frames += [int(a + (b - a) * 0.15)]
            elif s_.startswith("late:"):
                key = s_[5:]
                for n, a, b, _ in all_shots:
                    if key in n:
                        frames += [int(a + (b - a) * 0.9)]
            elif s_.startswith("dbg"):
                frames.append(s_)
            else:
                frames.append(int(s_))
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 90
        for f in frames:
            if isinstance(f, str):                       # dbg:FRAME:px:py:pz:lx:ly:lz:lens  (a free test camera)
                _, fr, px, py, pz, lx, ly, lz, ln = f.split(":")
                sc.timeline_markers.clear()
                cam, tgt = ww.make_camera("DbgCam", W["c_rig"], [(1, (float(px), float(py), float(pz)))],
                                          [(1, (float(lx), float(ly), float(lz)))], [(1, float(ln))], fstop=2.0)
                sc.camera = cam
                f = int(fr)
                sc.frame_set(f)
                sc.render.filepath = os.path.join(OUT, "stills", f"walls_dbg{f:04d}.jpg")
                bpy.ops.render.render(write_still=True)
                print("RENDER frame", f, "dbg")
                continue
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, "stills", f"walls_f{f:04d}.jpg")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s")
        return
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "v2_walls.blend"), compress=True)
    with open(os.path.join(OUT, "timing_v2_walls.json"), "w") as fh:
        json.dump({"fps": FPS, "lead": LEAD,
                   "shots": [dict(shot=n, first=a, last=b) for n, a, b, _ in all_shots],
                   "clips": [dict(clip=c["beat"], beat=c["beat"], first=c["first"], last=c["last"], wav=c["wav"],
                                  seconds=round(c["seconds"], 2), placeholder=False) for c in clips]}, fh, indent=1)
    print("v2 walls built:", end, "frames", len(bpy.data.objects), "objects")


if __name__ == "__main__" or True:
    if not os.environ.get('WALLS_NOMAIN'):
        main()
