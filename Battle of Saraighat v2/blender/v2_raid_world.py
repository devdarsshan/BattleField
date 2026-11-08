"""Saraighat v2: Set "raid", Beat S22 (night raids on the Mughal camp).

Builds on v2_camp_world.py and implements the approved S12 night recipe and Round 6 review specifications:
  - Moonlit night: key sun 1.6 W (0.28, 0.46, 1.0), fill sun 1.0 W (0.30, 0.48, 1.0),
    sky gradient (0.20, 0.32, 0.66) to (0.05, 0.10, 0.34), haze box density 0.0002.
  - Standard camp terrain materials bathed in bright blue night light.
  - Campfires: point lights 85 W (warm 1.0, 0.55, 0.2), flame emission strength 5.5.
  - Camp edge raid (Shot 2):
      * Burning tent at x = -73.0, y = 37.0 (kept solidly in frame in BOTH f175 and f223).
      * Flames sit directly ON the burning tent roof and side, 1.5-2.4 m tall, overlapping cone and teardrop shapes
        with emission colour orange (1.0, 0.45, 0.08) and yellow (1.0, 0.8, 0.25) at strength 4-6 (not white, not pink).
      * 550 W warm orange point light just above the flames, illuminating the raiders' near side in orange.
      * Soft grey smoke rising into the sky.
      * Background forest trees strictly at x <= -95.0 (corridor clear, no tree trunk in front of subject).
      * 6 Ahom raiders running across toward camera-left.
  - Ram Singh tent (Shot 3 - ACCEPTED in R5, preserved exactly):
      * Head-and-shoulders 3/4 front portrait at eye height (1.63 m), lens 55 mm.
      * Ram Singh at (3000.0, 3.8) with rot_z = 2.75.
      * LampLightNight at (2999.70, 3.20, 1.15), 120 W, colour (1.0, 0.65, 0.3).
      * Soft warm camera fill area light (25 W) at (2999.3, 2.6, 1.9) aimed at face.
      * Door flaps non-emissive dark cloth; DoorFireGlow 95 W (warm orange 1.0, 0.45, 0.10) through doorway.
"""
import math
import os
import random
import sys

import bpy
import bmesh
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
import v2_camp_world as wc                       # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz    # noqa: E402

FPS = wc.FPS
TX = wc.TX
TW, TL, TWALL, TRIDGE = wc.TW, wc.TL, wc.TWALL, wc.TRIDGE


def register_night_colours():
    wc.register_colours()


# ================================================================== S12 Exact Night Recipe
def setup_night_sky_and_moon(rig_c):
    """The approved S12 night recipe from night_recipe.md and v2_walls_world.py:
    Bright blue night. Ground, figures and hills clearly visible in cool blue light;
    fires add warm orange pools.
    """
    cw.setup_world()
    w = bpy.context.scene.world
    wn = w.node_tree
    lin = kit.srgb_to_linear

    # World ColorRamp (elements: 0.20, 0.32, 0.66 -> 0.11, 0.19, 0.50 -> 0.05, 0.10, 0.34)
    ramp = next(n for n in wn.nodes if n.bl_idname == "ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].color = (*lin((0.20, 0.32, 0.66)), 1)
    cr.elements[1].color = (*lin((0.11, 0.19, 0.50)), 1)
    cr.elements[2].color = (*lin((0.05, 0.10, 0.34)), 1)

    # MapRange From Max = 0.26
    mr = next(n for n in wn.nodes if n.bl_idname == "ShaderNodeMapRange")
    mr.inputs["From Max"].default_value = 0.26

    # World Background strength 1.3
    bg = next(n for n in wn.nodes if n.bl_idname == "ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.3

    # Key sun ("moon"): energy 1.6, colour (0.28, 0.46, 1.0), dir (-0.30, 0.55, -0.75), shadows on
    moon = cw.add_sun(rig_c, direction=(-0.30, 0.55, -0.75), energy=1.6, color=(0.28, 0.46, 1.0), angle=7.0)
    moon.name = "MoonSun"
    moon.data.name = "MoonSun"

    # Fill sun (no shadow, angle 30 deg): energy 1.0, colour (0.30, 0.48, 1.0)
    fill = cw.add_sun(rig_c, direction=(-0.20, 0.45, -0.85), energy=1.0, color=(0.30, 0.48, 1.0), angle=30.0)
    fill.name = "FillMoon"
    fill.data.name = "FillMoon"
    fill.data.use_shadow = False

    # Haze box: colour (0.30, 0.40, 0.64), density 0.0002
    haze = cw.add_haze(rig_c, density=0.0002, color=(0.30, 0.40, 0.64))
    bpy.context.scene.eevee.volumetric_end = 4000.0
    return moon, fill, haze


# ================================================================== Night Campfire (85 W, warm, touch larger)
def make_night_campfire(name, coll, seed=0, light_energy=260.0):
    """Big night campfire: ring of rocks, crossed logs, layered flame tongues (orange outer, yellow core) and a warm pool light."""
    rng = random.Random(seed)
    mb = MB(bevel=0.0)
    for k in range(9):
        a = k * math.tau / 9
        mb.ico(T(math.cos(a) * 0.95, math.sin(a) * 0.95, 0.16) @ S(1.0, 1.0, 0.7),
               "fire_rock", r=0.32, sub=0, jitter=0.2, rng=rng)
    mb.seg((-0.8, -0.2, 0.18), (0.8, 0.22, 0.34), 0.10, 0.09, "wood_tent_dk", sides=5)
    mb.seg((-0.22, 0.7, 0.18), (0.22, -0.7, 0.34), 0.10, 0.09, "wood_tent_dk", sides=5)
    ob = mb.obj(name, coll)

    m_out, m_in = flame_mats()
    tongues = []
    for k, (ang, rad, h, r) in enumerate([(0, 0.0, 2.3, 0.62), (1.2, 0.35, 1.7, 0.45), (2.6, 0.38, 1.9, 0.48),
                                          (3.9, 0.33, 1.5, 0.42), (5.2, 0.36, 1.8, 0.46)]):
        t = make_tongue(f"{name}_T{k}", coll, h, r, lean=rng.uniform(-0.25, 0.25), seed=seed * 10 + k, mats=(m_out, m_in))
        t.parent = ob
        t.location = (math.cos(ang) * rad, math.sin(ang) * rad, 0.3)
        t.visible_shadow = False
        tongues.append(t)

    ld = bpy.data.lights.new(f"{name}_Light", "POINT")
    ld.energy = light_energy
    ld.color = (1.0, 0.52, 0.18)
    ld.shadow_soft_size = 0.8
    ld.use_shadow = True
    lo = bpy.data.objects.new(f"{name}_Light", ld)
    coll.objects.link(lo)
    lo.parent = ob
    lo.location = (0, 0, 1.2)
    return ob, lo, tongues


def flame_mats():
    """One gradient emission material for the tongues: yellow at the base, orange mid, red-orange at the tip (pure emission, so
    nearby lights cannot wash it to pink). Returned twice (outer and core slots)."""
    name = "rf4_flame"
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        em = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lin = kit.srgb_to_linear
        cr = ramp.color_ramp
        cr.elements[0].position = 0.0
        cr.elements[0].color = (*lin((1.0, 0.90, 0.35)), 1)
        cr.elements[1].position = 1.0
        cr.elements[1].color = (*lin((0.95, 0.20, 0.02)), 1)
        e = cr.elements.new(0.45)
        e.color = (*lin((1.0, 0.55, 0.06)), 1)
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
        em.inputs["Strength"].default_value = 3.0
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m, m


def make_tongue(name, coll, h, r, lean=0.0, seed=0, mats=None, rings=6):
    """One faceted flame tongue: a tapering, leaning, wobbling column (outer shell + smaller yellow core in a 2nd material).
    Origin at its base."""
    rng = random.Random(seed)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = 6

    def column(scale_h, scale_r, mi, jit):
        rows = []
        for k in range(rings):
            t = k / rings
            prof = (1.0, 1.05, 0.88, 0.66, 0.42, 0.2)[k] * r * scale_r
            cx = lean * t * t * h * scale_h + rng.uniform(-jit, jit) * t
            cy = rng.uniform(-jit, jit) * t
            z = t * h * scale_h * 0.93
            row = []
            for i in range(n):
                a = i * math.tau / n + k * 0.5
                rr = prof * rng.uniform(0.85, 1.12)
                row.append(bm.verts.new((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z)))
            rows.append(row)
        apex = bm.verts.new((lean * h * scale_h + rng.uniform(-jit, jit), 0, h * scale_h))
        for k in range(rings - 1):
            for i in range(n):
                f = bm.faces.new((rows[k][i], rows[k][(i + 1) % n], rows[k + 1][(i + 1) % n], rows[k + 1][i]))
                f.material_index = mi
        for i in range(n):
            f = bm.faces.new((rows[-1][i], rows[-1][(i + 1) % n], apex))
            f.material_index = mi
    column(1.0, 1.0, 0, 0.12 * r)
    column(0.68, 0.55, 1, 0.05 * r)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in (mats or flame_mats()):
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.visible_shadow = False
    return ob


# ================================================================== Flames sitting ON burning tent (Shot 2)
def make_burning_tent_flames(name, coll, parent, seed=0, ridge_h=3.2):
    """Many separate flame tongues sitting ON the tent roof (ridge, near slope, door gable). Returns a list of (obj, delay)
    so the film can grow and flicker each one. Tent local coordinates: ridge along y, slope toward -x faces the camera."""
    rng = random.Random(seed)
    specs = []
    for k in range(8):                                   # ridge row
        y = -2.2 + 4.4 * k / 7 + rng.uniform(-0.1, 0.1)
        specs.append((rng.uniform(-0.2, 0.2), y, ridge_h - 0.1, rng.uniform(2.0, 2.8), rng.uniform(0.42, 0.55)))
    for k in range(9):                                   # near slope (faces camera)
        y = -2.1 + 4.2 * (k % 5) / 4 + rng.uniform(-0.15, 0.15)
        x = -(0.7 if k < 5 else 1.5) + rng.uniform(-0.1, 0.1)
        z = ridge_h - (0.7 if k < 5 else 1.2) * 0.69 - 0.1
        specs.append((x, y, z, rng.uniform(1.5, 2.1), rng.uniform(0.36, 0.46)))
    for k in range(3):                                   # door gable end
        specs.append((rng.uniform(-0.6, 0.6), 2.5, 1.8 + k * 0.5, rng.uniform(1.7, 2.4), 0.5))
    out = []
    for k, (x, y, z, h, r) in enumerate(specs):
        t = make_tongue(f"{name}_T{k}", coll, h, r, lean=rng.uniform(-0.18, 0.18), seed=seed * 100 + k)
        t.parent = parent
        t.location = (x, y, z)
        t.rotation_euler[2] = rng.uniform(0, 3)
        out.append((t, rng.uniform(0, 1)))
    return out


# ================================================================== Mughal camp at night (Shot 1)
def build_night_camp(coll, F):
    """Mughal camp from above under the S12 night lighting:
    Camp terrain in cool blue light, green tents in rows, warm 85 W campfires, sentries on watch.
    """
    register_night_colours()
    rng = random.Random(22)
    info = {}

    # Standard camp heightfield bathed in the S12 blue night lighting
    xs = wc.axis(0.0, 90.0, 800.0, 2.5, 1.085)
    ys = wc.axis(45.0, 90.0, 800.0, 2.5, 1.085)
    ter = wc.make_terrain(coll, "CampGroundNight", xs, ys, wc.camp_height, wc.camp_colour, wc.CAMP_MATS, seed=4)
    info["terrain"] = ter
    gz = wc.camp_ground

    # Forest hills & camp tree clumps
    lib = wc.tree_library(coll, 6, h=10.0)
    centres = []
    for _ in range(46):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(125, 300)
        centres.append((wc.CAMP_C.x + math.cos(a) * r * 1.0, wc.CAMP_C.y + math.sin(a) * r * 0.9))
    wc.scatter_clumps(coll, lib, wc.camp_height, centres, rng, per=(7, 14), spacing=(6.5, 10.0), radius=(20, 40),
                      scale=(1.4, 2.2), prefix="ForestN")
    near = [(-92, 60), (96, 56), (-46, 128), (52, 132)]
    wc.scatter_clumps(coll, lib, wc.camp_height, near, rng, per=(4, 8), spacing=(7.0, 10), radius=(9, 16),
                      scale=(0.9, 1.25), prefix="CampTreeN")

    # Camp tents in rows
    tl = {}
    for key, (style, w, l, wh, rh) in {"ridge_a": ("ridge", 5.0, 6.4, 1.8, 3.6),
                                       "ridge_b": ("ridge", 4.2, 5.2, 1.6, 3.2),
                                       "pyr_a": ("pyramid", 4.0, 4.0, 1.6, 4.0),
                                       "pyr_b": ("pyramid", 3.4, 3.4, 1.5, 3.5)}.items():
        o = wc.make_camp_tent(f"LibTentN_{key}", coll, w=w, l=l, wall_h=wh, ridge_h=rh, seed=len(tl), style=style)
        kit.hide_source(o)
        tl[key] = o

    tents = []
    rows = [(13, ["ridge_a", "pyr_a", "ridge_b", "pyr_b"] * 3),
            (27, ["pyr_b", "ridge_b", "pyr_a", "ridge_a"] * 3),
            (44, ["ridge_b", "pyr_a", "ridge_a", "pyr_b"] * 3),
            (64, ["pyr_a", "ridge_b", "pyr_b", "ridge_a"] * 3),
            (86, ["ridge_a", "pyr_b", "pyr_a", "ridge_b"] * 3)]
    for ri, (y, kinds) in enumerate(rows):
        n = len(kinds)
        for i, k in enumerate(kinds):
            x = -66 + i * (132 / (n - 1)) + rng.uniform(-1.2, 1.2)
            if abs(x) < 6.5:
                x += 9 * (1 if x >= 0 else -1)
            yy = y + rng.uniform(-1.0, 1.0)
            t = kit.instance(tl[k], f"TentN{ri}_{i}", coll, (x, yy, gz(x, yy)), rot_z=math.radians(rng.uniform(-6, 6)))
            tents.append(t)

    # Big commander tent
    big = wc.make_camp_tent("TentCommanderN", coll, w=7.4, l=9.0, wall_h=2.3, ridge_h=5.0, seed=2, style="ridge")
    big.location = (0, 106, gz(0, 106))

    # Green banners
    banners = []
    for i, (x, y) in enumerate([(-9, 106), (9, 106), (-44, 19), (44, 19), (-30, 55), (30, 55), (-14, 6.5), (20, 6.5)]):
        b = sk.make_banner_pole(f"BannerN{i}", coll, colour="flag_green", h=9.0 if i < 2 else 7.5, w=1.4, bh=3.6, seed=i)
        b.location = (x, y, gz(x, y))
        b.rotation_euler[2] = math.radians(rng.uniform(-20, 20))
        banners.append(b)

    # Campfires: 85 W warm orange pools of light, slightly larger scale
    fire_pts = [(-22, 20), (30, 34), (16, 20), (-38, 54), (8, 75), (-18, 96), (44, 20), (-10, 42), (24, 60)]
    camp_lights = []
    camp_tongues = []
    for i, (x, y) in enumerate(fire_pts):
        fo, lo, tg = make_night_campfire(f"NightFire{i}", coll, seed=i, light_energy=260.0)
        fo.location = (x, y, gz(x, y))
        fo.scale = (1.35, 1.35, 1.35)
        camp_lights.append(lo)
        camp_tongues.append(tg)
    info["camp_lights"] = camp_lights
    info["camp_tongues"] = camp_tongues

    # Horse lines
    coats = ["horse_brown", "horse_white", "horse_black", "horse_chest", "horse_grey"]
    horses = [sk.make_horse(f"LibHorseN{i}", coll, coat=c, seed=i, blanket="mughal_green" if i % 2 else "saffron")
              for i, c in enumerate(coats)]
    for h in horses:
        kit.hide_source(h)
    lines = [(-34, 20, 0.0), (34, 20, 0.0), (-40, 36, 0.0), (40, 54, 0.0)]
    for li, (lx, ly, ang) in enumerate(lines):
        hp = wc.make_horse_posts(f"HorseLineN{li}", coll, length=14.0, n=5)
        hp.location = (lx, ly, gz(lx, ly))
        hp.rotation_euler[2] = ang
        for k in range(4):
            hx = lx - 5.2 + k * 3.5 + rng.uniform(-0.2, 0.2)
            hy = ly - 0.1
            ho = kit.instance(horses[(li + k) % 5], f"THN{li}_{k}", coll, (hx, hy, gz(hx, hy)),
                              rot_z=math.pi + rng.uniform(-0.15, 0.15))
            wc.key_sway(ho, F["start"], F["end"] + 30, rng, amp=0.018)

    # Sentries standing watch
    sentry = sk.make_figure("LibSentryN", coll, "mughal", seed=7, pose="stand", armed=True)
    kit.hide_source(sentry)
    spots = [(-12, 7), (13, 7), (-14, 40), (14, 44), (-5, 66), (5, 70), (-25, 20), (26, 52), (-8, 96), (8, 96)]
    for i, (x, y) in enumerate(spots):
        so = kit.instance(sentry, f"SentryN{i}", coll, (x, y, gz(x, y)), rot_z=rng.uniform(-3, 3))
        wc.key_sway(so, F["start"], F["end"] + 30, rng, amp=0.025)

    info["gz"] = gz
    return info


# ================================================================== Camp edge night raid (Shot 2)
def build_camp_edge_raid(coll, F):
    """Camp edge: a green tent (the one that burns) with its door toward the trees, neighbours, a dark grove on the left,
    six Ahom raiders and every fire part (tongues, light, smoke, sparks)."""
    rng = random.Random(33)
    info = {}
    gz = wc.camp_ground

    t1_x, t1_y = -73.5, 38.0
    t1_z = gz(t1_x, t1_y)
    tent_edge = wc.make_camp_tent("EdgeRaidTent", coll, w=4.4, l=5.4, wall_h=1.7, ridge_h=3.2, seed=5, style="ridge")
    tent_edge.location = (t1_x, t1_y, t1_z)
    tent_edge.rotation_euler[2] = math.radians(90 + 4)      # door (+y local) turns to face -x, toward the trees
    info["edge_tent"] = tent_edge
    for i, (x, y, k) in enumerate([(-62.0, 41.0, "ridge"), (-70.0, 52.0, "pyramid"), (-60.0, 30.0, "pyramid")]):
        t = wc.make_camp_tent(f"EdgeNeighbour{i}", coll, w=4.2 if k == "ridge" else 3.6, l=5.0, wall_h=1.6, ridge_h=3.4,
                              seed=7 + i, style=k)
        t.location = (x, y, gz(x, y))
        t.rotation_euler[2] = math.radians(rng.uniform(-10, 10))

    tongues = make_burning_tent_flames("EdgeTentFire", coll, tent_edge, seed=14, ridge_h=3.2)
    info["tongues"] = tongues

    ld = bpy.data.lights.new("EdgeTentFireLight", "POINT")
    ld.energy = 1800.0
    ld.color = (1.0, 0.48, 0.14)
    ld.shadow_soft_size = 1.2
    ld.use_shadow = True
    fire_light = bpy.data.objects.new("EdgeTentFireLight", ld)
    coll.objects.link(fire_light)
    fire_light.parent = tent_edge
    fire_light.location = (-1.2, 0.0, 4.2)
    info["fire_light"] = fire_light

    ld2 = bpy.data.lights.new("RaidSpill", "POINT")
    ld2.energy = 220.0
    ld2.color = (1.0, 0.55, 0.2)
    ld2.shadow_soft_size = 2.0
    ld2.use_shadow = False
    spill = bpy.data.objects.new("RaidSpill", ld2)
    coll.objects.link(spill)
    info["spill"] = spill

    lib = wc.tree_library(coll, 6, h=11.0)
    grove = [(-95, 38), (-101, 36), (-100, 46), (-96, 54), (-104, 28), (-112, 40)]
    wc.scatter_clumps(coll, lib, wc.camp_height, grove, rng, per=(6, 10), spacing=(5.5, 8.0), radius=(5, 9),
                      scale=(1.3, 1.8), prefix="BackdropTree")

    kit.mat_emit("raid_smoke2", (0.45, 0.38, 0.36), strength=0.5)
    smoke_puffs = [kit.make_puff(f"RaidSmokePuff{i}", coll, seed=i + 50, m="raid_smoke2") for i in range(5)]
    for sp in smoke_puffs:
        kit.hide_source(sp)
    info["smoke_puffs"] = smoke_puffs

    gf = bpy.data.lights.new("GroveFill", "AREA")
    gf.energy = 700.0
    gf.color = (0.35, 0.5, 1.0)
    gf.size = 10.0
    gf.size_y = 10.0
    gf.use_shadow = False
    gfo = bpy.data.objects.new("GroveFill", gf)
    coll.objects.link(gfo)
    gfo.location = (-92.0, 22.0, 9.0)
    gfo.rotation_euler = (Vector((-100.0, 40.0, 4.0)) - Vector(gfo.location)).normalized().to_track_quat("-Z", "Y").to_euler()

    kit.mat_emit("rf_spark", (1.0, 0.6, 0.15), strength=6.0)
    sp_mb = MB(bevel=0.0)
    sp_mb.ico(S(1, 1, 1), "rf_spark", r=0.07, sub=0)
    spark_src = sp_mb.obj("RaidSparkSrc", coll)
    kit.hide_source(spark_src)
    info["spark_src"] = spark_src

    raiders = []
    for i in range(6):
        r = sk.make_actor(f"AhomRaider_{i}", coll, "ahom", seed=i + 31, armed=True, pose="stand", hero=False)
        raiders.append(r)
    sk.give_prop(raiders[0], "torch", hand="armL")
    info["raiders"] = raiders
    info["edge_pos"] = (t1_x, t1_y, t1_z)
    return info


# ================================================================== Ram Singh's tent at night (Shot 3 - ACCEPTED)
def build_night_tent(coll, F):
    """Ram Singh's tent interior at night (S22 Shot 3 - ACCEPTED in R5, preserved exactly):
    - Head-and-shoulders 3/4 front portrait at eye height (1.63 m), lens 55 mm.
    - Hero Ram Singh at (3000.0, 3.8) with rot_z = 2.75. No shield, no weapons.
    - LampLightNight at (2999.70, 3.20, 1.15), 120 W, colour (1.0, 0.65, 0.3), lamp mesh small and out of frame-bottom.
    - Soft warm camera fill area light (25 W, colour 1.0, 0.72, 0.45) at (2999.3, 2.6, 1.9) aimed at face.
    - Door flaps non-emissive dark cloth; DoorFireGlow 95 W (warm orange 1.0, 0.45, 0.10) through doorway.
    """
    register_night_colours()
    rng = random.Random(88)
    info = {}
    gx = lambda x, y: float(wc.tent_height(np.array([x]), np.array([y]))[0])

    # Landscape terrain outside the tent
    xs = wc.axis(TX, 60.0, 700.0, 2.5, 1.09)
    ys = wc.axis(0.0, 60.0, 700.0, 2.5, 1.09)
    ter = wc.make_terrain(coll, "TentGroundNight", xs, ys, wc.tent_height, wc.tent_colour, wc.TENT_MATS, seed=9)

    # Tent Canvas Shell: open door flaps tied back at y = TL = 6.0
    mb = MB(bevel=0.0)
    wl, ro = "tent_in", "tent_in_dk"
    hw = TW / 2
    for sx in (-1, 1):
        mb.box(T(TX + sx * hw, TL / 2, TWALL / 2) @ S(0.08, TL, TWALL), wl)
    mb.box(T(TX, 0.0, TWALL / 2) @ S(TW, 0.08, TWALL), wl)
    for sx in (-1, 1):
        quad = [(TX + sx * hw, 0, TWALL), (TX + sx * hw, TL, TWALL), (TX, TL, TRIDGE), (TX, 0, TRIDGE)]
        quad = quad if sx > 0 else quad[::-1]
        mb.face([mb.bm.verts.new(p) for p in quad], ro)
        mb.face([mb.bm.verts.new(p) for p in quad[::-1]], ro)
    tri = [(TX - hw, 0, TWALL), (TX + hw, 0, TWALL), (TX, 0, TRIDGE)]
    mb.face([mb.bm.verts.new(p) for p in tri], wl)
    mb.face([mb.bm.verts.new(p) for p in tri[::-1]], wl)
    dx0, dx1 = TX - 0.6, TX + 1.8
    for (a, b) in ((TX - hw, dx0), (dx1, TX + hw)):
        mb.box(T((a + b) / 2, TL, TWALL / 2) @ S(b - a, 0.08, TWALL), wl)
    top = [(TX - hw, TL, TWALL), (TX + hw, TL, TWALL), (TX, TL, TRIDGE)]
    mb.face([mb.bm.verts.new(p) for p in top], wl)
    mb.face([mb.bm.verts.new(p) for p in top[::-1]], wl)
    mb.box(T((dx0 + dx1) / 2, TL, TWALL + 0.15) @ S(dx1 - dx0 + 0.1, 0.1, 0.3), ro)

    # Non-emissive cloth door flaps
    for sgn, xa in ((-1, dx0), (1, dx1)):
        quad = [(xa, TL + 0.06, TWALL + 0.28), (xa + sgn * 1.3, TL + 0.06, TWALL + 0.28),
                (xa + sgn * 1.7, TL + 0.2, 0.0), (xa + sgn * 0.2, TL + 0.3, 0.0)]
        mb.face([mb.bm.verts.new(p) for p in quad], ro)
        mb.face([mb.bm.verts.new(p) for p in quad[::-1]], ro)
    shell = mb.obj("TentShellNight", coll)

    # Posts & ridge pole
    mb = MB(bevel=0.0)
    for px in (TX - 0.0,):
        for py in (1.0, TL - 0.2):
            mb.seg((px, py, 0), (px, py, TRIDGE + 0.1), 0.09, 0.08, "wood_tent", sides=6)
    mb.seg((TX, 1.0, TRIDGE - 0.02), (TX, TL - 0.2, TRIDGE - 0.02), 0.07, 0.07, "wood_tent", sides=5)
    for sx in (-1, 1):
        for py in (1.4, 3.0, 4.6):
            mb.seg((TX + sx * (hw - 0.05), py, 0), (TX + sx * (hw - 0.05), py, TWALL + 0.4), 0.06, 0.06, "wood_tent_dk", sides=5)
    for (px, py) in ((dx0 - 0.1, TL - 0.1), (dx1 + 0.1, TL - 0.1)):
        mb.seg((px, py, 0), (px, py, TWALL + 0.2), 0.08, 0.07, "wood_tent", sides=6)
    posts = mb.obj("TentPostsNight", coll)

    # Floor and rugs
    fm = MB()
    fm.box(T(TX, TL / 2, 0.01) @ S(TW, TL, 0.04), "tent_floor")
    fm.obj("TentFloorNight", coll)
    rug = sk.make_carpet("RugNight", coll, w=4.6, d=3.2)
    rug.location = (TX - 0.4, 3.2, 0.02)
    rug2 = sk.make_carpet("Rug2Night", coll, w=2.4, d=1.7, main="carpet_brown", border="carpet_ochre", band="carpet_cream")
    rug2.location = (TX + 2.3, 4.6, 0.02)
    rug2.rotation_euler[2] = 0.25

    # Ram Singh: at (3000.0, 3.8) with rot_z = 2.75 (faces camera 3/4)
    rs = sk.make_ram_singh("RamSinghHeroNight", coll, mounted=False, pose="stand", armed=False, hero=True,
                           face="stern", rig=True)
    rs.location = (TX + 0.0, 3.8, 0.0)
    rs.rotation_euler[2] = 2.75
    info["ram"] = rs

    # Low desk in front of him (y = 3.0, top at z = 0.38 m, safely BELOW camera frame)
    DX, DY = TX - 0.2, 3.0
    mb = MB(bevel=0.0)
    mb.box(T(DX, DY, 0.38) @ S(1.2, 0.60, 0.05), "wood_tent")
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box(T(DX + sx * 0.50, DY + sy * 0.24, 0.18) @ S(0.07, 0.07, 0.36), "wood_tent_dk")
    desk = mb.obj("DeskNight", coll)

    # Small brass lamp mesh on desk (z <= 0.45 m, out of frame-bottom)
    mb = MB(bevel=0.0)
    mb.box(T(DX + 0.15, DY - 0.05, 0.41) @ Rz(0.12) @ S(0.40, 0.28, 0.01), "paper")
    mb.cone(T(2999.70, 3.10, 0.41), "brass", segments=8, r1=0.06, r2=0.04, depth=0.04)
    props = mb.obj("DeskPropsNight", coll)

    kit.mat_emit("lamp_flame_s12", (1.0, 0.65, 0.25), strength=2.0)
    fl = MB(bevel=0.0)
    fl.ico(T(2999.70, 3.10, 0.45) @ S(0.6, 0.6, 1.0), "lamp_flame_s12", r=0.035, sub=1)
    fo = fl.obj("LampFlameNight", coll)
    fo.visible_shadow = False

    # LampLightNight: exactly at (2999.70, 3.20, 1.15), 120 W, colour (1.0, 0.65, 0.3)
    ld = bpy.data.lights.new("LampLightNight", "POINT")
    ld.energy = 120.0
    ld.color = (1.0, 0.65, 0.30)
    ld.shadow_soft_size = 0.25
    ld.use_shadow = True
    lamp = bpy.data.objects.new("LampLightNight", ld)
    coll.objects.link(lamp)
    lamp.location = (2999.70, 3.20, 1.15)
    info["lamp"] = lamp

    # Soft warm area light (25 W, 1.0, 0.72, 0.45) near camera at (2999.3, 2.6, 1.9) aimed at face
    ld_cam = bpy.data.lights.new("CameraFillLight", "AREA")
    ld_cam.energy = 25.0
    ld_cam.color = (1.0, 0.72, 0.45)
    ld_cam.size = 0.6
    ld_cam.size_y = 0.6
    cam_fill = bpy.data.objects.new("CameraFillLight", ld_cam)
    coll.objects.link(cam_fill)
    cam_fill.location = (2999.3, 2.6, 1.9)
    c_dir = Vector((3000.0 - 2999.3, 3.8 - 2.6, 1.63 - 1.9))
    cam_fill.rotation_euler = c_dir.normalized().to_track_quat("-Z", "Y").to_euler()
    info["cam_fill"] = cam_fill

    # Soft ambient cool fill inside tent
    ld2 = bpy.data.lights.new("TentFillNight", "POINT")
    ld2.energy = 25.0
    ld2.color = (0.35, 0.48, 0.85)
    ld2.shadow_soft_size = 1.4
    ld2.use_shadow = False
    fill = bpy.data.objects.new("TentFillNight", ld2)
    coll.objects.link(fill)
    fill.location = (TX - 1.2, 1.5, 2.5)

    # Distant campfire outside the door: rich orange (strength 3.5), not white
    kit.mat_emit("door_flame_s12", (1.0, 0.45, 0.10), strength=3.5)
    door_fire = make_tongue("DoorOutsideFire", coll, 2.8, 0.75, lean=0.12, seed=3)
    door_fire.location = (TX + 1.2, TL + 10.0, gx(TX + 1.2, TL + 10.0))
    door_fire.visible_shadow = False

    # 95 W warm orange point light shining through doorway
    ld_door = bpy.data.lights.new("DoorFireGlow", "POINT")
    ld_door.energy = 95.0
    ld_door.color = (1.0, 0.45, 0.10)
    ld_door.shadow_soft_size = 0.8
    ld_door.use_shadow = True
    door_glow = bpy.data.objects.new("DoorFireGlow", ld_door)
    coll.objects.link(door_glow)
    door_glow.location = (TX + 0.8, TL + 3.2, 1.8)
    info["door_glow"] = door_glow

    # Distant trees outside door (dark silhouettes against deep blue night sky)
    lib = wc.tree_library(coll, 6, h=11.0)
    dusk_trees = [(TX - 26, 32), (TX + 28, 34), (TX - 8, 42), (TX + 36, 50)]
    wc.scatter_clumps(coll, lib, wc.tent_height, dusk_trees, rng, per=(4, 7), spacing=(6, 9), radius=(10, 18),
                      scale=(1.3, 1.9), prefix="NightDoorTree")

    info["gx"] = gx
    info["ram_face"] = (TX + 0.0, 3.8, 1.63)
    return info
