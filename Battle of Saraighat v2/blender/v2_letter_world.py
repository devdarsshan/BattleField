"""Saraighat v2: beat S23 world - Ahom camp at the foot of Itakhuli hill at night.

Builds on v2_narrows_world.py (reusing its terrain, river, hill, trees and library).
Adds the small Ahom riverside camp:
  - Thatched huts under the hill framing the camp
  - Campfire with burning logs, embers, multi-tongue flame and warm firelight
  - Soft semi-transparent faint smoke plume drifting upward
  - Wooden post driven into the ground right by the fire
  - Bold arrow with rolled letter (plain cream paper, blank, tied with red thread)
  - Bright arrow flight trail
  - Unrolled letter prop (large blank cream parchment, no text)
  - Night sky with rich sapphire/indigo glow, cool blue moonlight, and hilltop beacon light in Lachit's shelter
"""
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import v2_narrows_world as W                                    # noqa: E402
import saraighat_kit as sk                                      # noqa: E402
import colachel_kit as kit                                      # noqa: E402
import colachel_world as cw                                     # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz                   # noqa: E402

# ------------------------------------------------------------------ Palette
LETTER_COLOURS = {
    # Letter & Arrow
    "paper_cream":       (0.94, 0.91, 0.82),    # plain cream letter paper
    "paper_cream_shade": (0.82, 0.78, 0.68),    # reverse / shaded side
    "thread_red":        (0.82, 0.12, 0.09),    # Ahom red thread
    "arrow_wood":        (0.35, 0.25, 0.15),    # dark bamboo / wood shaft
    "arrow_fletch":      (0.90, 0.90, 0.88),    # feather vanes
    "arrow_steel":       (0.30, 0.32, 0.35),    # forged iron head
    "arrow_trail":       (1.00, 0.95, 0.75),    # bright luminous motion trail
    # Camp wood & post
    "wood_post":         (0.36, 0.26, 0.16),    # timber post
    "wood_post_dk":      (0.24, 0.16, 0.10),
    "wood_tent_dk":      (0.30, 0.19, 0.12),
    # Campfire (orange-yellow, never pink or white)
    "fire_rock":         (0.48, 0.44, 0.40),
    "fire_ember":        (1.00, 0.22, 0.03),
    "fire_orange":       (1.00, 0.36, 0.04),
    "fire_yellow":       (1.00, 0.52, 0.05),
    # Extra kit colours for safety
    "smoke":             (0.88, 0.87, 0.84),
    "dust":              (0.80, 0.68, 0.46),
    "post":              (0.40, 0.31, 0.24),
    "steel":             (0.62, 0.63, 0.66),
    "cloth_t":           (0.62, 0.50, 0.38),
    "clay_pot":          (0.70, 0.36, 0.22),
    "bamboo":            (0.78, 0.69, 0.30),
    "bamboo_dk":         (0.55, 0.47, 0.20),
}


def register_palette():
    sk.register_palette()
    for k, v in LETTER_COLOURS.items():
        kit.PALETTE[k] = v


register_palette()


# ------------------------------------------------------------------ Props
def make_wooden_post(name, collection, h=1.85, r=0.085, seed=0):
    """Sturdy rough-hewn timber/bamboo post driven into the earth right by the campfire."""
    register_palette()
    rng = random.Random(seed)
    mb = MB(bevel=0.005)
    mb.seg((0, 0, -0.3), (0, 0, h), r * 1.15, r * 0.9, "wood_post", sides=7)
    mb.cone(T(0, 0, h + 0.02), "wood_post_dk", segments=7, r1=r * 0.92, r2=r * 0.88, depth=0.04)
    # cross-peg and rope lashing
    mb.box(T(0, 0.02, h * 0.65) @ S(0.26, 0.06, 0.06), "wood_post_dk")
    for zr in (h * 0.62, h * 0.68):
        mb.cone(T(0, 0, zr), "cloth_t", segments=8, r1=r * 1.06, r2=r * 1.06, depth=0.025)
    ob = mb.obj(name, collection)
    return ob


ARROW_K = 1.45          # toy-scale arrow: long enough to read from 15 m


def make_arrow_prop(name, collection):
    """Bold, clearly readable arrow: wooden shaft, steel bodkin head, 3 feather vanes, and rolled blank cream letter."""
    register_palette()
    mb = MB(bevel=0.0)
    # Shaft along +Y: length 1.10 m, radius 0.015 m (thick enough to read clearly)
    mb.seg((0, 0, 0), (0, 1.10, 0), 0.019, 0.019, "arrow_wood", sides=6)
    # Steel bodkin head at tip
    mb.cone(T(0, 1.16, 0) @ Rx(math.pi / 2), "arrow_steel", segments=4, r1=0.035, r2=0.0, depth=0.12)
    # 3 bold feather vanes at rear (y from 0.05 to 0.28)
    for i in range(3):
        M = Rz(i * math.tau / 3)
        v_pts = [(0.015, 0.05, 0.0), (0.06, 0.09, 0.0), (0.06, 0.25, 0.0), (0.015, 0.28, 0.0)]
        for sgn in (-1, 1):
            quad = [M @ Vector((p[0] * sgn * 0.5, p[1], p[0])) for p in v_pts]
            mb.face([mb.bm.verts.new(p) for p in (quad if sgn > 0 else quad[::-1])], "arrow_fletch")
    bmesh.ops.scale(mb.bm, vec=(ARROW_K, ARROW_K, ARROW_K), verts=list(mb.bm.verts))
    ob = mb.obj(name, collection)
    return ob


def make_thread_ring(name, collection, r=0.082):
    """Two red thread bands round a roll; local Z is the roll axis (the sheet mesh's Z)."""
    register_palette()
    mb = MB(bevel=0.0)
    for zb in (-0.085, 0.085):
        mb.cone(T(0, 0, zb), "thread_red", segments=12, r1=r, r2=r, depth=0.022)
    mb.seg((r, 0, 0.085), (r + 0.06, 0.0, -0.06), 0.005, 0.004, "thread_red", sides=3)
    return mb.obj(name, collection)


def make_arrow_trail(name, collection, length=9.0):
    """Bright luminous flight streak trailing behind the arrow in the dark night."""
    register_palette()
    mb = MB(bevel=0.0)
    kit.mat_emit("arrow_trail", LETTER_COLOURS["arrow_trail"], strength=28.0)
    # Tapered streak behind the arrow origin along -Y
    mb.cone(T(0, -length / 2, 0) @ Rx(math.pi / 2), "arrow_trail", segments=5, r1=0.004, r2=0.07, depth=length)
    ob = mb.obj(name, collection)
    ob.visible_shadow = False
    return ob


def make_unrolled_letter(name, collection, w=0.35, h=0.25):
    """Flat cream sheet (0.35 x 0.25 m), blank paper, held between Guard 1's hands, strictly NO writing."""
    register_palette()
    mb = MB(bevel=0.0)
    nx, ny = 7, 5
    verts = []
    for j in range(ny):
        y = -h / 2 + h * j / (ny - 1)
        row = []
        for i in range(nx):
            x = -w / 2 + w * i / (nx - 1)
            u = 2 * x / w
            zc = 0.012 * (1.0 - u * u)
            row.append(mb.bm.verts.new((x, y, zc)))
        verts.append(row)
    for j in range(ny - 1):
        for i in range(nx - 1):
            quad = [verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]]
            mb.face(quad, "paper_cream")
            mb.face([mb.bm.verts.new(v.co) for v in quad[::-1]], "paper_cream_shade")
    # Red untied thread dangling at top corner
    mb.seg((w / 2 - 0.02, h / 2, 0.01), (w / 2 + 0.02, h / 2 + 0.04, -0.04), 0.003, 0.002, "thread_red", sides=3)
    mb.seg((w / 2 + 0.02, h / 2 + 0.04, -0.04), (w / 2 + 0.01, h / 2 + 0.08, -0.08), 0.002, 0.002, "thread_red", sides=3)
    ob = mb.obj(name, collection)
    return ob



def make_paper_sheet(name, collection, w=0.30, L=0.36, nx=48):
    """Blank cream sheet that can roll up. Mesh-local: length along X (0..L), width along Z (+-w/2), normal Y. A Simple Deform
    BEND on axis Z curls it into a tube whose axis is local Z; animate modifiers["Roll"].angle (about 500 deg = rolled, 0 = flat).
    One plain cream material both sides: no text."""
    register_palette()
    mb = MB(bevel=0.0)
    rows = []
    for k in range(nx + 1):
        x = L * k / nx
        rows.append([mb.bm.verts.new((x, 0.0, -w / 2)), mb.bm.verts.new((x, 0.0, 0.0)), mb.bm.verts.new((x, 0.0, w / 2))])
    for k in range(nx):
        for j in range(2):
            quad = [rows[k][j], rows[k + 1][j], rows[k + 1][j + 1], rows[k][j + 1]]
            mb.face(quad, "paper_cream")
            mb.face([mb.bm.verts.new(v.co) for v in quad[::-1]], "paper_cream")
    ob = mb.obj(name, collection)
    md = ob.modifiers.new("Roll", "SIMPLE_DEFORM")
    md.deform_method, md.deform_axis, md.angle = "BEND", "Z", math.radians(360.0)
    return ob


def add_stars(collection, n=260, seed=5):
    """Tiny emissive points high in the northern/southern sky (no world texture needed)."""
    rng = random.Random(seed)
    kit.mat_emit("star", (0.85, 0.92, 1.0), strength=9.0)
    mb = MB(bevel=0.0)
    for _ in range(n):
        a = rng.uniform(0, math.tau)
        el = math.asin(rng.uniform(0.05, 0.98))
        r = 3200.0
        p = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * r
        mb.ico(T(p.x, p.y, p.z), "star", r=rng.uniform(2.2, 5.0), sub=0)
    ob = mb.obj("Stars", collection)
    ob.visible_shadow = False
    ob.visible_glossy = False
    return ob


def soft_glow_material(name, colour=(1.0, 0.62, 0.22), strength=9.0, power=1.6):
    """Emission that fades to nothing at the sphere's edge (a round glow, no hard disc)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*kit.srgb_to_linear(colour), 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = power
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs["Fac"])
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    return m


def emission_material(name, colour, strength):
    """Pure emission (no diffuse): flames lit by their own point light would otherwise blow out to pink."""
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*kit.srgb_to_linear(colour), 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def make_campfire(name, collection, seed=0):
    """Campfire with stone circle, embers, crossed logs, multi-tongue flame and warm point light."""
    register_palette()
    rng = random.Random(seed)
    mb = MB(bevel=0.01)
    # Ring of rocks
    n_stones = 10
    r_ring = 0.65
    for k in range(n_stones):
        a = k * math.tau / n_stones + rng.uniform(-0.1, 0.1)
        p = Vector((math.cos(a) * r_ring, math.sin(a) * r_ring, 0.10))
        mb.ico(T(p) @ S(1.15, 0.95, 0.70) @ Rz(rng.uniform(0, 3)), "fire_rock", r=0.16, sub=1, jitter=0.2, rng=rng)
    # Burning timber logs
    mb.seg((-0.52, -0.18, 0.14), (0.48, 0.22, 0.18), 0.08, 0.065, "wood_post_dk", sides=5)
    mb.seg((-0.22, 0.46, 0.16), (0.28, -0.42, 0.20), 0.075, 0.065, "wood_post_dk", sides=5)
    mb.seg((0.36, 0.30, 0.17), (-0.32, -0.25, 0.24), 0.07, 0.06, "wood_post_dk", sides=5)
    mb.seg((-0.38, 0.28, 0.18), (0.35, -0.22, 0.22), 0.065, 0.06, "wood_post_dk", sides=5)
    # Glowing ember bed
    emission_material("fire_ember", LETTER_COLOURS["fire_ember"], 1.6)
    mb.ico(T(0, 0, 0.10) @ S(1.3, 1.3, 0.55), "fire_ember", r=0.34, sub=1, jitter=0.15, rng=rng)
    ob = mb.obj(name, collection)

    # Multi-tongue flame: emissive orange-yellow (strength 3-6), never pink or white
    emission_material("fire_orange", LETTER_COLOURS["fire_orange"], 1.7)
    emission_material("fire_yellow", LETTER_COLOURS["fire_yellow"], 2.3)

    fl = MB()
    # Central flame tongue (tall, yellow core)
    fl.ico(T(0, 0, 0.32) @ S(0.75, 0.75, 1.3), "fire_yellow", r=0.22, sub=1)
    fl.cone(T(0, 0, 0.62), "fire_yellow", segments=6, r1=0.14, r2=0.0, depth=0.40)
    # Outer licking tongues (orange)
    fl_offsets = [
        (0.12, 0.10, 0.28, 0.75, 0.11, 0.34, 0.3),
        (-0.14, 0.08, 0.26, 0.70, 0.10, 0.32, -0.4),
        (0.06, -0.14, 0.27, 0.80, 0.12, 0.36, 0.2),
        (-0.10, -0.12, 0.25, 0.65, 0.09, 0.28, -0.2),
    ]
    for fx, fy, fz, fsc, fr1, fdep, fang in fl_offsets:
        fl.ico(T(fx, fy, fz) @ S(fsc, fsc, 1.2), "fire_orange", r=0.16, sub=1)
        fl.cone(T(fx * 1.1, fy * 1.1, fz + fdep * 0.7) @ Rx(fang * 0.5) @ Ry(fang * 0.3), "fire_orange",
                segments=5, r1=fr1, r2=0.0, depth=fdep)

    fo = fl.obj(name + "_Flame", collection, parent=ob)
    fo.visible_shadow = False

    # Warm campfire point light: 550 W (within 400-800 W range per night_recipe), warm colour (1.0, 0.55, 0.2)
    ld = bpy.data.lights.new(name + "_Light", "POINT")
    ld.energy = 550.0
    ld.color = (1.0, 0.55, 0.20)
    ld.shadow_soft_size = 0.45
    ld.use_shadow = True
    lo = bpy.data.objects.new(name + "_Light", ld)
    collection.objects.link(lo)
    lo.location = (0, 0, 0.45)
    lo.parent = ob

    return ob, lo, fo


# ------------------------------------------------------------------ Night Environment
def add_night_haze(collection, density=0.0002, color=(0.30, 0.40, 0.64)):
    """Bounded volume box for aerial perspective (never a world volume)."""
    haze = bpy.data.objects.get("Haze")
    if haze:
        return haze
    m = bpy.data.materials.new("Haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*kit.srgb_to_linear(color), 1)
    vol.inputs["Density"].default_value = density
    vol.inputs["Anisotropy"].default_value = 0.35
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    mb = MB()
    mb.box(T(-50, -180, 50) @ S(2400, 2400, 300), "Haze")
    ob = mb.obj("Haze", collection)
    ob.data.materials[0] = m
    ob.display_type = "BOUNDS"
    bpy.context.scene.eevee.volumetric_end = 4000.0
    return ob


def setup_night_environment(info, camp_origin):
    """Tune sky and lighting to match S12 night exactly per night_recipe.md."""
    # World background ramp: rich night sapphire & indigo (from S12 night)
    w = bpy.context.scene.world.node_tree
    ramp = next(n for n in w.nodes if n.bl_idname == "ShaderNodeValToRGB").color_ramp
    ramp.elements[0].color = (*kit.srgb_to_linear((0.20, 0.32, 0.66)), 1)      # horizon: luminous sapphire
    ramp.elements[1].color = (*kit.srgb_to_linear((0.11, 0.19, 0.50)), 1)      # mid: royal night blue
    ramp.elements[2].color = (*kit.srgb_to_linear((0.05, 0.10, 0.34)), 1)      # zenith: deep navy

    # Sky background strength 1.3
    bg = next(n for n in w.nodes if n.bl_idname == "ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.3

    # MapRange From Max 0.26
    mr = next((n for n in w.nodes if n.bl_idname == "ShaderNodeMapRange"), None)
    if mr:
        mr.inputs["From Max"].default_value = 0.26

    # Key sun ("moon"): energy 1.6, colour (0.28, 0.46, 1.0), direction (-0.30, 0.55, -0.75), shadows on
    sun = info.get("sun")
    if sun:
        sun.data.energy = 4.5      # recipe 1.6: this set's green ground needs more moonlight to read like S12
        sun.data.color = (0.34, 0.52, 1.0)
        sun.data.angle = math.radians(16.0)
        sun.rotation_mode = "XYZ"
        sun.rotation_euler = Vector((0.22, -0.62, -0.62)).normalized().to_track_quat("-Z", "Y").to_euler()   # light travels south: lights the hill face toward the camp
        sun.data.use_shadow = True

    # Fill sun (no shadow, angle 30 deg): energy 1.0, colour (0.30, 0.48, 1.0)
    fill = bpy.data.objects.get("FillSun")
    if fill:
        fill.data.energy = 2.4
        fill.data.color = (0.32, 0.50, 1.0)
        fill.data.angle = math.radians(30.0)
        fill.data.use_shadow = False

    # Haze box (never a world volume): colour (0.30, 0.40, 0.64), density 0.0002
    add_night_haze(info["coll"]["rig"], density=0.0002, color=(0.30, 0.40, 0.64))
    add_stars(info["coll"]["rig"])


def build_hilltop_beacon(coll, info):
    """Lachit's hilltop shelter on top of Itakhuli hill, with a small warm lamp glowing against the blue sky."""
    register_palette()
    # Hilltop shelter at Itakhuli plateau: (-64.4, -227.8, 59.0)
    M = W.shelter_root_matrix()
    shelter = sk.make_thatch_shelter("HilltopShelter", coll, w=4.5, d=3.8, h=2.6, seed=4, mat_floor=True)
    shelter.matrix_world = M

    # Small warm fire stand / lamp inside / near the shelter
    fl = sk.make_fire_stand("HilltopLamp", coll, h=1.4, lit=True)
    fl.matrix_world = M @ T(0.8, -0.6, 0.0)

    # Beacon point light: warm lamp (600W, radius 0.6m)
    ld = bpy.data.lights.new("HilltopBeacon", "POINT")
    ld.energy = 600.0
    ld.color = (1.0, 0.65, 0.25)
    ld.shadow_soft_size = 0.6
    ld.use_shadow = False
    lo = bpy.data.objects.new("HilltopBeacon", ld)
    coll.objects.link(lo)
    lo.matrix_world = M @ T(0.8, -0.6, 1.5)

    # Emissive flame on the lamp
    kit.mat_emit("lamp_flame", (1.0, 0.75, 0.25), 18.0)
    mb = MB(bevel=0.0)
    mb.ico(T(0, 0, 0), "lamp_flame", r=0.25, sub=1)
    halo = mb.obj("HilltopLampGlow", coll)
    halo.matrix_world = M @ T(0.8, -0.6, 1.4)
    halo.visible_shadow = False
    # soft round glow so the lamp reads from the camp 80 m away
    kit.PALETTE["lamp_glow"] = (1.0, 0.62, 0.22)
    gl = MB(bevel=0.0)
    gl.ico(T(0, 0, 0), "lamp_glow", r=1.0, sub=2)
    glow = gl.obj("HilltopLampHalo", coll)
    glow.data.materials[0] = soft_glow_material("lamp_glow_soft", strength=16.0, power=2.4)
    glow.matrix_world = M @ T(0.8, -0.6, 1.5) @ S(3.4, 3.4, 3.4)
    glow.visible_shadow = False

    return shelter, fl, lo, halo


# ------------------------------------------------------------------ Camp Setup
def build_camp_props(coll, camp_origin, rng, lib=None):
    """Thatched huts, campfire, post, and camp scatter under the hill."""
    register_palette()
    cx, cy, cz = camp_origin
    out = {}

    # Wooden post right next to the fire (forward-left of the fire)
    post_pos = (cx + 0.85, cy - 0.15, W.height(cx + 0.85, cy - 0.15))
    post = make_wooden_post("ArrowPost", coll, h=1.85, r=0.085, seed=7)
    post.location = post_pos
    post.rotation_euler = (0.04, -0.02, 0.08)
    out["post"] = post
    out["post_pos"] = post_pos

    # Campfire (warm accent per night_recipe)
    fire_pos = (cx - 0.15, cy - 0.20, W.height(cx - 0.15, cy - 0.20))
    fire_ob, fire_light, flame_ob = make_campfire("Campfire", coll, seed=3)
    fire_ob.location = fire_pos
    out["campfire"] = fire_ob
    out["fire_light"] = fire_light
    out["flame"] = flame_ob
    out["fire_pos"] = fire_pos

    # Huts framing the camp clearing under the hill:
    # Hut 1: left flank, angled toward the fire
    h1_pos = (cx - 11.5, cy - 5.0, W.height(cx - 11.5, cy - 5.0))
    h1 = kit.make_hut_gable("CampHut1", coll, w=4.5, d=3.5, h=2.3, seed=1)
    h1.location = h1_pos
    h1.rotation_euler[2] = math.radians(22.0)
    out["hut1"] = h1

    # Hut 2: right flank, angled toward the fire
    h2_pos = (cx - 8.6, cy + 0.2, W.height(cx - 8.6, cy + 0.2))
    h2 = kit.make_hut_gable("CampHut2", coll, w=4.2, d=3.4, h=2.2, seed=2)
    h2.location = h2_pos
    h2.rotation_euler[2] = math.radians(-18.0)
    out["hut2"] = h2

    # Hut 3: rear-left flank against the foot of the hill
    h3_pos = (cx + 10.5, cy - 10.5, W.height(cx + 10.5, cy - 10.5))
    h3 = kit.make_hut_gable("CampHut3", coll, w=3.8, d=3.0, h=2.0, seed=3)
    h3.location = h3_pos
    h3.rotation_euler[2] = math.radians(12.0)
    out["hut3"] = h3

    # Open lean-to bamboo rack and jars at the camp perimeter
    mb = MB(bevel=0.0)
    mb.seg((cx + 6.0, cy - 7.4, cz), (cx + 6.0, cy - 7.4, cz + 1.6), 0.06, 0.05, "bamboo_dk", sides=5)
    mb.seg((cx + 7.8, cy - 7.4, cz), (cx + 7.8, cy - 7.4, cz + 1.6), 0.06, 0.05, "bamboo_dk", sides=5)
    mb.seg((cx + 5.9, cy - 7.4, cz + 1.5), (cx + 7.9, cy - 7.4, cz + 1.5), 0.05, 0.05, "bamboo", sides=5)
    mb.seg((cx + 5.9, cy - 7.4, cz + 0.8), (cx + 7.9, cy - 7.4, cz + 0.8), 0.05, 0.05, "bamboo", sides=5)
    # Spears resting on the rack
    for k in range(3):
        mb.seg((cx + 6.3 + 0.6 * k, cy - 7.5, cz), (cx + 6.5 + 0.6 * k, cy - 7.2, cz + 2.3), 0.022, 0.02, "post", sides=4)
        mb.cone(T(cx + 6.5 + 0.6 * k, cy - 7.2, cz + 2.4), "steel", segments=4, r1=0.045, r2=0.0, depth=0.24)
    # Clay water jars by the rack
    for k, (jx, jy) in enumerate(((6.6, -7.2), (7.1, -7.3))):
        jz = W.height(cx + jx, cy + jy)
        mb.cone(T(cx + jx, cy + jy, jz + 0.28), "clay_pot", segments=8, r1=0.22, r2=0.14, depth=0.45)
        mb.cone(T(cx + jx, cy + jy, jz + 0.52), "clay_pot", segments=8, r1=0.12, r2=0.16, depth=0.10)
    out["rack"] = mb.obj("CampRack", coll)

    # Stumps / logs for seating around the fire
    mb_seat = MB(bevel=0.01)
    s1_pos = (cx + 1.5, cy - 0.5, W.height(cx + 1.5, cy - 0.5))
    mb_seat.cone(T(s1_pos[0], s1_pos[1], s1_pos[2] + 0.18), "wood_post_dk", segments=7, r1=0.24, r2=0.22, depth=0.36)
    s2_pos = (cx - 1.4, cy + 0.4, W.height(cx - 1.4, cy + 0.4))
    mb_seat.cone(T(s2_pos[0], s2_pos[1], s2_pos[2] + 0.18), "wood_post_dk", segments=7, r1=0.25, r2=0.22, depth=0.36)
    out["seats"] = mb_seat.obj("CampSeats", coll)

    # Arrow props:
    # Shot 1 arrow + flight trail
    arrow1 = make_arrow_prop("ArrowShot1", coll)
    trail1 = make_arrow_trail("ArrowTrail", coll)
    trail1.parent = arrow1
    out["arrow1"] = arrow1
    out["trail1"] = trail1

    # the letter: a blank sheet that starts rolled and tied with red thread (film script bakes where it is each frame)
    out["unrolled_letter"] = make_paper_sheet("PaperSheet", coll)
    out["thread"] = make_thread_ring("LetterThread", coll)

    # Tree clumps framing the camp perimeter and slope
    if lib:
        for i, (tx, ty, sc) in enumerate([]):
            src = lib.areca[i % len(lib.areca)]
            tz = W.height(cx + tx, cy + ty)
            kit.instance(src, f"CampTree{i}", coll, (cx + tx, cy + ty, tz - 0.3), rot_z=rng.uniform(0, math.tau), scale=sc)

    return out


def tune_terrain_for_night(sat=0.62, val=0.92):
    """The narrows terrain is vivid day green: pull its saturation down so moonlight turns it blue-grey, like the S12 night."""
    m = bpy.data.materials.get("TerrainCol")
    if not m or not m.use_nodes:
        return
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    link = next((l for l in nt.links if l.to_socket == b.inputs["Base Color"]), None)
    if not link:
        return
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = sat
    hs.inputs["Value"].default_value = val
    src = link.from_socket
    nt.links.remove(link)
    nt.links.new(src, hs.inputs["Color"])
    nt.links.new(hs.outputs["Color"], b.inputs["Base Color"])


# ------------------------------------------------------------------ Whole Set Builder
def build_letter_world(frames, res=(960, 540), samples=16, seed=7):
    """Build the complete S23 set: Itakhuli hill diorama, night sky/moon, hilltop shelter beacon, and Ahom camp."""
    register_palette()
    rng = random.Random(seed)

    # Build the base narrows set (terrain, river, hill, tree clumps)
    info = W.build_set(frames, res=res, samples=samples, seed=seed)

    # Re-register letter palette after kit.reset_scene inside W.build_set
    register_palette()

    tune_terrain_for_night()

    # Create camp and hilltop collections
    c_camp = kit.new_collection("Camp")
    c_hill = kit.new_collection("Hilltop")
    info["coll"]["camp"] = c_camp
    info["coll"]["hill"] = c_hill

    # Ahom camp at the foot of Itakhuli hill by the south shore
    # Coordinate: (-44.0, -154.0), facing south toward the hill
    camp_origin = (-44.0, -154.0, W.height(-44.0, -154.0))
    info["camp_origin"] = camp_origin

    # Configure deep sapphire night sky & moon
    setup_night_environment(info, camp_origin)

    # Lachit's shelter with glowing beacon on top of Itakhuli hill
    build_hilltop_beacon(c_hill, info)

    # Build campfire, post, huts, scatter and props
    camp_props = build_camp_props(c_camp, camp_origin, rng, lib=info.get("lib"))
    info["camp_props"] = camp_props

    return info
