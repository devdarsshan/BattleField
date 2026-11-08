"""Saraighat v2: the Alaboi plain (S20 and S21). Open grass country, low faceted hills on the horizon, a long Ahom infantry line
in white and red under red banners, the Rajput cavalry (saffron) waiting and then charging, Lachit and the king's envoy.

Everything is built at human scale (see v2_camp_world.py, whose helpers this file shares). Coordinates: the Ahom line stands
along the X axis at y = 0 (front rank) to y = -8 (rear rank) facing +Y; the Rajputs come from the north (+Y) and ride -Y.

  build_plain(coll, F) -> info
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import saraighat_kit as sk                       # noqa: E402
import colachel_kit as kit                       # noqa: E402
import v2_camp_world as wc                       # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz    # noqa: E402

FPS = wc.FPS
PL_COLOURS = {
    "pl_grass":   (0.43, 0.53, 0.23),
    "pl_grass2":  (0.39, 0.50, 0.21),
    "pl_grass3":  (0.47, 0.56, 0.25),
    "pl_dry":     (0.56, 0.63, 0.26),
    "pl_dirt":    (0.60, 0.46, 0.28),
    "pl_hill_a":  (0.40, 0.50, 0.20),
    "pl_hill_b":  (0.48, 0.58, 0.28),
    "pl_hill_mid": (0.54, 0.64, 0.44),
    "pl_hill_far": (0.60, 0.71, 0.62),
    "pl_hill_far2": (0.66, 0.77, 0.74),
    "pl_tuft":    (0.36, 0.58, 0.18),
    "pl_tuft2":   (0.58, 0.64, 0.26),
}
PL_MATS = ["pl_grass", "pl_grass2", "pl_grass3", "pl_dry", "pl_dirt", "pl_hill_a", "pl_hill_b", "pl_hill_mid", "pl_hill_far",
           "pl_hill_far2"]
CENTRE = (0.0, 20.0)

# line layout
RANKS, PER_RANK, DX_, DY_ = 6, 52, 1.7, 1.6
LINE_X0 = -(PER_RANK - 1) * DX_ / 2
# charge layout
CAV_ROWS, CAV_COLS = 7, 11
CAV_X0, CAV_DX, CAV_DY = -22.0, 4.0, 6.5
CAM_GAP_X = 0.0                       # the low gallop-through camera stands here: no rider rides within 1.4 m of it
CAV_SPEED = 17.0
CAV_Y0 = 66.0
CAV_PARK = 96.0                       # where the cavalry waits during S20


_PLAIN_DOMES = None


def plain_height(X, Y):
    global _PLAIN_DOMES
    if _PLAIN_DOMES is None:
        rng = random.Random(5)
        south = lambda x, y: y < -60
        _PLAIN_DOMES = (wc.ring_domes(CENTRE[0], CENTRE[1], 200, 250, 14, rng, 18, 34, 55, 80)
                        + wc.ring_domes(CENTRE[0], CENTRE[1], 330, 430, 12, rng, 30, 55, 80, 120)
                        + wc.ring_domes(CENTRE[0], CENTRE[1], 520, 640, 10, rng, 40, 70, 100, 150))
    r = np.hypot(X - CENTRE[0], (Y - CENTRE[1]) * 0.9)
    flat = wc.smooth(40, 140, r)
    roll = wc.fbm(X, Y, 51, 3, 80.0) * (0.12 + 0.3 * flat)
    return roll + wc.domes(X, Y, _PLAIN_DOMES) * wc.smooth(110, 170, r)


def plain_ground(x, y):
    return float(plain_height(np.array([x]), np.array([y]))[0])


def plain_colour(X, Y, Z, NZ):
    r = np.hypot(X - CENTRE[0], (Y - CENTRE[1]) * 0.9)
    n1 = wc.fbm(X, Y, 61, 3, 34.0)
    n2 = wc.fbm(X, Y, 62, 2, 16.0)
    g = np.where(n1 > 0.3, 2, np.where(n2 > 0.15, 1, 0))
    g = np.where(n1 < -0.62, 3, g)
    g = np.where((n2 < -0.8) & (n1 < 0), 4, g)
    hill = np.where(Z > 14, 5, 5)
    hill = np.where(r > 230, 7, hill)
    hill = np.where(r > 340, 8, hill)
    hill = np.where(r > 450, 9, hill)
    return np.where(r < 135, g, np.where(r < 150, 5, hill))


def make_tuft(name, coll, seed=0, h=0.55, dry=False):
    rng = random.Random(seed)
    mb = MB()
    m = "pl_tuft2" if dry else "pl_tuft"
    for i in range(7):
        a = rng.uniform(0, 6.28)
        lean = rng.uniform(0.2, 0.55)
        hh = h * rng.uniform(0.7, 1.2)
        mb.cone(T(math.cos(a) * 0.05, math.sin(a) * 0.05, hh * 0.5) @ Rz(a) @ Rx(lean), m, segments=3, r1=0.03, r2=0.0,
                depth=hh)
    return mb.obj(name, coll)


def clone_rig(rig, name, coll):
    """Cheap copy of an UNANIMATED Rig: every object copied with shared mesh data and the same hierarchy (so hundreds of
    riders cost almost nothing to build)."""
    root0 = rig.root

    def walk(o):
        out = [o]
        for c in o.children:
            out += walk(c)
        return out
    objs = walk(root0)
    new = {}
    for i, o in enumerate(objs):
        n = o.copy()
        n.animation_data_clear()
        n.name = f"{name}_{i}"
        n.hide_render = False
        n.hide_viewport = False
        coll.objects.link(n)
        new[o] = n
    for o in objs:
        if o.parent in new:
            new[o].parent = new[o.parent]
            new[o].matrix_parent_inverse = o.matrix_parent_inverse.copy()
    new[root0].location = (0, 0, 0)
    parts = {k: new[v] for k, v in rig.parts.items()}
    return sk.Rig(new[root0], parts, rig.kind, rig.rest, rig.hip, rig.pose)


def hide_rig(rig):
    for o in [rig.root] + list(rig.root.children_recursive):
        o.hide_render = True
        o.hide_viewport = True
    rig.root.location = (0, 0, -500)


def key_vis(objs, frame, hidden):
    for o in objs:
        o.hide_render = hidden
        o.keyframe_insert("hide_render", frame=frame)
        set_const(o)


def set_const(o):
    for fc in wc.fcurves(o):
        if fc.data_path == "hide_render":
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def tree_clumps(coll, rng):
    lib = wc.tree_library(coll, 6, h=10.0)
    far = [(-150, -30), (160, 10), (-170, 90), (180, 130), (-120, 180), (130, 200), (-30, -150), (60, -160), (-90, -140)]
    near = [(-118, -10), (120, 30), (-124, 70), (122, 80)]
    wc.scatter_clumps(coll, lib, plain_height, far, rng, per=(8, 14), spacing=(6, 9), radius=(16, 30), scale=(1.3, 2.0),
                      prefix="PlainTree")
    wc.scatter_clumps(coll, lib, plain_height, near, rng, per=(4, 8), spacing=(7, 10), radius=(9, 15), scale=(0.9, 1.3),
                      prefix="PlainTreeN")


def build_plain(coll, F, rig_c=None):
    """F keys: s20 (first, last), s21 (first, last) frames; 'fall' = frame offsets are computed from the charge."""
    wc.register_colours()
    for k, v in PL_COLOURS.items():
        kit.PALETTE.setdefault(k, v)
    rng = random.Random(21)
    info = {}
    f20a, f20b = F["s20"]
    f21a, f21b = F["s21"]
    end = f21b
    xs = wc.axis(CENTRE[0], 120.0, 900.0, 3.0, 1.085)
    ys = wc.axis(CENTRE[1], 120.0, 900.0, 3.0, 1.085)
    wc.make_terrain(coll, "PlainGround", xs, ys, plain_height, plain_colour, PL_MATS, seed=8)
    gz = plain_ground
    tree_clumps(coll, rng)
    # rocks and grass tufts (tufts give the ground-level shots some scale)
    for i in range(12):
        x, y = rng.uniform(-90, 90), rng.uniform(-40, 100)
        if -14 < y < 4 and abs(x) < 66:
            continue
        r = wc.make_rock_v(f"PRock{i}", coll, seed=i, size=rng.uniform(0.4, 1.1))
        r.location = (x, y, gz(x, y))
        r.rotation_euler[2] = rng.uniform(0, 6)
    tufts = [make_tuft(f"LibTuft{i}", coll, seed=i, dry=(i % 3 == 2)) for i in range(5)]
    for t in tufts:
        kit.hide_source(t)
    for i in range(260):
        x, y = rng.uniform(-60, 60), rng.uniform(-30, 40)
        if -11.0 < y < 1.5 and abs(x) < 48:
            continue
        kit.instance(rng.choice(tufts), f"Tuft{i}", coll, (x, y, gz(x, y)), rot_z=rng.uniform(0, 6), scale=rng.uniform(0.7, 1.5))

    # ------------------------------------------------------------ the Ahom line (crowd blocks; the middle ranks are swapped for
    # toppling single figures when the riders reach them)
    import crowd
    lib = [sk.make_ahom_soldier(f"LibAhom{i}", coll, seed=i) for i in range(4)]
    for o in lib:
        kit.hide_source(o)
    lanes = []                                           # the charge grid: lane x, row start y (front row first), speed
    for row in range(CAV_ROWS):
        for col in range(CAV_COLS):
            lanes.append((CAV_X0 + col * CAV_DX, CAV_Y0 + row * CAV_DY, CAV_SPEED))

    def arrive(x, y):
        best = None
        for lx, ly, sp in lanes:
            if abs(lx - x) < 3.0:
                t = (ly - y) / sp
                if best is None or t < best:
                    best = t
        return best
    CX, NC = -2.0, 28                                    # centre band that the charge breaks
    cx0 = CX - (NC - 1) * DX_ / 2
    nl = int(round((cx0 - LINE_X0) / DX_))
    nr = PER_RANK - nl - NC
    midy = -DY_ * (RANKS - 1) / 2
    flanks = []
    flanks.append(crowd.formation(coll, "ahom", rows=RANKS, cols=nl, spacing=(DX_, DY_), origin=(LINE_X0 + (nl - 1) * DX_ / 2, midy, 0),
                                  heading=0.0, jitter=0.2, seed=1, action="idle", scale=1.3, banners=0.03))
    xr0 = cx0 + NC * DX_
    flanks.append(crowd.formation(coll, "ahom", rows=RANKS, cols=nr, spacing=(DX_, DY_), origin=(xr0 + (nr - 1) * DX_ / 2, midy, 0),
                                  heading=0.0, jitter=0.2, seed=2, action="idle", scale=1.3, banners=0.03))
    falls = []
    rank_forms = []
    soldiers = []
    for rk in range(RANKS):
        y = -rk * DY_
        fm = crowd.formation(coll, "ahom", rows=1, cols=NC, spacing=(DX_, DY_), origin=(CX, y, 0), heading=0.0, jitter=0.2,
                             seed=10 + rk, action="idle", scale=1.3, banners=0.0)
        rank_forms.append(fm)
        ts = [arrive(cx0 + i * DX_, y) for i in range(NC)]
        ts = [t for t in ts if t is not None]
        t_hide = f21a + int((min(ts) + 0.05) * FPS)
        key_vis([fm], f20a, False)
        fm.hide_render = True
        fm.keyframe_insert("hide_render", frame=t_hide)
        set_const(fm)
        for i in range(NC):
            x = cx0 + i * DX_ + rng.uniform(-0.2, 0.2)
            o = kit.instance(lib[(i + rk) % 4], f"Fall{rk}_{i}", coll, (x, y, gz(x, y)), rot_z=rng.uniform(-0.1, 0.1), scale=1.3)
            soldiers.append(o)
            ta = arrive(x, y)
            tfall = f21a + int(((ta if ta is not None else min(ts)) + rng.uniform(0.05, 0.45)) * FPS)
            tfall = max(tfall, t_hide + 1)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=f20a)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=t_hide)
            set_const(o)
            base = o.rotation_euler.copy()
            o.keyframe_insert("rotation_euler", frame=t_hide)
            o.keyframe_insert("rotation_euler", frame=tfall)
            kind = rng.random()
            if kind < 0.55:
                rot, dz = (1.45, rng.uniform(-0.2, 0.2), base.z), 0.08
            elif kind < 0.8:
                rot, dz = (rng.uniform(0.2, 0.5), rng.choice((-1.4, 1.4)), base.z), 0.1
            else:
                rot, dz = (0.75, 0.0, base.z + rng.uniform(-0.5, 0.5)), 0.0
            o.rotation_euler = rot
            o.location.z = gz(x, y) + dz
            o.keyframe_insert("rotation_euler", frame=tfall + 9)
            o.keyframe_insert("location", index=2, frame=tfall + 9)
            falls.append((x, y, tfall))
    info["soldiers"] = soldiers
    info["falls"] = falls
    info["flanks"] = flanks + rank_forms

    # banners: the king's tall red banner at the centre, smaller red ones along the line; they fall when the riders reach them
    banners = []
    for bi, bx in enumerate((-34.0, -17.0, 0.0, 17.0, 34.0)):
        big = (bx == 0.0)
        b = sk.make_banner_pole(f"BannerR{bi}", coll, colour="flag_red", h=11.5 if big else 8.5, w=2.2 if big else 1.5,
                                bh=5.0 if big else 3.6, seed=bi)
        y = -DY_ * 1.5
        b.location = (bx, y, gz(bx, y))
        base = b.rotation_euler.copy()
        ta = arrive(bx, y)
        last = (f21a + int(ta * FPS) - 2) if ta is not None else end
        for f in range(f20a, last, 38):
            b.rotation_euler = (base.x, base.y + math.radians(3 * math.sin(f * 0.17 + bi)), base.z)
            b.keyframe_insert("rotation_euler", frame=f)
        if ta is not None:
            tf = f21a + int(ta * FPS) + 3
            b.rotation_euler = base
            b.keyframe_insert("rotation_euler", frame=tf - 2)
            b.rotation_euler = (math.radians(88 if big else 86), base.y, base.z + math.radians(rng.uniform(-8, 8)))
            b.keyframe_insert("rotation_euler", frame=tf + 16)
            b.location.z = gz(bx, y) + 0.12
            b.keyframe_insert("location", index=2, frame=tf + 16)
        banners.append(b)
    info["banners"] = banners

    # ------------------------------------------------------------ the Rajput cavalry: they wait far north (S20), then charge (S21)
    ccx = CAV_X0 + (CAV_COLS - 1) * CAV_DX / 2
    ccy = CAV_Y0 + (CAV_ROWS - 1) * CAV_DY / 2
    park = crowd.formation(coll, "rajput_cav", rows=CAV_ROWS, cols=CAV_COLS, spacing=(CAV_DX * 0.9, CAV_DY * 0.7),
                           origin=(ccx, CAV_PARK, 0), heading=math.pi, jitter=0.4, seed=3, action="idle", scale=1.3, banners=0.04)
    key_vis([park], f20a, False)
    park.hide_render = True
    park.keyframe_insert("hide_render", frame=f21a)
    set_const(park)
    charge = crowd.formation(coll, "rajput_cav", rows=CAV_ROWS, cols=CAV_COLS, spacing=(CAV_DX, CAV_DY), origin=(ccx, ccy, 0),
                             heading=math.pi, jitter=0.5, seed=4, action="gallop", scale=1.3, banners=0.04)
    key_vis([charge], f20a, True)
    charge.hide_render = False
    charge.keyframe_insert("hide_render", frame=f21a)
    set_const(charge)
    dur = int((ccy + 150.0) / CAV_SPEED * FPS)
    crowd.move_formation(charge, [(ccx, ccy), (ccx, -150.0)], f21a, f21a + dur, dust=True, ground=None, dust_density=0.8)
    info["riders"] = [park, charge]

    # a few big dust clouds hang over the broken line
    dust_src = [wc.make_dust(f"LibDust{i}", coll, seed=i) for i in range(3)]
    for d in dust_src:
        kit.hide_source(d)
    for j in range(30):
        x = rng.uniform(-24, 22)
        y = rng.uniform(-6, 3)
        if abs(x - CAM_GAP_X) < 7.0:
            x += 9.0 if x >= CAM_GAP_X else -9.0
        ta = arrive(x, y) or 3.9
        born = f21a + int((ta + rng.uniform(-0.2, 1.2)) * FPS)
        p0 = (x, y, gz(x, y) + 0.6)
        pf = kit.instance(dust_src[j % 3], f"DustCloud{j}", coll, p0)
        wc.key_puff(pf, born, p0, (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0.5), 1.5, rng.uniform(2.0, 3.4), 110)
    info["dust"] = 30

    # ------------------------------------------------------------ Lachit and the envoy (S20), Lachit alone (S21)
    L1 = sk.make_lachit("Lachit20", coll, rig=True, hero=True, face="stern")
    E1 = sk.make_envoy("Envoy20", coll, rig=True, hero=True, face="pleading")
    info["L1"], info["E1"] = L1, E1
    L1.root.location = (19.3, 9.0, gz(19.3, 9.0))
    L1.root.rotation_euler[2] = -math.pi / 2
    E1.root.location = (21.2, 9.0, gz(21.2, 9.0))
    E1.root.rotation_euler[2] = math.pi / 2
    info["L1_pos"], info["E1_pos"] = Vector((19.3, 9.0, 0.0)), Vector((21.2, 9.0, 0.0))
    # two escorts behind the envoy
    esc = []
    for j, (ex, ey) in enumerate([(27.5, 13.5), (28.0, 5.0)]):
        e = sk.make_ahom_soldier(f"Escort{j}", coll, seed=20 + j, rig=True)
        e.root.location = (ex, ey, gz(ex, ey))
        e.root.rotation_euler[2] = math.pi / 2 + rng.uniform(-0.2, 0.2)
        sk.animate_action(e, "idle", f20a, f20b, phase=rng.random())
        esc.append(e)
    info["escorts"] = esc
    return info
