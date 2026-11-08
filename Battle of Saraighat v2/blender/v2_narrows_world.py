"""v2 river narrows: a SIMPLE diorama of the Brahmaputra squeezed between steep green hills (Battle of Saraighat v2).

Competitor-style set: big faceted hills in flat colour patches, tree CLUMPS (not forest), a few rocks and huts, faceted
river water, a plain gradient sky.  All the detail goes into the boats and people (from saraighat_kit only).

SCALE (diorama metres, Z up, water surface z = 0)
  River half width 165 m at the narrows (x = 0), up to 260 m a kilometre away: the river reads as "squeezed".
  Hills 70-110 m, Itakhuli (south bank, left when looking downstream) about 70 m with a flat top for Lachit's shelter.
  Boats are the kit boats scaled KB = 1.4 (Ahom 12.6 m, Mughal 45 m); the shelter group and its people use KS = 1.4.
AXES
  The river runs along X; the Mughals come from the west (-X) and row east (+X).  South bank = -Y (Itakhuli), north = +Y.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import saraighat_kit as sk                                     # noqa: E402  (also puts the Colachel kit on sys.path)
import colachel_kit as kit                                     # noqa: E402
import colachel_world as cw                                    # noqa: E402
import assam_flora as fl                                       # noqa: E402
from colachel_kit import S, T, Rz                              # noqa: E402

TAU = math.tau
FPS = kit.FPS
KB = 1.9          # big Mughal boats
KA = 2.4          # small Ahom boats
KS = 1.4          # shelter group and the people on the hill
THETA = math.radians(-30.0)   # yaw of the shelter: its local +Y points almost north; the river lies to the right of that view
SHELTER_OFF = 12.0            # metres from the plateau centre toward the river
WATER_Z = 0.0

HAZE = (0.74, 0.80, 0.85)


# ------------------------------------------------------------------ small maths
def sm(x, e0, e1):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def n2(x, y, s, o=0.0):
    return noise.noise(Vector((x / s + o, y / s + o * 0.7, 0.37)))


def lerp(a, b, t):
    return a + (b - a) * t


def mix3(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))


# ------------------------------------------------------------------ the river and the land
def river_cy(x):
    return 26.0 * math.sin(x / 520.0 + 0.6)


def river_w(x):
    """Half width: tight at the narrows, opening up and finally pinching out at the far ends (hills close the view)."""
    ax = abs(x)
    w = 138.0 + 90.0 * sm(ax, 320.0, 1300.0)
    return w * (1.0 - 0.93 * sm(ax, 3300.0, 6200.0))


PX = -70.0
PY = river_cy(PX) - river_w(PX) - 112.0
FORT_OFF = 34.0                                    # the fort pad lies this far inland of the shelter plateau (along -dirv)
DIRV = (0.47, 0.88)
# domed hills: (x, side, distance of the centre beyond the bank, radius, height).  Itakhuli is the first south one.
HILLS = [
    (PX, -1, 112.0, 102.0, 66.0),
    (-430.0, -1, 100.0, 100.0, 72.0), (200.0, -1, 120.0, 112.0, 88.0), (500.0, -1, 140.0, 118.0, 64.0),
    (-720.0, -1, 140.0, 130.0, 84.0), (820.0, -1, 160.0, 130.0, 76.0), (-1050.0, -1, 170.0, 130.0, 66.0),
    (1150.0, -1, 170.0, 140.0, 70.0),
    (30.0, 1, 108.0, 108.0, 104.0), (-340.0, 1, 125.0, 108.0, 74.0), (350.0, 1, 95.0, 104.0, 72.0),
    (-660.0, 1, 150.0, 120.0, 88.0), (640.0, 1, 150.0, 118.0, 82.0), (-1000.0, 1, 170.0, 130.0, 70.0),
    (980.0, 1, 170.0, 130.0, 74.0),
    # a second, higher rank behind them (layered depth, a hazy skyline)
    (-180.0, -1, 520.0, 220.0, 130.0), (420.0, -1, 540.0, 220.0, 125.0), (-760.0, -1, 560.0, 230.0, 135.0),
    (-60.0, 1, 480.0, 220.0, 135.0), (520.0, 1, 520.0, 220.0, 135.0), (-700.0, 1, 520.0, 230.0, 130.0),
    (1100.0, -1, 560.0, 240.0, 135.0), (-1250.0, 1, 560.0, 240.0, 135.0),
]
_HILL_C = []
_TOP = [None]


def _hill_centres():
    if not _HILL_C:
        for hx, side, hd, R, H in HILLS:
            _HILL_C.append((hx, river_cy(hx) + side * (river_w(hx) + hd), R, H))
    return _HILL_C


def _natural(x, y):
    u = y - river_cy(x)
    w = river_w(x)
    d = abs(u) - w
    if d < 0:
        return 1.2 - 8.0 * sm(-d, 0.0, 28.0), d
    h = 1.2 + 0.6 * sm(d, 0.0, 18.0) + 26.0 * sm(d, 40.0, 520.0) + 36.0 * sm(d, 520.0, 1300.0)
    dome = 0.0
    for cx, cy_, R, H in _hill_centres():
        r2 = (x - cx) ** 2 + (y - cy_) ** 2
        if r2 < (2.6 * R) ** 2:
            dome += H * math.exp(-((math.sqrt(r2) / R) ** 2.3))
    h += dome * sm(d, 28.0, 140.0)
    h += 6.0 * n2(x, y, 120.0, 1.0) * sm(d, 15.0, 90.0) + 2.4 * n2(x, y, 36.0, 4.0) * sm(d, 15.0, 70.0)
    return h, d


def _bars(x, y, h):
    for bx, by, rx, ry in BARS:
        e = math.hypot((x - bx) / rx, (y - river_cy(bx) - by) / ry)
        if e < 1.0:
            h = max(h, 1.3 * (1 - sm(e, 0.55, 1.0)) - 0.3 * e)
    return h


BARS = [(380.0, -80.0, 80.0, 22.0), (-560.0, 95.0, 100.0, 26.0), (760.0, 70.0, 90.0, 24.0), (-1000.0, -60.0, 70.0, 20.0)]


def fort_centre():
    return (PX - DIRV[0] * FORT_OFF, PY - DIRV[1] * FORT_OFF)


def height(x, y):
    h, d = _natural(x, y)
    if _TOP[0] is None:
        _TOP[0] = _natural(PX, PY)[0]
    r = math.hypot(x - PX, y - PY)
    wgt = 1.0 - sm(r, 18.0, 27.0)
    fx, fy = fort_centre()
    wgt = max(wgt, 1.0 - sm(math.hypot(x - fx, y - fy), 14.0, 30.0))
    if wgt > 0:
        h = lerp(h, _TOP[0], wgt)
    return _bars(x, y, h)


def plateau_z():
    height(PX, PY)
    return _TOP[0]


def river_clear(x, y, margin=20.0):
    return abs(y - river_cy(x)) < river_w(x) - margin


def shore_y(x, side=-1):
    return river_cy(x) + side * river_w(x)


def shelter_root_matrix():
    return T(PX + 0.47 * SHELTER_OFF, PY + 0.88 * SHELTER_OFF, plateau_z()) @ Rz(THETA) @ S(KS, KS, KS)


def L(x, y, z):
    """Shelter-local (kit metres, before the KS scale) -> world."""
    return shelter_root_matrix() @ Vector((x, y, z))


# ------------------------------------------------------------------ materials
def vcol_material(name, rough=0.9, spec=0.2):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    attr = nt.nodes.new("ShaderNodeVertexColor") if False else nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    nt.links.new(attr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    return m


def _axis(lo, hi, bands):
    vals, v = [], lo
    while v < hi:
        vals.append(v)
        step = bands[-1][1]
        for lim, st in bands:
            if abs(v) < lim:
                step = st
                break
        v += step
    vals.append(hi)
    return vals


def srgb(c):
    return kit.srgb_to_linear(c)


# ------------------------------------------------------------------ terrain
def make_terrain(coll, seed=3):
    rng = random.Random(seed)
    xs = _axis(-7000.0, 7000.0, [(900, 9.0), (1500, 28.0), (3000, 90.0), (1e9, 450.0)])
    ys = _axis(-3300.0, 3300.0, [(340, 9.0), (520, 14.0), (1000, 34.0), (1500, 90.0), (1e9, 450.0)])
    # the fine band follows the river, so use bands in |y - cy| only for the inner rows (y is already centred near 0)
    nx, ny = len(xs), len(ys)
    pts = np.zeros((ny, nx, 3), np.float64)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            sx = xs[min(i + 1, nx - 1)] - xs[i] if i < nx - 1 else xs[i] - xs[i - 1]
            sy = ys[min(j + 1, ny - 1)] - ys[j] if j < ny - 1 else ys[j] - ys[j - 1]
            jx = jy = 0.0
            if 0 < i < nx - 1 and 0 < j < ny - 1:
                jx, jy = rng.uniform(-0.3, 0.3) * sx, rng.uniform(-0.3, 0.3) * sy
            px, py = x + jx, y + jy
            pts[j, i] = (px, py, height(px, py))
    bm = bmesh.new()
    verts = [[bm.verts.new(tuple(pts[j, i])) for i in range(nx)] for j in range(ny)]
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, d = verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]
            if (i + j) % 2:
                bm.faces.new((a, b, c))
                bm.faces.new((a, c, d))
            else:
                bm.faces.new((a, b, d))
                bm.faces.new((b, c, d))
    me = bpy.data.meshes.new("Terrain")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    # per-face colour: flat patches, as in the competitor look
    att = me.color_attributes.new("Col", "FLOAT_COLOR", "FACE")
    cols = np.zeros((len(me.polygons), 4), np.float32)
    for k, p in enumerate(me.polygons):
        c = p.center
        cols[k] = (*srgb(terrain_color(c.x, c.y, c.z, p.normal.z, rng)), 1.0)
    att.data.foreach_set("color", cols.ravel())
    me.materials.append(vcol_material("TerrainCol"))
    ob = bpy.data.objects.new("Terrain", me)
    coll.objects.link(ob)
    return ob


SAND = (0.80, 0.70, 0.50)
SAND_WET = (0.66, 0.58, 0.42)
GRASS_L = (0.52, 0.55, 0.27)
GRASS_M = (0.38, 0.45, 0.21)
GRASS_D = (0.22, 0.31, 0.14)
ROCK = (0.55, 0.48, 0.38)
DIRT = (0.64, 0.50, 0.30)


def terrain_color(x, y, h, nz, rng):
    u = y - river_cy(x)
    d = abs(u) - river_w(x)
    sh = rng.uniform(0.95, 1.05)
    if h < 0.9 and d < 20.0 and not (d > 6 and h > 1.0):
        c = mix3(SAND_WET, SAND, sm(h, -0.5, 1.2))
        if d > 4:
            c = SAND
    elif d < 14.0 and nz > 0.92:
        c = SAND if n2(x, y, 25.0, 2.0) > -0.3 else mix3(SAND, GRASS_L, 0.5)
    else:
        patch = 0.5 + 0.5 * n2(x, y, 70.0, 3.0)
        c = mix3(GRASS_L, GRASS_M, patch)
        c = mix3(c, GRASS_D, 0.35 + 0.35 * sm(h, 25.0, 110.0))
        if 0.45 + 0.4 * n2(x, y, 55.0, 8.0) > 0.78:
            c = mix3(c, DIRT, 0.55)
        steep = 1.0 - nz
        if steep > 0.25:
            c = mix3(c, ROCK, min(1.0, (steep - 0.25) / 0.2) * 0.85)
        if math.hypot(x - PX, y - PY) < 32.0:
            c = mix3(c, GRASS_M, 0.55)
    c = (c[0] * sh, c[1] * sh, c[2] * sh)
    # aerial perspective baked into the far ground
    r = math.hypot(x * 0.8, y)
    c = mix3(c, HAZE, 0.62 * sm(r, 1100.0, 4200.0))
    return c


# ------------------------------------------------------------------ water
WATER_SHALLOW = (0.58, 0.68, 0.60)
WATER_DEEP = (0.34, 0.48, 0.47)


def make_water(coll, frames, seed=11):
    rng = random.Random(seed)
    xs = _axis(-7000.0, 7000.0, [(900, 14.0), (1800, 34.0), (3200, 80.0), (1e9, 450.0)])
    bm = bmesh.new()
    rows = []
    for x in xs:
        cy = river_cy(x)
        w = river_w(x) + 36.0
        step = 14.0 if abs(x) < 900 else 34.0 if abs(x) < 1800 else 80.0 if abs(x) < 3200 else 450.0
        n = max(3, int(2 * w / step))
        row = []
        for k in range(n + 1):
            y = cy - w + 2 * w * k / n
            jx = rng.uniform(-0.28, 0.28) * step if 0 < k < n else 0.0
            jy = rng.uniform(-0.28, 0.28) * step * 0.7 if 0 < k < n else 0.0
            row.append(bm.verts.new((x + jx * 0.3, y + jy, WATER_Z)))
        rows.append(row)
    for ra, rb in zip(rows, rows[1:]):
        # stitch two vertex rows of different lengths by parameter
        i = j = 0
        while i < len(ra) - 1 or j < len(rb) - 1:
            ua = (i + 1) / (len(ra) - 1) if i < len(ra) - 1 else 9
            ub = (j + 1) / (len(rb) - 1) if j < len(rb) - 1 else 9
            if ua <= ub:
                bm.faces.new((ra[i], ra[i + 1], rb[j]))
                i += 1
            else:
                bm.faces.new((ra[i], rb[j + 1], rb[j]))
                j += 1
    me = bpy.data.meshes.new("River")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    att = me.color_attributes.new("Col", "FLOAT_COLOR", "FACE")
    cols = np.zeros((len(me.polygons), 4), np.float32)
    for k, p in enumerate(me.polygons):
        c = p.center
        depth = -height(c.x, c.y)
        t = sm(depth, 0.0, 9.0)
        col = mix3(WATER_SHALLOW, WATER_DEEP, t)
        shade = 1.0 + 0.07 * n2(c.x, c.y, 140.0, 4.0) + rng.uniform(-0.04, 0.04)
        col = (col[0] * shade, col[1] * shade, col[2] * shade)
        col = mix3(col, HAZE, 0.6 * sm(math.hypot(c.x * 0.8, c.y), 1100.0, 4200.0))
        cols[k] = (*srgb(col), 1.0)
    att.data.foreach_set("color", cols.ravel())
    m = vcol_material("WaterCol", rough=0.7, spec=0.12)
    me.materials.append(m)
    ob = bpy.data.objects.new("River", me)
    coll.objects.link(ob)
    ob.visible_shadow = False
    # gentle ripple: a displace modifier whose texture drifts downstream
    tex = bpy.data.textures.new("RiverTex", "CLOUDS")
    tex.noise_scale = 34.0
    drv = bpy.data.objects.new("RiverDriver", None)
    coll.objects.link(drv)
    mod = ob.modifiers.new("Ripple", "DISPLACE")
    mod.texture = tex
    mod.texture_coords = "OBJECT"
    mod.texture_coords_object = drv
    mod.strength = 0.22
    mod.mid_level = 0.5

    def keys():
        drv.location = (0, 0, 0)
        drv.keyframe_insert("location", frame=1)
        drv.location = (-90.0 * frames / FPS, 0.0, 0.0)
        drv.keyframe_insert("location", frame=frames)
    kit.keyframe_linear(keys)
    return ob


# ------------------------------------------------------------------ plants, rocks, huts
def build_library(coll):
    lib = fl.build_library(coll)
    rocks = [kit.make_rock(f"LibRock{i}", coll, seed=i, size=1.0) for i in range(4)]
    for r in rocks:
        kit.hide_source(r)
    huts = [kit.make_hut_gable(f"LibHut{i}", coll, w=3.8 + 0.4 * i, d=3.2, h=2.0, seed=i) for i in range(3)]
    for r in huts:
        kit.hide_source(r)
    return lib, rocks, huts


def _slope(x, y, e=6.0):
    return math.hypot(height(x + e, y) - height(x - e, y), height(x, y + e) - height(x, y - e)) / (2 * e)


def plant_clumps(coll, lib, rng, keepouts, n_target=300):
    """Tree clumps (5-12 trees) on the hills: a few big ones, nothing in the keep-out discs."""
    placed = []
    count = 0
    tries = 0
    k_inst = 0
    while len(placed) < n_target and tries < 14000:
        tries += 1
        x = rng.uniform(-1900.0, 1900.0)
        u = rng.uniform(-1.0, 1.0)
        y = river_cy(x) + (1 if u > 0 else -1) * (river_w(x) + rng.uniform(24.0, 620.0))
        h = height(x, y)
        if h < 6.0 or _slope(x, y) > 1.15:
            continue
        if any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in keepouts):
            continue
        if any(math.hypot(x - px, y - py) < 50.0 for px, py in placed):
            continue
        placed.append((x, y))
        nt = rng.randint(6, 14)
        rad = 15.0 + nt * 1.1
        for i in range(nt):
            a = rng.uniform(0, TAU)
            rr = rad * math.sqrt(rng.uniform(0.05, 1.0))
            tx, ty = x + math.cos(a) * rr, y + math.sin(a) * rr
            roll = rng.random()
            if roll < 0.66:
                src, sc = lib.tree[(k_inst + i) % len(lib.tree)], rng.uniform(0.8, 1.15)
            elif roll < 0.82:
                src, sc = lib.areca[i % len(lib.areca)], rng.uniform(0.7, 0.9)
            else:
                src, sc = lib.bamboo[i % len(lib.bamboo)], rng.uniform(0.6, 0.78)
            kit.instance(src, f"Tree{count}", coll, (tx, ty, height(tx, ty) - 0.4), rot_z=rng.uniform(0, TAU), scale=sc)
            count += 1
        k_inst += 1
    return placed, count


def plant_shore(coll, lib, rocks, huts, rng, keepouts):
    """Rock outcrops on the banks and hill flanks, and six small hamlets (huts) by the water; returns (huts, hamlet centres)."""
    n = 0
    for i in range(70):
        x = rng.uniform(-1400, 1400)
        side = rng.choice((-1, 1))
        dd = rng.choice((rng.uniform(-2.0, 30.0), rng.uniform(40.0, 260.0)))
        y = river_cy(x) + side * (river_w(x) + dd)
        if any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in keepouts):
            continue
        big = dd > 35
        kit.instance(rocks[i % 4], f"Rock{n}", coll, (x, y, max(0.0, height(x, y)) - 1.0), rot_z=rng.uniform(0, TAU),
                     scale=rng.uniform(7.0, 17.0) if big else rng.uniform(3.0, 7.0))
        n += 1
    out, centres = [], []
    for hx, side in ((-380.0, 1), (330.0, 1), (70.0, 1), (640.0, -1), (-260.0, -1), (-900.0, -1)):
        by = river_cy(hx) + side * (river_w(hx) + 30.0)
        centres.append((hx, by + side * 14.0))
        for k in range(5):
            x = hx + rng.uniform(-34, 34)
            y = by + side * rng.uniform(0, 14)
            if any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in keepouts):
                continue
            hut = kit.instance(huts[k % 3], f"Hut{len(out)}", coll, (x, y, height(x, y) - 0.1),
                               rot_z=rng.uniform(0, TAU), scale=2.3)
            out.append(hut)
    return out, centres


# ------------------------------------------------------------------ sky, sun, render
def setup_sky_sun(rig_c):
    """Plain gradient sky and one sun.  Returns the sun object; the film script keys the light per beat."""
    cw.setup_world()
    sun = cw.add_sun(rig_c, direction=(0.8, 0.3, -0.4), energy=8.0, color=(1.0, 0.74, 0.46), angle=7.0)
    w = bpy.context.scene.world.node_tree
    ramp = next(n for n in w.nodes if n.bl_idname == "ShaderNodeValToRGB").color_ramp
    ramp.elements[0].color = (*srgb((0.90, 0.85, 0.76)), 1)     # horizon: pale warm, matches the ground haze
    ramp.elements[1].color = (*srgb((0.72, 0.80, 0.88)), 1)
    ramp.elements[2].color = (*srgb((0.46, 0.64, 0.86)), 1)     # zenith: soft blue
    mr = next(n for n in w.nodes if n.bl_idname == "ShaderNodeMapRange")
    mr.inputs["From Max"].default_value = 0.26
    fill = cw.add_sun(rig_c, direction=(-0.2, 0.45, -0.85), energy=1.9, color=(1.0, 0.93, 0.85), angle=30.0)
    fill.name = "FillSun"
    fill.data.name = "FillSun"
    fill.data.use_shadow = False
    return sun


def setup_render(w, h, samples):
    sc = bpy.context.scene
    cw.setup_render(w, h, samples)
    ee = sc.eevee
    ee.use_raytracing = False
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92
    return sc


# ------------------------------------------------------------------ the whole set
def build_set(frames, res=(960, 540), samples=16, seed=5):
    rng = random.Random(seed)
    kit.reset_scene()
    fl.register_palette()
    sk.register_palette()
    sc = setup_render(res[0], res[1], samples)
    sc.frame_start, sc.frame_end = 1, frames
    c_terr = kit.new_collection("Terrain")
    c_water = kit.new_collection("Water")
    c_flora = kit.new_collection("Flora")
    c_rig = kit.new_collection("Rig")
    c_lib = kit.new_collection("Lib")
    out = {"rng": rng, "coll": {"terr": c_terr, "water": c_water, "flora": c_flora, "rig": c_rig, "lib": c_lib}}
    out["sun"] = setup_sky_sun(c_rig)
    out["terrain"] = make_terrain(c_terr)
    out["water"] = make_water(c_water, frames)
    lib, rocks, huts = build_library(c_lib)
    out["lib"] = lib
    # keep-outs: the hilltop with the shelter, and the bank where the Ahom boats wait (S02)
    keep = [(PX, PY, 60.0), (fort_centre()[0], fort_centre()[1], 45.0), (-20.0, river_cy(-20.0) - river_w(-20.0) - 30.0, 110.0)]
    out["keepouts"] = keep
    out["clumps"], out["n_trees"] = plant_clumps(c_flora, lib, rng, keep)
    out["huts"], out["hamlets"] = plant_shore(c_flora, lib, rocks, huts, rng, keep)
    return out
