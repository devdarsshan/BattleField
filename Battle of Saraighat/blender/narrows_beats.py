"""Set patches and assets for the narrows film beats S05, S12, S16 and S17 (narrows_film.py drives them).

  Patches applied BEFORE nw.build (nw.height is monkey-patched, the way hook_world.install_notch does it, so
  narrows_world.py itself keeps its behaviour):
    bluff     Itakhuli's river-facing flank (bearing BLUFF_DEG from the plateau centre) is cut into three stepped
              rock tiers below the plateau rim, for the night climb (S12)
    valley    a pass south-west of Itakhuli with a gently sloping floor between two hillsides, the rampart site (S16b)
    keepouts  no forest on the bluff corridor or on the rampart site
  Builders (after nw.build): build_s12, build_s16, build_s17, build_sky_extras. Everything that belongs to one beat is in
  its own collection and shown only during that beat (key_vis), so each beat is its own set dressing on the same world.

Axes as in narrows_world: the river runs along X and flows to -X; Itakhuli is on the south bank (-Y).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import narrows_world as nw                      # noqa: E402  (also puts the Colachel kit on sys.path)
import hook_world as hw                         # noqa: E402
import saraighat_kit as sk                      # noqa: E402
import colachel_kit as kit                      # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz   # noqa: E402

TAU = math.tau
FPS = kit.FPS


# ============================================================ small helpers
def sm(x, e0, e1):
    return nw.sm(x, e0, e1)


def paint(name, rgb):
    m = bpy.data.materials.get(name)
    if m:
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*kit.srgb_to_linear(rgb), 1)
        m.diffuse_color = (*kit.srgb_to_linear(rgb), 1)


_VIS_DONE = set()


def key_vis(coll, ranges):
    """Show collection `coll` (or a list of objects) only inside the frame ranges [(f0, f1), ...].  An object keyed by an
    earlier call keeps that visibility (call the specific lists before the collection that holds them)."""
    ranges = sorted(ranges)
    events = [(1, True)]
    for a, b in ranges:
        events.append((a, False))
        events.append((b + 1, True))
    # merge: state at each frame = hidden unless inside a range; emit only changes
    events.sort(key=lambda e: (e[0], e[1] is False))
    last = None
    keys = []
    for f, hidden in events:
        if keys and keys[-1][0] == f:
            keys[-1] = (f, hidden)
        elif last != hidden:
            keys.append((f, hidden))
        last = hidden
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "CONSTANT"
    try:
        objs = list(coll.all_objects) if isinstance(coll, bpy.types.Collection) else list(coll)
        for ob in objs:
            if ob.name in _VIS_DONE:
                continue
            _VIS_DONE.add(ob.name)
            for f, hidden in keys:
                ob.hide_render = hidden
                ob.keyframe_insert("hide_render", frame=f)
    finally:
        prefs.keyframe_new_interpolation_type = old


def lin_keys(fn):
    kit.keyframe_linear(fn)


# ============================================================ terrain patches
BLUFF_DEG = 160.0                        # direction (from the plateau centre, degrees from +X, CCW) the climb faces
TIERS = [(66.0, 72.0, 30.0), (92.0, 99.0, 30.0), (118.0, 126.0, 34.0)]       # (r0, r1, drop in metres): riser per tier
VAL_XC = -1135.0                         # x of the pass centre


def bank_y(x):
    return nw.river_cy(x) - nw.river_w(x)


def bluff_cut(x, y):
    cx, cy = nw.peak_centre("itakhuli")
    dx, dy = x - cx, (y - cy) * 0.92
    r = math.hypot(dx, dy)
    if r < 60.0 or r > 620.0:
        return 0.0
    ang = math.degrees(math.atan2(dy, dx))
    d = (ang - BLUFF_DEG + 180.0) % 360.0 - 180.0
    w = 1.0 - sm(abs(d), 34.0, 62.0)
    if w <= 0.0:
        return 0.0
    cut = sum(drop * sm(r, r0, r1) for r0, r1, drop in TIERS)
    return cut * w * (1.0 - sm(r, 250.0, 620.0))


def valley_floor_h(x, y):
    """Designed ground of the pass: floor sloping gently away from the river, hillsides rising on both flanks."""
    tb = bank_y(x) - y
    floor = 4.0 + 0.11 * max(0.0, tb - 15.0)
    side = 215.0 * sm(abs(x - VAL_XC), 125.0, 330.0)
    return floor + side + 1.0 * nw.n2(x, y, 28.0, 3.0)


def valley_apply(h, x, y):
    dx = abs(x - VAL_XC)
    mx = 1.0 - sm(dx, 330.0, 470.0)
    if mx <= 0.0:
        return h
    tb = bank_y(x) - y
    my = sm(tb, 18.0, 75.0) * (1.0 - sm(-y, 1290.0, 1430.0))
    w = mx * my
    if w <= 0.0:
        return h
    return h + w * (valley_floor_h(x, y) - h)


_h0 = None


def install_patches():
    """Patch nw.height (bluff + valley), refine the terrain grid round the bluff, add the keep-out discs."""
    global _h0
    if _h0 is None:
        _h0 = nw.height
    h0 = _h0

    def height(x, y):
        return valley_apply(h0(x, y), x, y) - bluff_cut(x, y)
    nw.height = height
    nw.BARS[:] = nw.BARS[5:]                              # no mid-river sandbars (pale blotches on the open water)
    nw.ZONES[0] = (1300, 900, 27.0, 2.7, 250.0)          # fewer, bigger trees: the broad canopy blobs of the Flow stills
    nw.ZONES[1] = (2600, 1500, 42.0, 3.4, 500.0)
    cx, cy = nw.peak_centre("itakhuli")
    nw.REFINE_X[:] = [(-300.0, 120.0, 4.0)]
    nw.REFINE_Y[:] = [(cy - 130.0, cy + 160.0, 4.0)]
    orig = getattr(nw, "_orig_make_markers", None) or nw.make_markers
    nw._orig_make_markers = orig

    def patched(coll):
        marks, keep = orig(coll)
        return marks, keep + keepout_discs()
    nw.make_markers = patched


def keepout_discs():
    out = []
    cx, cy = nw.peak_centre("itakhuli")
    for r in range(36, 200, 26):                       # the bluff corridor: no trees on the ledges and risers
        for s in range(-150, 151, 34):
            a = math.radians(BLUFF_DEG) + s / max(r, 1.0)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a) / 0.92, 34.0))
    for x in range(-1430, -880, 55):                  # the rampart worksite in the pass
        yb = bank_y(x)
        for tb in range(100, 300, 55):
            out.append((x, yb - tb, 50.0))
    return out


def restyle_bluff_terrain():
    """Rock faces on the risers, bare earth on the ledges (material indices only)."""
    ob = bpy.data.objects["Terrain"]
    me = ob.data
    names = [m.name for m in me.materials]
    mi = {n: names.index(n) for n in names}
    cx, cy = nw.peak_centre("itakhuli")
    n_c = 0
    for poly in me.polygons:
        c = poly.center
        if abs(c.x - cx) > 400 or abs(c.y - cy) > 400:
            continue
        dx, dy = c.x - cx, (c.y - cy) * 0.92
        r = math.hypot(dx, dy)
        if r < 56.0 or r > 190.0:
            continue
        ang = math.degrees(math.atan2(dy, dx))
        d = (ang - BLUFF_DEG + 180.0) % 360.0 - 180.0
        if abs(d) > 66.0:
            continue
        nz = poly.normal.z
        if nz < 0.62:
            poly.material_index = mi["cliff"] if nw.n2(c.x, c.y, 16.0, 2.0) > -0.05 else mi["cliff_dk"]
            n_c += 1
        elif r > 66.0:
            poly.material_index = mi["grass_dk"] if nw.n2(c.x, c.y, 14.0, 5.0) > 0.0 else mi["hill_a"]
    # rampart worksite: bare earth
    n_d = 0
    for poly in me.polygons:
        c = poly.center
        if not (-1480 < c.x < -840):
            continue
        tb = bank_y(c.x) - c.y
        if 40.0 < tb < 330.0 and abs(c.x - VAL_XC) < 300.0 and poly.normal.z > 0.8:
            poly.material_index = mi["dirt"] if nw.n2(c.x, c.y, 40.0, 7.0) > -0.25 else mi["dirt_dk"]
            n_d += 1
    return n_c, n_d


def calm_river():
    """Flatter river surface: the sea modifiers give big sun-facing facets that read as pale blotches from above."""
    ob = bpy.data.objects.get("River")
    if ob is None:
        return
    for m in ob.modifiers:
        if m.name == "SwellA":
            m.strength = 0.08
        elif m.name == "SwellB":
            m.strength = 0.14


def restyle_earth():
    """Warm brown earth (the kit's earth reads saturated orange after the grade)."""
    paint("earth", (0.60, 0.45, 0.28))
    paint("rampart_top", (0.69, 0.54, 0.34))
    paint("earth_dk", (0.47, 0.35, 0.22))


def restyle_huts():
    """Duller brown thatch like the Flow huts (the kit's thatch reads orange after the grade)."""
    paint("thatch", (0.60, 0.47, 0.27))
    paint("thatch_dk", (0.50, 0.39, 0.22))


# ============================================================ clouds and sky extras
def build_sky_extras(coll, rng, wisp_spots):
    """Translucent low cloud streaks (S05a / S17a: the veil over the hills) at the given (x, y, z, scale) spots."""
    srcs = [nw.make_wisp(f"LibWispS{i}", coll, seed=90 + i, size=1.0 + 0.15 * i) for i in range(4)]
    for s_ in srcs:
        kit.hide_source(s_)
    mw = bpy.data.materials.get("cloud_wisp")
    if mw:
        b_ = mw.node_tree.nodes["Principled BSDF"]
        b_.inputs["Alpha"].default_value = 0.2
    out = []
    for i, (x, y, z, sc) in enumerate(wisp_spots):
        out.append(kit.instance(srcs[i % 4], f"SkyWisp{i}", coll, (x, y, z), rot_z=rng.uniform(-0.5, 0.5), scale=sc))
    return out


def build_moon_stars(coll, rng, moon_dir):
    """Moon disc (emissive) and stars for the night; `moon_dir` = unit vector from the scene toward the moon."""
    kit.mat_emit("moon_glow", (0.92, 0.95, 1.0), strength=3.0)
    kit.mat_emit("star_glow", (0.88, 0.92, 1.0), strength=6.0)
    mb = MB()
    mb.ico(T(*(Vector(moon_dir).normalized() * 30000.0)) @ S(1, 1, 1), "moon_glow", r=700.0, sub=1)
    moon = mb.obj("Moon", coll)
    moon.visible_shadow = False
    sb = MB()
    d0 = Vector(moon_dir).normalized()
    n = 0
    while n < 150:
        v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.06, 1.0))).normalized()
        if v.dot(d0) > 0.97:
            continue
        sb.ico(T(*(v * 40000.0)), "star_glow", r=rng.uniform(70.0, 140.0), sub=1)
        n += 1
    stars = sb.obj("Stars", coll)
    stars.visible_shadow = False
    return moon, stars


# ============================================================ Itakhuli bluff, fort and the night climb (S12)
FS = 6.0                                  # people, ladders and fort scale on the bluff
P0 = None


def centre():
    cx, cy = nw.peak_centre("itakhuli")
    return Vector((cx, cy, nw.height(cx, cy)))


def lf(r, s=0.0, dz=0.0):
    """Bluff frame: r = distance (elliptical metric of the hill) from the plateau centre toward BLUFF_DEG, s = metres to
    the RIGHT when looking at the hill from outside.  Returns a world point dz above the terrain."""
    cx, cy = nw.peak_centre("itakhuli")
    a = math.radians(BLUFF_DEG) + s / max(r, 1.0)
    x, y = cx + r * math.cos(a), cy + r * math.sin(a) / 0.92
    return Vector((x, y, nw.height(x, y) + dz))


def face_dir(r, s=0.0):
    """Unit horizontal vector pointing up the hill (toward the plateau centre) at (r, s)."""
    p = lf(r, s)
    c = centre()
    v = Vector((c.x - p.x, c.y - p.y, 0.0))
    return v.normalized()


def climb_pose(lean, aL, aR, lL, lR):
    L = T(0, 0, 0.88) @ Rx(-lean)
    d = {"body": L @ T(0, 0, -0.88), "mode": "stand",
         "legL": T(0.1, 0, 0.88) @ Rx(lL), "legR": T(-0.1, 0, 0.88) @ Rx(lR)}
    for a, (fwd, out, bend) in (("armL", aL), ("armR", aR)):
        sgn = 1 if a == "armL" else -1
        d[a] = L @ T(sgn * 0.27, 0, 0.52) @ Rx(fwd) @ Ry(-sgn * out)
        d["bend" + a[-1]] = bend
    return d


def register_poses():
    kit.POSES["climb_a"] = climb_pose(0.10, (2.55, 0.12, (0.15, 0.0)), (2.25, -0.10, (0.2, 0.0)), 0.95, 0.0)    # torch up
    kit.POSES["climb_b"] = climb_pose(0.10, (1.9, 0.10, (0.55, 0.0)), (2.5, -0.10, (0.15, 0.0)), 0.0, 0.9)
    kit.POSES["climb_c"] = climb_pose(0.12, (2.4, 0.12, (0.2, 0.0)), (1.9, -0.12, (0.5, 0.0)), 0.9, 0.05)
    kit.POSES["torch_up"] = climb_pose(0.0, (0.0, 0.1, (0.22, 0.0)), (2.25, -0.1, (0.25, 0.0)), 0.0, 0.0)       # standing, torch high
    kit.POSES["torch_fwd"] = climb_pose(0.04, (0.0, 0.1, (0.22, 0.0)), (1.6, -0.12, (0.5, 0.0)), 0.0, 0.0)


def ladder_between(name, coll, foot, top, extra=2.5):
    """A bamboo ladder from `foot` up to `top` (+extra metres), leaning on the rim above."""
    a = (top - foot)
    ln = a.length + extra
    lad = sk.make_ladder(name, coll, length=ln / FS, width=0.5, rung=0.34)
    lad.scale = (FS, FS, FS)
    z = a.normalized()
    side = Vector((-z.y, z.x, 0.0))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    x = side
    y = z.cross(x)
    M = Matrix(((x.x, y.x, z.x, foot.x), (x.y, y.y, z.y, foot.y), (x.z, y.z, z.z, foot.z), (0, 0, 0, 1)))
    lad.matrix_world = M @ Matrix.Diagonal((FS, FS, FS, 1))
    return lad, z


def add_torch_to(fig, pose, src_torch, coll, rng, lights, end, scale=1.0):
    """Clone the torch, parent it to the figure at the raised hand, and add a flickering warm point light."""
    hp = sk.hand_point(pose, "armR")
    root, amap = hw.clone_tree(src_torch, f"T{len(lights)}", coll)
    root.parent = fig
    root.location = (hp.x, hp.y, hp.z - 0.12)
    root.scale = (1.0, 1.0, 1.0)
    root.rotation_euler = (0, 0, 0)
    flame = [amap[c] for c in src_torch.children]
    for fo in flame:
        fo.scale = (1.6, 1.6, 1.6)
        kit.animate_flicker(fo, rng, 1, end, amount=0.3, every=(3, 6))
    ld = bpy.data.lights.new(f"TorchLight{len(lights)}", "POINT")
    ld.color = (1.0, 0.58, 0.26)
    ld.energy = 40000.0
    ld.shadow_soft_size = 2.5
    lo = bpy.data.objects.new(ld.name, ld)
    coll.objects.link(lo)
    lo.parent = root
    lo.location = (0.0, 0.0, 1.15)
    lights.append((lo, ld))
    return root


def flicker_lights(lights, rng, start, end, base=40000.0):
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        for lo, ld in lights:
            f = start
            while f <= end:
                ld.energy = base * rng.uniform(0.75, 1.15)
                ld.keyframe_insert("energy", frame=f)
                f += rng.randint(3, 7)
    finally:
        prefs.keyframe_new_interpolation_type = old


def make_flag_object(name, coll, base_h, w, h, mat_name, style, seed, pole_r=0.03):
    mb = MB()
    mb.seg((0, 0, 0), (0, 0, base_h), pole_r, pole_r * 0.75, "bamboo", sides=5)
    sk._flag(mb, (0, 0, base_h), w, h, mat_name, style=style, rng=random.Random(seed), wave=0.16)
    return mb.obj(name, coll)


def wave_flag(ob, rng, f0, f1, amp=0.20):
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        base = ob.rotation_euler.copy()
        sc = ob.scale.copy()
        f = f0
        while f <= f1:
            ob.rotation_euler = (base.x, base.y, base.z + rng.uniform(-amp, amp))
            ob.scale = (sc.x * rng.uniform(0.9, 1.06), sc.y, sc.z)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)
            f += rng.randint(5, 9)
    finally:
        prefs.keyframe_new_interpolation_type = old


def build_s12(coll_all, coll_night, coll_dawn_flags, coll_green, coll_red, info, tm, rng):
    """The fort and bluff, climbers, ladders, torches.  Returns a dict of parts.
    tm needs: f0, f1 (S12 frames), f_half (start of S12b), f_swap (green->red flag change)."""
    lib = info["lib"]
    register_poses()
    out = {}
    c = centre()
    out["centre"] = c
    # ---- rock lumps on the risers and plants on the ledges
    srcs = [nw.make_cliff(f"LibBluffRock{i}", coll_all, seed=130 + i, size=9 + 2 * (i % 4)) for i in range(6)]
    for s_ in srcs:
        kit.hide_source(s_)
    k = 0
    rocks = []
    for (r0, r1, drop) in TIERS:
        for s in range(-120, 121, 19):
            for _ in range(1):
                rr = rng.uniform(r0 - 1, r1 + 2)
                ss = s + rng.uniform(-5, 5)
                p = lf(rr, ss)
                ang = math.degrees(math.atan2(p.y - c.y, p.x - c.x))
                d = (ang - BLUFF_DEG + 180) % 360 - 180
                if abs(d) > 60:
                    continue
                rocks.append(kit.instance(srcs[k % 6], f"BluffRock{k}", coll_all, (p.x, p.y, p.z - rng.uniform(3, 12)),
                                          rot_z=rng.uniform(0, TAU), scale=rng.uniform(0.55, 0.95)))
                k += 1
    out["rocks"] = rocks
    plants = []
    n = 0
    for (rr0, rr1) in ((74.0, 90.0), (100.0, 116.0), (128.0, 175.0)):
        for _ in range(26):
            r = rng.uniform(rr0, rr1)
            s = rng.uniform(-125, 125)
            p = lf(r, s)
            ang = math.degrees(math.atan2(p.y - c.y, p.x - c.x))
            d = (ang - BLUFF_DEG + 180) % 360 - 180
            if abs(d) > 58 or abs(s) < 0:
                continue
            u = rng.random()
            if u < 0.5:
                src, sc = lib.bush[n % len(lib.bush)], rng.uniform(0.9, 1.6)
            elif u < 0.8:
                src, sc = lib.bamboo[n % len(lib.bamboo)], rng.uniform(0.5, 0.85)
            else:
                src, sc = lib.banana[n % len(lib.banana)], rng.uniform(1.0, 1.5)
            plants.append(kit.instance(src, f"LedgePlant{n}", coll_all, (p.x, p.y, p.z - 0.4), rot_z=rng.uniform(0, TAU), scale=sc))
            n += 1
    out["plants"] = plants
    # ---- fort
    fz = c.z - 0.2
    u = Vector((math.cos(math.radians(BLUFF_DEG)), math.sin(math.radians(BLUFF_DEG)), 0.0))
    rz = math.atan2(u.x, -u.y) + math.pi * 0.0       # local -Y (the gate side) points out along u
    fort = sk.make_hill_fort("Fort", coll_all, w=16.0, d=12.0, wall_h=2.7, flag=None, seed=3)
    fort.scale = (FS, FS, FS)
    fort.location = (c.x + u.x * 4.0, c.y + u.y * 4.0, fz)
    fort.rotation_euler = (0, 0, rz)
    out["fort"] = fort
    hw_, hd_ = 8.0, 6.0
    cols = {"green": ("flag_green", coll_green), "red": ("flag_red", coll_red)}
    flags = []
    for tag, (mname, cl) in cols.items():
        specs = [((-hw_, -hd_), 5.35 + 0.0, 1.7, 1.15, 0.5, "pennant"), ((hw_, -hd_), 5.35, 1.7, 1.15, 0.5, "pennant"),
                 ((hw_, hd_), 5.35, 1.7, 1.15, 0.5, "pennant"), ((-hw_, hd_), 5.35, 1.7, 1.15, 0.5, "pennant"),
                 ((0.0, hd_ * 0.4), 0.2, 7.0, 2.0, 1.1, "rect")]
        for i, ((fx, fy), z0f, ph, w, h, style) in enumerate(specs):
            fo = make_flag_object(f"Flag_{tag}{i}", cl, ph - (0.0 if style == "rect" else 0.0), w, h, mname, style, seed=i + 5,
                                  pole_r=0.07 if style == "rect" else 0.03)
            fo.parent = fort
            fo.location = (fx, fy, z0f - (0.1 if style == "pennant" else 0.0))
            flags.append(fo)
    for fo in flags:
        wave_flag(fo, rng, 1, tm.f1)
    out["flags"] = flags
    # ---- soldiers: standing guards on the towers at dawn
    guards = []
    tower_z = 0.2 + 3.2 + 0.07
    for i, (fx, fy) in enumerate(((-hw_, -hd_), (hw_, -hd_), (hw_, hd_), (-hw_, hd_))):
        g = kit.make_figure(f"Guard{i}", coll_dawn_flags, "ahom", seed=70 + i, pose="stand_as" if i % 2 else "point_as", armed=True)
        g.parent = fort
        g.location = (fx * 0.97, fy * 0.97, tower_z)
        g.scale = (1.0, 1.0, 1.0)
        g.rotation_euler = (0, 0, math.pi * (0.0 if fy < 0 else 1.0) + rng.uniform(-0.4, 0.4))
        guards.append(g)
    out["guards"] = guards
    # ---- ladders, climbers, ledge soldiers (night group)
    torch_src = sk.make_torch("TorchSrc", coll_night, lit=True, h=0.9)
    hw.hide_tree(torch_src)
    bpy.data.materials["torch_flame"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5.0
    lights = []
    figs = []
    lad_specs = [(0, -32.0), (0, 30.0), (1, -12.0), (1, 46.0), (2, -30.0), (2, 22.0), (2, 70.0)]
    tier_geo = [(66.5, 80.0), (91.5, 106.0), (117.5, 133.0)]
    ladders = []
    for i, (t, s) in enumerate(lad_specs):
        r_top, r_foot = tier_geo[t]
        top = lf(r_top, s)
        top.z = nw.height(top.x, top.y) + 0.0
        # the upper surface behind the rim is the previous ledge (or the plateau)
        ur = r_top - 4.0
        top = lf(r_top - 1.0, s)
        top.z = lf(ur, s).z + 1.5
        foot = lf(r_foot, s)
        lad, zdir = ladder_between(f"Ladder{i}", coll_night, foot, top)
        ladders.append(lad)
        yaw = math.atan2(-face_dir(r_foot, s).x, face_dir(r_foot, s).y)
        lean = math.atan2(math.hypot(zdir.x, zdir.y), zdir.z)
        poses = ("climb_a", "climb_c", "climb_b", "climb_c")
        for j, kk in enumerate((0.20, 0.52)):
            pose = poses[(i + j) % 4]
            f = kit.make_figure(f"Climber{i}_{j}", coll_night, "ahom", seed=80 + 2 * i + j, pose=pose, armed=False)
            p = foot + zdir * (kk * (top - foot).length + 1.6) + face_dir(r_foot, s) * (-0.7 * FS * 0.0)
            back = -face_dir(r_foot, s) * 0.0
            f.location = p - Vector((0, 0, 0.0)) + (-face_dir(r_foot, s)) * 0.55 * FS * 0.35
            f.scale = (FS, FS, FS)
            f.rotation_euler = (-lean * 0.9, 0, yaw)
            figs.append((f, pose))
    out["ladders"] = ladders
    ledge_specs = [(138.0, -60.0, "torch_up", True), (142.0, -20.0, "stand_as", False), (136.0, 10.0, "torch_fwd", True),
                   (146.0, 40.0, "point_as", False), (140.0, 75.0, "torch_up", True), (150.0, -95.0, "stand_as", False),
                   (110.0, -45.0, "torch_up", True), (112.0, -8.0, "stand_as", False), (108.0, 24.0, "torch_fwd", True),
                   (111.0, 62.0, "stand_as", False), (84.0, -52.0, "torch_up", True), (86.0, -8.0, "stand_as", False),
                   (82.0, 20.0, "torch_up", True), (84.0, 52.0, "point_as", False)]
    for i, (r, s, pose, torch) in enumerate(ledge_specs):
        p = lf(r, s)
        fd = face_dir(r, s)
        yaw = math.atan2(-fd.x, fd.y) + rng.uniform(-0.35, 0.35)
        f = kit.make_figure(f"Ledger{i}", coll_night, "ahom", seed=110 + i, pose=pose, armed=pose != "point_as")
        f.location = p
        f.scale = (FS, FS, FS)
        f.rotation_euler = (0, 0, yaw)
        figs.append((f, pose))
    for f, pose in figs:
        if pose in ("climb_a", "torch_up", "torch_fwd") or (pose == "climb_b"):
            pass
    # torches: every figure whose pose holds the right arm high
    for f, pose in figs:
        if pose in ("climb_a", "climb_b", "torch_up", "torch_fwd", "climb_c"):
            if pose == "climb_c" and rng.random() < 0.5:
                continue
            add_torch_to(f, pose, torch_src, coll_night, rng, lights, tm.f1)
    for f, pose in figs:
        kit.animate_idle(f, rng, 1, tm.f1, amount=0.02)
    flicker_lights(lights, rng, 1, tm.f1)
    out["figs"] = figs
    out["lights"] = lights
    # a few small Ahom dugouts on the water far below are skipped: the camera never sees the river foot in these shots
    return out


# ============================================================ dawn mist (S12b)
def build_mist(coll, rng, tm_end):
    """Dawn mist: a bounded volume slab lying on the river and lowlands west of the narrows (like the rain curtain)."""
    m = bpy.data.materials.new("DawnMist")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*kit.srgb_to_linear((0.92, 0.84, 0.88)), 1)
    vol.inputs["Density"].default_value = 0.0035
    vol.inputs["Anisotropy"].default_value = 0.3
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    mb = MB()
    mb.box(T(-2900.0, 0.0, 30.0) @ S(5600.0, 3200.0, 90.0), "cloud_wisp")
    ob = mb.obj("DawnMist", coll)
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return [ob]


# ============================================================ the rampart (S16b)
WALL_ND = 40                               # sub-sections for the wall mesh
WALL_H = 16.0
WALL_BASE_W = 52.0
WALL_TOP_W = 30.0
WORK_K = 6.0                               # worker scale


def wall_points(n):
    """Centre line of the rampart: from the east (hillside A) to the west (hillside B), 170 m south of the bank."""
    xa, xb = -1010.0, -1262.0
    pts = []
    for i in range(n + 1):
        x = xa + (xb - xa) * i / n
        y = bank_y(x) - 175.0 + 6.0 * math.sin(x / 70.0)
        pts.append((x, y))
    return pts


def wall_at(x):          # same centre line as wall_points
    """(x, y, unit normal toward the river) of the wall centre line at x."""
    y = bank_y(x) - 175.0 + 6.0 * math.sin(x / 70.0)
    x2 = x - 10.0
    y2 = bank_y(x2) - 175.0 + 6.0 * math.sin(x2 / 70.0)
    tg = Vector((x2 - x, y2 - y, 0.0)).normalized()
    nm = Vector((-tg.y, tg.x, 0.0))
    if nm.y < 0:
        nm = -nm
    return x, y, nm


def yaw_facing(fx, fy):
    """rotation_z that makes a figure (front = +Y) face the horizontal direction (fx, fy)."""
    return math.atan2(-fx, fy)


def wall_ground(x, y):
    return nw.height(x, y)


def build_wall_segments(coll, nseg, rng):
    """The rampart as `nseg` mesh objects with a 'Low' shape key (low heap, stakes sunk) that blends to the full wall.
    Returns [(object, (x_mid, y_mid))] and per-section data for workers: sec[i] = (x, y, normal, crest_z_full, crest_z_low)."""
    n = WALL_ND
    pts = wall_points(n)
    secs = []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n, i + 1)]
        tg = Vector((b[0] - a[0], b[1] - a[1], 0.0)).normalized()
        nm = Vector((-tg.y, tg.x, 0.0))                      # +normal toward the river side (north)
        if nm.y < 0:
            nm = -nm
        e = max(0.3, min(1.0, min(i, n - i) * (252.0 / n) / 28.0))          # the ends sink into the ground
        g_s = wall_ground(x - nm.x * WALL_TOP_W / 2, y - nm.y * WALL_TOP_W / 2)
        g_n = wall_ground(x + nm.x * WALL_TOP_W / 2, y + nm.y * WALL_TOP_W / 2)
        g_c = wall_ground(x, y)
        zc = max(g_s, g_n, g_c) + WALL_H * e
        secs.append(dict(x=x, y=y, tg=tg, nm=nm, zfull=zc, zlow=max(g_s, g_n, g_c) + 1.4, gc=g_c))
    per = n // nseg
    objs = []
    for si in range(nseg):
        i0, i1 = si * per, (si + 1) * per
        bm = bmesh.new()
        full, low = [], []             # per-vertex coordinates for both shape keys (same vertex order)
        mats = ["earth", "rampart_top", "earth_dk", "palisade", "palisade_dk"]
        rings = []
        for i in range(i0, i1 + 1):
            sd = secs[i]
            x, y, nm = sd["x"], sd["y"], sd["nm"]
            q = [-WALL_BASE_W / 2, -WALL_TOP_W / 2, WALL_TOP_W / 2, WALL_BASE_W / 2]
            ring = []
            for k, qq in enumerate(q):
                px, py = x + nm.x * qq, y + nm.y * qq
                gz = wall_ground(px, py)
                if k in (0, 3):
                    zf = zl = gz - 2.5
                else:
                    zf, zl = sd["zfull"] + rng.uniform(-0.4, 0.4), sd["zlow"]
                v = bm.verts.new((px, py, zf))
                full.append((px, py, zf))
                low.append((px, py, zl))
                ring.append(v)
            rings.append(ring)
        for a_, b_ in zip(rings, rings[1:]):
            for k in range(3):
                f = bm.faces.new((a_[k], a_[k + 1], b_[k + 1], b_[k]))
                f.material_index = (0 if k == 0 else 1 if k == 1 else 2)
        # end caps
        for ring in (rings[0], rings[-1]):
            f = bm.faces.new((ring[0], ring[1], ring[2], ring[3]))
            f.material_index = 0
        # palisade stakes along the river-side crest edge
        step = 2.1
        for i in range(i0, i1):
            sd0, sd1 = secs[i], secs[i + 1]
            ln = math.hypot(sd1["x"] - sd0["x"], sd1["y"] - sd0["y"])
            m = max(1, int(ln / step))
            for j in range(m):
                t = j / m
                x = sd0["x"] + (sd1["x"] - sd0["x"]) * t
                y = sd0["y"] + (sd1["y"] - sd0["y"]) * t
                nm = sd0["nm"]
                px, py = x + nm.x * (WALL_TOP_W / 2 - 1.5), y + nm.y * (WALL_TOP_W / 2 - 1.5)
                zb_f = sd0["zfull"] + (sd1["zfull"] - sd0["zfull"]) * t - 1.0
                zb_l = sd0["zlow"] + (sd1["zlow"] - sd0["zlow"]) * t - 1.0
                hh = rng.uniform(9.0, 11.0)
                rr = 0.55
                tip = 2.4
                sides = 4
                base_vs = []
                top_vs = []
                for kq in range(sides):
                    ang = TAU * kq / sides + math.pi / 4
                    base_vs.append(bm.verts.new((px + rr * math.cos(ang), py + rr * math.sin(ang), zb_f)))
                    full.append((px + rr * math.cos(ang), py + rr * math.sin(ang), zb_f))
                    low.append((px + rr * math.cos(ang), py + rr * math.sin(ang), zb_l))
                for kq in range(sides):
                    ang = TAU * kq / sides + math.pi / 4
                    top_vs.append(bm.verts.new((px + rr * 0.9 * math.cos(ang), py + rr * 0.9 * math.sin(ang), zb_f + hh)))
                    full.append((px + rr * 0.9 * math.cos(ang), py + rr * 0.9 * math.sin(ang), zb_f + hh))
                    low.append((px + rr * 0.9 * math.cos(ang), py + rr * 0.9 * math.sin(ang), zb_l))
                tipv = bm.verts.new((px, py, zb_f + hh + tip))
                full.append((px, py, zb_f + hh + tip))
                low.append((px, py, zb_l))
                mi_ = 3 if rng.random() > 0.3 else 4
                for kq in range(sides):
                    k2 = (kq + 1) % sides
                    f = bm.faces.new((base_vs[kq], base_vs[k2], top_vs[k2], top_vs[kq]))
                    f.material_index = mi_
                    f = bm.faces.new((top_vs[kq], top_vs[k2], tipv))
                    f.material_index = mi_
        bm.normal_update()
        me = bpy.data.meshes.new(f"WallSeg{si}")
        bm.to_mesh(me)
        bm.free()
        for m_ in mats:
            me.materials.append(kit.mat(m_))
        for p in me.polygons:
            p.use_smooth = False
        ob = bpy.data.objects.new(f"WallSeg{si}", me)
        coll.objects.link(ob)
        ob.shape_key_add(name="Basis", from_mix=False)
        kb = ob.shape_key_add(name="Low", from_mix=False)
        for vi, co in enumerate(low):
            kb.data[vi].co = co
        kb.value = 1.0
        for vi, co in enumerate(full):
            me.vertices[vi].co = co
            ob.data.shape_keys.key_blocks["Basis"].data[vi].co = co
        objs.append((ob, kb, i0, i1))
    return objs, secs


def grow_wall(objs, f_start, f_end, rng, stagger=0.55, dur_frac=0.5):
    """Key each segment's Low value 1 -> 0, staggered from the east end to the west end between f_start and f_end."""
    n = len(objs)
    span = f_end - f_start
    dur = span * dur_frac
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    tim = []
    try:
        for i, (ob, kb, i0, i1) in enumerate(objs):
            a = f_start + (span - dur) * (i / max(1, n - 1)) * stagger + rng.uniform(0, 4)
            b = a + dur
            kb.value = 1.0
            kb.keyframe_insert("value", frame=1)
            kb.keyframe_insert("value", frame=int(a))
            kb.value = 0.0
            kb.keyframe_insert("value", frame=int(b))
            tim.append((a, b))
    finally:
        prefs.keyframe_new_interpolation_type = old
    return tim


def make_worker_sources(coll):
    out = {}
    for tool in ("hoe", "basket", "rest", "stand"):
        out[tool] = [sk.make_worker(f"LibWorker_{tool}{i}", coll, tool=tool, seed=10 * i + 3) for i in range(4)]
        for ob in out[tool]:
            kit.hide_source(ob)
    return out


def build_s16(coll, info, tm, rng, tim_wall_fn):
    """Rampart, workers, earth heaps, boats on the river. tm: f0, f1 (S16), f_b (start of S16b), f_grow0."""
    out = {}
    wsrc = make_worker_sources(coll)
    objs, secs = build_wall_segments(coll, 10, rng)
    out["wall"] = objs
    tim = grow_wall(objs, tm.f_grow0, tm.f1 - 8, rng)
    out["wall_times"] = tim

    def growth_at(i_sec, f):
        """Wall growth fraction (0 low .. 1 full) at section index and frame, from the segment timings."""
        si = min(len(objs) - 1, i_sec * len(objs) // (WALL_ND + 1))
        a, b = tim[si]
        return max(0.0, min(1.0, (f - a) / max(1.0, b - a)))

    workers = []
    n = 0

    def place(tool, x, y, z, yaw, scale=WORK_K):
        nonlocal n
        src = wsrc[tool][n % 4]
        ob = kit.instance(src, f"Worker{n}", coll, (x, y, z), rot_z=yaw, scale=scale)
        n += 1
        return ob

    # ---- diggers on the inland (south) slope and in a ditch
    for k in range(28):
        i = rng.randint(2, 28)
        sd = secs[i]
        q = -WALL_BASE_W / 2 - rng.uniform(5, 26)
        x, y = sd["x"] + sd["nm"].x * q, sd["y"] + sd["nm"].y * q
        z = wall_ground(x, y)
        yaw = yaw_facing(sd["nm"].x, sd["nm"].y) + rng.uniform(-0.5, 0.5)       # face the wall
        ob = place("hoe", x, y, z, yaw)
        base = ob.rotation_euler.copy()
        f = rng.randint(0, 20)
        per = rng.randint(22, 32)
        up = False
        while f <= tm.f1:
            ob.rotation_euler = (base.x + (0.0 if up else 0.28), base.y, base.z)
            ob.keyframe_insert("rotation_euler", frame=max(1, f))
            up = not up
            f += per // 2
        workers.append(ob)
    # ---- carriers: earth baskets from the pits to the wall foot (and back), walking the ground
    for k in range(20):
        i = rng.randint(3, 28)
        sd = secs[i]
        q0 = -WALL_BASE_W / 2 - rng.uniform(32, 52)
        q1 = -WALL_BASE_W / 2 + 2.0 + rng.uniform(0, 3)
        ob = place("basket", sd["x"], sd["y"], 0.0, 0.0)
        half = rng.randint(60, 90)
        prefs = bpy.context.preferences.edit
        old = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "LINEAR"
        try:
            f = 1
            forward = rng.random() < 0.5                       # True: this key is the arrival at the wall foot
            yaw_in = yaw_facing(sd["nm"].x, sd["nm"].y)
            yaw_out = yaw_facing(-sd["nm"].x, -sd["nm"].y)
            while f <= tm.f1 + 2 * half:
                qq = q1 if forward else q0
                qx, qy = sd["x"] + sd["nm"].x * qq, sd["y"] + sd["nm"].y * qq
                ob.location = (qx, qy, wall_ground(qx, qy))
                ob.keyframe_insert("location", frame=f)
                ob.rotation_euler = (0, 0, yaw_in if forward else yaw_out)      # the trip just made
                ob.keyframe_insert("rotation_euler", frame=f)
                ob.rotation_euler = (0, 0, yaw_out if forward else yaw_in)      # the next trip
                ob.keyframe_insert("rotation_euler", frame=f + 2)
                forward = not forward
                f += half
        finally:
            prefs.keyframe_new_interpolation_type = old
        workers.append(ob)
    # ---- crest workers: ride up with the growing wall
    for k in range(28):
        i = rng.randint(2, 28)
        sd = secs[i]
        q = rng.uniform(-WALL_TOP_W / 2 + 2.5, WALL_TOP_W / 2 - 5.0)
        x, y = sd["x"] + sd["nm"].x * q, sd["y"] + sd["nm"].y * q
        tool = ("hoe", "stand", "rest", "basket")[k % 4]
        yaw = rng.uniform(0, TAU)
        ob = place(tool, x, y, sd["zlow"], yaw)
        prefs = bpy.context.preferences.edit
        old = prefs.keyframe_new_interpolation_type
        prefs.keyframe_new_interpolation_type = "LINEAR"
        try:
            for fr in (1, int(tim[min(len(tim) - 1, i * len(tim) // (WALL_ND + 1))][0]), int(tim[min(len(tim) - 1, i * len(tim) // (WALL_ND + 1))][1])):
                g = growth_at(i, fr)
                ob.location = (x, y, sd["zlow"] + (sd["zfull"] - sd["zlow"]) * g)
                ob.keyframe_insert("location", frame=fr)
            ob.location = (x, y, sd["zfull"])
            ob.keyframe_insert("location", frame=tm.f1 + 40)
        finally:
            prefs.keyframe_new_interpolation_type = old
        if tool == "hoe":
            base = ob.rotation_euler.copy()
            f = rng.randint(0, 20)
            up = False
            per = rng.randint(24, 34)
            while f <= tm.f1:
                ob.rotation_euler = (base.x + (0.0 if up else 0.28), base.y, base.z)
                ob.keyframe_insert("rotation_euler", frame=max(1, f))
                up = not up
                f += per // 2
        else:
            kit.animate_idle(ob, rng, 1, tm.f1, amount=0.03)
        workers.append(ob)
    # ---- resting workers on the ground beside the wall
    for k in range(12):
        i = rng.randint(2, 28)
        sd = secs[i]
        q = -WALL_BASE_W / 2 - rng.uniform(8, 20)
        x, y = sd["x"] + sd["nm"].x * q + rng.uniform(-6, 6), sd["y"] + sd["nm"].y * q
        ob = place("rest" if k % 2 else "stand", x, y, wall_ground(x, y), rng.uniform(0, TAU))
        kit.animate_idle(ob, rng, 1, tm.f1, amount=0.03)
        workers.append(ob)
    out["workers"] = workers
    # ---- earth heaps beside the pits
    heaps = []
    for k in range(26):
        i = rng.randint(1, WALL_ND - 1)
        sd = secs[i]
        q = -WALL_BASE_W / 2 - rng.uniform(4, 40)
        x, y = sd["x"] + sd["nm"].x * q, sd["y"] + sd["nm"].y * q
        mb = MB()
        mb.ico(S(rng.uniform(2.5, 5.0), rng.uniform(2.5, 4.5), rng.uniform(1.2, 2.2)) @ Rz(rng.uniform(0, 3)), "earth", r=1.0, sub=1,
               jitter=0.2, rng=rng)
        ob = mb.obj(f"Heap{k}", coll)
        ob.location = (x, y, wall_ground(x, y) + 0.2)
        heaps.append(ob)
    out["heaps"] = heaps
    return out


# ============================================================ boats (S17, S16b background)
def make_boat_sources(coll, tag="N"):
    a_src = [sk.make_ahom_boat(f"{tag}AhomSrc{i}", coll, length=9.0, seed=i + 2) for i in (1, 2, 3)]
    m_src = [sk.make_mughal_boat(f"{tag}MughalSrc{i}", coll, length=32.0, guns=16, seed=i) for i in (1, 2, 3)]
    for b, _ in a_src + m_src:
        hw.hide_tree(b)
    return a_src, m_src


def place_boat(src, tag, i, coll, scale, samples, rng, bob=0.35, roll=0.02, period=(56, 70), swing=0.22, lift=0.07, end=1000):
    s_boat, s_oars = src
    root, amap = hw.clone_tree(s_boat, f"{tag}{i}", coll)
    root.scale = (scale, scale, scale)
    oars = [(amap[o], sx) for o, sx in s_oars]
    hw.key_boat_path(root, samples, rng, bob=bob, roll=roll)
    hw.row_oars(oars, 1, end, period=rng.randint(*period), rng=rng, swing=swing, lift=lift, calm=1.0)
    return root


def build_s17(coll, info, tm, rng):
    """Mughal fleet massed in the narrows (S17a), the hero boat + darting Ahom boats (S17b).
    tm: f0, f1 (S17), f_b (start of S17b), f_guns (the words 'sixteen cannon'), f_fast (the words 'small and fast'),
    hero = (x at the beat start, lane offset, speed)."""
    a_src, m_src = make_boat_sources(coll)
    out = {}
    KM = 5.0
    hx0, hlane, hv = tm.hero
    fleet = []
    vM = hv                                                 # m/s upstream
    ranks = 5
    lanes = [-215.0, -72.0, 72.0, 215.0]
    k = 0
    end = tm.f1
    for r in range(ranks):
        for li, lane in enumerate(lanes):
            if (r + li) % 2 == 1 and r > 0 and r < ranks - 1 and not (r == 0 and li == 1):
                continue
            hero = (r == 0 and li == 1)
            x0 = hx0 if hero else 260.0 - r * 205.0 + (60.0 if li % 2 else 0.0) + rng.uniform(-18, 18)
            samples = []
            for f in range(tm.f0, end + 14, 12):
                t = (f - tm.f0) / FPS
                x = x0 + vM * t
                wscale = nw.river_w(x) / 350.0
                y = nw.river_cy(x) + lane * min(1.0, wscale) * 0.92 + (0.0 if hero else 5.0 * math.sin(t * 0.3 + k))
                hd = math.atan(hw.cy_slope(x)) + (0.0 if hero else rng.uniform(-0.04, 0.04))
                samples.append((f, x, y, hd))
            root = place_boat(m_src[k % 3], "Mu", k, coll, KM, samples, rng, bob=0.5, roll=0.012, end=end)
            keep = hero or (r >= 2 and li == 1)
            fleet.append((root, samples, lane, r, keep))
            k += 1
    out["fleet"] = fleet
    # Ahom boats: idle on the far (north) side, then dart upstream on "small and fast"
    ahom = []
    KA = 9.0
    t_b = (tm.f_b - tm.f0) / FPS
    t_f = (tm.f_fast - tm.f0) / FPS
    for i in range(6):
        xs = hx0 + hv * t_b + 190.0 + 58.0 * i
        lane_y_off = 10.0 + (i % 2) * 30.0
        samples = []
        for f in range(tm.f0, end + 14, 6):
            t = (f - tm.f0) / FPS
            if t < t_f:
                x = xs + 3.0 * (t - t_b)
                dv = 0.0
                hd = 0.04 * math.sin(f / 20.0 + i)
            else:
                tt = t - t_f
                x = xs + 3.0 * (t_f - t_b) + 3.0 * tt + 15.0 * min(tt, 1.0) ** 2 + 30.0 * max(0.0, tt - 1.0)
                dv = -14.0 * min(1.0, tt / 3.0) * (1 if i % 2 == 0 else 0.5)
                hd = -0.18 if i % 2 == 0 else -0.08
            samples.append((f, x, nw.river_cy(x) + lane_y_off + dv, hd))
        root = place_boat(a_src[i % 3], "Ah", i, coll, KA, samples, rng, bob=0.25, roll=0.03, period=(24, 30), swing=0.5, lift=0.16, end=end)
        ahom.append((root, samples))
    out["ahom"] = ahom
    return out
