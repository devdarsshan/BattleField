"""Assets for the S01-S02 hook of the Battle of Saraighat, added on top of the built narrows set (narrows_world).

  shelter group (thatched shelter, sick Lachit, two attendants, sword) at MK_shelter, ringed with bamboo, banana,
  areca and bushes; Ahom soldiers pointing from the plateau rim; the Ahom flotilla turning and rowing upstream;
  seven Ahom boats moored at the south bank; the Mughal fleet coming up the river with intermittent bow smoke.

SCALE: the kit is at real size (people 1.8 m) but the set is a diorama (trees 22-28 m, river 700-1000 m wide), so every
kit group sits under a scale factor.  K scales the shelter group, people and Ahom boats; KM scales the Mughal boats
(already ~3.5x an Ahom boat in the kit, so they stay clearly bigger).

AXES: the river flows to -X (west).  The Mughals sail UP it (toward +X), the Ahom boats retreat the same way.
Everything is built in world metres; animation is in frames (24 fps).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import narrows_world as nw                      # noqa: E402  (also puts the Colachel kit on sys.path)
import saraighat_kit as sk                      # noqa: E402
import colachel_kit as kit                      # noqa: E402

TAU = math.tau
K = 6.0            # kit metres -> set metres for the moored Ahom boats and the people on the bank (S02)
KS = 4.5           # ... for the shelter group and the soldiers on the plateau rim (S01)
KM = 5.5           # Mughal boats
FL_K = 16.0         # the retreating flotilla seen from a distance in S01b (the moored boats of S02 use K)
THETA = math.radians(-62.0)  # yaw of the shelter group: its local +Y (the open side) looks ENE (bearing 62 E), up the long river reach
FPS = kit.FPS


# ============================================================ frames of reference
def shelter_origin():
    """The shelter sits 13 m back from the plateau rim on the ENE side (MK_shelter is 25 m further inland, too far from
    the edge to see the river: a flat hilltop hides everything below its rim unless the eye is close to the edge)."""
    cx, cy_ = nw.peak_centre("itakhuli")
    dx, dy = -math.sin(THETA), math.cos(THETA)
    t = 0.0
    while math.hypot(t * dx, 0.92 * t * dy) < 62.0:
        t += 0.25
    x, y = cx + dx * t - dx * 13.0, cy_ + dy * t - dy * 13.0
    return Vector((x, y, nw.height(x, y)))


P0 = None


def local_to_world(p, theta=THETA, k=KS):
    """Shelter-group local (kit metres, x right of the view, y toward the river, z up) -> world metres."""
    global P0
    if P0 is None:
        P0 = shelter_origin()
    M = Matrix.Translation(P0) @ Matrix.Rotation(theta, 4, "Z") @ Matrix.Diagonal((k, k, k, 1))
    return M @ Vector(p)


def ground_at(x, y, dz=0.0):
    return Vector((x, y, nw.height(x, y) + dz))


# ============================================================ the notch: a cliff on Itakhuli's river side
NOTCH_DEPTH = 150.0


def _sm(x, e0, e1):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def notch(x, y):
    """Metres cut from the Itakhuli dome on its north (river) side: a cliff just outside the plateau rim that lowers the
    shoulder of the dome, so the river is visible from the hilltop (a convex dome hides its own foot)."""
    cx, cy_ = nw.peak_centre("itakhuli")
    dx, dy = x - cx, (y - cy_) * 0.92
    r = math.hypot(dx, dy)
    if r > 600.0 or r < 60.0:
        return 0.0
    ang = math.degrees(math.atan2(dy, dx))
    if ang > 230.0:
        ang -= 360.0
    w = _sm(ang, -30.0, 0.0) * (1.0 - _sm(ang, 200.0, 230.0))
    if w <= 0.0:
        return 0.0
    return NOTCH_DEPTH * w * _sm(r, 64.0, 104.0) * (1.0 - _sm(r, 250.0, 580.0))


_height0 = None


def install_notch():
    global _height0
    if _height0 is None:
        _height0 = nw.height
    h0 = _height0

    def height(x, y):
        return h0(x, y) - notch(x, y)
    nw.height = height


# ============================================================ clear rim (view from the plateau)
def view_discs():
    """Discs (x, y, r) of the Itakhuli rim and slopes kept free of forest, so the camera can see the river."""
    o = shelter_origin()
    cx, cy_ = nw.peak_centre("itakhuli")
    f = Vector((-math.sin(THETA), math.cos(THETA), 0.0))
    out = []
    for d in (60.0, 130.0, 210.0, 290.0, 370.0, 450.0, 530.0, 610.0, 690.0, 770.0):    # down the shelter's view line (ENE)
        out.append((o.x + f.x * d, o.y + f.y * d, 80.0 + 0.05 * d))
    for d in (80.0, 160.0, 240.0, 320.0, 400.0, 480.0, 560.0, 640.0):                 # NE shoulder: S01b view and the S02 descent
        out.append((cx + 0.30 * d, cy_ + 0.95 * d, 95.0 + 0.04 * d))
    for d in (200.0, 330.0, 460.0):                                                   # north-north-east, toward the river
        out.append((cx - 0.05 * d + 20.0, cy_ + d, 100.0))
    out += [(cx + 30.0, cy_ + 55.0, 70.0), (cx + 8.0, cy_ + 62.0, 70.0), (cx + 50.0, cy_ + 28.0, 60.0)]
    return out


def install_keepouts():
    """Make nw.build keep the forest out of view_discs() (plant_forest takes the markers' keep list)."""
    orig = getattr(nw, "_orig_make_markers", None) or nw.make_markers
    nw._orig_make_markers = orig

    def patched(coll):
        marks, keep = orig(coll)
        return marks, keep + view_discs()
    nw.make_markers = patched


def restyle_cleared_slope(info, rng, coll):
    """Terrain inside the cleared discs becomes light olive meadow (the nearby slope in S01b), with bushes and a few
    bananas on it; the dark forest-floor colour is for under the trees only."""
    import numpy as np
    ob = bpy.data.objects["Terrain"]
    me = ob.data
    names = [m.name for m in me.materials]
    cx, cy_ = nw.peak_centre("itakhuli")
    discs = view_discs()
    mi = {n: names.index(n) for n in ("hill_a", "hill_c", "hill_b", "dirt") if n in names}
    changed = 0
    for poly in me.polygons:
        c = poly.center
        if abs(c.x - cx) > 900 or abs(c.y - cy_) > 900:
            continue
        if not any(math.hypot(c.x - x, c.y - y) < r for x, y, r in discs):
            continue
        d = math.hypot(c.x - cx, (c.y - cy_) * 0.92)
        if d > 64.0 and c.z > 120:
            poly.material_index = mi["hill_c"] if (int(c.x * 0.13) + int(c.y * 0.17)) % 3 else mi["hill_a"]
            changed += 1
    # low plants on that slope
    lib = info["lib"]
    out = []
    n = 0
    for _ in range(5000):
        if n >= 260:
            break
        x, y, r = rng.choice(discs)
        a, rr = rng.uniform(0, TAU), r * math.sqrt(rng.random())
        px, py = x + math.cos(a) * rr, y + math.sin(a) * rr
        d = math.hypot(px - cx, (py - cy_) * 0.92)
        if d < 66.0 or d > 700.0:
            continue
        pz = nw.height(px, py)
        if rng.random() < 0.8:
            src, sc = lib.bush[n % len(lib.bush)], rng.uniform(0.7, 1.5)
        else:
            src, sc = lib.banana[n % len(lib.banana)], rng.uniform(0.7, 1.1)
        out.append(kit.instance(src, f"SlopePlant{n}", coll, (px, py, pz - 0.2), rot_z=rng.uniform(0, TAU), scale=sc))
        n += 1
    return changed, out


# ============================================================ animation helpers
def keyed(ob, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert("location", frame=frame)
    if rot is not None:
        ob.rotation_euler = rot
        ob.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        ob.scale = scale
        ob.keyframe_insert("scale", frame=frame)


def row_oars(oars, start, end, period=40, rng=None, swing=0.45, lift=0.16, calm=1.0):
    """Rowing stroke about each oar's own base orientation (works for the Ahom and the Mughal oars)."""
    rng = rng or random.Random(1)
    ph = rng.randint(0, period - 1)
    pattern = ((0.0, lift, swing), (0.45, lift, -swing * 0.9), (0.6, -lift * 0.9, -swing * 0.9), (0.95, -lift * 0.9, swing * 0.95))
    for ob, sx in oars:
        b = ob.rotation_euler.copy()
        f = start - ph
        while f <= end + period:
            for df, dl, sw in pattern:
                ff = round(f + df * period)
                if ff < start - 1 or ff > end + 1:
                    continue
                ob.rotation_euler = (b.x, b.y + dl * calm, b.z + sx * sw * calm)
                ob.keyframe_insert("rotation_euler", frame=ff)
            f += period
        ob.rotation_euler = b


def clone_tree(src, tag, coll):
    """Copy an object and all its children, sharing mesh data (cheap instances of a whole boat)."""
    amap = {}

    def rec(ob, parent):
        n = bpy.data.objects.new(f"{tag}_{ob.name}", ob.data)
        n.location = ob.location.copy()
        n.rotation_euler = ob.rotation_euler.copy()
        n.scale = ob.scale.copy()
        coll.objects.link(n)
        n.parent = parent
        if parent is not None:
            n.matrix_parent_inverse = ob.matrix_parent_inverse.copy()
        amap[ob] = n
        for ch in ob.children:
            rec(ch, n)
        return n
    return rec(src, None), amap


def hide_tree(root):
    for ob in [root] + list(root.children_recursive):
        ob.hide_render = True
        ob.hide_viewport = True
    root.location = (0, 0, -500)


def cy_slope(x):
    return (nw.river_cy(x + 20) - nw.river_cy(x - 20)) / 40.0


def shore_y(x, side=-1):
    """y of the water's edge on the south (-1) or north bank at x."""
    cy, w = nw.river_cy(x), nw.river_w(x)
    y = cy + side * (w - 80)
    for _ in range(200):
        if nw.height(x, y) > -0.6:
            return y
        y += side * 2.0
    return cy + side * w


def _smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


SURGE_T0 = 18.0          # seconds from frame 1 when the Mughals pick up speed (set by hook_film from the story times)


def key_boat_path(root, samples, rng, bob=0.35, roll=0.025, z=0.0):
    """samples: [(frame, x, y, heading)] (heading = direction of travel, rad).  Bow is local +Y."""
    ph = rng.uniform(0, 6)
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        for f, x, y, h in samples:
            t = f / FPS
            zz = z + bob * math.sin(t * 1.3 + ph) * 0.5
            pitch = roll * 0.6 * math.sin(t * 0.9 + ph + 1.0)
            rl = roll * math.sin(t * 1.1 + ph)
            keyed(root, f, loc=(x, y, zz), rot=(pitch, rl, h - math.pi / 2))
    finally:
        prefs.keyframe_new_interpolation_type = old


# ============================================================ the shelter group (S01a)
def build_shelter(coll, rng, end):
    root = bpy.data.objects.new("ShelterRoot", None)
    root.empty_display_size = 1.0
    coll.objects.link(root)
    root.location = shelter_origin()
    root.rotation_euler = (0, 0, THETA)
    root.scale = (KS, KS, KS)

    def child(ob, loc, rot=0.0):
        ob.parent = root
        ob.location = loc
        ob.rotation_euler = (0, 0, rot)
        return ob

    shelter = child(sk.make_thatch_shelter("Shelter", coll, w=5.6, d=4.6, h=2.7, mat_floor=False, pot=False), (0, 0, 0))
    lachit = child(sk.make_lachit_sick("LachitSick", coll), (0.1, 0.1, 0.12), -math.pi / 2)
    att1 = child(kit.make_figure("Attendant1", coll, "ahom", seed=7, pose="kneel_tend", armed=False), (-1.03, 0.80, 0.12), math.pi)
    att2 = child(kit.make_figure("Attendant2", coll, "ahom", seed=8, pose="sit_bowl", armed=False), (1.9, 0.8, 0.12), 1.75)
    pot = child(sk.make_clay_pot("ClayPot", coll, scale=1.0), (1.15, 1.15, 0.12))
    sword = None                                                        # the kit's Lachit carries his own sword
    # small motions: the attendant at his head tends him, the other shifts, Lachit breathes
    kit.animate_idle(att1, rng, 1, end, amount=0.035)
    kit.animate_idle(att2, rng, 1, end, amount=0.03)
    f = 1
    while f <= end:                                                     # slow breathing: chest rises and falls
        lachit.scale = (1.0, 1.0, 1.0 + 0.02 * (1 if (f // 50) % 2 else 0))
        lachit.keyframe_insert("scale", frame=f)
        f += 50
    return root, dict(shelter=shelter, lachit=lachit, att1=att1, att2=att2, pot=pot)


def build_garden(coll, lib, rng):
    """Dense bamboo, banana, areca and bushes round the shelter (the S01a frame), leaving the river side open."""
    out = []
    cx, cy_ = nw.peak_centre("itakhuli")
    Rflat = nw.PEAKS["itakhuli"][3]

    def flat(x, y):
        return math.hypot(x - cx, (y - cy_) * 0.92) < Rflat - 3.0

    clear = rim_positions()

    def put(src_list, lx, ly, sc, n, tag):
        w = local_to_world((lx, ly, 0.0))
        if not flat(w.x, w.y):
            return None
        if any(math.hypot(w.x - qx, w.y - qy) < 10.0 for qx, qy in clear):       # clearings round the rim soldiers
            return None
        if tag != "bush" and abs(lx) < 4.4 and ly < 0.0:                         # the camera's way out behind the shelter
            return None
        if tag != "bush":                                                        # keep the S01b camera route and sight lines open
            pts = [(cx + a_, cy_ + b_) for a_, b_ in S1B_PATH]
            segs = list(zip(pts, pts[1:])) + [(pts[-1], q) for q in clear]
            for (ax, ay), (qx, qy) in segs:
                bx_, by_ = qx - ax, qy - ay
                t = max(0.0, min(1.0, ((w.x - ax) * bx_ + (w.y - ay) * by_) / max(1e-6, bx_ * bx_ + by_ * by_)))
                if math.hypot(w.x - (ax + bx_ * t), w.y - (ay + by_ * t)) < 11.0:
                    return None
        elif abs(lx - 1.0) < 1.5 and ly > 2.4:                                   # low bushes off the exit line over the lip
            return None
        z = nw.height(w.x, w.y)
        ob = kit.instance(src_list[n % len(src_list)], f"{tag}{len(out)}", coll, (w.x, w.y, z - 0.2), rot_z=rng.uniform(0, TAU), scale=sc)
        out.append(ob)
        return ob

    n = 0
    g = 4.5 / KS                                                         # the ranges below were laid out at K = 4.5
    # (kind, x range, y range, count, scale range)
    specs = [
        ("bamboo", (-9.0, -4.2), (-3.0, 7.0), 34, (0.75, 1.1)),         # the dense bamboo wall on the left of S01a
        ("bamboo", (-6.0, 6.0), (-9.0, -5.5), 6, (0.7, 1.0)),           # behind (never in the frame, but they cast shade)
        ("bamboo", (6.0, 9.0), (-5.5, 0.0), 3, (0.7, 0.95)),
        ("banana", (-7.5, -3.8), (-1.0, 7.5), 14, (0.9, 1.3)),          # banana mid-left, under the bamboo
        ("banana", (3.9, 6.0), (-3.0, 2.0), 3, (0.8, 1.1)),
        ("banana", (-7.0, -3.5), (5.5, 9.0), 3, (0.7, 1.0)),
        ("areca", (3.9, 6.8), (1.0, 3.4), 4, (0.85, 1.1)),              # palms mid-right against the river view
        ("areca", (-2.0, 3.0), (3.5, 3.9), 0, (0.45, 0.6)),
        ("bush", (-8.0, -3.8), (-6.0, 8.0), 26, (0.55, 1.0)),
        ("bush", (3.8, 8.0), (-6.0, 7.0), 16, (0.55, 1.0)),
        ("bush", (-4.0, 4.0), (4.0, 7.5), 22, (0.4, 0.8)),              # low, on the rim, bottom of the frame
        ("bush", (-5.0, 5.0), (-8.0, -4.0), 8, (0.5, 0.9)),
    ]
    for kind, xr, yr, count, sr in specs:
        src = getattr(lib, kind)
        for i in range(count):
            for _try in range(8):
                lx, ly = rng.uniform(*xr) * g, rng.uniform(*yr) * g
                if kind != "bush" and math.hypot(lx / 3.4, ly / 3.0) < 1.0:
                    continue                                                 # keep the roof and floor clear
                if kind == "bush" and math.hypot(lx / 3.3, ly / 2.9) < 1.0:
                    continue
                sc = rng.uniform(*sr)

                if put(src, lx, ly, sc, n, kind):
                    n += 1
                    break
    for lx, ly, sc in ((-2.7, 3.6, 0.5), (-1.7, 4.0, 0.45), (2.9, 3.7, 0.5)):    # three palms on the rim, mid-frame against the river
        if put(lib.areca, lx, ly, sc, n, "areca"):
            n += 1
    # grass tufts on the bare earth round the garden
    for i in range(40):
        lx, ly = rng.uniform(-9, 8) * g, rng.uniform(-8, 9.5) * g
        if abs(lx) < 3.7 and abs(ly) < 3.3:
            continue
        w = local_to_world((lx, ly, 0.0))
        if flat(w.x, w.y):
            out.append(kit.instance(lib.grass[i % 4], f"HGrass{i}", coll, (w.x, w.y, nw.height(w.x, w.y) - 0.1),
                                    rot_z=rng.uniform(0, TAU), scale=rng.uniform(1.0, 1.7)))
    return out


# ============================================================ cliff-edge soldiers (S01b)
S1B_PATH = [(57.0, 31.0), (65.0, 22.0), (56.0, 8.0), (44.0, -4.0), (42.0, -18.0), (46.0, -36.0)]   # the S01b camera route on the plateau (m from centre)
RIM_SPOTS = [(6, "point", 11), (-2, "stand", 12), (-10, "point", 13), (-18, "stand", 14), (-26, "point", 15)]


def rim_positions():
    cx, cy_ = nw.peak_centre("itakhuli")
    out = []
    for a_deg, pose, seed in RIM_SPOTS:
        a = math.radians(a_deg)
        r = 61.0 + (seed % 3) * 0.6
        out.append((cx + math.cos(a) * r, cy_ + math.sin(a) * r / 0.92))
    return out


def build_cliff_soldiers(coll, rng, end, target=(900.0, 150.0)):
    """Ahom soldiers on the plateau's north-east rim, pointing at the river (S01b, held on screen in the left third)."""
    cx, cy_ = nw.peak_centre("itakhuli")
    objs = []
    for (a_deg, pose, seed), (x, y) in zip(RIM_SPOTS, rim_positions()):
        z = nw.height(x, y)
        f = kit.make_figure(f"RimMan{seed}", coll, "ahom", seed=seed, pose=pose, armed=(pose == "stand"))
        tx, ty = target[0] - x, target[1] - y
        f.location = (x, y, z)
        f.rotation_euler = (0, 0, math.atan2(-tx, ty) + rng.uniform(-0.15, 0.15))
        f.scale = (KS, KS, KS)
        kit.animate_idle(f, rng, 1, end, amount=0.025)
        objs.append(f)
    return objs


# ============================================================ boats
def make_sources(coll):
    a_src = [sk.make_ahom_boat(f"AhomSrc{i}", coll, length=9.0, seed=i) for i in (1, 2, 3)]
    a_moor = [sk.make_ahom_boat(f"AhomMoor{i}", coll, length=9.0, seed=20 + i, prow_kind="ahom") for i in (1, 2)]
    m_src = [sk.make_mughal_boat(f"MughalSrc{i}", coll, length=32.0, guns=16, seed=i) for i in (1, 2, 3)]
    for b, _ in a_src + a_moor + m_src:
        hide_tree(b)
    return a_src, a_moor, m_src


def ahom_flotilla(coll, src, rng, end, n=13):
    """The Ahom boats of S01b: they swing round (a U-turn through north, a few the other way) and row upstream."""
    boats = []
    v, om = 30.0, 0.50
    for i in range(n):
        s_boat, s_oars = src[i % len(src)]
        root, amap = clone_tree(s_boat, f"Fl{i}", coll)
        root.scale = (FL_K, FL_K, FL_K)
        oars = [(amap[o], sx) for o, sx in s_oars]
        # position at mid-turn (heading north or south), spread over the river west of the narrows
        x_m = 950.0 + 700.0 * (i / (n - 1)) + rng.uniform(-40, 40)
        side_ccw = (i % 5 == 3)
        s_off = rng.uniform(-40, 200) if not side_ccw else rng.uniform(80, 240)
        y_m = nw.river_cy(x_m) + s_off
        t_m = (4.0 + 12.0 * (i / (n - 1)) + rng.uniform(-1.2, 1.2)) * (end / (30.0 * FPS))
        t_m = 7.5 + 4.5 * (i / (n - 1)) + rng.uniform(-0.6, 0.6)
        sgn = -1.0 if side_ccw else 1.0
        dt = 1.0 / FPS * 6

        def heading(t):
            if not side_ccw:
                return max(0.0, min(math.pi, math.pi / 2 - om * (t - t_m)))
            return max(math.pi, min(TAU, 3 * math.pi / 2 + om * (t - t_m)))
        # integrate from mid-turn both ways
        pts = {}
        T_end = end / FPS
        x, y = x_m, y_m
        t = t_m
        pts[t_m] = (x, y)
        while t < T_end + dt:
            h = heading(t)
            x += v * math.cos(h) * dt
            y += v * math.sin(h) * dt
            t += dt
            pts[round(t, 4)] = (x, y)
        x, y = x_m, y_m
        t = t_m
        while t > -dt:
            h = heading(t)
            x -= v * math.cos(h) * dt
            y -= v * math.sin(h) * dt
            t -= dt
            pts[round(t, 4)] = (x, y)
        samples = []
        for t in sorted(pts):
            f = round(t * FPS) + 1
            if f < 1 or f > end + 6:
                continue
            h = heading(t)
            samples.append((f, pts[t][0], pts[t][1], h))
        key_boat_path(root, samples, rng, bob=0.5, roll=0.03)
        row_oars(oars, 1, end, period=rng.randint(34, 42), rng=rng, calm=1.0)
        boats.append((root, samples))
    return boats


def ahom_moored(coll, src, rng, end, x0=-100.0):
    """Seven Ahom boats waiting at the south bank below Itakhuli (S02), in two ranks, bows toward the Mughals."""
    boats = []
    plan = [(0, 0.0), (0, 58.0), (0, 118.0), (0, 176.0),            # rank, x offset
            (1, 28.0), (1, 88.0), (1, 146.0)]
    for i, (rank, dx) in enumerate(plan):
        s_boat, s_oars = src[i % len(src)]
        root, amap = clone_tree(s_boat, f"Mo{i}", coll)
        root.scale = (K, K, K)
        oars = [(amap[o], sx) for o, sx in s_oars]
        x = x0 + dx + rng.uniform(-4, 4)
        ys = shore_y(x)
        y = ys + 17.0 + rank * 19.0 + rng.uniform(-1.5, 1.5)
        head = math.pi + 0.22 + rng.uniform(-0.08, 0.08)                    # bow west-north-west, angled out from the bank
        root.location = (x, y, 0.0)
        root.rotation_euler = (0, 0, head - math.pi / 2)
        samples = [(f, x, y, head) for f in range(1, end + 12, 12)]
        key_boat_path(root, samples, rng, bob=0.3, roll=0.02)
        row_oars(oars, 1, end, period=rng.randint(70, 90), rng=rng, swing=0.2, lift=0.06, calm=1.0)   # idle dipping
        boats.append(root)
    return boats


def make_sails(coll):
    """Library meshes for a mast + plain square sail (cloth colour, no emblem): full, half-set and furled.  Kit metres,
    origin at the deck centre line, bow +Y; they are parented to each Mughal boat (which carries the KM scale)."""
    kit.PALETTE["sail_cloth"] = (0.90, 0.84, 0.70)
    kit.PALETTE["sail_cloth_dk"] = (0.74, 0.67, 0.52)
    out = {}
    for kind, (z0, z1) in (("full", (6.4, 15.2)), ("half", (10.5, 15.2)), ("furled", (14.0, 15.2))):
        mb = kit.MB()
        mb.seg((0, 4.0, 3.2), (0, 4.0, 17.8), 0.3, 0.2, "plank", sides=6)                 # mast
        mb.seg((-6.4, 4.0, 15.4), (6.4, 4.0, 15.4), 0.18, 0.18, "plank", sides=5)          # yard
        if kind == "furled":
            mb.box(kit.T(0, 4.25, 14.7) @ kit.S(11.6, 0.9, 1.1), "sail_cloth_dk")
        else:
            h = z1 - z0
            mb.box(kit.T(0, 4.35, (z0 + z1) / 2 + h * 0.22) @ kit.Rx(0.07) @ kit.S(11.8, 0.12, h * 0.55), "sail_cloth")
            mb.box(kit.T(0, 4.35, (z0 + z1) / 2 - h * 0.22) @ kit.Rx(-0.09) @ kit.S(11.8, 0.12, h * 0.55), "sail_cloth_dk")
            mb.seg((-5.9, 4.4, z0 + 0.1), (5.9, 4.4, z0 + 0.1), 0.1, 0.1, "plank", sides=4)  # boom of the foot
        ob = mb.obj(f"LibSail_{kind}", coll)
        kit.hide_source(ob)
        out[kind] = ob
    return out


def mughal_fleet(coll, src, rng, end, puff_src, t_reveal=14.3, sails=None):
    """28 big Mughal boats in a loose, staggered, irregular mass coming up the river.  The leader is at x ~ +150 when
    the film says "Behind them comes the war fleet"; before that the whole fleet is west of the camera's views."""
    boats = []
    n = 34
    placed = []
    for i in range(n):
        u = i / (n - 1)
        for _try in range(600):
            xr = -(u ** 1.25) * 1350.0 + rng.uniform(-90, 90) + (0.0 if i else 40.0)
            lane = rng.uniform(-90.0, 230.0)
            if all(math.hypot(xr - a, lane - b) > 135.0 for a, b in placed):
                break
        placed.append((xr, lane))
    for k, (xr, lane) in enumerate(placed):
        s_boat, s_oars = src[k % len(src)]
        root, amap = clone_tree(s_boat, f"Mu{k}", coll)
        root.scale = (KM, KM, KM)
        oars = [(amap[o], sx) for o, sx in s_oars]
        if sails:
            kind = ("full", "half", "half", "furled")[k % 4]
            sob = bpy.data.objects.new(f"Mu{k}_Sail", sails[kind].data)
            coll.objects.link(sob)
            sob.parent = root
        vM = rng.uniform(36.0, 44.0)
        hjit = rng.uniform(-0.2, 0.2)
        samples = []
        for f in range(1, end + 14, 12):
            t = (f - 1) / FPS
            x = 0.0 + xr + vM * (t - t_reveal)
            y = nw.river_cy(x) + lane * (0.8 if x < -1200 else 1.0)
            samples.append((f, x, y, math.atan(cy_slope(x)) + hjit))
        key_boat_path(root, samples, rng, bob=0.5, roll=0.012)
        row_oars(oars, 1, end, period=rng.randint(56, 70), rng=rng, swing=0.22, lift=0.07, calm=1.0)
        boats.append((root, samples, xr))
    # bow guns on the leaders: bursts of white smoke from just after the reveal
    L = 32.0 * KM
    pn = 0
    f_rev = int(t_reveal * FPS)
    for root, samples, xr in boats:
        if xr < -900:
            continue
        for ev in range(rng.randint(3, 5)):
            f0 = rng.randint(max(2, f_rev - 60), end - 70)
            fi = min(len(samples) - 1, max(0, (f0 - 1) // 12))
            fx, x, y, h = samples[fi]
            for j in range(rng.randint(2, 3)):
                born = f0 + j * 4 + rng.randint(0, 3)
                ob = kit.instance(puff_src[pn % len(puff_src)], f"MuSmoke{pn}", coll, (0, 0, 0), scale=0.0)
                ob.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
                ch, sh = math.cos(h), math.sin(h)
                bx = x + ch * L * 0.46 + rng.uniform(-6, 6)
                by = y + sh * L * 0.46 + rng.uniform(-6, 6)
                p0 = (bx + math.cos(h + 1.57) * rng.uniform(-8, 8), by + math.sin(h + 1.57) * rng.uniform(-8, 8), 20.0 + rng.uniform(0, 6))
                vel = (4.5 + rng.uniform(-1, 1), rng.uniform(-1.2, 1.2), rng.uniform(1.0, 2.2))
                kit.animate_puff(ob, born, end, p0, vel, s0=6.0, s1=rng.uniform(17.0, 27.0), grow=22.0, drag=0.5, step=6,
                                 fade=(born + 70 + rng.randint(0, 30), born + 150 + rng.randint(0, 40)))
                pn += 1
    return boats


def bank_hillside(info, coll, rng, x_lo=-300.0, x_hi=430.0, n=1000):
    """Lush planting on the lower north face of Itakhuli above the moored boats (the S02 hillside), plus lighter colour
    for the bare slope there."""
    lib = info["lib"]
    ob = bpy.data.objects["Terrain"]
    me = ob.data
    names = [m.name for m in me.materials]
    mi = {k: names.index(k) for k in ("hill_a", "hill_c", "hill_b", "dirt") if k in names}
    out = []
    k = 0
    for _ in range(n * 6):
        if k >= n:
            break
        x = rng.uniform(x_lo, x_hi)
        ys = shore_y(x)
        y = ys - rng.uniform(6.0, 260.0)
        z = nw.height(x, y)
        if z < 2.0 or z > 330.0 or nw.bar_mask(x, y) > 0.05:
            continue
        if math.hypot(x - 300.0, y + 252.0) < 75.0:                      # keep the camera's arrival path clear
            continue
        r = rng.random()
        if r < 0.22:
            src, sc = lib.bamboo[k % len(lib.bamboo)], rng.uniform(0.75, 1.1)
        elif r < 0.38:
            src, sc = lib.banana[k % len(lib.banana)], rng.uniform(1.2, 1.8)
        elif r < 0.52:
            src, sc = lib.areca[k % len(lib.areca)], rng.uniform(0.85, 1.15)
        elif r < 0.68:
            src, sc = lib.tree[k % len(lib.tree)], rng.uniform(0.7, 1.0)
        else:
            src, sc = lib.bush[k % len(lib.bush)], rng.uniform(0.9, 1.7)
        out.append(kit.instance(src, f"BankHill{k}", coll, (x, y, z - 0.4 * sc), rot_z=rng.uniform(0, TAU), scale=sc))
        k += 1
    for poly in me.polygons:
        c = poly.center
        if x_lo - 40 < c.x < x_hi + 40 and 0.0 < c.z < 330.0 and c.y < shore_y(c.x) - 4.0 and c.y > shore_y(c.x) - 280.0:
            if names[poly.material_index] in ("forest_floor", "hill_d", "hill_b", "hill_a", "hill_c"):
                q = (int(c.x * 0.11) * 7 + int(c.y * 0.13) * 3) % 7
                poly.material_index = (mi["hill_c"], mi["hill_a"], mi["hill_b"], mi["hill_c"], mi["dirt"], mi["hill_a"], mi["hill_b"])[q]
    return out


def bank_soldiers_and_plants(coll, lib, rng, end, x0=-100.0):
    """Standing Ahom soldiers on the sand beside the moored boats, and bank plants, as in the S02 still."""
    out = []
    for i, dx in enumerate((-30.0, 0.0, 38.0, 96.0, 150.0, 205.0)):
        x = x0 + dx + rng.uniform(-6, 6)
        ys = shore_y(x)
        y = ys - rng.uniform(5, 14)
        z = max(nw.height(x, y), 0.0)
        f = kit.make_figure(f"BankMan{i}", coll, "ahom", seed=30 + i, pose="stand")
        f.location = (x, y, z)
        f.rotation_euler = (0, 0, math.atan2(0.0, 1.0) + rng.uniform(-0.5, 0.5))    # facing the river (+Y), mostly
        f.scale = (K, K, K)
        kit.animate_idle(f, rng, 1, end, amount=0.03)
        out.append(f)
    # plants on the bank strip
    for i in range(34):
        x = x0 - 70 + rng.uniform(0, 340)
        ys = shore_y(x)
        y = ys - rng.uniform(16, 70)
        z = nw.height(x, y)
        if z < 0.8 or nw.bar_mask(x, y) > 0.05:
            continue
        r = rng.random()
        if r < 0.3:
            src, sc = lib.banana[i % 4], rng.uniform(1.0, 1.5)
        elif r < 0.5:
            src, sc = lib.bamboo[i % 4], rng.uniform(0.7, 1.0)
        elif r < 0.62:
            src, sc = lib.areca[i % 4], rng.uniform(0.8, 1.0)
        else:
            src, sc = lib.bush[i % len(lib.bush)], rng.uniform(0.8, 1.5)
        out.append(kit.instance(src, f"BankPlant{i}", coll, (x, y, z - 0.2), rot_z=rng.uniform(0, TAU), scale=sc))
    for i in range(30):
        x = x0 - 80 + rng.uniform(0, 380)
        ys = shore_y(x)
        y = ys - rng.uniform(3, 30)
        z = nw.height(x, y)
        if z > 0.4:
            out.append(kit.instance(lib.grass[i % 4], f"BankGrass{i}", coll, (x, y, z - 0.1), rot_z=rng.uniform(0, TAU),
                                    scale=rng.uniform(1.2, 2.0)))
    return out


# ============================================================ entry point
def restyle_shelter(parts):
    """Earth floor (same colour as the plateau), shaded golden-brown roof underside, duller straw for the mat."""
    kit.PALETTE["thatch_under"] = (0.40, 0.27, 0.13)
    lin = kit.srgb_to_linear

    def paint(name, rgb):
        m = bpy.data.materials.get(name)
        if m:
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (*lin(rgb), 1)
            m.diffuse_color = (*lin(rgb), 1)
    paint("soil", kit.PALETTE["dirt"])
    paint("thatch_gold", (0.74, 0.57, 0.27))
    paint("thatch_gold2", (0.62, 0.46, 0.22))
    paint("mat_a", (0.68, 0.55, 0.32))
    paint("mat_b", (0.55, 0.44, 0.26))
    under = kit.mat("thatch_under")
    me = parts["shelter"].data
    me.materials.append(under)
    idx = len(me.materials) - 1
    n = 0
    for p in me.polygons:
        if p.normal.z < -0.35 and me.materials[p.material_index].name in ("thatch_gold", "thatch_gold2", "mat_a", "mat_b"):
            p.material_index = idx
            n += 1
    return n


def hide_distractions(info):
    """No cotton-ball clouds (they sat below the skyline in these views) and no village huts (read as orange tiles)."""
    n = 0
    for ob in list(bpy.data.objects):
        if ob.name.startswith(("Puff", "Wisp", "Hut_", "VPlant_", "BeachBoat_", "Cliff", "Boulder")):
            ob.hide_render = True
            ob.hide_viewport = True
            n += 1
    return n


def lift_forest():
    """Lighter canopy and forest floor so the shaded forests are not near-black (colour values, not the grade)."""
    lin = kit.srgb_to_linear
    for name, k in (("leaf_a", 1.45), ("leaf_b", 1.35), ("leaf_c", 1.5), ("leaf_d", 1.25)):
        m = bpy.data.materials.get(name)
        if m and name in kit.PALETTE:
            c = tuple(min(1.0, v * k) for v in kit.PALETTE[name])
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin(c), 1)
    m = bpy.data.materials.get("forest_floor")
    if m:
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin((0.26, 0.36, 0.16)), 1)


def calm_water():
    """Less mirror-like river so the low sun does not blow it out to white (material values only, not the grade)."""
    sea = bpy.data.materials.get("Sea")
    if sea:
        b = sea.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.8
        b.inputs["Specular IOR Level"].default_value = 0.03


def set_afternoon_sun(azimuth=245.0, elevation=23.0, colour=(1.0, 0.74, 0.46), energy=8.5):
    """Low warm late-afternoon sun in the west-south-west (azimuth = bearing the light comes FROM)."""
    sun = bpy.data.objects["Sun"]
    az, el = math.radians(azimuth), math.radians(elevation)
    to_sun = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
    sun.data.color = colour
    sun.data.energy = energy
    calm_water()
    lift_forest()
    return to_sun


def build_hook(info, end, t_reveal=14.3):
    """Add every hook asset to the built narrows set. `end` is the last frame. Returns a dict of what was made."""
    rng = random.Random(21)
    sk.register_palette()
    kit.fx_materials()
    lib = info["lib"]
    coll = kit.new_collection("Hook")
    out = {}
    out["hidden"] = hide_distractions(info)
    for ob in info.get("garden", []):                                   # replaced by the denser garden below
        bpy.data.objects.remove(ob, do_unlink=True)
    out["slope_changed"], out["slope_plants"] = restyle_cleared_slope(info, rng, coll)
    out["shelter_root"], out["shelter_parts"] = build_shelter(coll, rng, end)
    out["roof_under"] = restyle_shelter(out["shelter_parts"])
    out["garden"] = build_garden(coll, lib, rng)
    out["rim"] = build_cliff_soldiers(coll, rng, end)
    a_src, a_moor, m_src = make_sources(coll)
    puffs = [kit.make_puff(f"LibHookPuff{i}", coll, seed=60 + i, m="smoke") for i in range(4)]
    for p in puffs:
        kit.hide_source(p)
    sails = make_sails(coll)
    out["flotilla"] = ahom_flotilla(coll, a_src, rng, end)
    out["moored"] = ahom_moored(coll, a_moor, rng, end)
    out["bank"] = bank_soldiers_and_plants(coll, lib, rng, end)
    out["hillside"] = bank_hillside(info, coll, rng)
    out["mughal"] = mughal_fleet(coll, m_src, rng, end, puffs, t_reveal=t_reveal, sails=sails)
    return out
