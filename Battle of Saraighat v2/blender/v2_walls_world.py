"""v2 walls world: Itakhuli hill fort, the second hill, the river and the long earth walls (beats S12, S16, S18, S19).

Metres. X runs west to east (the river flows west, the Mughals come from the west), Y runs south to north.
  * Hill A (Itakhuli): plateau |x| < 20, 10 < y < 36 at Z_TOP, terraced south face to the river bank, fort on top.
  * Hill B: a rounded hill at x = 150.
  * The river lies at y = -34 .. -106 (centre River_cy(x)); the earth wall (rampart + bamboo palisade) runs along
    y = WALL_Y from hill A to hill B with the ditch on the north (enemy) side.
Everything is simple: big faceted forms, flat colours, a few tree clumps and rocks. Figures and props come from
saraighat_kit only. This file also holds the animation helpers (rig, action cycles) used by v2_walls_film.py.
"""
import math
import os
import random
import sys

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy                                       # noqa: E402
import bmesh                                     # noqa: E402
from mathutils import Matrix, Vector             # noqa: E402

import saraighat_kit as sk                       # noqa: E402
import saraighat_look as look                    # noqa: E402
import assam_flora as fl                         # noqa: E402
import colachel_world as cw                      # noqa: E402

kit = sk.kit
MB, T, S, Rx, Ry, Rz = kit.MB, kit.T, kit.S, kit.Rx, kit.Ry, kit.Rz
PI = math.pi
FPS = 24

# ------------------------------------------------------------------ layout constants
Z_TOP = 24.0                      # Itakhuli plateau height
PLAIN = 1.2                       # level of the plain
FORT_C = Vector((0.0, 23.0, Z_TOP))
FORT_S = 1.5
HB_C = (150.0, 8.0)               # hill B centre
WALL_Y = -3.0                     # wall line (world Y)
WALL_X0, WALL_X1 = 30.0, 132.0
WALL_S = 1.6                      # wall scale (kit rampart is 2.6 m high)
RIVER_HALF = 36.0
GAP_E = 0.55                       # height fraction of the earth fill in an unfinished gap
GAP_LOCAL = [(-3.2, 3.2), (3.5, 9.5)]       # unfinished gaps in the 2nd and 3rd rampart segments (kit metres)
GROUND0 = PLAIN - 0.2                # ground level under the wall

COLOURS = {
    "w_grass_a": (0.52, 0.55, 0.27), "w_grass_b": (0.38, 0.45, 0.21), "w_grass_c": (0.46, 0.51, 0.24),
    "w_dry": (0.60, 0.57, 0.29), "w_dirt": (0.60, 0.49, 0.33), "w_dirt_dk": (0.49, 0.39, 0.26),
    "w_rock_a": (0.55, 0.48, 0.38), "w_rock_b": (0.47, 0.42, 0.34), "w_rock_c": (0.62, 0.55, 0.44),
    "w_bank": (0.80, 0.70, 0.50), "w_wet": (0.66, 0.58, 0.42),
    "w_hill_a": (0.40, 0.48, 0.22), "w_hill_b": (0.30, 0.39, 0.18), "w_hill_c": (0.48, 0.52, 0.25),
    "w_far_a": (0.62, 0.70, 0.66), "w_far_b": (0.56, 0.66, 0.64),
    "w_water": (0.46, 0.64, 0.62),
    "w_ladder": (0.74, 0.62, 0.30),
}
for _k, _v in COLOURS.items():
    kit.PALETTE.setdefault(_k, _v)

# muddy brown and ochre earth for the wall and fort pad (the kit's earth reads orange): darker fresh faces, lighter dry top
EARTH = {"earth": (0.38, 0.28, 0.19), "rampart_top": (0.55, 0.43, 0.28), "earth_dk": (0.25, 0.18, 0.12),
         "ditch": (0.15, 0.11, 0.08), "soil": (0.31, 0.23, 0.15), "shawl_grey": (0.62, 0.62, 0.60)}
for _k, _v in EARTH.items():
    kit.PALETTE[_k] = _v


def recolour_earth():
    for k, v in EARTH.items():
        m = bpy.data.materials.get(k)
        if m is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if b:
            b.inputs["Base Color"].default_value = (*kit.srgb_to_linear(v), 1)
        m.diffuse_color = (*kit.srgb_to_linear(v), 1)


# ------------------------------------------------------------------ small maths
def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def sstep(a, b, x):
    t = clamp((x - a) / (b - a)) if a != b else 0.0
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def nz(x, y, s, o=0.0):
    return 0.5 * (math.sin(x / s * 1.3 + o) * math.cos(y / s * 1.1 + o * 1.7) +
                  0.7 * math.sin((x + y) / s * 0.7 + o * 2.3))


def river_cy(x):
    return -70.0 + 14.0 * math.sin(x / 230.0) + 150.0 * sstep(-260.0, -900.0, x)


# ------------------------------------------------------------------ the ground
def _terr_south(d):
    """Terraced height for distance d south of the plateau edge: two ledges and ladder risers."""
    if d <= 5.5:
        return lerp(Z_TOP, 16.6, sstep(0, 5.5, d))
    if d <= 10.5:
        return 16.6 - 0.3 * (d - 5.5) / 5.0
    if d <= 15.5:
        return lerp(16.3, 9.2, sstep(10.5, 15.5, d))
    if d <= 20.5:
        return 9.2 - 0.3 * (d - 15.5) / 5.0
    if d <= 26.0:
        return lerp(8.9, 2.8, sstep(20.5, 26.0, d))
    return lerp(2.8, PLAIN, sstep(26.0, 40.0, d))


def hill_a(x, y):
    dx = max(abs(x) - 20.0, 0.0)
    ds = max(10.0 - y, 0.0)
    dn = max(y - 36.0, 0.0)
    d = math.hypot(dx, max(ds, dn))
    smooth = Z_TOP * math.exp(-((d / 24.0) ** 1.6))
    if ds <= 0 or d <= 0:
        return smooth if d > 0 else Z_TOP
    sf = (ds / d) ** 1.6
    return lerp(smooth, _terr_south(d), sf)


def hill_b(x, y):
    r = math.hypot((x - HB_C[0]) / 38.0, (y - HB_C[1]) / 30.0)
    return 28.0 * math.exp(-(r ** 2.3) * 1.5)


DOMES = [  # (cx, cy, radius, height): big olive domes on both banks, as in the narrows set
    (-120, 150, 110, 55), (60, 210, 130, 70), (240, 175, 120, 62), (-330, 150, 120, 64), (430, 210, 140, 76),
    (-540, 270, 160, 88), (660, 190, 150, 72), (-90, 430, 220, 122), (310, 440, 220, 116),
    (-150, -240, 120, 60), (60, -255, 140, 72), (250, -225, 110, 56), (-420, -245, 130, 66), (450, -265, 140, 74),
    (-700, -300, 170, 92), (700, -300, 170, 86), (-120, -520, 230, 126), (330, -520, 230, 120),
    (-690, -300, 1, 1), (-1150, 380, 1, 1),
]
DOMES = [d for d in DOMES if d[2] > 1]
for _x, _h in ((-650, 80), (-950, 88), (-1250, 96), (-1550, 104)):          # hills closing in on the river to the west
    for _side in (1, -1):
        _R = 150.0 + 0.04 * abs(_x)
        DOMES.append((_x + 40 * _side, river_cy(_x) + _side * (_R * 0.9 + RIVER_HALF + 10.0), _R, _h))


def domes(x, y):
    m = 0.0
    for cx, cy, R, Hh in DOMES:
        r2 = ((x - cx) ** 2 + (y - cy) ** 2) / (R * R)
        if r2 < 1.0:
            m = max(m, Hh * (1.0 - r2) ** 1.4)
    return m


def land(x, y):
    """Terrain height ignoring the river channel."""
    z = PLAIN + 0.5 * nz(x, y, 30.0, 1.0) + 0.25 * nz(x, y, 9.0, 3.0)
    rr = math.hypot(x, y)
    z += 120.0 * (sstep(1400.0, 3800.0, rr) ** 1.5) * (0.6 + 0.5 * nz(x, y, 300.0, 2.0))
    z = max(z, domes(x, y) * (0.96 + 0.06 * nz(x, y, 40.0, 5.0)) + PLAIN)
    # flat working ground along the wall, with the ditch carved on the north side
    if WALL_X0 - 14.0 < x < WALL_X1 + 14.0:
        band = sstep(WALL_Y + 30.0, WALL_Y + 18.0, y) * sstep(WALL_Y - 30.0, WALL_Y - 12.0, y) *             sstep(WALL_X0 - 14.0, WALL_X0 + 4.0, x) * sstep(WALL_X1 + 14.0, WALL_X1 - 4.0, x)
        z = lerp(z, GROUND0 + 0.12 * nz(x, y, 14.0, 4.0), band)
        trench = sstep(WALL_Y + 3.0, WALL_Y + 6.2, y) * sstep(WALL_Y + 11.4, WALL_Y + 8.4, y)
        z -= 3.0 * trench * band
    z = max(z, hill_a(x, y) + 0.3 * nz(x, y, 6.0, 8.0), hill_b(x, y) + 0.5 * nz(x, y, 7.0, 4.0))
    return z


def height(x, y):
    z = land(x, y)
    t = abs(y - river_cy(x))
    k = sstep(RIVER_HALF + 18.0, RIVER_HALF - 3.0, t) * sstep(-1800.0, -1300.0, x)
    return lerp(z, -2.6, k)


def _axis(bands, lo, hi):
    vals = []
    for a, b, st in bands:
        v = a
        while v < b - 1e-6:
            vals.append(v)
            v += st
    vals.append(bands[-1][1])
    return vals


def build_ground(coll, seed=3):
    rng = random.Random(seed)
    xs = _axis([(-4500, -1500, 220), (-1500, -900, 30), (-900, -300, 12), (-300, -100, 6), (-100, 240, 2.0), (240, 420, 8), (420, 1500, 60), (1500, 4500, 220)], -4500, 4500)
    ys = _axis([(-4500, -1200, 220), (-1200, -300, 60), (-300, -140, 8), (-140, 60, 2.0), (60, 300, 6), (300, 1200, 60), (1200, 4500, 220)], -4500, 4500)
    bm = bmesh.new()
    grid = []
    for j, y in enumerate(ys):
        row = []
        for i, x in enumerate(xs):
            jx = jy = 0.0
            if 0 < i < len(xs) - 1 and 0 < j < len(ys) - 1:
                stx, sty = xs[i + 1] - xs[i], ys[j + 1] - ys[j]
                jx, jy = rng.uniform(-0.2, 0.2) * stx, rng.uniform(-0.2, 0.2) * sty
            px, py = x + jx, y + jy
            row.append(bm.verts.new((px, py, height(px, py))))
        grid.append(row)
    mats = ["w_grass_a", "w_grass_b", "w_grass_c", "w_dry", "w_dirt", "w_dirt_dk", "w_rock_a", "w_rock_b",
            "w_rock_c", "w_bank", "w_wet", "w_hill_a", "w_hill_b", "w_hill_c", "w_far_a", "w_far_b"]
    mi = {m: i for i, m in enumerate(mats)}
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c2, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            tris = ((a, b, c2), (a, c2, d)) if (i + j) % 2 == 0 else ((a, b, d), (b, c2, d))
            for tri in tris:
                f = bm.faces.new(tri)
                f.normal_update()
                cx = sum(v.co.x for v in tri) / 3
                cy = sum(v.co.y for v in tri) / 3
                cz = sum(v.co.z for v in tri) / 3
                slope = math.acos(clamp(f.normal.z, -1, 1))
                f.material_index = mi[_face_mat(cx, cy, cz, slope)]
    me = bpy.data.meshes.new("Ground")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(kit.mat(m))
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new("Ground", me)
    coll.objects.link(ob)
    return ob


def _face_mat(x, y, z, slope):
    rr = math.hypot(x, y)
    n1 = nz(x, y, 22.0, 2.0)
    n2 = nz(x, y, 9.0, 6.0)
    t = abs(y - river_cy(x))
    if rr > 1000:
        return "w_far_a" if n1 > 0 else "w_far_b"
    if z < -0.2:
        return "w_wet"
    if t < RIVER_HALF + 6.0 and z < 1.6:
        return "w_bank"
    if slope > 0.85 and z > 4.0:
        return ("w_rock_a", "w_rock_b", "w_rock_c")[int((n1 + 1.0) * 1.5) % 3]
    # trampled earth around the wall line and the hill A foot
    if 28.0 < x < 136.0 and z < 3.4 and (-15.5 < y < -7.5 or 2.0 < y < 10.0):
        return "w_dirt" if n1 > -0.15 else "w_dirt_dk"
    if (hill_a(x, y) > 6.0 or hill_b(x, y) > 5.0) and z > 4.0:
        return ("w_hill_a", "w_hill_b", "w_hill_c")[int((n1 + 1.0) * 1.5) % 3]
    if z > 22.0 and abs(x) < 24.0 and 8.0 < y < 38.0:
        return "w_dry" if n2 > 0 else "w_dirt"
    if y > 70.0 or y < -125.0:
        return "w_hill_a" if n1 > 0.1 else "w_hill_b" if n1 > -0.2 else "w_hill_c"
    return ("w_grass_a", "w_grass_b", "w_grass_c", "w_dry")[int((n1 + 1.0) * 2.0) % 4] if n2 > -0.35 else "w_grass_b"


def build_water(coll):
    rng = random.Random(11)
    bm = bmesh.new()
    xs = _axis([(-4500, -300, 60), (-300, 300, 12), (300, 4500, 60)], 0, 0)
    ys = _axis([(-260, -30, 8)], 0, 0)
    grid = []
    for j, y in enumerate(ys):
        row = []
        for i, x in enumerate(xs):
            jz = rng.uniform(-0.05, 0.05)
            row.append(bm.verts.new((x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), jz)))
        grid.append(row)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c2, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            for tri in ((a, b, c2), (a, c2, d)):
                bm.faces.new(tri)
    me = bpy.data.meshes.new("Water")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("w_water_mat")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*kit.srgb_to_linear(COLOURS["w_water"]), 1)
    b.inputs["Roughness"].default_value = 0.7
    b.inputs["Specular IOR Level"].default_value = 0.12
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new("Water", me)
    coll.objects.link(ob)
    wv = ob.modifiers.new("Wave", "WAVE")
    wv.height, wv.width, wv.narrowness, wv.speed = 0.22, 7.0, 2.0, 0.045
    wv.use_normal = False
    wv.start_position_x, wv.start_position_y = 300.0, 0.0
    return ob


# ------------------------------------------------------------------ scene, sky, lights
class Lighting:
    """Sun, sky gradient, haze and look values for each state, keyed with constant interpolation."""
    STATES = {
        "night": dict(sun_e=1.6, sun_col=(0.28, 0.46, 1.0), sun_dir=(-0.30, 0.55, -0.75),
                      sky=((0.20, 0.32, 0.66), (0.11, 0.19, 0.50), (0.05, 0.10, 0.34)), sky_str=1.3,
                      haze=(0.30, 0.40, 0.64), haze_d=0.0002, look="night", fill=1.0, fill_col=(0.30, 0.48, 1.0)),
        "dawn": dict(sun_e=6.5, sun_col=(1.0, 0.60, 0.38), sun_dir=(-0.88, 0.22, -0.26),
                     sky=((1.0, 0.80, 0.62), (0.93, 0.74, 0.78), (0.56, 0.68, 0.90)), sky_str=1.05,
                     haze=(0.96, 0.78, 0.74), haze_d=0.0002, look="outdoor", fill=1.2, fill_col=(1.0, 0.82, 0.74)),
        "day": dict(sun_e=8.0, sun_col=(1.0, 0.74, 0.46), sun_dir=(-0.42, 0.72, -0.52),
                    sky=((0.90, 0.85, 0.76), (0.72, 0.80, 0.88), (0.46, 0.64, 0.86)), sky_str=1.0,
                    haze=(0.74, 0.80, 0.85), haze_d=0.00006, look="outdoor", fill=1.9, fill_col=(1.0, 0.93, 0.85)),
    }

    def __init__(self, rig_c):
        self.sun = cw.scene_base(rig_c, sun_dir=(-0.42, 0.72, -0.52), sun_energy=7.0, haze_density=0.0004)
        self.sun.data.angle = math.radians(7.0)
        self.fill = cw.add_sun(rig_c, direction=(-0.2, 0.45, -0.85), energy=1.9, color=(1.0, 0.93, 0.85), angle=30.0)
        self.fill.name = "FillSun"
        self.fill.data.name = "FillSun"
        self.fill.data.use_shadow = False
        wn = bpy.context.scene.world.node_tree
        mr = next(n for n in wn.nodes if n.bl_idname == "ShaderNodeMapRange")
        mr.inputs["From Max"].default_value = 0.26
        self.haze = bpy.data.objects["Haze"]
        me = self.haze.data
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, matrix=T(0, -100, 150) @ S(3200, 2800, 400), verts=bm.verts)
        bm.to_mesh(me)
        bm.free()
        self.haze.location = (0, 0, 0)
        w = bpy.context.scene.world.node_tree
        self.ramp = next(n for n in w.nodes if n.bl_idname == "ShaderNodeValToRGB").color_ramp
        self.bg = next(n for n in w.nodes if n.bl_idname == "ShaderNodeBackground")
        self.vol = next(n for n in self.haze.data.materials[0].node_tree.nodes
                        if n.bl_idname == "ShaderNodeVolumePrincipled")
        bpy.context.scene.eevee.volumetric_end = 4000.0

    def key(self, state, frame):
        L = self.STATES[state]
        lin = kit.srgb_to_linear
        sun = self.sun
        sun.data.energy = L["sun_e"]
        sun.data.color = L["sun_col"]
        sun.rotation_mode = "XYZ"
        sun.rotation_euler = Vector(L["sun_dir"]).normalized().to_track_quat("-Z", "Y").to_euler()
        self.fill.data.energy = L["fill"]
        self.fill.data.color = L["fill_col"]
        self.fill.data.keyframe_insert("energy", frame=frame)
        self.fill.data.keyframe_insert("color", frame=frame)
        sun.data.keyframe_insert("energy", frame=frame)
        sun.data.keyframe_insert("color", frame=frame)
        sun.keyframe_insert("rotation_euler", frame=frame)
        for el, col in zip(self.ramp.elements, L["sky"]):
            el.color = (*lin(col), 1)
            el.keyframe_insert("color", frame=frame)
        self.bg.inputs["Strength"].default_value = L["sky_str"]
        self.bg.inputs["Strength"].keyframe_insert("default_value", frame=frame)
        self.vol.inputs["Color"].default_value = (*lin(L["haze"]), 1)
        self.vol.inputs["Density"].default_value = L["haze_d"]
        self.vol.inputs["Color"].keyframe_insert("default_value", frame=frame)
        self.vol.inputs["Density"].keyframe_insert("default_value", frame=frame)
        # film look values (same transform as everywhere; only the small grade steps change)
        Lk = look.LOOKS[L["look"]]
        sc = bpy.context.scene
        sc.view_settings.exposure = Lk["exposure"]
        sc.view_settings.keyframe_insert("exposure", frame=frame)
        ng = sc.compositing_node_group
        if ng:
            for n in ng.nodes:
                if n.bl_idname == "CompositorNodeHueSat":
                    s_ = look._socket(n, "Saturation")
                    s_.default_value = Lk["sat"]
                    s_.keyframe_insert("default_value", frame=frame)
                if n.bl_idname == "CompositorNodeBrightContrast":
                    c_ = look._socket(n, "Contrast")
                    c_.default_value = Lk["contrast"]
                    c_.keyframe_insert("default_value", frame=frame)


def all_fcurves(idblock):
    ad = getattr(idblock, "animation_data", None)
    if not ad or not ad.action:
        return []
    out = []
    act = ad.action
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def set_constant(idblock):
    for fc in all_fcurves(idblock):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


# ------------------------------------------------------------------ animation helpers
def add_cycle(idblock):
    for fc in all_fcurves(idblock):
        if not any(m.type == "CYCLES" for m in fc.modifiers):
            fc.modifiers.new("CYCLES")


def show_between(ob, f0, f1, end):
    """Render visibility only in [f0, f1] (constant keys)."""
    ob.hide_render = True
    if f0 > 1:
        ob.keyframe_insert("hide_render", frame=1)
    ob.hide_render = False
    ob.keyframe_insert("hide_render", frame=f0)
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=min(f1 + 1, end + 1))
    for fc in all_fcurves(ob):
        if fc.data_path == "hide_render":
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def only_in(obs, ranges, end):
    """Show objects only inside the (f0, f1) ranges; hidden everywhere else (constant keys)."""
    ev = {1: True}
    for f0, f1 in ranges:
        ev[min(f1 + 1, end + 1)] = True
    for f0, f1 in ranges:
        ev[f0] = False
    for ob in obs:
        for f, h in sorted(ev.items()):
            ob.hide_render = h
            ob.keyframe_insert("hide_render", frame=f)
        for fc in all_fcurves(ob):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def linear_keys(ob, path, frame, value, index=-1):
    setattr(ob, path, value)
    ob.keyframe_insert(path, frame=frame, index=index)


def key_lin(ob):
    for fc in all_fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


# ------------------------------------------------------------------ rigged figures
class Rig:
    """Walker with a torso empty at the hip so the body and arms can pitch while the legs stay put.
    root -> legL, legR, torso(hip) -> body, armL, armR, props."""

    def __init__(self, name, coll, kind, seed=0, armed=False):
        self.name = name
        self.root, parts = sk.make_walker_as(name, coll, kind, seed=seed, armed=armed)
        self.torso = bpy.data.objects.new(name + "_torso", None)
        coll.objects.link(self.torso)
        self.torso.parent = self.root
        self.torso.location = (0, 0, 0.88)
        self.torso.empty_display_size = 0.1
        self.legs = (parts["legL"], parts["legR"])
        self.arms = (parts["armL"], parts["armR"])
        self.body = parts["body"]
        for ob in (self.body, *self.arms):
            loc = Vector(ob.location)
            ob.parent = self.torso
            ob.location = loc - Vector((0, 0, 0.88))
        self.parts = [self.root, self.torso, self.body, *self.legs, *self.arms]

    def objects(self):
        return self.parts


def rig_mesh_clone(rig, name, coll):
    """Cheap duplicate of a Rig sharing the part meshes."""
    r = Rig.__new__(Rig)
    r.name = name
    r.root = bpy.data.objects.new(name, None)
    coll.objects.link(r.root)
    r.torso = bpy.data.objects.new(name + "_torso", None)
    coll.objects.link(r.torso)
    r.torso.parent = r.root
    r.torso.location = (0, 0, 0.88)
    mk = {}
    for key, src in (("body", rig.body), ("legL", rig.legs[0]), ("legR", rig.legs[1]),
                     ("armL", rig.arms[0]), ("armR", rig.arms[1])):
        ob = bpy.data.objects.new(f"{name}_{key}", src.data)
        coll.objects.link(ob)
        ob.parent = r.torso if key in ("body", "armL", "armR") else r.root
        ob.location = src.location
        mk[key] = ob
    r.body = mk["body"]
    r.legs = (mk["legL"], mk["legR"])
    r.arms = (mk["armL"], mk["armR"])
    r.parts = [r.root, r.torso, r.body, *r.legs, *r.arms]
    return r


def _kf(ob, path, frame, val, idx=None):
    if idx is None:
        setattr(ob, path, val)
        ob.keyframe_insert(path, frame=frame)
    else:
        v = list(getattr(ob, path))
        v[idx] = val
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=frame, index=idx)


def pose_hold(rig, arms=(0.0, 0.0), legs=(0.0, 0.0), pitch=0.0, frame=1):
    """Static pose: arm / leg swing (rad about X), torso pitch (forward lean, rad)."""
    for ob, v in zip(rig.arms, arms):
        ob.rotation_euler = (v, 0, 0)
    for ob, v in zip(rig.legs, legs):
        ob.rotation_euler = (v, 0, 0)
    rig.torso.rotation_euler = (-pitch, 0, 0)


def act_idle(rig, frame0, rng, amp=0.02, period=70):
    """Slow breathing sway of the torso (cycled)."""
    p = rng.randint(0, period)
    rig.torso.rotation_euler = (0, 0, 0)
    rig.torso.keyframe_insert("rotation_euler", frame=frame0 + p)
    rig.torso.rotation_euler = (-amp, 0, amp * 0.6)
    rig.torso.keyframe_insert("rotation_euler", frame=frame0 + p + period // 2)
    rig.torso.rotation_euler = (0, 0, 0)
    rig.torso.keyframe_insert("rotation_euler", frame=frame0 + p + period)
    add_cycle(rig.torso)


def act_walk(rig, frame0, stride=14, swing=0.5, arms_up=None, phase=0, bob=0.04):
    """Leg / arm swing cycle (cycled). arms_up: fixed arm rotation (e.g. holding a basket overhead)."""
    f = frame0 + phase
    for k, s in enumerate((1, -1, 1)):
        fr = f + k * stride
        rig.legs[0].rotation_euler = (s * swing, 0, 0)
        rig.legs[1].rotation_euler = (-s * swing, 0, 0)
        rig.legs[0].keyframe_insert("rotation_euler", frame=fr)
        rig.legs[1].keyframe_insert("rotation_euler", frame=fr)
        if arms_up is None:
            rig.arms[0].rotation_euler = (-s * swing * 0.8, 0, 0)
            rig.arms[1].rotation_euler = (s * swing * 0.8, 0, 0)
            rig.arms[0].keyframe_insert("rotation_euler", frame=fr)
            rig.arms[1].keyframe_insert("rotation_euler", frame=fr)
        rig.body.location = (0, 0, -0.88 + (0.0 if s > 0 else bob))
        rig.body.keyframe_insert("location", frame=fr)
    if arms_up is not None:
        for ob, v in zip(rig.arms, arms_up):
            ob.rotation_euler = v
    for ob in (*rig.legs, *rig.arms, rig.body):
        add_cycle(ob)
    # only the legs, arms (when swinging) and body bob get cycles; fixed arms have no keys


def act_dig(rig, frame0, stride=22, phase=0, lean=0.75, stroke=0.28):
    """Bent over, chopping at the earth: torso pitch oscillates, arms down in front (cycled)."""
    f = frame0 + phase
    for k, s in enumerate((0, 1, 0)):
        fr = f + k * stride // 2
        rig.torso.rotation_euler = (-(lean + stroke * s), 0, 0)
        rig.torso.keyframe_insert("rotation_euler", frame=fr)
        for ob in rig.arms:
            ob.rotation_euler = (1.35 - 0.25 * s, 0, 0)
            ob.keyframe_insert("rotation_euler", frame=fr)
    add_cycle(rig.torso)
    for ob in rig.arms:
        add_cycle(ob)


def act_climb(rig, frame0, stride=18, phase=0):
    """Ladder climbing: legs alternate, arms alternate reaching up (cycled)."""
    f = frame0 + phase
    for k, s in enumerate((1, -1, 1)):
        fr = f + k * stride
        rig.legs[0].rotation_euler = (0.9 if s > 0 else 0.0, 0, 0)
        rig.legs[1].rotation_euler = (0.0 if s > 0 else 0.9, 0, 0)
        rig.arms[0].rotation_euler = (2.2 if s < 0 else 1.2, 0, 0)
        rig.arms[1].rotation_euler = (1.2 if s < 0 else 2.2, 0, 0)
        for ob in (*rig.legs, *rig.arms):
            ob.keyframe_insert("rotation_euler", frame=fr)
    for ob in (*rig.legs, *rig.arms):
        add_cycle(ob)


def travel(ob, frame0, frame1, p0, p1, face=None, bob=0.0, bob_period=14):
    """Move a root from p0 to p1 linearly (face the direction of travel unless `face`)."""
    d = Vector(p1) - Vector(p0)
    rz = face if face is not None else math.atan2(d.y, d.x) - PI / 2
    ob.location = p0
    ob.rotation_euler = (0, 0, rz)
    ob.keyframe_insert("location", frame=frame0)
    ob.keyframe_insert("rotation_euler", frame=frame0)
    ob.location = p1
    ob.keyframe_insert("location", frame=frame1)
    ob.keyframe_insert("rotation_euler", frame=frame1)
    key_lin(ob)


def shuttle(ob, frame0, p0, p1, speed=1.2, bob=0.05):
    """Back and forth between p0 and p1 forever (cycled, turns round at each end); static meshes get a walk bob."""
    d = Vector(p1) - Vector(p0)
    L = d.length
    T_ = max(8, int(L / speed * FPS))
    rz = math.atan2(d.y, d.x) - PI / 2
    keys = [(0, p0, rz), (T_, p1, rz), (T_ + 3, p1, rz + PI), (2 * T_ + 3, p0, rz + PI), (2 * T_ + 6, p0, rz + 2 * PI)]
    for dt, p, r in keys:
        ob.location = p
        ob.rotation_euler = (0, 0, r)
        ob.keyframe_insert("location", frame=frame0 + dt)
        ob.keyframe_insert("rotation_euler", frame=frame0 + dt)
    key_lin(ob)
    add_cycle(ob)
    return 2 * T_ + 6


def bob_static(ob, frame0, period=14, amp=0.05, phase=0):
    """Walk bob in Z for a static figure, on top of whatever the location track does. Uses a delta transform."""
    z = 0.0
    for k in range(3):
        ob.delta_location = (0, 0, amp if k == 1 else 0.0)
        ob.keyframe_insert("delta_location", frame=frame0 + phase + k * period // 2, index=2)
    add_cycle(ob)


def sway_static(ob, frame0, rx=0.12, period=20, phase=0, axis=0):
    """Rock a static figure back and forth about X (digging stroke) with delta rotation, cycled."""
    for k in range(3):
        v = [0.0, 0.0, 0.0]
        v[axis] = rx if k == 1 else 0.0
        ob.delta_rotation_euler = v
        ob.keyframe_insert("delta_rotation_euler", frame=frame0 + phase + k * period // 2)
    add_cycle(ob)


# ------------------------------------------------------------------ props
def make_torch_lit(name, coll, energy=450.0, radius=0.25):
    t = sk.make_torch(name, coll, lit=True)
    ld = bpy.data.lights.new(name + "_L", "POINT")
    ld.energy = energy
    ld.color = (1.0, 0.62, 0.28)
    ld.shadow_soft_size = radius
    ld.use_shadow = False
    lo = bpy.data.objects.new(name + "_L", ld)
    coll.objects.link(lo)
    lo.parent = t
    lo.location = (0, 0, 1.25)
    return t, lo


def flicker(light, frame0, rng, base=None, amp=0.18, step=5, n=60):
    base = base or light.data.energy
    f = frame0
    for _ in range(3):
        light.data.energy = base * (1 + rng.uniform(-amp, amp))
        light.data.keyframe_insert("energy", frame=f)
        f += rng.randint(3, 6)
    add_cycle(light.data)


# ------------------------------------------------------------------ the world
def place_on_ground(ob, x, y, rot=0.0, sink=0.0):
    ob.location = (x, y, height(x, y) - sink)
    ob.rotation_euler = (0, 0, rot)


def build(res=(960, 540), samples=16, frames=1700):
    """Build the static set. Returns a dict (World) of handles."""
    kit.reset_scene()
    sk.register_palette()
    fl.register_palette()
    for k, v in COLOURS.items():
        kit.PALETTE.setdefault(k, v)
    cw.setup_render(res[0], res[1], samples)
    sc = bpy.context.scene
    sc.eevee.use_raytracing = False
    sc.frame_start, sc.frame_end = 1, frames
    c_ground = kit.new_collection("Ground")
    c_flora = kit.new_collection("Flora")
    c_works = kit.new_collection("Works")
    c_lib = kit.new_collection("Lib")
    c_rig = kit.new_collection("Rig")
    c_act = kit.new_collection("Actors")
    W = dict(sc=sc, c_ground=c_ground, c_flora=c_flora, c_works=c_works, c_lib=c_lib, c_rig=c_rig, c_act=c_act)
    W["light"] = Lighting(c_rig)
    W["ground"] = build_ground(c_ground)
    W["water"] = build_water(c_ground)
    W["moon"] = build_moon(c_ground)
    W["lib"] = build_lib(c_lib)
    plant(W)
    build_fort(W)
    build_wall(W)
    boats(W)
    look.apply(sc, "outdoor")
    recolour_earth()
    return W


def build_moon(coll):
    mb = MB()
    mb.ico(T(0, 0, 0), "moon", r=40.0, sub=2)
    kit.mat_emit("moon", (0.95, 0.96, 0.85), strength=6.0)
    ob = mb.obj("Moon", coll)
    ob.location = (-380.0, 1500.0, 540.0)
    ob.visible_shadow = False
    return ob


def build_lib(coll):
    lib = {}
    lib["tree"] = [fl.make_broadleaf(f"LibT{i}", coll, seed=20 + i, height=9.0 + 1.0 * (i % 4), crown=1.0 + 0.1 * (i % 3), blobs=3 + i % 2)
                   for i in range(6)]
    lib["bamboo"] = [fl.make_bamboo_clump(f"LibB{i}", coll, seed=60 + i, culms=8 + i, height=11.0 + i, radius=1.5)
                     for i in range(3)]
    lib["banana"] = [fl.make_banana(f"LibBan{i}", coll, seed=80 + i, height=4.0 + 0.4 * i) for i in range(3)]
    lib["rock"] = [kit.make_rock(f"LibR{i}", coll, seed=30 + i, size=1.0) for i in range(5)]
    lib["bush"] = [sk.make_round_bush(f"LibBu{i}", coll, seed=90 + i, size=1.3) for i in range(3)]
    for lst in lib.values():
        for ob in lst:
            kit.hide_source(ob)
    return lib


def _clump(W, kinds, cx, cy, n, spread, rng, scale=(0.8, 1.2), avoid=None, prefix="Fl"):
    coll = W["c_flora"]
    for i in range(n):
        a = rng.uniform(0, math.tau)
        r = spread * math.sqrt(rng.random())
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if height(x, y) < 0.4:
            continue
        if avoid and avoid(x, y):
            continue
        kind = rng.choice(kinds)
        src = rng.choice(W["lib"][kind])
        sc_ = rng.uniform(*scale)
        kit.instance(src, f"{prefix}{cx:.0f}_{i}", coll, (x, y, height(x, y) - 0.15), rot_z=rng.uniform(0, 6.28),
                     scale=(sc_ * 0.55, sc_ * 0.55, sc_) if kind == "bamboo" else sc_)


def plant(W):
    rng = random.Random(5)
    wall_zone = lambda x, y: (WALL_X0 - 4 < x < WALL_X1 + 4 and -30 < y < 24)
    face_zone = lambda x, y: (-27 < x < 27 and -20 < y < 10)
    avoid = lambda x, y: wall_zone(x, y) or face_zone(x, y)
    # hill A: clumps on the flanks and the back, bamboo at the ledge ends
    for cx, cy, n in ((-34, 10, 9), (-30, 30, 8), (34, 26, 7), (0, 44, 9), (-16, 52, 6), (22, 46, 6)):
        _clump(W, ("tree", "tree", "bamboo"), cx, cy, n, 9.0, rng, avoid=avoid, prefix="A")
    for cx, cy in ((-24, -4), (25, -2), (-23, 12), (24, 13)):
        _clump(W, ("bamboo",), cx, cy, 2, 3.0, rng, scale=(0.9, 1.1), prefix="Ab")
    # river bank trees west of the hill (frame for the G night shot) and east near the wall
    for cx, cy, n in ((-62, -22, 8), (-52, -30, 5), (-75, 0, 7), (66, -26, 5), (120, -28, 5), (-110, 10, 8)):
        _clump(W, ("tree", "banana", "bamboo"), cx, cy, n, 10.0, rng, avoid=avoid, prefix="Bk")
    # hill B: trees on top and flanks
    for cx, cy, n in ((140, 24, 9), (162, 10, 8), (150, -4, 4), (178, 20, 6)):
        _clump(W, ("tree", "tree", "bamboo"), cx, cy, n, 9.0, rng, avoid=lambda x, y: (y < 0 and x < 140), prefix="B")
    # tree clumps on the big domes (olive hills with dark tree dots, as in the narrows set)
    for i, (cx, cy, R, Hh) in enumerate(DOMES):
        if math.hypot(cx, cy) > 900:
            continue
        for k in range(3):
            a = rng.uniform(0, math.tau)
            rr_ = R * rng.uniform(0.15, 0.6)
            _clump(W, ("tree", "tree", "bamboo"), cx + rr_ * math.cos(a), cy + rr_ * math.sin(a), 9, R * 0.18, rng,
                   scale=(1.8, 2.6), prefix=f"D{i}_{k}_")
    # a few farther clumps for the high shots
    for cx, cy in ((-100, 60), (-60, 80), (90, 70), (200, 60), (230, -10), (70, 50), (190, 90), (10, 90), (-150, 40)):
        _clump(W, ("tree", "tree", "bamboo"), cx, cy, 7, 12.0, rng, avoid=avoid, prefix="Far")
    # south bank
    for cx, cy in ((-60, -140), (30, -150), (120, -135), (210, -150), (-140, -160), (300, -150)):
        _clump(W, ("tree", "tree"), cx, cy, 8, 16.0, rng, prefix="Sb")
    # rocks: risers of hill A and a few at the wall
    for i in range(34):
        x = rng.uniform(-26, 26)
        d = rng.choice((5.0, 6.0, 12.0, 13.0, 21.0, 22.5, 25.0))
        y = 10 - d + rng.uniform(-1.0, 1.0)
        s = rng.uniform(1.0, 2.4)
        kit.instance(W["lib"]["rock"][i % 5], f"RkA{i}", W["c_flora"], (x, y, height(x, y) - 0.25 * s),
                     rot_z=rng.uniform(0, 6.28), scale=s)
    for i in range(16):
        x = rng.uniform(34, 130)
        y = rng.choice((-24, -20, 14, 18, 22)) + rng.uniform(-3, 3)
        s = rng.uniform(0.8, 1.7)
        kit.instance(W["lib"]["rock"][i % 5], f"RkW{i}", W["c_flora"], (x, y, height(x, y) - 0.2 * s),
                     rot_z=rng.uniform(0, 6.28), scale=s)
    for i in range(14):
        a = rng.uniform(0, math.tau)
        x, y = rng.uniform(-70, 190), rng.uniform(-34, -26)
        if height(x, y) > 0.3:
            kit.instance(W["lib"]["rock"][i % 5], f"RkR{i}", W["c_flora"], (x, y, height(x, y)),
                         rot_z=a, scale=rng.uniform(1.0, 2.2))


def build_fort(W):
    c = W["c_works"]
    forts = {}
    for key, flag in (("green", "green"), ("none", None)):
        f = sk.make_hill_fort(f"Fort_{key}", c, w=16.0, d=12.0, wall_h=2.7, flag=flag, seed=4)
        f.location = FORT_C
        f.scale = (FORT_S, FORT_S, FORT_S)
        forts[key] = f
    W["forts"] = forts


def wall_tf(xw, yw=None, scale=WALL_S):
    """Matrix placing a kit rampart (length along Y, ditch +X) so its length runs along world X with the ditch north."""
    return Matrix.Translation((xw, WALL_Y if yw is None else yw, height(xw, WALL_Y if yw is None else yw))) @ Rz(PI / 2) @ \
        Matrix.Diagonal((scale, scale, scale, 1.0))


def build_wall(W):
    c = W["c_works"]
    seglen = (WALL_X1 - WALL_X0) / 3.0
    kl = seglen / WALL_S + 4.4                      # the 2.2 m end tapers of neighbours overlap, so no dips
    W["wall_segs"] = []
    sets = {"unfinished": [None, GAP_LOCAL[0], GAP_LOCAL[1]], "finished": [None, None, None]}
    for state, gaps in sets.items():
        objs = []
        for i, gap in enumerate(gaps):
            xc = WALL_X0 + seglen * (i + 0.5)
            r = sk.make_palisade_rampart(f"Wall_{state}{i}", c, length=kl, h=2.6, base_w=8.0, top_w=4.6, ditch=True,
                                         gap=gap, palisade=True, seed=7 + i, workers=False)
            r.matrix_world = wall_tf(xc)
            r.location.z = GROUND0
            objs.append(r)
        W["wall_" + state] = objs
    # earth fill across each gap (the kit leaves only a low heap): a half-height mound, no palisade yet
    fills = []
    for i, (g0, g1) in enumerate(GAP_LOCAL):
        xc = WALL_X0 + seglen * (i + 1.5)
        xa, xb = xc - g1 * WALL_S, xc - g0 * WALL_S
        e = GAP_E
        hh = 2.6 * e * WALL_S
        tw = 4.6 * (0.6 + 0.4 * e) / 2 * WALL_S
        bw = 8.0 * (0.7 + 0.3 * e) / 2 * WALL_S
        ext = 1.4 * WALL_S
        mb = MB()
        xs_ = [xa - ext, xa, xb, xb + ext]
        hs_ = [0.0, hh, hh, 0.0]
        rings = []
        for x_, h_ in zip(xs_, hs_):
            k = h_ / hh
            rings.append([mb.bm.verts.new((x_, WALL_Y - bw * (0.3 + 0.7 * k), 0.0)), mb.bm.verts.new((x_, WALL_Y - tw * k, h_)),
                          mb.bm.verts.new((x_, WALL_Y + tw * k, h_)), mb.bm.verts.new((x_, WALL_Y + bw * (0.3 + 0.7 * k), 0.0))])
        for a in range(3):
            for b in range(3):
                m_ = "rampart_top" if b == 1 else "earth"
                mb.face([rings[a][b], rings[a][b + 1], rings[a + 1][b + 1], rings[a + 1][b]][::-1], m_)
        mb.face(rings[0][::-1], "earth")
        mb.face(rings[3], "earth")
        f = mb.obj(f"WallFill{i}", c)
        f.location.z = GROUND0
        _recalc_obj(f)
        fills.append(f)
        # loose stakes lying in front of the fill
    # faceted earth heaps along the toe and the ditch lip
    hr = random.Random(77)
    for state, n in (("unfinished", 46), ("finished", 14)):
        mb = MB()
        for _ in range(n):
            x = hr.uniform(WALL_X0 + 2, WALL_X1 - 2)
            y = WALL_Y + hr.choice((-1, 1)) * hr.uniform(5.8, 8.8) * (1.0 if hr.random() < 0.7 else 1.2)
            mb.ico(T(x, y, GROUND0 - 0.1) @ S(hr.uniform(1.0, 1.9), hr.uniform(0.8, 1.4), hr.uniform(0.4, 0.8)),
                   "earth_dk" if hr.random() < 0.55 else "rampart_top", r=1.0, sub=1, jitter=0.2, rng=hr)
        h = mb.obj(f"EarthHeaps_{state}", c)
        W["wall_" + state].append(h)
    W["wall_unfinished"] += fills
    W["seglen"] = seglen
    # the ground under the wall is nearly flat (PLAIN); expose crest geometry for the actor placement
    W["crest_z"] = PLAIN - 0.2 + 2.6 * WALL_S


def _recalc_obj(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


def wall_pt(xw, lx):
    """World point on the wall top at world x=xw, local cross offset lx (+ = north / ditch side, in kit metres).
    Returns (x, y, z) standing on the crest (z = crest height)."""
    return Vector((xw, WALL_Y + lx * WALL_S, PLAIN - 0.2 + 2.6 * WALL_S * 0.98))


def boats(W):
    c = W["c_works"]
    out = []
    for i, (x, y, rz) in enumerate(((-18, -33, 0.15), (-6, -35.5, -0.1), (9, -34.0, 0.25), (60, -34.5, 0.0), (-85, -40, 0.3))):
        parts = sk.make_ahom_boat(f"Boat{i}", c, length=9.0, crew=False)
        ob = parts[0] if isinstance(parts, (tuple, list)) else parts
        ob.location = (x, y, 0.0)
        ob.rotation_euler = (0, 0, rz + PI / 2)
        out.append(ob)
    W["boats"] = out


# ------------------------------------------------------------------ cameras
def make_camera(name, coll, pos_keys, look_keys, lens_keys, focus=None, fstop=3.0, sensor=36.0):
    """pos_keys / look_keys / lens_keys: [(frame, value)]. A track-to target empty is keyed to follow look_keys,
    and the camera focuses on it (depth of field)."""
    cd = bpy.data.cameras.new(name)
    cd.sensor_width = sensor
    cd.clip_start, cd.clip_end = 0.3, 6000.0
    cam = bpy.data.objects.new(name, cd)
    coll.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_T", None)
    tgt.empty_display_size = 0.5
    coll.objects.link(tgt)
    con = cam.constraints.new("TRACK_TO")
    con.target, con.track_axis, con.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    for f, p in pos_keys:
        cam.location = p
        cam.keyframe_insert("location", frame=f)
    for f, p in look_keys:
        tgt.location = p
        tgt.keyframe_insert("location", frame=f)
    for f, v in lens_keys:
        cd.lens = v
        cd.keyframe_insert("lens", frame=f)
    cam.location = pos_keys[0][1]
    tgt.location = look_keys[0][1]
    bpy.context.view_layer.update()
    look.dof(cam, target=tgt, fstop=1.1 if fstop < 0.5 else 3.0)
    return cam, tgt
