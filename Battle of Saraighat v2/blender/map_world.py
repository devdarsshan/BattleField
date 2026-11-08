"""The parchment map of the Brahmaputra valley (Battle of Saraighat, set B).

Look target: Flow stills S03a-S04b, S07a-S07b, S09a-S09b, S15a-S15b. An aged parchment sheet (textures/assam_map.jpg),
a faceted blue river ribbon, rounded low-poly green hills and tree clusters standing on the paper, colour washes
(red = Ahom, green = Mughal), and toy-soldier tokens. North is up, top-down camera. No text anywhere.

Units: 1 Blender metre = 1 real km (see assam_geo.py). The paper is 667 x 375 m.

Entry points (see map_probe.py for examples):
    W = build_map()                      scene, sheet, river, hills, light, camera, all props (hidden unless shown)
    cam_set(cx, cy, width_km, tilt=0)    top-down camera framing `width_km` of map centred on (cx, cy)
    wash(W, "red_east", alpha, frame)    colour washes: red_east, red_ceded, green_ceded, green_west, border
    tint_hills(W, pred, "red"|"green")   recolour hills and trees (pred(x, y) -> bool, or a 0..1 weight)
    add_*(W, ...)                        tokens and props; every add returns its group name, W["groups"][name] = [objs]
    show(W, group, True/False) / reveal(W, group, frame)   toggle groups for a clip
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT_DIR = os.path.join(os.path.dirname(ROOT), "Battle of Colachel", "blender")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if KIT_DIR not in sys.path:
    sys.path.append(KIT_DIR)

import bpy
import bmesh
from mathutils import Vector

import colachel_kit as kit
import assam_geo as geo
import saraighat_look as film_look

TEX = os.path.join(HERE, "textures")
SX0, SX1, SY0, SY1 = geo.SHEET
PAD = geo.TABLE_PAD
Z_WASH, Z_ROAD, Z_RIVER = 0.18, 0.60, 1.7

# ------------------------------------------------------------------ palette (flat matte, as in the kit)
PAL = {
    "tok_green":    (0.22, 0.50, 0.20),
    "tok_green_dk": (0.12, 0.32, 0.14),
    "tok_green_lt": (0.30, 0.56, 0.24),
    "tok_red":      (0.80, 0.14, 0.10),
    "tok_red_dk":   (0.50, 0.07, 0.06),
    "tok_red_lt":   (0.90, 0.30, 0.20),
    "sg_river_a":   (0.20, 0.45, 0.74),
    "sg_river_b":   (0.26, 0.54, 0.80),
    "sg_river_c":   (0.15, 0.37, 0.65),
    "sg_road_a":    (0.84, 0.68, 0.46),
    "sg_road_b":    (0.75, 0.59, 0.39),
    "sg_eleph":     (0.50, 0.50, 0.54),
    "sg_eleph_dk":  (0.36, 0.36, 0.40),
    "sg_ivory":     (0.93, 0.90, 0.80),
    "sg_wood":      (0.56, 0.40, 0.26),
    "sg_wood_dk":   (0.38, 0.26, 0.17),
    "sg_wood_lt":   (0.72, 0.56, 0.36),
    "sg_thatch":    (0.64, 0.46, 0.26),
    "sg_curtain":   (0.42, 0.09, 0.12),
    "sg_brass":     (0.82, 0.62, 0.26),
    "sg_meadow":    (0.50, 0.66, 0.30),
    "sg_mound":     (0.46, 0.62, 0.28),
    "sg_earth":     (0.60, 0.47, 0.32),
    "sg_leather":   (0.36, 0.17, 0.12),
    "sg_page":      (0.92, 0.88, 0.76),
    "sg_tent":      (0.93, 0.91, 0.85),
    "sg_fire":      (0.95, 0.45, 0.10),
    "sg_skin":      (0.55, 0.38, 0.28),
    "sg_cloth":     (0.72, 0.60, 0.45),
    "sg_cloth2":    (0.62, 0.34, 0.26),
}


def register_palette():
    """Create the flat materials (after reset_scene, which clears them)."""
    for n, c in PAL.items():
        kit.mat(n, c)

HILL_GREEN = [(0.26, 0.50, 0.14), (0.20, 0.42, 0.11), (0.31, 0.55, 0.17)]
HILL_RED = [(0.62, 0.13, 0.15), (0.52, 0.10, 0.12), (0.70, 0.17, 0.18)]
TREE_GREEN = [(0.12, 0.32, 0.09), (0.15, 0.37, 0.10), (0.10, 0.27, 0.08)]
TREE_RED = [(0.42, 0.06, 0.09), (0.50, 0.08, 0.11), (0.36, 0.05, 0.08)]


def lin(c):
    return kit.srgb_to_linear(c)


# ------------------------------------------------------------------ scene, light, camera
def setup_scene(width=960, height=540, samples=16):
    kit.reset_scene()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.render.film_transparent = False
    ee = sc.eevee
    ee.taa_render_samples = samples
    ee.use_shadows = True
    try:
        ee.use_raytracing = False
    except Exception:
        pass
    film_look.apply(sc, "map")                        # the film's shared grade (saraighat_look)
    # soft warm daylight: a sun from the upper left (shadows fall down-right, as in the Flow stills) and a
    # soft sky. Nothing emissive.
    w = bpy.data.worlds.new("MapSky")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*lin((0.84, 0.86, 0.92)), 1)
    bg.inputs["Strength"].default_value = 0.24
    ld = bpy.data.lights.new("MapSun", "SUN")
    ld.energy = 5.8
    ld.color = (1.0, 0.92, 0.80)
    ld.angle = math.radians(5)
    sun = bpy.data.objects.new("MapSun", ld)
    sc.collection.objects.link(sun)
    sun.rotation_euler = Vector((0.40, -0.46, -0.80)).normalized().to_track_quat("-Z", "Y").to_euler()
    return sc


CAM_LENS = 40.0


def make_camera():
    cd = bpy.data.cameras.new("MapCam")
    cd.lens = CAM_LENS
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 36.0
    cd.clip_start, cd.clip_end = 5.0, 6000.0
    cam = bpy.data.objects.new("MapCam", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def cam_set(cx, cy, width_km, tilt_deg=0.0, frame=None, cam=None):
    """Aim the camera straight down (tilt 0) so that `width_km` of map fills the frame width, north up."""
    cam = cam or bpy.context.scene.camera
    d = width_km * CAM_LENS / 36.0
    t = math.radians(tilt_deg)
    cam.location = (cx, cy - d * math.sin(t), d * math.cos(t))
    cam.rotation_euler = (t, 0.0, 0.0)
    if frame is not None:
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)
    return cam


def sheet_width():
    return (SX1 - SX0) + 2 * PAD * 0.42          # the whole paper with a thin margin of table


# ------------------------------------------------------------------ materials
def objcol_material(name="sg_objcol"):
    """Flat matte colour read from the object's colour, so hills and trees can be tinted (and animated)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.25
    return m


def image_material(name, path, alpha=False, rough=0.95):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "sRGB"
    if alpha:
        img.alpha_mode = "STRAIGHT"
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    tx.interpolation = "Linear"
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.0
    if alpha:
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(tx.outputs["Alpha"], mul.inputs[0])
        nt.links.new(oi.outputs["Alpha"], mul.inputs[1])
        nt.links.new(mul.outputs["Value"], b.inputs["Alpha"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    return m


def flat_quad(name, coll, x0, x1, y0, y1, z, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    me.update()
    uv = me.uv_layers.new(name="UV")
    for loop, uvc in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[loop.index].uv = uvc
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


# ------------------------------------------------------------------ sheet, table, river, road
def build_sheet(coll):
    m = image_material("sg_paper", os.path.join(TEX, "assam_map.jpg"))
    sheet = flat_quad("MapSheet", coll, SX0 - PAD, SX1 + PAD, SY0 - PAD, SY1 + PAD, 0.0, m)
    tab = kit.mat("sg_table", (0.69, 0.65, 0.58))
    flat_quad("MapTable", coll, -3000, 3000, -3000, 3000, -0.6, tab)
    return sheet


def _clip_ok(p, inset=4.0):
    return SX0 + inset <= p[0] <= SX1 - inset and SY0 + inset <= p[1] <= SY1 - inset


def faceted_ribbon(name, coll, centre, widths, mats, z, zjit, step=2, across=3, seed=1, lat_jit=1.0):
    """A faceted low-poly ribbon along `centre` (list of (x,y)), `widths` per point, random diagonal per quad,
    vertex heights jittered so the facets catch the light differently (the look of the Flow river)."""
    rng = random.Random(seed)
    idx = [i for i in range(0, len(centre), step)]
    if idx[-1] != len(centre) - 1:
        idx.append(len(centre) - 1)
    bm = bmesh.new()
    rows = []
    for k, i in enumerate(idx):
        cx, cy = centre[i]
        a = centre[max(i - 1, 0)]
        b = centre[min(i + 1, len(centre) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        tx, ty = dx / L, dy / L
        nx, ny = -ty, tx
        hw = widths[i] / 2
        row = []
        for j in range(across + 1):
            u = -1 + 2 * j / across
            edge = j in (0, across)
            off = u * hw + (0 if edge else rng.uniform(-lat_jit, lat_jit))
            along = rng.uniform(-1.2, 1.2) if not edge else rng.uniform(-0.6, 0.6)
            zz = z + (rng.uniform(-zjit, zjit) * (0.5 if edge else 1.0))
            row.append(bm.verts.new((cx + nx * off + tx * along, cy + ny * off + ty * along, zz)))
        rows.append(row)
    for k in range(len(rows) - 1):
        for j in range(across):
            v = [rows[k][j], rows[k][j + 1], rows[k + 1][j + 1], rows[k + 1][j]]
            tris = ([v[0], v[1], v[2]], [v[0], v[2], v[3]]) if rng.random() < 0.5 else ([v[0], v[1], v[3]], [v[1], v[2], v[3]])
            for tri in tris:
                try:
                    f = bm.faces.new(tri)
                except ValueError:
                    continue
                f.material_index = rng.randrange(len(mats))
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    # make sure normals face up
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    bm.to_mesh(me)
    bm.free()
    for mn in mats:
        me.materials.append(kit.mat(mn))
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def build_river(coll):
    pts = geo.RIVER
    keep = [i for i, p in enumerate(pts) if _clip_ok(p, 5.0)]
    i0, i1 = keep[0], keep[-1]
    centre = pts[i0:i1 + 1]
    widths = [geo.river_width(i) for i in range(i0, i1 + 1)]
    return faceted_ribbon("MapRiver", coll, centre, widths, ["sg_river_a", "sg_river_b", "sg_river_c", "sg_river_a"],
                          Z_RIVER, 1.2, step=4, across=2, seed=5, lat_jit=2.0)


def build_road(coll):
    pts = geo.road_poly()
    pts = [p for p in pts if _clip_ok(p, 10.0)]
    widths = [13.0] * len(pts)
    ob = faceted_ribbon("MapRoad", coll, pts, widths, ["sg_road_a", "sg_road_b", "sg_road_a"], Z_ROAD, 0.30, step=2,
                        across=2, seed=9, lat_jit=0.8)
    return ob


# ------------------------------------------------------------------ hills and trees
def _blob(name, coll, seed, sub, jitter, rng_sq=0.0):
    rng = random.Random(seed)
    mb = kit.MB()
    mb.ico(kit.S(1.0, 1.0, 1.0), "sg_objcol", r=1.0, sub=sub, jitter=jitter, rng=rng)
    ob = mb.obj(name, coll)
    return ob


class Scatter:
    """Placement helper: keeps blobs off the river corridor, the sheet edge and keep-clear circles."""

    def __init__(self, seed=3):
        self.rng = random.Random(seed)
        self.big = []          # (x, y, r)
        self.small = []        # (x, y, r)
        self.keep_clear = []   # (x, y, r)

    def free(self, x, y, r, corridor=34.0, narrows=False, grid=None):
        if not (SX0 + 15 + r * 0.4 < x < SX1 - 15 - r * 0.4 and SY0 + 15 + r * 0.4 < y < SY1 - 15 - r * 0.4):
            return False
        for cx, cy, cr in self.keep_clear:
            if math.hypot(x - cx, y - cy) < cr + r:
                return False
        d, i, _ = geo.river_nearest(x, y)
        if d < geo.river_width(i) / 2 + r * (0.75 if narrows else 1.0) + (0.0 if narrows else corridor):
            return False
        return True

    def spaced(self, x, y, r, pool, k):
        for (ox, oy, orr) in pool:
            if math.hypot(x - ox, y - oy) < (r + orr) * k:
                return False
        return True


def build_hills(coll, lib_c):
    """The Flow pattern: a dense dark mass of many small rounded hills (with tree balls on them) on BOTH banks at the
    Guwahati pinch, then scattered groups of 2-4 medium hills with clumps of small round trees between them along each
    bank, and open parchment in between so the grid shows. Returns records {ob, kind, x, y, gi, r, region}."""
    rng = random.Random(23)
    sc = Scatter()
    objcol_material()
    big_src = [_blob(f"SGHillSrc{i}", lib_c, 100 + i, 2, 0.17) for i in range(8)]
    small_src = [_blob(f"SGTreeSrc{i}", lib_c, 200 + i, 1, 0.13) for i in range(6)]
    for o in big_src + small_src:
        kit.hide_source(o)
    recs = []
    for nm, rad in (("Dhubri", 26), ("Garhgaon", 34), ("Hoolungapara", 26)):
        x, y = geo.site(nm)
        sc.keep_clear.append((x, y, rad))
    cx_, cy_ = camp_site()
    sc.keep_clear.append((cx_, cy_, 40))
    sc.keep_clear.append((216.0, 216.0, 46))          # the small red area north of the pinch (S04b)
    sc.keep_clear.append((398.0, 72.0, 30))           # the chronicle book (S06b)

    def put(kind, x, y, r, flat, region, gi=None, z0=None):
        src = (big_src if kind == "hill" else small_src)
        o = kit.instance(src[len(recs) % len(src)], f"SG{kind}{len(recs)}", coll,
                         (x, y, r * flat * 0.18 if z0 is None else z0), rot_z=rng.uniform(0, 6.28),
                         scale=(r * rng.uniform(0.95, 1.3), r * rng.uniform(0.85, 1.1), r * flat))
        gi = rng.randrange(3) if gi is None else gi
        o.color = (*lin((HILL_GREEN if kind == "hill" else TREE_GREEN)[gi]), 1.0)
        recs.append({"ob": o, "kind": kind, "x": x, "y": y, "gi": gi, "r": r, "region": region})
        if z0 is None:
            (sc.big if kind == "hill" else sc.small).append((x, y, r))
        return o

    def tree_on(rec_ob, rx, ry, hr, region, n):
        for _ in range(n):
            a, d = rng.uniform(0, 6.28), hr * rng.uniform(0.0, 0.6)
            x, y = rx + math.cos(a) * d, ry + math.sin(a) * d
            hh = rec_ob.scale.z * 0.9 * math.sqrt(max(0.05, 1 - (d / (hr * 1.1)) ** 2))
            r = rng.uniform(1.9, 2.8)
            put("tree", x, y, r, rng.uniform(0.9, 1.05), region, gi=rng.choice((0, 1, 2)), z0=rec_ob.location.z + hh - r * 0.1)

    def clump(cx, cy, n, region, spread=11.0):
        """A tight clump of small round trees standing on the paper."""
        got = 0
        for _ in range(n * 40):
            if got >= n:
                break
            a, rr = rng.uniform(0, 6.28), spread * math.sqrt(rng.random())
            x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
            r = rng.uniform(2.1, 3.1)
            if sc.free(x, y, r, corridor=22.0) and sc.spaced(x, y, r, sc.small, 1.05) and sc.spaced(x, y, r, sc.big, 0.8):
                put("tree", x, y, r, rng.uniform(0.9, 1.05), region)
                got += 1

    # ---- the pinch: a dense dark mass on both banks, hills squeezing the river to a gap
    gi_ = geo.river_index_at_x(geo.site("Saraighat")[0])
    narrows_hills = []
    for nm, bank in geo.NARROW_HILLS:
        placed = 0
        for _ in range(4000):
            if placed >= 34:
                break
            i = max(0, min(len(geo.RIVER) - 1, gi_ + int(rng.uniform(-14.0, 14.0))))
            hw = geo.river_width(i) / 2
            across = rng.uniform(0.0, 38.0)
            along = rng.uniform(-8.0, 8.0)
            r = rng.uniform(7.0, 11.0)
            px_, py_ = geo.offset_pt(i, bank * (hw + r * 0.85 + across))
            tx, ty = geo.river_tangent(i)
            x, y = px_ + tx * along, py_ + ty * along
            if sc.free(x, y, r, narrows=True) and sc.spaced(x, y, r, sc.big, 0.62):
                o = put("hill", x, y, r, rng.uniform(0.85, 1.15), "narrows", gi=rng.choice((1, 1, 0)))
                narrows_hills.append((o, x, y, r))
                placed += 1
    for o, x, y, r in narrows_hills:                  # tree balls on the pinch hills
        tree_on(o, x, y, r, "narrows", rng.randint(3, 6))
    # ---- scattered groups along both banks (open parchment between them)
    xs = [34, 72, 108, 258, 298, 338, 378, 418, 458, 496]
    for bank in (+1, -1):
        for gx_ in xs:
            if rng.random() < 0.08:
                continue
            for _try in range(30):
                x = gx_ + rng.uniform(-14, 14)
                i = geo.river_index_at_x(x)
                off = bank * rng.uniform(64, 112)
                px_, py_ = geo.offset_pt(i, off)
                if not (SY0 + 26 < py_ < SY1 - 26) or not sc.free(px_, py_, 12, corridor=28.0):
                    continue
                n_h = rng.randint(2, 4)
                for _h in range(n_h):
                    for _t in range(30):
                        a, rr = rng.uniform(0, 6.28), rng.uniform(0, 17.0)
                        hx, hy = px_ + math.cos(a) * rr, py_ + math.sin(a) * rr * 0.8
                        r = rng.uniform(8.0, 12.5)
                        if sc.free(hx, hy, r, corridor=22.0) and sc.spaced(hx, hy, r, sc.big, 0.8):
                            put("hill", hx, hy, r, rng.uniform(0.8, 1.1), f"scatter{bank}")
                            break
                for _c in range(3):
                    a = rng.uniform(0, 6.28)
                    clump(px_ + math.cos(a) * 28, py_ + math.sin(a) * 20, rng.randint(5, 12), f"scatter{bank}")
                break
    print("hills:", sum(1 for r in recs if r["kind"] == "hill"), "trees:", sum(1 for r in recs if r["kind"] == "tree"))
    return recs


def _hill_colour(rec, w):
    g = (HILL_GREEN if rec["kind"] == "hill" else TREE_GREEN)[rec["gi"]]
    r = (HILL_RED if rec["kind"] == "hill" else TREE_RED)[rec["gi"]]
    return tuple(g[k] + (r[k] - g[k]) * w for k in range(3))


def tint_hills(W, pred, amount=1.0, frame=None):
    """Recolour hills and trees between green (0) and the red Ahom tint (1). pred(x, y) -> bool or a 0..1 weight;
    amount scales it. With `frame`, the colour is keyframed (a wash that spreads)."""
    for rec in W["hills"]:
        w = max(0.0, min(1.0, float(pred(rec["x"], rec["y"])) * amount))
        o = rec["ob"]
        o.color = (*lin(_hill_colour(rec, w)), 1.0)
        if frame is not None:
            o.keyframe_insert("color", frame=frame)


# ------------------------------------------------------------------ washes
WASH_FILES = {
    "red_east": "assam_wash_red_east.png",
    "red_ceded": "assam_wash_red_ceded.png",
    "green_ceded": "assam_wash_green_ceded.png",
    "green_west": "assam_wash_green_west.png",
    "border": "assam_border.png",
}


def build_washes(coll):
    out = {}
    for k, fn in WASH_FILES.items():
        m = image_material(f"sg_wash_{k}", os.path.join(TEX, fn), alpha=True, rough=1.0)
        z = Z_WASH + (0.02 if k == "border" else 0.0)
        ob = flat_quad(f"Wash_{k}", coll, SX0 - PAD, SX1 + PAD, SY0 - PAD, SY1 + PAD, z, m)
        ob.visible_shadow = False
        ob.color = (1, 1, 1, 0.0)
        out[k] = ob
    return out


def wash(W, name, alpha, frame=None):
    ob = W["washes"][name]
    ob.color = (1, 1, 1, alpha)
    if frame is not None:
        ob.keyframe_insert("color", frame=frame)
    ob.hide_render = alpha <= 0.001 and frame is None
    return ob


def all_washes(W, red_east=0.0, red_ceded=0.0, green_ceded=0.0, green_west=0.0, border=0.0):
    for k, a in (("red_east", red_east), ("red_ceded", red_ceded), ("green_ceded", green_ceded),
                 ("green_west", green_west), ("border", border)):
        wash(W, k, a)


# ------------------------------------------------------------------ groups
def new_group(W, name):
    W["groups"][name] = []
    return W["groups"][name]


def show(W, group, visible=True):
    for o in W["groups"][group]:
        o.hide_render = not visible
        o.hide_viewport = not visible


def show_blocks(W, group, fraction=1.0, f_on=None):
    """Show only the first `fraction` of the formations added to `group` (a host that grows): the rest are hidden.
    With f_on the shown blocks appear at that frame instead (reveal)."""
    blocks = W.get("blocks", {}).get(group, [])
    n = int(round(len(blocks) * fraction))
    for k, blk in enumerate(blocks):
        for o in blk:
            o.hide_render = k >= n
            o.hide_viewport = k >= n


def reveal(W, group, frame):
    for o in W["groups"][group]:
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=frame)


def _link(W, g, ob):
    W["groups"][g].append(ob)
    return ob


# ------------------------------------------------------------------ token meshes
T, S, Rx, Rz = kit.T, kit.S, kit.Rx, kit.Rz


def _fig_tok(mb, m, dk, spear=True, bow=False, hat=True):
    for sx in (-1, 1):
        mb.box(T(sx * 0.8, 0, 1.2) @ S(1.1, 1.2, 2.4), dk)
    mb.box(T(0, 0, 3.7) @ S(3.0, 1.9, 2.7), m)
    for sx in (-1, 1):
        mb.box(T(sx * 1.9, 0.1, 3.8) @ S(0.9, 0.95, 2.4), m)
    mb.ico(T(0, 0.1, 5.9), m, r=1.05, sub=1)
    if hat:
        mb.cone(T(0, 0.1, 6.7), dk, segments=6, r1=1.25, r2=0.35, depth=0.95)
    if spear:
        mb.seg((2.3, 0.6, 1.2), (2.3, 0.7, 10.2), 0.24, 0.12, dk, sides=4)
        mb.cone(T(2.3, 0.7, 10.6), m, segments=4, r1=0.38, r2=0.0, depth=0.9)
    if bow:
        pts = [(-2.4 + 0.5 * math.sin(a), 1.4 + 3.6 * math.sin(a), 3.6 + 3.2 * math.cos(a)) for a in (-1.5, -0.75, 0, 0.75, 1.5)]
        for p0, p1 in zip(pts, pts[1:]):
            mb.seg(p0, p1, 0.18, 0.18, dk, sides=4)
        mb.seg(pts[0], pts[-1], 0.05, 0.05, m, sides=3)


def make_foot(name, coll, m="tok_green", dk="tok_green_dk", bow=False):
    mb = kit.MB(bevel=0.03)
    _fig_tok(mb, m, dk, spear=not bow, bow=bow)
    return mb.obj(name, coll)


def make_horseman(name, coll, m="tok_green", dk="tok_green_dk"):
    mb = kit.MB(bevel=0.03)
    mb.ico(T(0, 0, 3.6) @ S(1.5, 3.7, 1.8), m, r=1.0, sub=1)
    mb.seg((0, 3.1, 3.9), (0, 5.2, 5.6), 0.95, 0.6, m, sides=5)
    mb.ico(T(0, 5.75, 5.6) @ S(0.62, 1.15, 0.72), m, r=1.0, sub=1)
    mb.cone(T(0, 4.6, 6.4) @ kit.Rx(-0.5), dk, segments=4, r1=0.45, r2=0.1, depth=1.0)
    mb.ico(T(0, -3.9, 3.6) @ S(0.5, 1.4, 0.4), dk, r=1.0, sub=1)
    for sx in (-1, 1):
        for sy in (-2.6, 2.4):
            mb.seg((sx * 0.8, sy, 3.2), (sx * 0.8, sy + 0.2, 0.0), 0.42, 0.3, dk, sides=4)
    mb.box(T(0, 0.3, 6.1) @ S(2.0, 1.4, 2.6), dk)
    mb.ico(T(0, 0.3, 8.1), m, r=1.0, sub=1)
    mb.cone(T(0, 0.3, 8.9), dk, segments=6, r1=1.2, r2=0.3, depth=0.9)
    mb.seg((1.9, 0.2, 3.5), (2.2, 3.6, 10.5), 0.22, 0.12, dk, sides=4)
    return mb.obj(name, coll)


def make_commander(name, coll, scale=1.0):
    """Red commander token: a red figure holding a banner (Lachit, shown only as a token)."""
    mb = kit.MB(bevel=0.04)
    s = scale
    mb.cone(T(0, 0, 0.5 * s), "tok_red_dk", segments=10, r1=5.2 * s, r2=4.8 * s, depth=1.0 * s)      # base
    mb.box(T(0, 0, 3.4 * s) @ S(4.4 * s, 3.0 * s, 5.4 * s), "tok_red")
    mb.ico(T(0, 0, 7.4 * s), "tok_red_lt", r=2.0 * s, sub=1)
    mb.cone(T(0, 0, 9.0 * s), "tok_red_dk", segments=6, r1=2.4 * s, r2=0.6 * s, depth=1.6 * s)
    mb.seg((3.2 * s, 0, 1.0 * s), (3.2 * s, 0, 17.0 * s), 0.34 * s, 0.22 * s, "sg_wood_dk", sides=4)
    # pennant: a cloth that lies almost flat so it reads from straight above (two-sided)
    q = [(3.2 * s, 0.0, 16.6 * s), (3.2 * s + 6.0 * s, 0.6 * s, 15.8 * s), (3.2 * s + 6.0 * s, 3.4 * s, 15.3 * s),
         (3.2 * s, 2.8 * s, 16.4 * s)]
    mb.face([mb.bm.verts.new(p) for p in q], "tok_red")
    mb.face([mb.bm.verts.new(p) for p in q[::-1]], "tok_red")
    return mb.obj(name, coll)


def make_boat_token(name, coll, m="green"):
    boat = kit.make_boat(name, coll, length=4.4, width=1.5, seed=3)
    pal = ("tok_green", "tok_green_dk", "tok_green_lt") if m == "green" else ("tok_red", "tok_red_dk", "tok_red_lt")
    kit.recolor(boat, {"hull": pal[0], "hull_in": pal[1], "plank": pal[2]})
    return boat


def make_cannon_token(name, coll, m="green"):
    c = kit.make_cannon(name, coll)
    pal = ("tok_green", "tok_green_dk", "tok_green_lt") if m == "green" else ("tok_red", "tok_red_dk", "tok_red_lt")
    kit.recolor(c, {"plank": pal[0], "post": pal[1], "iron": pal[1]})
    return c


def make_elephant_token(name, coll, caparison="sg_curtain"):
    """Grey elephant with a pack saddle, built from a few faceted blobs (readable top-down)."""
    mb = kit.MB(bevel=0.03)
    mb.ico(T(0, -0.5, 6.6) @ S(4.0, 8.2, 4.6), "sg_eleph", r=1.0, sub=1)
    mb.ico(T(0, 7.4, 7.4) @ S(3.0, 3.2, 3.6), "sg_eleph", r=1.0, sub=1)
    for sx in (-1, 1):
        mb.box(T(sx * 3.5, 6.6, 7.2) @ Rz(sx * 0.4) @ S(0.5, 3.4, 4.2), "sg_eleph_dk")           # ears
        mb.seg((sx * 1.3, 8.8, 5.6), (sx * 1.9, 11.4, 4.6), 0.5, 0.2, "sg_ivory", sides=4)       # tusks
    mb.seg((0, 9.6, 6.2), (0, 11.0, 3.2), 1.25, 0.9, "sg_eleph", sides=5)                        # trunk
    mb.seg((0, 11.0, 3.2), (0, 12.3, 1.6), 0.9, 0.55, "sg_eleph", sides=5)
    mb.seg((0, -8.4, 7.4), (0, -9.6, 3.6), 0.35, 0.2, "sg_eleph_dk", sides=4)                    # tail
    for sx in (-1, 1):
        for sy in (-4.6, 3.4):
            mb.seg((sx * 2.1, sy, 5.0), (sx * 2.2, sy, 0.0), 1.15, 1.0, "sg_eleph", sides=5)
    mb.box(T(0, -0.8, 9.2) @ S(5.6, 6.0, 1.0), caparison)                                         # cloth
    mb.box(T(0, -0.8, 10.4) @ S(3.4, 3.6, 1.6), "sg_wood")                                         # pack
    mb.box(T(0, -0.8, 11.6) @ S(2.8, 3.0, 0.9), "sg_brass")
    return mb.obj(name, coll)


def make_cart(name, coll, with_chest=True):
    mb = kit.MB(bevel=0.04)
    mb.box(T(0, 0, 2.4) @ S(6.6, 11.0, 0.8), "sg_wood")
    for sx in (-1, 1):
        mb.box(T(sx * 3.2, 0, 3.4) @ S(0.5, 11.0, 1.3), "sg_wood_dk")
        mb.cone(T(sx * 3.6, 0, 2.2) @ kit.Ry(math.pi / 2), "sg_wood_dk", segments=10, r1=2.2, r2=2.2, depth=0.6)
    mb.seg((0, 5.0, 2.6), (0, 14.5, 3.4), 0.34, 0.3, "sg_wood_dk", sides=4)                       # shaft
    if with_chest:
        mb.box(T(0, -0.4, 5.0) @ S(4.4, 5.8, 3.4), "sg_wood_lt")
        mb.box(T(0, -0.4, 6.8) @ S(4.6, 6.0, 0.5), "sg_wood_dk")
        for dy in (-2.2, 1.4):
            mb.box(T(0, -0.4 + dy, 5.1) @ S(4.7, 0.5, 3.5), "sg_brass")
    return mb.obj(name, coll)


def make_palanquin(name, coll):
    """Closed curtained palanquin carried on two long poles, heading +Y. No person inside."""
    mb = kit.MB(bevel=0.05)
    for sx in (-1, 1):
        mb.seg((sx * 5.2, -17.0, 7.0), (sx * 5.2, 17.0, 7.0), 0.42, 0.42, "sg_wood_dk", sides=5)
    mb.box(T(0, 0, 7.6) @ S(9.0, 11.0, 0.8), "sg_wood")
    mb.box(T(0, 0, 10.4) @ S(8.2, 10.0, 5.0), "sg_wood_dk")
    for sy in (-1, 1):
        mb.box(T(0, sy * 5.1, 10.2) @ S(7.0, 0.5, 4.4), "sg_curtain")
    for sx in (-1, 1):
        mb.box(T(sx * 4.15, 0, 10.2) @ S(0.5, 8.0, 4.4), "sg_curtain")
    mb.box(T(0, 0, 13.4) @ S(11.4, 6.6, 1.0), "sg_wood")                                           # roof (curtains show at the ends)
    mb.box(T(0, 0, 14.1) @ S(10.0, 5.4, 0.5), "sg_wood_dk")
    return mb.obj(name, coll)


def make_palace(name, coll):
    """The Ahom royal enclosure at Garhgaon: a square timber stockade with corner towers and a hall."""
    mb = kit.MB(bevel=0.05)
    mb.box(T(0, 0, 1.0) @ S(40, 40, 2.0), "sg_wood_lt")
    for sx in (-1, 1):
        mb.box(T(sx * 18.5, 0, 4.0) @ S(2.0, 37, 4.0), "sg_wood")
        mb.box(T(0, sx * 18.5, 4.0) @ S(37, 2.0, 4.0), "sg_wood")
        for sy in (-1, 1):
            mb.box(T(sx * 18.5, sy * 18.5, 6.0) @ S(6.5, 6.5, 8.0), "sg_wood_dk")
            mb.cone(T(sx * 18.5, sy * 18.5, 12.2), "sg_thatch", segments=4, r1=5.4, r2=0.5, depth=4.4)
    mb.box(T(0, 0, 4.5) @ S(18, 14, 5.0), "sg_wood")
    mb.cone(T(0, 0, 10.0) @ Rz(math.pi / 4), "sg_thatch", segments=4, r1=14.0, r2=3.0, depth=5.5)
    mb.box(T(0, -19.6, 2.4) @ S(8, 3, 1.2), "sg_wood_dk")                                           # steps at the gate
    return mb.obj(name, coll)


def make_maidam(name, coll):
    """A royal burial mound (maidam): a low grassy dome on an earthen ring."""
    mb = kit.MB()
    mb.cone(T(0, 0, 0.7), "sg_earth", segments=14, r1=14.0, r2=13.0, depth=1.4)
    mb.ico(T(0, 0, 0.6) @ S(12.0, 12.0, 7.4), "sg_mound", r=1.0, sub=2, jitter=0.03, rng=random.Random(4))
    return mb.obj(name, coll)


def make_book(name, coll):
    """A closed blank chronicle book: leather cover with a gold frame and a plain diamond, strap and clasp, no writing."""
    mb = kit.MB(bevel=0.08)
    mb.box(T(0, 0, 1.0) @ S(26, 19, 2.0), "sg_leather")
    mb.box(T(0.6, 0, 3.0) @ S(24.4, 17.6, 2.2), "sg_page")
    mb.box(T(0, 0, 5.1) @ S(26, 19, 2.0), "sg_leather")
    mb.box(T(-12.8, 0, 3.0) @ S(1.8, 19, 6.2), "sg_leather")
    z = 6.2
    for sy in (-1, 1):
        mb.box(T(0, sy * 7.6, z) @ S(21.0, 0.7, 0.35), "sg_brass")
    for sx in (-1, 1):
        mb.box(T(sx * 10.2, 0, z) @ S(0.7, 15.2, 0.35), "sg_brass")
    mb.box(T(0, 0, z + 0.1) @ kit.Rz(math.pi / 4) @ S(5.0, 5.0, 0.4), "sg_brass")
    mb.box(T(7.5, 0, 5.4) @ S(2.8, 19.4, 2.4), "sg_leather")                                        # strap
    mb.box(T(7.5, 0, 6.2) @ S(2.0, 3.4, 0.5), "sg_brass")
    return mb.obj(name, coll)


# ------------------------------------------------------------------ token libraries
def build_library(W):
    lib = kit.new_collection("SGMapLibrary")
    L = {}
    L["foot_g"] = make_foot("TokFootG", lib)
    L["archer_g"] = make_foot("TokArcherG", lib, bow=True)
    L["horse_g"] = make_horseman("TokHorseG", lib)
    L["foot_r"] = make_foot("TokFootR", lib, "tok_red", "tok_red_dk")
    L["archer_r"] = make_foot("TokArcherR", lib, "tok_red", "tok_red_dk", bow=True)
    L["horse_r"] = make_horseman("TokHorseR", lib, "tok_red", "tok_red_dk")
    L["boat_g"] = make_boat_token("TokBoatG", lib, "green")
    L["boat_r"] = make_boat_token("TokBoatR", lib, "red")
    L["cannon_g"] = make_cannon_token("TokCannonG", lib, "green")
    L["cannon_r"] = make_cannon_token("TokCannonR", lib, "red")
    L["elephant"] = make_elephant_token("TokElephant", lib)
    L["cart"] = make_cart("TokCart", lib)
    L["commander"] = make_commander("TokCommander", lib)
    for k, o in L.items():
        kit.hide_source(o)
    W["lib"] = L
    W["lib_c"] = lib
    return L


# ------------------------------------------------------------------ placing tokens
TOKEN_SCALE = {"foot": 1.45, "archer": 1.45, "horse": 1.25, "boat": 5.4, "cannon": 5.4}


def _inst(W, g, key, name, x, y, heading_deg, scale, z=0.35):
    """Place a library token; its local +Y faces `heading_deg` (0 = east, 90 = north)."""
    o = kit.instance(W["lib"][key], f"{name}", W["coll"], (x, y, z), rot_z=math.radians(heading_deg - 90.0), scale=scale)
    return _link(W, g, o)


def add_formation(W, group, kind, centre, rows, cols, gap, heading, colour="g", scale=None, jitter=0.5, seed=1,
                  banner=False):
    """A block of identical tokens (kind: foot, archer, horse, cannon). Rows run along `heading`."""
    if group not in W["groups"]:
        new_group(W, group)
    start = len(W["groups"][group])
    rng = random.Random(seed)
    key = f"{kind}_{colour}"
    sc = scale or TOKEN_SCALE.get(kind, 1.2)
    h = math.radians(heading)
    fx, fy = math.cos(h), math.sin(h)
    sx_, sy_ = -fy, fx
    for r in range(rows):
        for c in range(cols):
            u = (c - (cols - 1) / 2) * gap[1]
            v = (r - (rows - 1) / 2) * gap[0]
            x = centre[0] + sx_ * u + fx * v + rng.uniform(-jitter, jitter)
            y = centre[1] + sy_ * u + fy * v + rng.uniform(-jitter, jitter)
            _inst(W, group, key, f"{group}_{r}_{c}_{start}", x, y, heading + rng.uniform(-4, 4), sc)
    W.setdefault("blocks", {}).setdefault(group, []).append(W["groups"][group][start:])
    return group


def add_commander_on_hill(W, near, bank=-1, group="commander", scale=1.9):
    """Stand the red commander on top of the hill nearest `near` on the given bank (-1 south, +1 north) of the river."""
    best, bd = None, 1e9
    for rec in W["hills"]:
        if rec["kind"] != "hill":
            continue
        d, i, side = geo.river_nearest(rec["x"], rec["y"])
        if side != bank:
            continue
        dd = math.hypot(rec["x"] - near[0], rec["y"] - near[1])
        if dd < bd:
            best, bd = rec, dd
    o = best["ob"]
    top = o.location.z + o.scale.z * 0.95
    new_group(W, group)
    c = kit.instance(W["lib"]["commander"], group, W["coll"], (best["x"], best["y"], top), rot_z=0.0, scale=scale)
    _link(W, group, c)
    return group


def add_commander(W, at, group="commander", scale=1.0, heading=0.0):
    new_group(W, group)
    _inst(W, group, "commander", group, at[0], at[1], 90 + heading, scale * 1.3)
    return group


def add_boats(W, group, i0, i1, n, colour="g", lateral=0.0, scale=None, jitter=0.0, per_row=1, row_gap=11.0):
    """Boat tokens spaced along the river from index i0 to i1 (points of geo.RIVER), pointing east (downstream is west;
    a fleet moving up river faces east)."""
    if group not in W["groups"]:
        new_group(W, group)
    sc = scale or TOKEN_SCALE["boat"]
    for k in range(n):
        i = int(round(i0 + (i1 - i0) * (k / max(1, n - 1))))
        tx, ty = geo.river_tangent(i)
        ang = math.degrees(math.atan2(ty, tx))
        for r in range(per_row):
            lat = lateral + (r - (per_row - 1) / 2) * row_gap
            x, y = geo.offset_pt(i, lat)
            _inst(W, group, f"boat_{colour}", f"{group}_{k}_{r}", x, y, ang + random.uniform(-jitter, jitter), sc, z=Z_RIVER + 0.35)
    return group


def add_column(W, group, kind, i0, i1, offset, spacing, files=2, file_gap=7.0, colour="g", scale=None, seed=2,
               mix=None):
    """Two (or more) files of tokens walking along the river from i0 to i1 at `offset` km from the centre line."""
    if group not in W["groups"]:
        new_group(W, group)
    rng = random.Random(seed)
    sc = scale or TOKEN_SCALE.get(kind, 1.2)
    # walk the river polyline
    pts = geo.path_along(i0, i1, offset)
    acc, nxt, n = 0.0, 0.0, 0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-6:
            continue
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        while nxt <= acc + L:
            t = nxt - acc
            px_, py_ = a[0] + ux * t, a[1] + uy * t
            ang = math.degrees(math.atan2(uy, ux))
            for f in range(files):
                off = (f - (files - 1) / 2) * file_gap
                x, y = px_ - uy * off + rng.uniform(-0.6, 0.6), py_ + ux * off + rng.uniform(-0.6, 0.6)
                k = kind if not mix else mix[(n + f) % len(mix)]
                _inst(W, group, f"{k}_{colour}", f"{group}_{n}_{f}", x, y, ang, sc)
            n += 1
            nxt += spacing
        acc += L
    return group


def add_palanquin(W, at, heading=180.0, group="palanquin", scale=2.0):
    """Closed curtained palanquin with four bearers (no person inside)."""
    new_group(W, group)
    if "pal_src" not in W:
        W["pal_src"] = make_palanquin("TokPalanquin", W["lib_c"])
        kit.hide_source(W["pal_src"])
    pal = kit.instance(W["pal_src"], group, W["coll"], (at[0], at[1], 0.35), rot_z=math.radians(heading - 90.0),
                       scale=scale)
    _link(W, group, pal)
    h = math.radians(heading)
    fx, fy = math.cos(h), math.sin(h)
    for k, (u, v) in enumerate(((5.2, 17.0), (-5.2, 17.0), (5.2, -17.0), (-5.2, -17.0))):
        # bearers stand at the pole ends (u across, v along the heading)
        f = kit.make_figure(f"{group}_bearer{k}", W["coll"], "villager", seed=k, cloth=("cloth_t", "cloth_r")[k % 2])
        f.location = (at[0] + (-fy * u + fx * v) * scale, at[1] + (fx * u + fy * v) * scale, 0.35)
        f.rotation_euler[2] = math.radians(heading - 90.0)
        f.scale = (scale * 8.0, scale * 8.0, scale * 8.0)
        _link(W, group, f)
    return group


def add_elephants(W, group, positions, heading=180.0, scale=2.2):
    new_group(W, group)
    for k, (x, y) in enumerate(positions):
        _inst(W, group, "elephant", f"{group}_{k}", x, y, heading + random.Random(k).uniform(-6, 6), scale)
    return group


def add_carts(W, group, positions, heading=180.0, scale=3.1):
    new_group(W, group)
    for k, (x, y) in enumerate(positions):
        _inst(W, group, "cart", f"{group}_{k}", x, y, heading, scale)
    return group


def add_hostages(W, group, positions, heading=180.0, scale=14.0):
    """Four small figures, the sons of the Ahom nobles (S09): plain villagers, bare headed, no weapons."""
    new_group(W, group)
    cloths = ("cloth_w", "cloth_t", "cloth_r", "cloth_w")
    for k, (x, y) in enumerate(positions):
        f = kit.make_figure(f"{group}_{k}", W["coll"], "villager", seed=20 + k, cloth=cloths[k % 4])
        f.location = (x, y, 0.35)
        f.rotation_euler[2] = math.radians(heading - 90.0)
        f.scale = (scale, scale, scale)
        _link(W, group, f)
    return group


def add_palace(W, group="palace", at=None):
    new_group(W, group)
    at = at or geo.site("Garhgaon")
    p = make_palace("Garhgaon", W["coll"])
    p.location = (at[0], at[1], 0.2)
    p.rotation_euler[2] = math.radians(-6)
    return _link(W, group, p) and group


def add_maidam(W, group="maidam", at=None):
    new_group(W, group)
    at = at or geo.site("Hoolungapara")
    o = make_maidam("Maidam", W["coll"])
    o.location = (at[0], at[1], 0.1)
    _link(W, group, o)
    for k in range(5):                                      # a few small trees around it
        a = k * 1.26 + 0.4
        t = kit.instance(W["tree_src"], f"MaidamTree{k}", W["coll"], (at[0] + math.cos(a) * 22, at[1] + math.sin(a) * 18, 1.0),
                         rot_z=a, scale=(3.4, 3.4, 3.4 * 0.9))
        t.color = (*lin(TREE_GREEN[k % 3]), 1.0)
        _link(W, group, t)
    return group


def camp_site():
    """Where the Dhubri camp is drawn. Dhubri lies at the very west edge of the sheet, so the camp is drawn a little inside it."""
    d = geo.site("Dhubri")
    return (d[0] + 46.0, d[1] + 40.0)


def add_camp(W, group="camp", at=None):
    """The small separate camp at Dhubri: plain tents round a fire on a meadow patch, no figures (Guru Tegh Bahadur is
    never shown)."""
    new_group(W, group)
    at = at or camp_site()
    rng = random.Random(8)
    # meadow
    bm = bmesh.new()
    verts = []
    for k in range(14):
        a = k * math.tau / 14
        rr = 34 + 8 * math.sin(a * 3 + 1) + rng.uniform(-3, 3)
        verts.append(bm.verts.new((at[0] + math.cos(a) * rr, at[1] + math.sin(a) * rr * 0.85, 0.22)))
    bm.faces.new(verts)
    me = bpy.data.meshes.new("CampMeadow")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(kit.mat("sg_meadow"))
    ob = bpy.data.objects.new("CampMeadow", me)
    W["coll"].objects.link(ob)
    ob.visible_shadow = False
    _link(W, group, ob)
    if "tent_src" not in W:
        W["tent_src"] = kit.make_ridge_tent("TokTent", W["lib_c"], w=2.6, length=3.6, h=2.2)
        kit.hide_source(W["tent_src"])
    src = W["tent_src"]
    for k in range(5):
        a = k * math.tau / 5 + 0.5
        t = kit.instance(src, f"CampTent{k}", W["coll"], (at[0] + math.cos(a) * 25, at[1] + math.sin(a) * 21, 0.25),
                         rot_z=a + math.pi / 2 + math.pi, scale=(4.6, 4.6, 4.6))
        _link(W, group, t)
    mb = kit.MB()
    mb.cone(T(0, 0, 0.7), "sg_wood_dk", segments=7, r1=3.8, r2=3.2, depth=1.4)
    mb.cone(T(0, 0, 2.6), "sg_fire", segments=5, r1=2.2, r2=0.0, depth=4.2)
    f = mb.obj("CampFire", W["coll"])
    f.location = (at[0], at[1], 0.25)
    _link(W, group, f)
    return group


def add_book(W, group="book", at=(585.0, 60.0), heading=12.0, scale=1.7):
    new_group(W, group)
    for k in range(400):                       # nearest free spot to `at` (not under a hill or the river)
        a = k * 2.4
        rr = 2.0 * math.sqrt(k) * 4.0
        cand = (at[0] + math.cos(a) * rr, at[1] + math.sin(a) * rr)
        if not _blocked(W, cand[0], cand[1], 24):
            at = cand
            break
    b = make_book("Chronicle", W["coll"])
    b.location = (at[0], at[1], 0.2)
    b.rotation_euler[2] = math.radians(heading)
    b.scale = (scale, scale, scale)
    return _link(W, group, b) and group


def add_road(W, group="road"):
    new_group(W, group)
    return _link(W, group, build_road(W["coll"])) and group


# ------------------------------------------------------------------ helpers for placing things on the valley
def river_pt_at_x(x, offset=0.0):
    """Point at map x, `offset` km north (+) or south (-) of the river, and the river's heading there (deg, east = 0)."""
    i = geo.river_index_at_x(x)
    tx, ty = geo.river_tangent(i)
    p = geo.offset_pt(i, offset)
    return p, math.degrees(math.atan2(ty, tx)), i


def set_sun(elevation_deg=None, energy=None, color=None, azimuth_deg=None, ambient=None):
    """Change the sun for a clip (S37a wants low, late light). Azimuth 0 = light travels toward +x."""
    sun = bpy.data.objects["MapSun"]
    if ambient is not None:
        bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = ambient
    if energy is not None:
        sun.data.energy = energy
    if color is not None:
        sun.data.color = color
    if elevation_deg is not None or azimuth_deg is not None:
        el = math.radians(elevation_deg if elevation_deg is not None else 55.0)
        az = math.radians(azimuth_deg if azimuth_deg is not None else -45.0)
        d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), -math.sin(el)))
        sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def _blocked(W, x, y, r, pad=1.0):
    """True if a circle at (x, y) radius r touches a hill, a tree, the river or the sheet edge."""
    if not (SX0 + 14 + r < x < SX1 - 14 - r and SY0 + 14 + r < y < SY1 - 14 - r):
        return True
    for rec in W["hills"]:
        if rec["kind"] != "hill":
            continue
        if math.hypot(x - rec["x"], y - rec["y"]) < rec["r"] * 1.2 * pad + r:
            return True
    d, i, _ = geo.river_nearest(x, y)
    return d < geo.river_width(i) / 2 + r + 2.0


def fill_region(W, group, box, n_blocks, kinds, rows, cols, gap, heading, colour="g", seed=1, scale=None,
                clear=None, tries=4000, sep=1.3):
    """Pack up to n_blocks formations (kinds cycled) into box = (x0, x1, y0, y1) without touching hills or the river.
    Returns the number placed."""
    if group not in W["groups"]:
        new_group(W, group)
    rng = random.Random(seed)
    r_blk = 0.5 * math.hypot(rows * gap[0], cols * gap[1])
    placed = []
    n = 0
    for _ in range(tries):
        if n >= n_blocks:
            break
        x, y = rng.uniform(box[0], box[1]), rng.uniform(box[2], box[3])
        if _blocked(W, x, y, r_blk * 0.7):
            continue
        if any(math.hypot(x - px_, y - py_) < r_blk * sep for px_, py_ in placed):
            continue
        if clear and clear(x, y):
            continue
        add_formation(W, group, kinds[n % len(kinds)], (x, y), rows, cols, gap, heading, colour, scale=scale,
                      seed=seed * 100 + n)
        placed.append((x, y))
        n += 1
    return n


def add_rampart(W, group, pts, colour="r", spacing=4.6, h=5.5):
    """A line of upright stakes along a polyline (the earthen rampart / palisade as a toy token)."""
    if group not in W["groups"]:
        new_group(W, group)
    if "stake_" + colour not in W:
        mb = kit.MB(bevel=0.04)
        mb.box(T(0, 0, h / 2) @ S(1.6, 1.6, h), "tok_red" if colour == "r" else "tok_green")
        mb.cone(T(0, 0, h + 0.5), "tok_red_dk" if colour == "r" else "tok_green_dk", segments=4, r1=1.1, r2=0.0, depth=1.2)
        W["stake_" + colour] = mb.obj("TokStake" + colour, W["lib_c"])
        kit.hide_source(W["stake_" + colour])
    src = W["stake_" + colour]
    acc = 0.0
    n = 0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        t = 0.0
        while t < L:
            x, y = a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L
            o = kit.instance(src, f"{group}_{n}", W["coll"], (x, y, 0.3), rot_z=0.3 * n, scale=1.8)
            _link(W, group, o)
            n += 1
            t += spacing
    return group


# ------------------------------------------------------------------ orchestrator
def build_map(width=960, height=540, samples=16, hills=True):
    setup_scene(width, height, samples)
    register_palette()
    coll = kit.new_collection("Map")
    W = {"coll": coll, "groups": {}}
    build_sheet(coll)
    build_river(coll)
    W["washes"] = build_washes(coll)
    build_library(W)
    objcol_material()
    W["tree_src"] = _blob("SGMaidamTreeSrc", W["lib_c"], 300, 1, 0.12)
    kit.hide_source(W["tree_src"])
    W["hills"] = build_hills(coll, W["lib_c"]) if hills else []
    make_camera()
    cam_set((SX0 + SX1) / 2, (SY0 + SY1) / 2, sheet_width())
    return W


def save(path=None):
    bpy.ops.wm.save_as_mainfile(filepath=path or os.path.join(HERE, "map.blend"))
