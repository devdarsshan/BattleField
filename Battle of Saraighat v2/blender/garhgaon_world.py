"""Set C of the Saraighat film: Garhgaon, the Ahom capital (S08a dry, S08b in heavy rain).

Laid out to match frames/S08a.jpeg and S08b.jpeg: a thatched three-tier timber palace on a raised earthen plinth with a
picket fence round the top, a palisade gateway with a watch deck and green banners, Mughal soldiers, a town of huts and
forest round it, bamboo, areca palms, faceted green hills, a forest road climbing into the hills on the right where a small
royal party walks away (S08a, "The king flees into the hills"); then the same place in rain: low light, wet mud, puddles,
sagging Mughal tents with huddled soldiers (S08b).

Coordinates: metres, Z up, ground near 0. The palace stands on the plinth (top at PLINTH_Z) north of the gate; the
camera looks north-east from the south-west. Everything is parts from saraighat_kit / assam_flora / colachel_kit.

  build(coll, F, ...) -> info dict         build the whole set; F = dict of key frames (see court_film.py)
  height(x, y)                            terrain height (for placing things and for the camera)
  key_lighting(F)                         sun / sky / cloud / ground colours / rain keyed for the dry -> rain change
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector, noise

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import saraighat_kit as sk                      # noqa: E402  (puts the Colachel kit on sys.path)
import colachel_kit as kit                      # noqa: E402
import assam_flora as fl                        # noqa: E402
import saraighat_look as look                   # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz   # noqa: E402

FPS = 24
TAU = math.tau

PAL = {
    "gh_grass":     (0.27, 0.39, 0.15),
    "gh_grass_dk":  (0.21, 0.32, 0.12),
    "gh_grass_lt":  (0.33, 0.45, 0.18),
    "gh_hill":      (0.30, 0.42, 0.19),
    "gh_hill_dk":   (0.23, 0.34, 0.15),
    "gh_hill_far":  (0.50, 0.60, 0.44),
    "gh_hill_far2": (0.58, 0.67, 0.52),
    "road_dirt":    (0.56, 0.41, 0.26),
    "road_dirt_dk": (0.48, 0.34, 0.21),
    "gh_forest":    (0.22, 0.34, 0.14),
    "cloud_day":    (0.95, 0.96, 0.98),
}
for _k, _v in PAL.items():
    kit.PALETTE.setdefault(_k, _v)

# ------------------------------------------------------------------ layout
PLINTH = (-17.0, 11.0, -3.0, 21.0)          # x0, x1, y0, y1 of the plinth top
PLINTH_LO = (-21.0, 15.0, -6.5, 25.0)       # the lower step
PLINTH_Z = 4.4
LOW_Z = 2.0
PALACE_AT = (-4.5, 12.0)
GATE_AT = (12.0, -9.5)
FENCE_Y = -9.5                               # the palisade line the gate stands in
ROAD = [(-30, -40), (-14, -31), (-2, -23), (8, -17), (16, -13.5), (24, -10), (33, -3), (38, 8), (46, 20), (58, 31),
        (74, 40), (94, 50), (118, 66), (145, 84), (175, 104)]
GATE_SPUR = [(GATE_AT[0], GATE_AT[1] - 1.0), (14.5, -14.0)]
CAMERA_PATH = []                              # camera positions, set by court_film (rain keep-out)


def _n(x, y, s, o=0.0):
    return noise.noise(Vector((x / s + o, y / s - o, o * 0.37)))


def _ss(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def _rect_dist(x, y, r):
    dx = max(r[0] - x, 0.0, x - r[1])
    dy = max(r[2] - y, 0.0, y - r[3])
    return math.hypot(dx, dy)


def _seg_dist(px, py, a, b):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy)))
    return math.hypot(px - ax - vx * t, py - ay - vy * t)


def road_dist(x, y, hw=3.4):
    """Distance outside the road's edge (negative on the road)."""
    best = 1e9
    for a, b in zip(ROAD, ROAD[1:]):
        best = min(best, _seg_dist(x, y, a, b) - hw)
    best = min(best, _seg_dist(x, y, *GATE_SPUR) - 2.6)
    return best


def base_height(x, y):
    h = 0.55 * _n(x, y, 38.0, 1.3) + 0.18 * _n(x, y, 9.0, 2.1)
    # rolling hills: close ones to the east and north (the forest road climbs into them), high far ranges behind
    r = math.hypot(x - 10.0, y - 6.0)
    ridge = (1.0 - abs(_n(x, y, 95.0, 7.7))) ** 2
    ridge2 = (1.0 - abs(_n(x, y, 55.0, 3.1))) ** 2
    east = _ss(30.0, 120.0, 0.9 * x + 0.35 * y)
    north = _ss(55.0, 150.0, y - 0.15 * x)
    h += east * (7.0 + 26.0 * ridge2 + 8.0 * _n(x, y, 30.0, 5.5))
    h += north * (10.0 + 34.0 * ridge + 6.0 * _n(x, y, 35.0, 4.4))
    far = _ss(150.0, 330.0, r)
    h += far * (14.0 + 46.0 * ridge)
    return h


def height(x, y):
    h = base_height(x, y)
    d1 = _rect_dist(x, y, PLINTH)
    d2 = _rect_dist(x, y, PLINTH_LO)
    zp = LOW_Z * (1.0 - min(1.0, d2 / 1.6)) + (PLINTH_Z - LOW_Z) * (1.0 - min(1.0, d1 / 1.8))
    sw = min(1.0, zp / 0.8)
    h = h * (1.0 - sw) + zp * sw
    rd = road_dist(x, y)
    if rd < 0.0:
        h -= 0.22
    return h


# ------------------------------------------------------------------ terrain
def _axis(edges, steps):
    out = []
    for (a, b), s in zip(zip(edges, edges[1:]), steps):
        n = max(1, round((b - a) / s))
        out += [(a + (b - a) * i / n, (b - a) / n) for i in range(n)]
    out.append((edges[-1], steps[-1]))
    return out


def make_terrain(coll, seed=3):
    rng = random.Random(seed)
    xs = _axis([-330, -130, -50, -28, 22, 60, 140, 330], [26, 7, 2.6, 1.0, 2.6, 6, 8])
    ys = _axis([-300, -110, -55, -12, 36, 90, 330], [26, 7, 2.6, 1.0, 2.6, 8])
    bm = bmesh.new()
    grid = []
    for j, (y, sy) in enumerate(ys):
        row = []
        for i, (x, sx) in enumerate(xs):
            jx = jy = 0.0
            if 0 < i < len(xs) - 1 and 0 < j < len(ys) - 1:
                jx, jy = rng.uniform(-0.3, 0.3) * sx, rng.uniform(-0.3, 0.3) * sy
            px, py = x + jx, y + jy
            row.append(bm.verts.new((px, py, height(px, py))))
        grid.append(row)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    mats = ["gh_grass", "gh_grass_dk", "gh_grass_lt", "plinth", "plinth_dk", "road_dirt", "road_dirt_dk", "gh_hill",
            "gh_hill_dk", "gh_hill_far", "gh_hill_far2"]
    for f in bm.faces:
        x, y, z = f.calc_center_median()
        dlow = _rect_dist(x, y, PLINTH_LO)
        rd = road_dist(x, y)
        if dlow < 1.7:
            m = "plinth" if f.normal.z > 0.93 else "plinth_dk"
        elif rd < 0.4 * _n(x, y, 2.5, 4.2):
            m = "road_dirt" if _n(x, y, 4.0, 2.2) > -0.1 else "road_dirt_dk"
        elif z > 70:
            m = "gh_hill_far2" if _n(x, y, 40.0, 3.3) > 0.1 else "gh_hill_far"
        elif z > 34:
            m = "gh_hill_far" if _n(x, y, 30.0, 9.1) > 0.0 else "gh_hill"
        elif z > 9:
            k = _n(x, y, 22.0, 4.5)
            m = "gh_hill" if k > -0.1 else "gh_hill_dk"
        else:
            k = _n(x, y, 10.0, 5.5)
            m = "gh_grass_lt" if k > 0.35 else ("gh_grass_dk" if k < -0.25 else "gh_grass")
        f.material_index = mats.index(m)
    me = bpy.data.meshes.new("Terrain")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(kit.mat(m))
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new("Terrain", me)
    coll.objects.link(ob)
    return ob


# ------------------------------------------------------------------ helpers
def _key(ob, path, frame, value=None, index=-1):
    if value is not None:
        setattr(ob, path, value)
    ob.keyframe_insert(path, frame=frame, index=index)


def _flutter(ob, rng, f0, f1, amount=0.08, every=(14, 24)):
    base = ob.rotation_euler.copy()
    f = f0 + rng.randint(0, 10)
    while f <= f1:
        ob.rotation_euler = (base.x, base.y, base.z + rng.uniform(-amount, amount))
        ob.keyframe_insert("rotation_euler", frame=f)
        f += rng.randint(*every)
    ob.rotation_euler = base


def place(src, name, coll, loc, rot=0.0, scale=1.0, ground=True):
    x, y, z = loc
    if ground:
        z = height(x, y) + z
    return kit.instance(src, name, coll, (x, y, z), rot_z=rot, scale=scale)


def _fence_segments(coll, src_long, p0, p1, name, lift=-0.05, seglen=5.0):
    """Instances of a library fence along p0 -> p1, each lowered to the lower ground of its two ends."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    n = max(1, int(round(d.length / seglen)))
    ang = math.atan2(d.y, d.x)
    out = []
    for i in range(n):
        a = p0 + d * (i / n)
        b = p0 + d * ((i + 1) / n)
        z = min(height(a.x, a.y), height(b.x, b.y), height((a.x + b.x) / 2, (a.y + b.y) / 2)) + lift
        ob = kit.instance(src_long, f"{name}{i}", coll, (a.x, a.y, z), rot_z=ang, scale=(d.length / n / seglen, 1, 1))
        out.append(ob)
    return out


def _on_plinth(x, y, pad=0.0):
    return _rect_dist(x, y, PLINTH_LO) <= pad


# ------------------------------------------------------------------ build
def build(coll_root, F, end, rng_seed=11):
    """Build Garhgaon. coll_root: parent collection. F: key frames (dict): walk0, light0, light1, rain_on, tents0,
    tents1. Returns a dict of the parts the film needs."""
    rng = random.Random(rng_seed)
    fl.register_palette()
    sk.register_court_palette()
    c_terr = kit.new_collection("GH_Terrain", coll_root)
    c_flora = kit.new_collection("GH_Flora", coll_root)
    c_town = kit.new_collection("GH_Town", coll_root)
    c_people = kit.new_collection("GH_People", coll_root)
    c_lib = kit.new_collection("GH_Lib", coll_root)
    c_rain = kit.new_collection("GH_Rain", coll_root)
    c_sky = kit.new_collection("GH_Sky", coll_root)
    info = {}
    info["terrain"] = make_terrain(c_terr)

    # ---- library sources (hidden)
    lib = fl.build_library(c_lib, nvar=6)
    src_fence_pal = sk.make_palisade_fence("Lib_Palisade", c_lib, length=5.0, h=2.5, pointed=True, seed=2)
    kit.hide_source(src_fence_pal)
    src_fence_pic = sk.make_palisade_fence("Lib_Picket", c_lib, length=5.0, h=1.25, pointed=False, seed=3)
    kit.hide_source(src_fence_pic)
    src_puddle = [sk.make_puddle(f"Lib_Puddle{i}", c_lib, r=1.0, seed=i) for i in range(3)]
    src_mud = [sk.make_puddle(f"Lib_Mud{i}", c_lib, r=1.0, seed=10 + i, mud=True) for i in range(2)]
    src_bush = [sk.make_round_bush(f"Lib_Bush{i}", c_lib, seed=i, size=1.0) for i in range(6)]
    src_hut = [kit.make_hut_gable(f"Lib_Hut{i}", c_lib, w=4.4, d=3.6, h=2.2, seed=i) for i in range(3)]
    for ob in src_puddle + src_mud + src_bush + src_hut:
        kit.hide_source(ob)

    # ---- the palace on its plinth
    palace = sk.make_ahom_palace("Palace", c_town, w=14.0, d=7.0, seed=1)
    palace.location = (PALACE_AT[0], PALACE_AT[1], PLINTH_Z)
    palace.rotation_euler.z = math.pi
    palace.scale = (1.35, 1.35, 1.35)
    info["palace"] = palace

    # picket fence round the top of the plinth: front and left side lengths, a gap by the porch steps
    px0, px1, py0, py1 = -15.2, 9.6, -1.4, 19.5
    z0 = PLINTH_Z
    for name, p0, p1 in (("FenceFrontL", (px0, py0), (0.2, py0)), ("FenceFrontR", (4.8, py0), (px1, py0)),
                         ("FenceRight", (px1, py0), (px1, py1)), ("FenceBack", (px1, py1), (px0, py1)),
                         ("FenceLeft", (px0, py1), (px0, py0))):
        _fence_segments(c_town, src_fence_pic, p0, p1, name, lift=-0.0)

    # the stair up the front of the plinth (11 steps of 0.4 m) with timber rails
    sm = MB()
    for i in range(11):
        yy = -8.2 + 0.5 * i
        zt = 0.4 * (i + 1)
        sm.box(T(2.9, yy + 0.25, (zt - 0.3) / 2) @ S(3.2, 0.5, zt + 0.3), "plinth")
        sm.box(T(2.9, yy + 0.02, zt - 0.03) @ S(3.2, 0.06, 0.09), "wood_pal_dk")
    for sx in (-1, 1):
        sm.seg((2.9 + sx * 1.75, -8.2, 0.9), (2.9 + sx * 1.75, -2.8, 5.0), 0.08, 0.08, "wood_pal_dk", sides=5)
        sm.seg((2.9 + sx * 1.75, -8.2, 0.0), (2.9 + sx * 1.75, -8.2, 1.1), 0.1, 0.1, "wood_pal_dk", sides=5)
    sm.obj("PlinthStair", c_town)

    # ---- the palisade line with the gateway, banners
    gx, gy = GATE_AT
    gate = sk.make_gatehouse("Gate", c_town, w=3.2, deck_z=4.8)
    gate.location = (gx, gy, height(gx, gy) - 0.05)
    gate.rotation_euler.z = math.pi
    info["gate"] = gate
    _fence_segments(c_town, src_fence_pal, (-12.0, gy), (gx - 3.6, gy), "PalL")
    _fence_segments(c_town, src_fence_pal, (gx + 3.6, gy), (gx + 11.0, gy), "PalR")
    _fence_segments(c_town, src_fence_pal, (-12.0, gy), (-12.0, gy + 8.5), "PalLBack")
    flag_g = [sk.make_banner_pole(f"Lib_Banner{i}", c_lib, colour="flag_green", h=5.2, seed=i) for i in range(1)]
    for ob in flag_g:
        kit.hide_source(ob)
    banners = []
    for i, (bx, by, rot) in enumerate(((-3.2, gy - 0.9, math.pi + 0.1), (gx + 6.3, gy - 1.6, math.pi - 0.15),
                                       (26.5, -13.0, math.pi + 0.3))):
        b = kit.instance(flag_g[0], f"Banner{i}", c_town, (bx, by, height(bx, by)), rot_z=rot)
        _flutter(b, rng, 1, end, 0.07)
        banners.append(b)
    info["banners"] = banners

    # ---- soldiers: Mughal matchlock men at the gate, on the deck and in front of the fence
    figs = []
    fi = 0

    def soldier(x, y, rot, z=0.0, seed=None, pose="stand", on_ground=True):
        nonlocal fi
        fi += 1
        ob = kit.make_figure(f"Mughal{fi}", c_people, "mughal", seed=seed if seed is not None else fi, pose=pose)
        ob.location = (x, y, (height(x, y) if on_ground else 0.0) + z)
        ob.rotation_euler.z = rot
        kit.animate_idle(ob, rng, 1, end, amount=0.025)
        figs.append(ob)
        return ob
    deck_z = height(gx, gy) - 0.05 + 4.8 + 0.07
    deck = [soldier(gx - 0.9, gy + 0.1, math.pi + 0.15, z=4.85), soldier(gx + 1.0, gy + 0.1, math.pi - 0.1, z=4.85)]
    info["deck_soldiers"] = deck
    info["gate_soldiers"] = [soldier(gx - 1.9, gy - 1.3, math.pi + 0.25), soldier(gx + 2.1, gy - 1.5, math.pi - 0.1),
                             soldier(gx + 0.2, gy - 3.2, math.pi + 0.5),
                             soldier(gx + 7.8, gy - 2.0, math.pi - 0.3)]
    info["front_soldiers"] = [soldier(-10.5, -17.8, math.pi + 0.4), soldier(-7.2, -17.0, math.pi + 0.2)]
    soldier(1.6, -0.6, math.pi - 0.4, z=0.0)                         # at the top of the stair
    soldier(4.2, -0.5, math.pi + 0.2, z=0.0)

    # ---- town: huts among the trees
    hut_spots = [(-33, 24, -0.3), (-44, 14, 0.2), (-24, 38, 0.0)]
    for i, (x, y, r) in enumerate(hut_spots):
        place(src_hut[i % 3], f"Hut{i}", c_town, (x, y, 0.0), rot=r, scale=1.35)

    # ---- the plants (instances of the shared library)
    pts_tree, pts_palm, pts_bamboo, pts_banana, pts_bush, pts_grass = [], [], [], [], [], []
    keep = [(gx, gy, 9.0), (-4.5, 12.0, 16.0)]

    def free(x, y, pad=0.0, road=4.5, tall=True):
        if _rect_dist(x, y, PLINTH_LO) < 2.6 + pad:
            return False
        if tall and (_rect_dist(x, y, (-48, 50, -64, -14)) == 0 or _rect_dist(x, y, (-48, 19, -64, -4)) == 0):
            return False                                                   # keep the view to the gate and palace open
        if road_dist(x, y) < road:
            return False
        for (kx, ky, kr) in keep:
            if math.hypot(x - kx, y - ky) < kr + pad:
                return False
        if _rect_dist(x, y, (-14, 22, -20, -4)) < 1.5 and x < gx + 14:      # the forecourt in front of the palisade
            return False
        return True
    tries = 0
    while len(pts_tree) < 340 and tries < 8000:
        tries += 1
        x, y = rng.uniform(-110, 175), rng.uniform(-75, 150)
        if not free(x, y):
            continue
        h = height(x, y)
        dens = 1.0 if (abs(x - 10) > 28 or y > 24) else 0.45
        if rng.random() > dens:
            continue
        sc = rng.uniform(0.42, 0.62) * (1.0 + 0.5 * _ss(10, 60, h))
        pts_tree.append((x, y, h - 0.2, rng.uniform(0, TAU), sc))
    tries = 0
    while len(pts_palm) < 70 and tries < 4000:
        tries += 1
        x, y = rng.uniform(-60, 120), rng.uniform(-50, 90)
        if not free(x, y, 1.0):
            continue
        pts_palm.append((x, y, height(x, y) - 0.2, rng.uniform(0, TAU), rng.uniform(0.55, 0.8)))
    for (x, y) in ((-22, 8), (-24, 14), (-19, 20), (-28, 17), (-21, 27)):       # bamboo left of the plinth
        pts_bamboo.append((x + rng.uniform(-1, 1), y, height(x, y) - 0.2, rng.uniform(0, TAU), rng.uniform(0.5, 0.62)))
    for (x, y) in ((19, 12), (23, 16), (-8, 29), (4, 31), (-24, -8), (-27, -3), (-22, -1)):
        pts_bamboo.append((x, y, height(x, y) - 0.2, rng.uniform(0, TAU), rng.uniform(0.5, 0.65)))
    tries = 0
    while len(pts_banana) < 24 and tries < 3000:
        tries += 1
        x, y = rng.uniform(-55, 70), rng.uniform(-40, 45)
        if not free(x, y, 1.0, 5.0):
            continue
        pts_banana.append((x, y, height(x, y) - 0.2, rng.uniform(0, TAU), rng.uniform(0.45, 0.7)))
    # foreground shrubs: a row along the bottom of the S08 frame and at the camera side
    for i in range(30):
        x = rng.uniform(-58, -4)
        y = rng.uniform(-50, -36) + 0.12 * (x + 30)
        if road_dist(x, y) < 6.0:
            continue
        pts_bush.append((x, y, height(x, y) - 0.2, rng.uniform(0, TAU), rng.uniform(2.6, 5.0)))
    tries = 0
    while len(pts_bush) < 130 and tries < 4000:
        tries += 1
        x, y = rng.uniform(-60, 110), rng.uniform(-45, 80)
        if not free(x, y, 0.0, 4.0, tall=False):
            continue
        pts_bush.append((x, y, height(x, y) - 0.1, rng.uniform(0, TAU), rng.uniform(1.3, 3.0)))
    tries = 0
    while len(pts_grass) < 260 and tries < 6000:
        tries += 1
        x, y = rng.uniform(-60, 90), rng.uniform(-50, 70)
        if not free(x, y, 0.0, 3.4, tall=False) and rng.random() > 0.2:
            continue
        pts_grass.append((x, y, height(x, y) - 0.1, rng.uniform(0, TAU), rng.uniform(0.3, 0.55)))
    fl.scatter_instances(c_flora, lib.tree, pts_tree, "Tree")
    for o in fl.scatter_instances(c_flora, lib.areca, pts_palm, "Palm"):
        o.scale = (o.scale.x * 0.5, o.scale.y * 0.5, o.scale.z * 1.05)
    for o in fl.scatter_instances(c_flora, lib.bamboo, pts_bamboo, "Bamboo"):
        o.scale = (o.scale.x * 0.5, o.scale.y * 0.5, o.scale.z * 1.0)
    fl.scatter_instances(c_flora, lib.banana, pts_banana, "Banana")
    fl.scatter_instances(c_flora, src_bush, pts_bush, "Bush")
    fl.scatter_instances(c_flora, lib.grass, pts_grass, "Grass")
    info["counts"] = dict(tree=len(pts_tree), palm=len(pts_palm), bamboo=len(pts_bamboo), banana=len(pts_banana),
                          bush=len(pts_bush), grass=len(pts_grass))

    # ---- the royal party walking away up the forest road (S08a), brisk, the white parasol held over the king
    start = (22.0, -9.0)
    path = [(24, -10), (33, -3), (38, 8), (46, 20), (58, 31), (74, 40), (94, 50), (118, 66), (145, 84)]
    members = [("ahom_king", (0.0, 0.0), False, "King"), ("ahom", (1.0, -0.6), False, "Umbrella"),
               ("ahom", (-0.9, -1.9), False, "AttA"), ("ahom", (0.7, -2.9), False, "AttB")]
    party = []
    for kind, (ox, oy), armed, nm in members:
        root, parts = sk.make_walker_as(f"Party_{nm}", c_people, kind, seed=5 + len(party), armed=armed)
        way = [(start[0] + ox, start[1] + oy)] + [(x + ox, y + oy) for x, y in path]
        root.location = (way[0][0], way[0][1], height(*way[0]))
        root.rotation_euler.z = math.atan2(way[1][1] - way[0][1], way[1][0] - way[0][0]) - math.pi / 2
        root.keyframe_insert("location", frame=1)
        root.keyframe_insert("rotation_euler", frame=1)
        kit.animate_walk(root, parts, way, height, start=F["walk0"], end=end, stride_frames=15, swing=0.4, speed=1.9)
        party.append(root)
        if nm == "Umbrella":
            umb = sk.make_royal_umbrella("Parasol", c_people, h=2.45, r=0.85)
            umb.parent = root
            umb.location = (-0.5, 0.0, 0.0)
    info["party"] = party

    # ---- rain curtain (visible only in S08b), a scrolling streak field with a hole round the camera path
    info["rain"] = make_rain_field(c_rain, rng, F)
    info["puddles"] = add_puddles(coll_root, c_lib, rng, F)

    # ---- wet-camp props: tents, huddled soldiers, soldiers walking in, puddles and mud
    tents, seated, walkers = build_camp(c_people, c_town, c_lib, rng, F, end, src_puddle, src_mud, info)
    info["tents"], info["seated"], info["walkers"] = tents, seated, walkers

    # ---- sky: low-poly clouds (day white -> storm grey, keyed by key_lighting)
    clouds = []
    for i in range(11):
        c = kit.make_cloud(f"Cloud{i}", c_sky, seed=i, size=rng.uniform(1.4, 2.4))
        x, y = rng.uniform(-120, 260), rng.uniform(90, 300)
        c.location = (x, y, rng.uniform(60, 120))
        c.rotation_euler.z = rng.uniform(0, 3)
        c.visible_shadow = False
        clouds.append(c)
    info["clouds"] = clouds
    info["figs"] = figs
    return info


def make_rain_field(coll, rng, F, half=60.0, count=6500, centre=(8.0, -4.0)):
    """Rain streaks in a 2*half square, stacked twice (0-60 m, 60-120 m) so the field can scroll down 60 m and jump back
    without a visible seam. A clear zone round the camera keeps streaks off the lens. Alpha and scroll are keyed."""
    m = kit.mat("rain_gh", (0.66, 0.70, 0.76))
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = 0.0
    b.inputs["Emission Color"].default_value = (*kit.srgb_to_linear((0.70, 0.74, 0.80)), 1)
    b.inputs["Emission Strength"].default_value = 0.12
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    mb = MB()
    pts = []
    while len(pts) < count:
        x, y = rng.uniform(-half, half), rng.uniform(-half, half)
        wx, wy = centre[0] + x, centre[1] + y
        if any(math.hypot(wx - cx, wy - cy) < 11.0 for cx, cy, cz in CAMERA_PATH):
            continue
        pts.append((x, y, rng.uniform(0, 60.0)))
    for stack in (0.0, 60.0):
        for x, y, z in pts:
            mb.box(T(x, y, z + stack) @ Rx(0.14) @ S(0.018, 0.018, rng.uniform(1.0, 2.0)), "rain_gh")
    ob = mb.obj("Rain", coll)
    ob.location = (centre[0], centre[1], 0.0)
    ob.visible_shadow = False
    ob.data.materials.clear()
    ob.data.materials.append(m)
    period = 150
    ob.location.z = 0.0
    ob.keyframe_insert("location", index=2, frame=1)
    ob.location.z = -60.0
    ob.keyframe_insert("location", index=2, frame=1 + period)
    _linear_cycle(ob, "location", 2)
    return ob


def _linear_cycle(ob, path, index):
    """Make an object's keyed channel linear and cyclic (works with layered actions too)."""
    try:
        act = ob.animation_data.action
        curves = []
        if hasattr(act, "fcurves"):
            curves = list(act.fcurves)
        else:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        curves += list(cb.fcurves)
        for fc in curves:
            if fc.data_path == path and fc.array_index == index:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                if not any(md.type == "CYCLES" for md in fc.modifiers):
                    fc.modifiers.new("CYCLES")
    except Exception as e:                                                   # noqa: BLE001
        print("cycle fail", e)


def build_camp(c_people, c_town, c_lib, rng, F, end, src_puddle, src_mud, info):
    """Mughal tents pitched on the forecourt (they grow in as the rain comes), soldiers walking in and huddling, puddles
    and mud patches that appear on the ground."""
    tents, seated, walkers = [], [], []
    tent_src = [sk.make_sag_tent(f"Lib_Tent{i}", c_lib, w=3.8, length=4.8, h=2.5, sag=0.4, seed=i) for i in range(3)]
    for t in tent_src:
        kit.hide_source(t)
    spots = [(-16.0, -20.5, 2.55, 1.25, 0), (17.0, -13.5, 2.35, 1.0, 1), (23.0, 5.5, 2.0, 1.0, 2),
             (-7.0, -14.0, 2.7, 1.0, 1), (29.0, 12.0, 1.9, 1.0, 0)]
    t0, t1 = F["tents0"], F["tents1"]
    for i, (x, y, rot, sc, si) in enumerate(spots):
        z = height(x, y) - 0.05
        tent = kit.instance(tent_src[si], f"Tent{i}", c_town, (x, y, z), rot_z=rot, scale=sc)
        tent.scale = (0.001, 0.001, 0.001)
        tent.keyframe_insert("scale", frame=1)
        ta = t0 + i * 5
        tent.keyframe_insert("scale", frame=ta)
        tent.scale = (sc * 1.0, sc * 1.0, sc * 1.1)
        tent.keyframe_insert("scale", frame=ta + 14)
        tent.scale = (sc, sc, sc)
        tent.keyframe_insert("scale", frame=ta + 22)
        tents.append(tent)
        # a pair huddled under the front of the tent
        fwd = Vector((-math.sin(rot), math.cos(rot)))
        for k, off in enumerate((-0.55, 0.55)):
            side = Vector((fwd.y, -fwd.x))
            p = Vector((x, y)) + fwd * (2.3 * sc + 0.1) + side * off * sc
            s = kit.make_figure(f"Huddle{i}_{k}", c_people, "mughal", seed=40 + i * 2 + k, pose="bench")
            s.location = (p.x, p.y, height(p.x, p.y) + 0.0)
            s.rotation_euler.z = rot + math.pi + rng.uniform(-0.3, 0.3)
            s.hide_render = True
            s.keyframe_insert("hide_render", frame=1)
            s.hide_render = False
            s.keyframe_insert("hide_render", frame=ta + 8)
            kit.animate_idle(s, rng, ta + 8, end, amount=0.02)
            seated.append(s)
    # soldiers who walk to the tents (they vanish into them; the seated ones appear)
    wk = [((-1.9, -2.2), (-9.5, -17.5)), ((1.4, -2.0), (-6.0, -14.5)), ((0.5, -3.4), (16.0, -12.0))]
    for i, (off, tgt) in enumerate(wk):
        gx, gy = GATE_AT
        root, parts = sk.make_walker_as(f"WalkIn{i}", c_people, "mughal", seed=70 + i, armed=True)
        a = (gx + off[0], gy + off[1])
        way = [a, tgt]
        root.location = (a[0], a[1], height(*a))
        root.rotation_euler.z = math.atan2(tgt[1] - a[1], tgt[0] - a[0]) - math.pi / 2
        root.hide_render = True
        root.keyframe_insert("hide_render", frame=1)
        root.keyframe_insert("location", frame=1)
        root.keyframe_insert("rotation_euler", frame=1)
        walkers.append((root, parts, way))
    return tents, seated, walkers


def animate_walkers(info, F, end):
    """The soldiers who walk to the tents: appear at the gate at the start of the rain and walk, then vanish."""
    for i, (root, parts, way) in enumerate(info["walkers"]):
        s = F["rain_on"] - 20 + i * 14
        e = s + 110
        root.hide_render = False
        root.keyframe_insert("hide_render", frame=s)
        root.hide_render = True
        root.keyframe_insert("hide_render", frame=e + 1)
        for ch in (root,):
            pass
        kit.animate_walk(root, parts, way, height, start=s, end=e, stride_frames=14, swing=0.4, speed=1.5)
        # animate_walk keys the leg swing then resets; the root already carries the 'hidden' keyframes above


# ------------------------------------------------------------------ lighting: dry -> rain
DRY = dict(sun_energy=2.0, sun_color=(0.96, 0.88, 0.74), sky_mix=0.92, sky_strength=0.80, cloud=(0.60, 0.62, 0.67))
WET = dict(sun_energy=0.45, sun_color=(0.78, 0.84, 0.94), sky_mix=1.0, sky_strength=0.42, cloud=(0.36, 0.38, 0.43))
WET_GROUND = {"road_dirt": (0.40, 0.27, 0.16), "road_dirt_dk": (0.34, 0.23, 0.14), "plinth": (0.48, 0.32, 0.18),
              "plinth_dk": (0.40, 0.27, 0.15), "gh_grass": (0.22, 0.36, 0.14), "gh_grass_dk": (0.17, 0.29, 0.11),
              "gh_grass_lt": (0.28, 0.42, 0.17), "gh_hill": (0.24, 0.38, 0.16), "gh_hill_dk": (0.18, 0.30, 0.13),
              "gh_hill_far": (0.34, 0.45, 0.28), "gh_hill_far2": (0.42, 0.53, 0.38)}


def _lerp(a, b, t):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    return a + (b - a) * t


def _key_mat_colour(name, rgb, frame):
    m = bpy.data.materials.get(name)
    if not m:
        return
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*kit.srgb_to_linear(rgb), 1)
    b.inputs["Base Color"].keyframe_insert("default_value", frame=frame)


def key_lighting(F, info):
    """Key the dry -> rain change between F['light0'] (dry) and F['light1'] (full rain): sun, sky, clouds, ground colours,
    rain alpha. The same objects serve both looks (one continuous move)."""
    sun = bpy.data.objects["Sun"]
    wnode = bpy.context.scene.world.node_tree
    storm = wnode.nodes["StormMix"]
    bg = next(n for n in wnode.nodes if n.bl_idname == "ShaderNodeBackground")
    f0, f1 = F["light0"], F["light1"]
    mid = (f0 + f1) // 2
    clouds_m = kit.mat("cloud")
    cb = clouds_m.node_tree.nodes["Principled BSDF"]
    cb.inputs["Emission Strength"].default_value = 0.8
    dry_ground = {k: kit.PALETTE[k] for k in WET_GROUND}
    for f, t in ((f0, 0.0), (mid, 0.55), (f1, 1.0)):
        L = {k: _lerp(DRY[k], WET[k], t) for k in DRY}
        sun.data.energy = L["sun_energy"]
        sun.data.keyframe_insert("energy", frame=f)
        sun.data.color = L["sun_color"]
        sun.data.keyframe_insert("color", frame=f)
        storm.inputs["Factor"].default_value = L["sky_mix"]
        storm.inputs["Factor"].keyframe_insert("default_value", frame=f)
        bg.inputs["Strength"].default_value = L["sky_strength"]
        bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
        cb.inputs["Base Color"].default_value = (*kit.srgb_to_linear(L["cloud"]), 1)
        cb.inputs["Base Color"].keyframe_insert("default_value", frame=f)
        cb.inputs["Emission Color"].default_value = (*kit.srgb_to_linear(L["cloud"]), 1)
        cb.inputs["Emission Color"].keyframe_insert("default_value", frame=f)
        for name, wet in WET_GROUND.items():
            _key_mat_colour(name, _lerp(dry_ground[name], wet, t), f)
    rm = bpy.data.materials["rain_gh"].node_tree.nodes["Principled BSDF"]
    for f, a in ((F["rain_on"] - 1, 0.0), (F["rain_on"] + 40, 0.3), (F["light1"], 0.42)):
        rm.inputs["Alpha"].default_value = a
        rm.inputs["Alpha"].keyframe_insert("default_value", frame=f)
    # puddles grow in with the rain
    for i, p in enumerate(info.get("puddles", [])):
        s = F["rain_on"] + 6 + (i * 9) % 70
        sc = p.scale.copy()
        p.scale = (0.001, 0.001, 1.0)
        p.keyframe_insert("scale", frame=1)
        p.keyframe_insert("scale", frame=s)
        p.scale = (sc.x, sc.y, 1.0)
        p.keyframe_insert("scale", frame=s + 60)
    # the ground colours are dry again if the clip is replayed from frame 1
    for name in WET_GROUND:
        _key_mat_colour(name, dry_ground[name], 1)


def add_puddles(coll_root, c_lib, rng, F):
    """Puddles and mud patches on the road and the forecourt (they grow in once the rain starts). Returns the objects."""
    c = kit.new_collection("GH_Puddles", coll_root)
    srcs = [bpy.data.objects[f"Lib_Puddle{i}"] for i in range(3)]
    srcm = [bpy.data.objects[f"Lib_Mud{i}"] for i in range(2)]
    out = []
    spots = [(8, -17.5, 1.3), (14, -12.5, 1.9), (22, -9.5, 1.6), (30, -5, 1.2), (36, 3, 1.5), (-2, -23, 1.6),
             (-12, -29, 1.4), (3, -19.5, 1.0), (18, -16.5, 1.3), (11, -4, 1.3), (-5, -9, 1.6), (6, -12, 1.5),
             (40, 13, 1.3), (26, -2, 1.2), (-9, -3, 1.4), (17.5, 1.5, 1.0)]
    for i, (x, y, r) in enumerate(spots):
        zz = height(x, y) + 0.07
        ob = kit.instance(srcs[i % 3], f"Puddle{i}", c, (x, y, zz), rot_z=rng.uniform(0, 3), scale=r)
        out.append(ob)
    for i in range(14):
        x, y = rng.uniform(-14, 36), rng.uniform(-30, 4)
        if road_dist(x, y) > 5.5 and not (-14 < x < 20 and -14 < y < -2):
            continue
        r = rng.uniform(1.6, 3.0)
        ob = kit.instance(srcm[i % 2], f"Mud{i}", c, (x, y, height(x, y) + 0.05), rot_z=rng.uniform(0, 3), scale=r)
        out.append(ob)
    return out
