"""Set A: the Guwahati narrows (Battle of Saraighat, 1671). Blender 5.x, EEVEE, headless-safe.

SCALE (diorama, metres, Z up, water surface at z = 0)
  The river is about 1000 m wide at the narrows and widens to about 2300 m up- and downstream. Hills are a few
  hundred metres (Itakhuli 215 m, Aswakranta 185 m). Plants and huts are exaggerated about 2.5x (trees 22-28 m,
  huts about 12 m wide, bamboo 24 m) so they read from a camera 300-900 m up, the way the Flow stills read.
  Boats, figures, ramparts and the shelter/fort come from other kit files at this same scale.

AXES
  The river runs along X and flows toward -X (west). South bank = -Y side (Itakhuli), north bank = +Y side
  (Aswakranta). Upstream is +X (east). The centreline is river_cy(x), the half width river_w(x), both exported.
  Looking downstream (the S05a / S05b view) the camera looks toward -X: Itakhuli is on the left, as in the stills.

MARKERS (empties in collection "Markers"; each one's local +Y axis points at the river)
  MK_shelter   thatched shelter spot on the Itakhuli plateau (S01a: Lachit on his mat, river view)
  MK_fort      fort spot on the same plateau, behind the shelter
  MK_narrows   the middle of the gap at the water surface (useful for cameras and boat lines)
  MK_ramp_a / MK_ramp_b  the two ends of the rampart line between Itakhuli and the next hills (S16b)

ENTRY POINTS
  build(lighting="day")            build the whole set in the current scene (resets it); returns a dict
  set_lighting("day"|"rain", frame=None)   day / overcast-rain; frame keys it for a dimming transition
  height(x, y), river_cy(x), river_w(x)    the terrain, for placing things from other files
  river_clear(x, y)                True where there is open water (keep boats here)
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat\blender"
KIT_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "Battle of Colachel", "blender"))
for _p in (KIT_DIR, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import saraighat_look as look
import colachel_kit as kit                                    # noqa: E402
import colachel_world as cw                                   # noqa: E402
import surround                                               # noqa: E402
import assam_flora as fl                                      # noqa: E402
from colachel_kit import MB, S, T, Rz, Ry                         # noqa: E402

EXTRA = {
    "forest_floor": (0.15, 0.23, 0.10),
    "hill_a":       (0.40, 0.48, 0.26),
    "hill_b":       (0.37, 0.48, 0.25),
    "hill_c":       (0.45, 0.51, 0.30),
    "hill_d":       (0.33, 0.43, 0.22),
    "plain":        (0.31, 0.40, 0.20),
    "grass_dk":     (0.33, 0.44, 0.20),
    "bank_sand":    (0.87, 0.77, 0.58),
    "bank_sand_dk": (0.80, 0.70, 0.52),
    "cliff":        (0.42, 0.39, 0.35),
    "cliff_dk":     (0.41, 0.37, 0.31),
    "cliff_lt":     (0.50, 0.46, 0.40),
    "far_hill_a":   (0.60, 0.66, 0.54),
    "far_hill_b":   (0.68, 0.72, 0.64),
    "cloud_wisp":   (0.97, 0.97, 0.96),
    "hut_wood":     (0.40, 0.31, 0.22),
    "dirt":         (0.66, 0.50, 0.34),
    "dirt_dk":      (0.58, 0.43, 0.29),
    "cloud_puff":   (0.96, 0.94, 0.91),
    "cloud_puff_dk": (0.80, 0.76, 0.72),
    "rain_streak":  (0.80, 0.83, 0.88),
}
for _k, _v in EXTRA.items():
    kit.PALETTE.setdefault(_k, _v)

TAU = math.tau


# ============================================================ small helpers
def sm(x, e0, e1):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def n2(x, y, s, o=0.0):
    return noise.noise(Vector((x / s + o, y / s - o, o * 0.37)))


# ================================================================== the river
def river_cy(x):
    a = 70 * math.sin(x / 900 + 0.4) + 40 * math.sin(x / 380 + 1.0)
    a += 240 * sm(abs(x), 500, 1700) * math.sin(x / 1050 + 0.9)
    far = 0.00005 * max(0.0, abs(x) - 1600) ** 2
    return a + (far if x > 0 else -0.8 * far)


def river_w(x):
    ax = abs(x)
    return (350.0 + 650.0 * sm(ax, 250, 1500)) * (1.0 - 0.4 * sm(ax, 4200, 6000))


def river_clear(x, y, margin=40.0):
    return abs(y - river_cy(x)) < river_w(x) - margin and abs(x) < 4500


# peaks: name -> (x, side, inland, Rf flat radius, Rb base radius, height). centre = bank + inland.
# Exaggerated on purpose (stylised diorama): the two gate hills are 0.65-0.75x the river width tall, steep-sided domes.
PEAKS = {
    "itakhuli":   (40.0, -1, 630.0, 70.0, 830.0, 700.0),     # south bank, flat top
    "aswakranta": (-40.0, +1, 640.0, 10.0, 830.0, 680.0),   # north bank, rounded
    "bluff_s1":   (1300.0, -1, 480.0, 20.0, 680.0, 420.0),
    "bluff_n1":   (1550.0, +1, 440.0, 20.0, 660.0, 440.0),
    "bluff_s2":   (-1350.0, -1, 480.0, 20.0, 680.0, 440.0),
    "bluff_n2":   (-1650.0, +1, 440.0, 20.0, 660.0, 460.0),
    "head_s3":    (-2800.0, -1, 300.0, 20.0, 700.0, 420.0),
    "head_n3":    (-3350.0, +1, 300.0, 20.0, 720.0, 460.0),
    "head_n4":    (2800.0, +1, 300.0, 20.0, 700.0, 420.0),
    "head_s4":    (3400.0, -1, 300.0, 20.0, 720.0, 450.0),
    "head_n5":    (-4400.0, +1, 150.0, 20.0, 900.0, 520.0),
    "head_s5":    (4700.0, -1, 150.0, 20.0, 900.0, 520.0),
}


def peak_centre(name):
    x, side, inland, *_ = PEAKS[name]
    return x, river_cy(x) + side * (river_w(x) + inland)


# Village pockets: name -> (x, side, inland, radius). inland < 0 puts the centre inside the river: the village sits on
# a raised sand spit (a BARS entry is generated for each) that reaches out from the bank, as in S05a.
VILLAGES = {
    "north_up":   (480.0, +1, -110.0, 190.0),      # spit + terrace on the north bank, upstream of Aswakranta (S05a right)
    "south_up":   (590.0, -1, -110.0, 190.0),      # spit + terrace on the south bank, upstream of Itakhuli (S05a left)
    "north_lee":  (-640.0, +1, -70.0, 190.0),      # downstream of Aswakranta
    "south_lee":  (-540.0, -1, -70.0, 190.0),      # downstream of Itakhuli
    "south_far":  (1900.0, -1, 120.0, 180.0),
    "north_far":  (2300.0, +1, 200.0, 170.0),
}

# sandbars: (x, lateral offset from centreline, half length along X, half width across, top height[, edge start])
# mid-river bars sit at a fraction of the local half width; spits are anchored on the bank.
BARS = [
    (-900.0, -0.40 * river_w(-900.0), 230.0, 110.0, 1.3),
    (1200.0, -0.20 * river_w(1200.0), 380.0, 110.0, 1.2),      # island upstream
    (-1500.0, +0.35 * river_w(-1500.0), 330.0, 120.0, 1.3),
    (2700.0, +0.20 * river_w(2700.0), 420.0, 130.0, 1.2),
    (-2300.0, -0.30 * river_w(-2300.0), 360.0, 110.0, 1.2),
    # sand spits reaching out from the banks (dry grass tufts, S05a foreground)
    (330.0, river_w(330.0) - 110.0, 150.0, 150.0, 1.5),
    (1450.0, -(river_w(1450.0) - 150.0), 170.0, 190.0, 1.5),
    (1700.0, river_w(1700.0) - 150.0, 160.0, 150.0, 1.4),
    (-260.0, -(river_w(-260.0) - 100.0), 130.0, 120.0, 1.4),
]
for _n, (_vx, _side, _in, _R) in VILLAGES.items():
    if _in < 0:     # village spit: a raised shelf with a defined edge (the terrace the huts stand on)
        BARS.append((_vx, _side * (river_w(_vx) + _in), _R * 1.2, _R * 1.0, 4.0, 0.55))


def bar_mask(x, y):
    return _bar(x, y)[0]


def _bar(x, y):
    s = y - river_cy(x)
    m, top = 0.0, 1.2
    for bar in BARS:
        bx, off, L, Wd, tp = bar[:5]
        e0 = bar[5] if len(bar) > 5 else 0.1
        d = math.hypot((x - bx) / L, (s - off) / Wd)
        if d < 1.0:
            mm = 1 - sm(d, e0, 1.0)
            if mm > m:
                m, top = mm, tp
    return m, top


def pocket_mask(x, y):
    s = y - river_cy(x)
    m = 0.0
    for vx, side, inland, R in VILLAGES.values():
        c = side * (river_w(vx) + inland)
        d = math.hypot(x - vx, (s - c) * 1.15) / R
        if d < 1.0:
            m = max(m, 1 - sm(d, 0.6, 1.0))
    return m


def peak_mask(x, y, only=None):
    m = 0.0
    for name, (px, side, inland, Rf, Rb, H) in PEAKS.items():
        cx = px
        cyy = river_cy(px) + side * (river_w(px) + inland)
        d = math.hypot(x - cx, (y - cyy) * 0.92)
        if d < Rb:
            m = max(m, (1 - sm(d, Rf, Rb)))
    return m


def height(x, y):
    cy = river_cy(x)
    w = river_w(x)
    s = y - cy
    a = abs(s)
    t = a - w
    ax = abs(x)
    q = 1 - sm(ax, 500, 2400)                       # 1 in the narrows, 0 far away
    # --- channel bed and banks
    if t < 0:
        u = a / w
        z = -(12.0 * (1 - u * u) ** 0.8) + 0.5 * n2(x, y, 60, 2) * (1 - u * u)
        z += 40.0 * sm(ax, 5600, 6400)               # the far channel closes behind the headlands
        plain = z
    else:
        plain = 0.35 * sm(t, 0, 6) + 1.7 * sm(t, 0, 40) + 1.6 * sm(t, 40, 160) + 0.6 * n2(x, y, 40, 3) * sm(t, 10, 60)
        plain += 40.0 * sm(ax, 5600, 6400)
        z = plain
    # --- hills
    if t > -90:
        tt = max(t, 0.0)
        ramp = 330 + 550 * (1 - q)
        t0 = 70 + 520 * (1 - q)
        kk = sm(tt, t0, t0 + ramp)
        ridge = 1 - abs(n2(x, y, 650, 1.7))
        ridge2 = 1 - abs(n2(x, y, 230, 4.2))
        rel = kk * (70 + 230 * ridge ** 1.4 + 60 * ridge2 + 170 * q)
        rel += sm(tt, 1500, 3600) * (200 + 380 * ridge ** 2)          # tall faceted mountains far behind the forest
        pm = peak_mask(x, y)
        hill = 0.0
        if pm > 0:
            best, bh = 0.0, 0.0
            for name, (px, side, inland, Rf, Rb, H) in PEAKS.items():
                cyy = river_cy(px) + side * (river_w(px) + inland)
                d = math.hypot(x - px, (y - cyy) * 0.92)
                if d < Rb:
                    pmk = 1 - sm(d, Rf, Rb)
                    if pmk > best:
                        best, bh = pmk, H
            hill = bh * best + 0.03 * bh * n2(x, y, 110, 0.9) * best * (1 - best) * 4
            if best > 0.995:
                hill = bh + 0.2 * n2(x, y, 6, 1.1)
        pk = pocket_mask(x, y)
        z = plain + (rel * (1 - pm) * (1 - pk) * sm(t, 25, 130) + hill * (1 - 0.9 * pk)) * sm(t, -90, 25)
    # --- sandbars, spits and village shelves
    bm, top = _bar(x, y)
    if bm > 0:
        top = top + 0.25 * n2(x, y, 30, 5)
        if z < top:
            z += bm * (top - z)
    # --- keep the outer edge of the world above the far plane
    ex = max(sm(ax, 6500, 8800), sm(abs(y), 4300, 5800))
    return 3.0 + (z - 3.0) * (1 - ex)


# ============================================================ terrain mesh
def _axis(lo, hi, bands, coarse):
    vals, v = [], lo
    while v < hi:
        vals.append(v)
        step = coarse
        for a, b, st in bands:
            if a <= v < b:
                step = st
                break
        v += step
    return vals + [hi]


REFINE_X = []       # extra finer grid bands (a, b, step) along X / Y, tried before the default bands (empty = the original mesh)
REFINE_Y = []


def make_terrain(coll, seed=3):
    rng = random.Random(seed)
    xs = _axis(-9000.0, 9000.0, list(REFINE_X) + [(-1500, 1500, 18.0), (-3500, 3500, 55.0)], 160.0)
    ys = _axis(-6000.0, 6000.0, list(REFINE_Y) + [(-1500, 1500, 18.0), (-3200, 3200, 55.0)], 160.0)
    verts = []
    grid = []
    bm = bmesh.new()
    for j, y in enumerate(ys):
        row = []
        for i, x in enumerate(xs):
            jx = jy = 0.0
            if 0 < i < len(xs) - 1 and 0 < j < len(ys) - 1:
                stx = xs[i + 1] - xs[i]
                sty = ys[j + 1] - ys[j]
                jx, jy = rng.uniform(-0.3, 0.3) * stx, rng.uniform(-0.3, 0.3) * sty
            px, py = x + jx, y + jy
            row.append(bm.verts.new((px, py, height(px, py))))
        grid.append(row)
    mats = ["sand_wet", "bank_sand", "plain", "forest_floor", "hill_a", "hill_b", "hill_c", "hill_d", "cliff",
            "cliff_dk", "bank_sand_dk", "grass_dk", "dirt", "dirt_dk"]
    mi = {m: i for i, m in enumerate(mats)}
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c2, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            fs = [bm.faces.new(tri) for tri in (((a, b, c2), (a, c2, d)) if (i + j) % 2 == 0 else ((a, b, d), (b, c2, d)))]
            for f in fs:
                f.normal_update()
            cx = (a.co.x + b.co.x + c2.co.x + d.co.x) / 4
            cyv = (a.co.y + b.co.y + c2.co.y + d.co.y) / 4
            cz = (a.co.z + b.co.z + c2.co.z + d.co.z) / 4
            t = abs(cyv - river_cy(cx)) - river_w(cx)
            slope = max(math.acos(max(-1, min(1, f.normal.z))) for f in fs)
            bmk = bar_mask(cx, cyv)
            pmx = peak_mask(cx, cyv)
            pkm = pocket_mask(cx, cyv)
            dist = math.hypot(cx, cyv)
            near = 1 - sm(dist, 1500, 3800)
            wob = 14.0 * n2(cx, cyv, 90.0, 4.0)
            if cz < 0.5 and t < 5:
                m = "sand_wet"
            elif bmk > 0.15 and cz > 2.2 and pmx < 0.2:
                m = "grass_dk" if n2(cx, cyv, 60.0, 7.0) > 0.1 else "plain"          # grassy top of a village spit
            elif bmk > 0.15 and cz < 2.2 and pmx < 0.2:
                m = "grass_dk" if (bmk > 0.75 and n2(cx, cyv, 50.0, 3.0) > 0.25) else "bank_sand"
            elif pmx > 0.985:
                m = "dirt" if n2(cx, cyv, 30.0, 5.0) > -0.2 else "dirt_dk"
            elif t < 75 + 120 * pkm + wob and cz < 5.0:
                m = "bank_sand" if n2(cx, cyv, 80.0, 9.0) > -0.5 else "bank_sand_dk"
            elif slope > 1.4 and cz > 8 and n2(cx, cyv, 70.0, 6.0) > -0.25:
                m = "cliff" if n2(cx, cyv, 38.0, 2.0) > 0 else "cliff_dk"       # coherent rock patches, not speckle
            elif cz < 7 and t < 500 and slope < 0.6:
                m = "plain"
            elif rng.random() < near * 0.97:
                m = "forest_floor"
            else:
                m = rng.choice(("hill_a", "hill_b", "hill_c", "hill_d", "hill_a", "hill_c"))
            for f in fs:
                f.material_index = mi[m]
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


# ================================================================== the river
RIVER_SHALLOW = (0.44, 0.50, 0.38)
RIVER_DEEP = (0.37, 0.45, 0.39)
RIVER_EDGE = (0.52, 0.52, 0.40)
FLOW = (-3.0, 0.0)                                       # m/s, toward -X (downstream)


def make_river(coll, rig_c, frames):
    """The kit's faceted water (colachel_world.make_faceted_sea) with river colours, one big slow swell and a
    gentle drift downstream instead of sea swell."""
    old = (cw.SEA_SHALLOW, cw.SEA_DEEP, cw.SEA_FOAM)
    cw.SEA_SHALLOW, cw.SEA_DEEP, cw.SEA_FOAM = RIVER_SHALLOW, RIVER_DEEP, RIVER_EDGE
    try:
        sea = cw.make_faceted_sea(coll, rig_c, frames, box=(-6500.0, 6500.0, -2900.0, 2900.0),
                                  depth_fn=lambda x, y: -height(x, y) * 2.2, step=20.0, far_step=160.0,
                                  detail_box=(-2400.0, 2400.0, -1300.0, 1300.0), name="River", seed=11)
    finally:
        cw.SEA_SHALLOW, cw.SEA_DEEP, cw.SEA_FOAM = old
    sea.visible_shadow = False
    # tame the sea modifiers into river ripples and re-aim their drift down the river
    for mod in sea.modifiers:
        if mod.name == "SwellA":
            mod.strength, mod.texture.noise_scale = 0.3, 160.0
        elif mod.name == "SwellB":
            mod.strength, mod.texture.noise_scale = 0.5, 55.0
        elif mod.name == "Storm":
            mod.strength = 0.0
    for nm in ("SwellA", "SwellB", "Storm"):
        drv = bpy.data.objects.get(nm + "Driver")
        if drv:
            drv.animation_data_clear()
            sp = 1.0 if nm == "SwellA" else 1.6
            def keys(drv=drv, sp=sp):
                drv.location = (0, 0, 0)
                drv.keyframe_insert("location", frame=1)
                drv.location = (FLOW[0] * sp * frames / kit.FPS, FLOW[1], 0)
                drv.keyframe_insert("location", frame=frames)
            kit.keyframe_linear(keys)
    mat = sea.data.materials[0]
    cw._sock(mat.node_tree.nodes["StormMix"].inputs, "B_Color").default_value = (*kit.srgb_to_linear((0.33, 0.38, 0.33)), 1)
    b = mat.node_tree.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Specular IOR Level"].default_value = 0.2
    # flow streaks: stretch the per-vertex shade along the river so the surface reads as moving water
    me = sea.data
    att = me.color_attributes["Col"] if "Col" in me.color_attributes else me.attributes["Col"]
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    cols = np.empty(len(att.data) * 4, np.float32)
    att.data.foreach_get("color", cols)
    cols = cols.reshape(-1, 4)
    if len(cols) == n:
        for i in range(n):
            f = 1.0 + 0.10 * n2(co[i, 0], co[i, 1], 260.0, 8.0) + 0.06 * n2(co[i, 0] * 0.25, co[i, 1] * 2.0, 90.0, 3.0)                 + 0.10 * ((i * 2654435761 % 1000) / 500.0 - 1.0)
            cols[i, :3] *= f
        att.data.foreach_set("color", cols.ravel())
    return sea


# ================================================================ rocks, cloud
def make_cliff(name, coll, seed=0, size=22.0):
    """A rock stack: several fused, rounded faceted lumps in grey-brown (softer than a polyhedron)."""
    rng = random.Random(seed)
    mb = MB()
    for k in range(rng.randint(4, 6)):
        r = size * rng.uniform(0.5, 0.85)
        off = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * size * 0.5
        mb.ico(T(off + Vector((0, 0, r * 0.7))) @ S(1.1, 1.0, rng.uniform(1.1, 1.7)) @ Rz(rng.uniform(0, 3)),
               rng.choice(("cliff", "cliff", "cliff_dk", "cliff_lt")), r=r, sub=2, jitter=0.12, rng=rng)
    return mb.obj(name, coll)


def puff_material():
    for nm, em in (("cloud_puff", 0.12), ("cloud_puff_dk", 0.06)):
        m = kit.mat(nm)
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Roughness"].default_value = 1.0
        b.inputs["Alpha"].default_value = 0.9
        b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
        b.inputs["Emission Strength"].default_value = em
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return m


def make_cloud_puff(name, coll, seed=0, size=1.0):
    """Small soft cumulus: many overlapping rounded lumps, warm-grey underside, white crown."""
    rng = random.Random(seed)
    mb = MB()
    n = rng.randint(5, 7)
    for k in range(n):                                  # underside row
        u = k / (n - 1) - 0.5
        r = size * rng.uniform(38, 58) * (1.0 - 0.55 * abs(u))
        mb.ico(T(u * size * 170, rng.uniform(-18, 18) * size, r * 0.45) @ S(1.0, 0.9, 0.7) @ Rz(rng.uniform(0, 3)),
               "cloud_puff_dk", r=r, sub=2, jitter=0.08, rng=rng)
    for k in range(rng.randint(4, 6)):                  # crown
        r = size * rng.uniform(32, 50)
        mb.ico(T(rng.uniform(-70, 70) * size, rng.uniform(-14, 14) * size, size * rng.uniform(34, 62)) @ S(1.0, 0.9, 0.82),
               "cloud_puff", r=r, sub=2, jitter=0.08, rng=rng)
    ob = mb.obj(name, coll)
    puff_material()
    ob.visible_shadow = False
    return ob


def wisp_material():
    m = kit.mat("cloud_wisp")
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Alpha"].default_value = 0.32
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Emission Color"].default_value = (*kit.srgb_to_linear((0.97, 0.97, 0.96)), 1)
    b.inputs["Emission Strength"].default_value = 0.55
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def make_wisp(name, coll, seed=0, size=1.0):
    """Low cloud wisp for hilltops: a flat cluster of translucent white faceted blobs."""
    rng = random.Random(seed)
    mb = MB()
    for k in range(rng.randint(5, 8)):
        r = size * rng.uniform(40, 80)
        off = Vector((rng.uniform(-110, 110), rng.uniform(-35, 35), rng.uniform(-6, 10))) * size
        mb.ico(T(off) @ S(1.0, 0.7, 0.32) @ Rz(rng.uniform(0, 3)), "cloud_wisp", r=r, sub=1, jitter=0.16, rng=rng)
    ob = mb.obj(name, coll)
    wisp_material()
    ob.visible_shadow = False
    return ob


# ============================================================== vegetation
def _slope(x, y, z0=None):
    z0 = height(x, y) if z0 is None else z0
    return max(abs(height(x + 6, y) - z0), abs(height(x, y + 6) - z0)) / 6.0, z0


ZONES = [  # (half length X, depth from bank, spacing, scale, chunk)
    (1300, 900, 22.0, 2.0, 250.0),
    (2600, 1500, 36.0, 2.9, 500.0),
    (5500, 2800, 105.0, 4.6, 900.0),
    (9000, 5200, 190.0, 7.0, 1800.0),
]


def plant_forest(coll, lib, rng, density=1.0, markers=None):
    """Dense forest on every bank and hill, in four rings of falling detail (near zone is full resolution)."""
    bakers = [fl.Baker(z[4]) for z in ZONES]
    keep_out = markers or []
    stats = {}
    prev = (0, 0)
    for zi, (X, D, sp0, sc0, chunk) in enumerate(ZONES):
        sp = sp0 / math.sqrt(density)
        bk = bakers[zi]
        n = 0
        x = -X
        while x < X:
            xj = x + rng.uniform(-0.4, 0.4) * sp
            w = river_w(xj)
            cyc = river_cy(xj)
            for side in (-1, 1):
                tt = 0.0
                while tt < D:
                    ttj = tt + rng.uniform(-0.4, 0.4) * sp
                    tt += sp
                    if abs(xj) < prev[0] and ttj < prev[1]:
                        continue
                    if ttj < 4:
                        continue
                    y = cyc + side * (w + ttj)
                    z = height(xj, y)
                    if z < 1.6:
                        continue
                    pk = pocket_mask(xj, y)
                    if bar_mask(xj, y) > 0.05:
                        continue
                    pmk = peak_mask(xj, y)
                    if zi < 2:
                        sl, _ = _slope(xj, y, z)
                        if sl > 2.4:
                            continue
                    else:
                        sl = 0.0
                    if any(math.hypot(xj - mx, y - my) < mr for mx, my, mr in keep_out):
                        continue
                    if zi >= 2 and z > 430 + 70 * n2(xj, y, 300.0, 3.0):          # tree line: bare olive peaks
                        continue
                    # flat plateau tops stay clear (a garden is planted round the edge separately)
                    if pmk > 0.985:
                        continue
                    sc = sc0 * rng.uniform(0.85, 1.25)
                    rot = rng.uniform(0, TAU)
                    r = rng.random()
                    if zi >= 2:
                        src = lib.far[n % len(lib.far)]
                    else:
                        grove = n2(xj, y, 150.0, 5.5)
                        near_water = ttj < 380
                        if pk > 0.7:
                            if r < 0.6:
                                continue
                            src = (lib.banana if r < 0.8 else lib.areca)[n % 4]
                        elif grove > 0.3 and r < 0.55:
                            src = lib.bamboo[n % len(lib.bamboo)]
                            sc *= rng.uniform(0.8, 1.1)
                        elif r < (0.14 if near_water else 0.07):
                            src = lib.areca[n % len(lib.areca)]
                            sc *= 0.8
                        elif r < (0.2 if near_water else 0.1) and zi == 0:
                            src = lib.banana[n % len(lib.banana)]
                        else:
                            src = lib.tree[n % len(lib.tree)]
                    bk.add(src, xj, y, z - 0.6 * sc, rot, sc)
                    if zi < 2 and rng.random() < 0.75 and pk < 0.2:        # understory plants between the trees
                        a2, d2 = rng.uniform(0, TAU), rng.uniform(7, 15) * sc0
                        bx, by = xj + math.cos(a2) * d2, y + math.sin(a2) * d2
                        bz = height(bx, by)
                        if bz > 1.6 and bar_mask(bx, by) < 0.05:
                            bk.add(lib.bush[n % len(lib.bush)], bx, by, bz - 0.2, rng.uniform(0, TAU), rng.uniform(1.0, 1.6) * sc0 * 0.8)
                    n += 1
            x += sp
        prev = (X, D)
        stats[zi] = n
    objs = []
    for zi, bk in enumerate(bakers):
        objs += bk.bake(coll, prefix=f"Forest{zi}")
    return objs, stats


def plateau_garden(coll, lib, rng, markers):
    """Bamboo, bananas and a few areca round the Itakhuli plateau edge (S01a), clear in the middle."""
    x0, y0 = peak_centre("itakhuli")
    Rf = PEAKS["itakhuli"][3]
    z0 = height(x0, y0)
    objs = []
    for k in range(34):
        a = rng.uniform(0, TAU)
        r = rng.uniform(Rf - 14, Rf + 6)
        x, y = x0 + math.cos(a) * r * 1.0, y0 + math.sin(a) * r * 1.0
        if any(math.hypot(x - mx, y - my) < mr for mx, my, mr in markers):
            continue
        z = height(x, y)
        u = rng.random()
        if u < 0.4:
            src, sc = lib.bamboo[k % 4], rng.uniform(0.5, 0.75)
        elif u < 0.75:
            src, sc = lib.banana[k % 4], rng.uniform(0.7, 1.0)
        else:
            src, sc = lib.areca[k % 4], rng.uniform(0.6, 0.85)
        objs.append(kit.instance(src, f"Garden{k}", coll, (x, y, z - 0.3), rot_z=rng.uniform(0, TAU), scale=sc))
    return objs


def plant_grass(coll, lib, rng):
    """Tall green and dry-gold tufts on the sandbars, spits and beaches."""
    pts, dry = [], []

    def add(x, y, z, sc, p_dry):
        (dry if rng.random() < p_dry else pts).append((x, y, z - 0.1, rng.uniform(0, TAU), sc))

    for bar in BARS:
        bx, off, L, Wd, top = bar[:5]
        for _ in range(int(L * Wd / 170)):
            for _t in range(8):
                x = bx + rng.uniform(-L, L) * 0.85
                y = river_cy(x) + off + rng.uniform(-Wd, Wd) * 0.85
                if bar_mask(x, y) > 0.3:
                    break
            else:
                continue
            add(x, y, height(x, y), rng.uniform(1.0, 2.0), 0.55)
    for vx, side, inland, R in VILLAGES.values():
        c = side * (river_w(vx) + inland)
        for _ in range(60):
            x = vx + rng.uniform(-R, R)
            y = river_cy(x) + c + rng.uniform(-R, R) * 0.9
            z = height(x, y)
            if 0.8 < z < 4.2 and 0.02 < bar_mask(x, y) < 0.95:
                add(x, y, z, rng.uniform(1.0, 1.9), 0.4)
    for _ in range(420):                                                # sparse tufts along the whole shoreline
        x = rng.uniform(-2600, 2600)
        side = rng.choice((-1, 1))
        y = river_cy(x) + side * (river_w(x) + rng.uniform(5, 60))
        z = height(x, y)
        if 0.8 < z < 3.6 and bar_mask(x, y) < 0.05 and (abs(x) > 130 or rng.random() < 0.5):
            add(x, y, z, rng.uniform(1.2, 2.2), 0.3)
    objs = fl.scatter_instances(coll, lib.grass, pts, "Grass") + fl.scatter_instances(coll, lib.grass_dry, dry, "GrassDry")
    return objs


# ================================================================ villages
HUT_SCALE = 5.5


def build_villages(coll, lib, rng):
    gable = [kit.make_hut_gable(f"LibHutG{i}", coll, seed=20 + i, w=4.0 + 0.3 * i, d=3.2 + 0.2 * i) for i in range(4)]
    hip = [kit.make_hut_hip(f"LibHutH{i}", coll, seed=30 + i) for i in range(3)]
    boat = [kit.make_boat(f"LibBoatV{i}", coll, length=4.4, width=1.5, seed=40 + i) for i in range(3)]
    fence = kit.make_fence("LibFenceV", coll, length=4.0, height=1.1, seed=3)
    for ob in gable + hip + boat + [fence]:
        kit.hide_source(ob)
    objs = []
    info = {}
    for vi, (name, (vx, side, inland, R)) in enumerate(VILLAGES.items()):
        n_huts = 8 if name.endswith("far") else 15
        centre_s = side * (river_w(vx) + inland)
        placed = []
        tries = 0
        while len(placed) < n_huts and tries < 900:
            tries += 1
            x = vx + rng.uniform(-R, R) * 0.75
            y = river_cy(x) + centre_s + rng.uniform(-R, R) * 0.55
            if pocket_mask(x, y) < 0.55 or height(x, y) < 2.0:
                continue
            if any(math.hypot(x - px, y - py) < 31 for px, py in placed):
                continue
            placed.append((x, y))
            z = height(x, y)
            src = gable[len(placed) % 4] if rng.random() < 0.6 else hip[len(placed) % 3]
            # doors toward the river: kit huts have their door on -Y; river is +Y for the south bank
            face = (math.pi if side < 0 else 0.0) + rng.uniform(-0.5, 0.5)
            objs.append(kit.instance(src, f"Hut_{name}_{len(placed)}", coll, (x, y, z - 0.3), rot_z=face, scale=HUT_SCALE))
            # banana / areca / bamboo among the huts
            for j in range(rng.randint(1, 3)):
                a = rng.uniform(0, TAU)
                px, py = x + math.cos(a) * rng.uniform(9, 16), y + math.sin(a) * rng.uniform(9, 16)
                if pocket_mask(px, py) < 0.3:
                    continue
                kind = rng.choice((lib.banana, lib.banana, lib.areca, lib.bamboo))
                sc = rng.uniform(0.85, 1.1) if kind is not lib.bamboo else rng.uniform(0.5, 0.7)
                objs.append(kit.instance(kind[j % 4], f"VPlant_{name}_{len(placed)}_{j}", coll,
                                         (px, py, height(px, py) - 0.3), rot_z=rng.uniform(0, TAU), scale=sc))
        k = 0
        for _try in range(200):                                  # country boats pulled up on the sand edge
            if k >= 4:
                break
            x = vx + rng.uniform(-R, R)
            y = river_cy(x) + centre_s + rng.uniform(-R, R)
            z = height(x, y)
            if 0.5 < z < 1.5 and bar_mask(x, y) > 0.02:
                objs.append(kit.instance(boat[k % 3], f"BeachBoat_{name}_{k}", coll, (x, y, z + 0.1),
                                         rot_z=rng.uniform(0, TAU), scale=4.2))
                k += 1
        info[name] = len(placed)
    return objs, info


def place_rocks(coll, rng):
    """Craggy headlands where Itakhuli and Aswakranta meet the water, plus boulders along the banks."""
    srcs = [make_cliff(f"LibCliff{i}", coll, seed=70 + i, size=18 + 5 * (i % 4)) for i in range(6)]
    for s in srcs:
        kit.hide_source(s)
    out = []
    n = 0
    for nm, nstacks in (("itakhuli", 10), ("aswakranta", 10), ("bluff_s1", 4), ("bluff_n1", 4), ("bluff_s2", 4),
                        ("bluff_n2", 4)):
        px, side, inland, Rf, Rb, H = PEAKS[nm]
        for k in range(nstacks):
            big = nm in ("itakhuli", "aswakranta")
            x = px + rng.uniform(-300, 300) if big else px + rng.uniform(-200, 200)
            t = rng.uniform(-30, 60) if big else rng.uniform(-2, 120)
            y = river_cy(x) + side * (river_w(x) + t)
            z = height(x, y)
            if z < 0.5:
                continue
            out.append(kit.instance(srcs[n % 6], f"Cliff{n}", coll, (x, y, z - 6.0), rot_z=rng.uniform(0, TAU),
                                    scale=rng.uniform(1.0, 1.9) if big else rng.uniform(0.7, 1.3)))
            n += 1
    boul = [kit.make_rock(f"LibBoul{i}", coll, seed=80 + i, size=1.0) for i in range(3)]
    for b in boul:
        kit.hide_source(b)
        b.data.materials.clear()
        b.data.materials.append(kit.mat("cliff_lt"))
    for k in range(170):
        x = rng.uniform(-2200, 2200)
        side = rng.choice((-1, 1))
        y = river_cy(x) + side * (river_w(x) + rng.uniform(-6, 40))
        z = height(x, y)
        if z > -0.3 and bar_mask(x, y) < 0.05:
            out.append(kit.instance(boul[k % 3], f"Boulder{k}", coll, (x, y, max(z, 0.0) - 0.4), rot_z=rng.uniform(0, TAU),
                                    scale=rng.uniform(4, 12)))
    return out


# ================================================================ sky, light
DAY = dict(sun_energy=7.5, sun_color=(1.0, 0.80, 0.55), sky_mix=0.0, sky_strength=1.15, river_mix=0.0, water_rough=0.55, water_spec=0.2,
           haze_color=look.HAZE_COLOR_DAY, haze_density=look.HAZE_MAX_DENSITY * 0.8, curtain=0.0, wisp=(0.99, 0.98, 0.96),
           exposure=look.LOOKS["outdoor"]["exposure"])
RAIN = dict(sun_energy=2.0, sun_color=(0.86, 0.88, 0.94), sky_mix=0.75, sky_strength=0.95, river_mix=0.0, water_rough=0.3, water_spec=0.7,
            haze_color=(0.68, 0.72, 0.76), haze_density=0.00006, curtain=1.0, wisp=(0.80, 0.82, 0.86),
            exposure=look.LOOKS["rain"]["exposure"])
# Sun in the north-north-east, low (about 25 deg): shadows fall south-south-west, so the river-facing flank of Itakhuli
# (left of the S05a view) is lit gold and the Aswakranta flank opposite is in shadow, as in the Flow stills.
SUN_DIR = (-0.35, -0.80, -0.38)


def _lerp(a, b, t):
    if isinstance(a, tuple):
        return tuple(_lerp(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


# Optional state keys (not part of DAY / RAIN, so day and rain behave exactly as before): sun_dir = direction the
# light travels, sky_b = flat sky colour mixed in by sky_mix, sky_ramp = (horizon, mid, top) colours of the sky gradient.
SKY_RAMP_DAY = ((0.97, 0.94, 0.88), look.SKY_DAY, (0.66, 0.80, 0.96))
OPT_DEFAULT = dict(sun_dir=SUN_DIR, sky_b=(0.50, 0.53, 0.58), sky_ramp=SKY_RAMP_DAY)
NIGHT = dict(sun_energy=2.4, sun_color=(0.60, 0.72, 1.0), sky_mix=0.0, sky_strength=0.9, river_mix=0.0, water_rough=0.35,
             water_spec=0.6, haze_color=(0.12, 0.18, 0.36), haze_density=0.000005, curtain=0.0, wisp=(0.34, 0.40, 0.55),
             exposure=look.LOOKS["night"]["exposure"],
             sun_dir=(0.49, -0.59, -0.64), sky_b=(0.10, 0.14, 0.30),
             sky_ramp=((0.26, 0.32, 0.58), (0.15, 0.21, 0.45), (0.09, 0.13, 0.33)))
DAWN = dict(sun_energy=3.2, sun_color=(1.0, 0.62, 0.48), sky_mix=0.0, sky_strength=1.0, river_mix=0.0, water_rough=0.5,
            water_spec=0.25, haze_color=(0.80, 0.80, 0.90), haze_density=look.HAZE_MAX_DENSITY * 0.9, curtain=0.0,
            wisp=(0.93, 0.88, 0.90), exposure=look.LOOKS["outdoor"]["exposure"],
            sun_dir=(0.88, -0.22, -0.16), sky_b=(0.50, 0.53, 0.58),
            sky_ramp=((1.0, 0.82, 0.70), (0.95, 0.72, 0.72), (0.70, 0.62, 0.80)))
EXTRA_MODES = {"night": NIGHT, "dawn": DAWN}


def full_state(mode="day", mix=None, base=None):
    """A complete lighting state (DAY keys plus the optional keys): `mode` is day / rain / night / dawn, blended from
    `base` (a state, default day) by mix (default 1 = fully `mode`)."""
    tgt = {"day": DAY, "rain": RAIN}.get(mode) or EXTRA_MODES[mode]
    t = 1.0 if mix is None else mix
    a = dict(DAY, **OPT_DEFAULT) if base is None else base
    b = dict(tgt)
    for k, v in OPT_DEFAULT.items():
        b.setdefault(k, v)
    return {k: _lerp(a[k], b[k], t) for k in a}


def set_lighting(mode="day", frame=None, mix=None):
    """Switch between day and overcast rain. mix (0..1) blends; frame keyframes the change."""
    t = mix if mix is not None else (0.0 if mode == "day" else 1.0)
    L = {k: _lerp(DAY[k], RAIN[k], t) for k in DAY}
    return _apply(L, frame)


def apply_state(L, frame=None):
    """Apply a state from full_state(); frame keys every value (so a beat can hold its own lighting)."""
    return _apply(L, frame)


def _apply(L, frame=None):
    lin = kit.srgb_to_linear

    def put(owner, attr, val, index=-1):
        setattr(owner, attr, val)
        if frame is not None:
            owner.keyframe_insert(attr, frame=frame, index=index)

    sun = bpy.data.objects["Sun"]
    put(sun.data, "energy", L["sun_energy"])
    put(sun.data, "color", L["sun_color"])
    if "sun_dir" in L:
        sun.rotation_mode = "XYZ"
        sun.rotation_euler = Vector(L["sun_dir"]).normalized().to_track_quat("-Z", "Y").to_euler()
        if frame is not None:
            sun.keyframe_insert("rotation_euler", frame=frame)
    w = bpy.context.scene.world.node_tree
    put(w.nodes["StormMix"].inputs["Factor"], "default_value", L["sky_mix"])
    if "sky_b" in L:
        sk_in = next(s_ for s_ in w.nodes["StormMix"].inputs if s_.identifier == "B_Color")
        put(sk_in, "default_value", (*lin(L["sky_b"]), 1))
    if "sky_ramp" in L:
        ramp = next(n for n in w.nodes if n.bl_idname == "ShaderNodeValToRGB").color_ramp
        for el, col in zip(ramp.elements, L["sky_ramp"]):
            el.color = (*lin(col), 1)
        if frame is not None:
            for el in ramp.elements:
                el.keyframe_insert("color", frame=frame)
    bg = next(n for n in w.nodes if n.bl_idname == "ShaderNodeBackground")
    put(bg.inputs["Strength"], "default_value", L["sky_strength"])
    sea = bpy.data.materials.get("Sea")
    if sea:
        sb = sea.node_tree.nodes["Principled BSDF"]
        put(sb.inputs["Roughness"], "default_value", L["water_rough"])
        put(sb.inputs["Specular IOR Level"], "default_value", L["water_spec"])
        put(sea.node_tree.nodes["StormMix"].inputs["Factor"], "default_value", L["river_mix"])
    haze = bpy.data.objects["Haze"]
    vol = next(n for n in haze.data.materials[0].node_tree.nodes if n.bl_idname == "ShaderNodeVolumePrincipled")
    put(vol.inputs["Color"], "default_value", (*lin(L["haze_color"]), 1))
    put(vol.inputs["Density"], "default_value", L["haze_density"])
    cur = bpy.data.objects.get("RainCurtain")
    if cur:
        cv = next(n for n in cur.data.materials[0].node_tree.nodes if n.bl_idname == "ShaderNodeVolumePrincipled")
        put(cv.inputs["Density"], "default_value", 0.0018 * L["curtain"])
    put(bpy.context.scene.view_settings, "exposure", L["exposure"])
    for wn, shade in (("cloud_wisp", 1.0), ("cloud_puff", 0.97), ("cloud_puff_dk", 0.82)):
        wm = bpy.data.materials.get(wn)
        if wm:
            b = wm.node_tree.nodes["Principled BSDF"]
            col = tuple(c * shade for c in L["wisp"])
            if wn == "cloud_puff_dk":
                col = (col[0], col[1] * 0.97, col[2] * 0.93)
            put(b.inputs["Base Color"], "default_value", (*lin(col), 1))
            put(b.inputs["Emission Color"], "default_value", (*lin(col), 1))
    rs = bpy.data.materials.get("rain_streak")
    if rs:
        put(rs.node_tree.nodes["Principled BSDF"].inputs["Alpha"], "default_value", 0.35 * L["curtain"])
        so = bpy.data.objects.get("RainStreaks")
        if so and frame is None:
            so.hide_render = L["curtain"] < 0.02
    return L


def _resize_box(ob, centre, size):
    me = ob.data
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=T(*centre) @ S(*size), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ob.location = (0, 0, 0)


def setup_sky_and_light(rig_c):
    sun = cw.scene_base(rig_c, sun_dir=SUN_DIR, sun_energy=DAY["sun_energy"], haze_density=DAY["haze_density"])
    haze = bpy.data.objects["Haze"]
    _resize_box(haze, (0.0, 0.0, 420.0), (30000.0, 20000.0, 1000.0))
    # clear light Assam sky: warm only at the horizon, the film's look (saraighat_look) keeps it from going cream
    w = bpy.context.scene.world.node_tree
    ramp = next(n for n in w.nodes if n.bl_idname == "ShaderNodeValToRGB").color_ramp
    ramp.elements[0].color = (*kit.srgb_to_linear((0.97, 0.94, 0.88)), 1)
    ramp.elements[1].color = (*kit.srgb_to_linear(look.SKY_DAY), 1)
    ramp.elements[2].color = (*kit.srgb_to_linear((0.66, 0.80, 0.96)), 1)
    sun.data.angle = math.radians(6.0)
    return sun, haze


def make_rain_curtain(coll):
    """Dense rain haze bank downstream, visible only in the rain look (S05b)."""
    m = bpy.data.materials.new("RainCurtain")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*kit.srgb_to_linear((0.60, 0.64, 0.68)), 1)
    vol.inputs["Density"].default_value = 0.0
    vol.inputs["Anisotropy"].default_value = 0.2
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    mb = MB()
    mb.box(T(-3200.0, 0.0, 300.0) @ S(2800.0, 2600.0, 700.0), "cloud_wisp")
    ob = mb.obj("RainCurtain", coll)
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob


def make_rain_streaks(coll, rng):
    """A few hundred very thin, short, slanted, low-alpha rain streaks scattered in depth downstream of the
    S05b camera (visible in rain mode only); the volume haze behind them gives the soft grey curtain."""
    m = kit.mat("rain_streak")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = 0.0
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Emission Color"].default_value = (*kit.srgb_to_linear((0.82, 0.85, 0.89)), 1)
    b.inputs["Emission Strength"].default_value = 0.3
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    mb = MB()
    for k in range(1400):
        x = rng.uniform(-3600, 900) if rng.random() < 0.8 else rng.uniform(200, 900)
        y = river_cy(x) + rng.uniform(-900, 900)
        z = rng.uniform(8, 420)
        ln = rng.uniform(14, 40)
        mb.box(T(x, y, z) @ Ry(0.30 + rng.uniform(-0.04, 0.04)) @ S(rng.uniform(0.45, 0.9), 0.25, ln), "rain_streak")
    ob = mb.obj("RainStreaks", coll)
    ob.visible_shadow = False
    return ob


CLEAR_LINES = []          # [(camera xyz, target xyz)] segments kept free of cloud (set by build / the probe)
CLEAR_R = 420.0


def _seg_dist(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    ap = [p[i] - a[i] for i in range(3)]
    L2 = sum(v * v for v in ab) or 1.0
    t = max(0.0, min(1.0, sum(ap[i] * ab[i] for i in range(3)) / L2))
    return math.dist(p, [a[i] + ab[i] * t for i in range(3)])


def _cloud_ok(x, y, z):
    return all(_seg_dist((x, y, z), a, b) > CLEAR_R for a, b in CLEAR_LINES)


def scatter_wisps(coll, rng):
    """A few soft cloud clusters sitting on the hill crowns and upper slopes (never in a camera's view line)."""
    puffs = [make_cloud_puff(f"LibPuff{i}", coll, seed=60 + i, size=1.0 + 0.1 * i) for i in range(5)]
    for s_ in puffs:
        kit.hide_source(s_)
    out = []
    spots = []

    def try_spot(cx, cyy, r0, r1, dz0, dz1, sc0, sc1):
        for _ in range(40):
            a = rng.uniform(0, TAU)
            r = rng.uniform(r0, r1)
            x, y = cx + math.cos(a) * r, cyy + math.sin(a) * r
            z = height(x, y) + rng.uniform(dz0, dz1)
            if _cloud_ok(x, y, z):
                spots.append((x, y, z, rng.uniform(sc0, sc1)))
                return

    for nm in ("itakhuli", "aswakranta"):
        cx, cyy = peak_centre(nm)
        for k in range(3):
            try_spot(cx, cyy, 90, 330, 30, 80, 1.7, 2.5)
    for nm in ("bluff_s1", "bluff_n1", "bluff_s2", "bluff_n2", "head_s3", "head_n3", "head_n4", "head_s4"):
        cx, cyy = peak_centre(nm)
        if rng.random() < 0.85:
            try_spot(cx, cyy, 0, 260, 30, 80, 1.5, 2.3)
    for nm in ("head_n5", "head_s5"):
        cx, cyy = peak_centre(nm)
        try_spot(cx, cyy, 0, 300, 25, 70, 1.4, 2.0)
    for i, (x, y, z, sc) in enumerate(spots):
        out.append(kit.instance(puffs[i % 5], f"Puff{i}", coll, (x, y, z), rot_z=rng.uniform(0, TAU), scale=sc))
    return out


def far_ring(coll, rgb, n, r0, r1, seed, hmin, hmax, name):
    """Ring of broad faceted mountains on the horizon (wide, not spiky), pale with distance."""
    rng = random.Random(seed)
    kit.PALETTE[name] = rgb
    mb = MB()
    for k in range(n):
        a = k * TAU / n + rng.uniform(-0.04, 0.04)
        r = rng.uniform(r0, r1)
        hg = rng.uniform(hmin, hmax)
        base = hg * rng.uniform(3.2, 5.0)
        mb.cone(T(math.cos(a) * r, math.sin(a) * r, hg / 2 - 20) @ Rz(rng.uniform(0, 3)), name,
                segments=rng.choice((7, 8, 9)), r1=base, r2=base * rng.uniform(0.12, 0.3), depth=hg)
    ob = mb.obj(name, coll)
    ob.visible_shadow = False
    return ob


def far_world(coll):
    """Everything past the terrain tile: far plane, two rings of pale hills, so no edge or bare horizon shows."""
    fp = surround.far_ground(coll, (0.62, 0.67, 0.55), z=-1.5, R=90000.0)
    ring1 = far_ring(coll, (0.55, 0.62, 0.48), 60, 11500.0, 14500.0, 5, 500.0, 900.0, "far_hill_a")
    ring2 = far_ring(coll, (0.68, 0.73, 0.65), 56, 18000.0, 24000.0, 9, 900.0, 1500.0, "far_hill_b")
    return fp, ring1, ring2


# ============================================================ markers
def make_markers(coll):
    """Empties with +Y toward the river. Returns {name: (x, y, z)} and the keep-out discs for planting."""
    ix, iy = peak_centre("itakhuli")
    top = PEAKS["itakhuli"][5]
    marks = {
        "MK_shelter": (ix + 22.0, iy + 34.0, top),
        "MK_fort": (ix - 22.0, iy - 14.0, top),
        "MK_narrows": (0.0, river_cy(0.0), 0.0),
        "MK_ramp_a": (ix - 60.0, iy - 150.0, height(ix - 60.0, iy - 150.0)),
        "MK_ramp_b": (ix - 520.0, iy - 160.0, height(ix - 520.0, iy - 160.0)),
    }
    for nm, (x, y, z) in marks.items():
        e = bpy.data.objects.new(nm, None)
        e.empty_display_type = "ARROWS"
        e.empty_display_size = 12.0
        e.location = (x, y, z)
        coll.objects.link(e)
        if nm in ("MK_shelter", "MK_fort"):
            e["note"] = "local +Y points at the river (north); keep ~25 m clear"
    keep = [(marks["MK_shelter"][0], marks["MK_shelter"][1], 26.0), (marks["MK_fort"][0], marks["MK_fort"][1], 40.0)]
    return marks, keep


# ================================================================= build
def build(lighting="day", frames=240, density=1.0, seed=7, res=(960, 540), samples=16, reset=True, forest=True,
          clear_lines=None):
    """Build set A in the current scene. Returns a dict of what it made."""
    rng = random.Random(seed)
    CLEAR_LINES[:] = list(clear_lines or [])
    if reset:
        kit.reset_scene()
    fl.register_palette()
    for k, v in EXTRA.items():
        kit.PALETTE.setdefault(k, v)
    cw.setup_render(res[0], res[1], samples)
    sc = bpy.context.scene
    sc.eevee.volumetric_end = 16000.0
    sc.frame_start, sc.frame_end = 1, frames
    c_terr = kit.new_collection("Terrain")
    c_water = kit.new_collection("Water")
    c_flora = kit.new_collection("Flora")
    c_vill = kit.new_collection("Villages")
    c_rig = kit.new_collection("Rig")
    c_lib = kit.new_collection("Lib")
    c_mark = kit.new_collection("Markers")
    c_far = kit.new_collection("Far")
    c_sky = kit.new_collection("Clouds")
    out = {}
    sun, haze = setup_sky_and_light(c_rig)
    out["sun"], out["haze"] = sun, haze
    out["terrain"] = make_terrain(c_terr)
    out["river"] = make_river(c_water, c_rig, frames)
    out["far"] = far_world(c_far)
    marks, keep = make_markers(c_mark)
    out["markers"] = marks
    lib = fl.build_library(c_lib)
    out["lib"] = lib
    out["rocks"] = place_rocks(c_terr, rng)
    out["villages"], out["village_huts"] = build_villages(c_vill, lib, rng)
    out["grass"] = plant_grass(c_flora, lib, rng)
    out["garden"] = plateau_garden(c_flora, lib, rng, keep)
    if forest:
        out["forest"], out["forest_counts"] = plant_forest(c_flora, lib, rng, density, markers=keep)
    out["wisps"] = scatter_wisps(c_sky, rng)
    out["curtain"] = make_rain_curtain(c_far)
    out["streaks"] = make_rain_streaks(c_far, rng)
    look.apply(sc, "rain" if lighting == "rain" else "outdoor")
    set_lighting(lighting)
    return out


if __name__ == "__main__":
    info = build()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "narrows.blend"), compress=True)
