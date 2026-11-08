"""v2 court sets: Garhgaon (S08) and the Ahom palace hall (S10, S11), built in the competitor grammar.

Differences from v1 (garhgaon_world.py / court_world.py): simple surroundings (tree clumps, flat parade ground, few
shapes), the army is a real crowd in the yard, the king's party carries a RED umbrella, rain is bright and readable, the
people are staged per shot (cuts, not one continuous move). Characters come from saraighat_kit only.

  build_garhgaon(coll, rig_c, F, end) -> info     Garhgaon at the world origin (yard, gate, palace, road, rain camp)
  build_hall(coll, rig_c, Fh, end) -> info        the hall at x = HX (v1 shell reused through court_world)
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
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import saraighat_kit as sk                      # noqa: E402
import colachel_kit as kit                      # noqa: E402
import assam_flora as fl                        # noqa: E402
import garhgaon_world as gw                     # noqa: E402
import court_world as cwd                       # noqa: E402
import crowd                                    # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz   # noqa: E402

TAU = math.tau
HX = cwd.HX

# ------------------------------------------------------------------ palette additions
PAL = {
    "yard":       (0.86, 0.73, 0.52),            # the parade ground: pale sandy earth, so green coats stand out
    "yard_dk":    (0.80, 0.66, 0.45),
    "yard_lt":    (0.91, 0.79, 0.58),
    "yard_edge":  (0.66, 0.60, 0.34),
    "flag_red":   (0.80, 0.14, 0.11),
}
for _k, _v in PAL.items():
    kit.PALETTE.setdefault(_k, _v)

# ------------------------------------------------------------------ the Garhgaon terrain with a flat parade ground
YARD = (-26.0, 64.0, -52.0, -12.5)               # x0, x1, y0, y1 of the flat yard in front of the gate
_orig_base = gw.base_height


def _yard_mask(x, y):
    d = gw._rect_dist(x, y, YARD)
    return 1.0 - gw._ss(0.0, 9.0, d)


def _base_flat(x, y):
    m = _yard_mask(x, y)
    return _orig_base(x, y) * (1.0 - m) + 0.0 * m


gw.base_height = _base_flat                      # gw.height() (palace, fence, walkers, terrain) now sees the yard
height = gw.height


def make_terrain(coll, seed=3):
    """gw.make_terrain with the yard painted in warm earth with soft patches (a bigger step in colour than the grass)."""
    ob = gw.make_terrain(coll, seed)
    me = ob.data
    names = [m.name for m in me.materials]
    for extra in ("yard", "yard_dk", "yard_lt", "yard_edge"):
        if extra not in names:
            me.materials.append(kit.mat(extra))
            names.append(extra)
    for p in me.polygons:
        x, y, z = p.center
        if gw._rect_dist(x, y, gw.PLINTH_LO) < 1.7:
            continue
        if gw.road_dist(x, y) < 0.4 * gw._n(x, y, 2.5, 4.2):
            continue
        d = gw._rect_dist(x, y, YARD)
        if d < 4.0:
            k = gw._n(x, y, 7.0, 5.5)
            nm = "yard_lt" if k > 0.28 else ("yard_dk" if k < -0.22 else "yard")
            if d > 1.5:
                nm = "yard_edge"
            p.material_index = names.index(nm)
    return ob


# ------------------------------------------------------------------ small helpers
def clump(coll, rng, src, centre, n, radius, scale=(0.4, 0.6), prefix="Clump", z_off=-0.2):
    pts = []
    cx, cy = centre
    for _ in range(n):
        a, r = rng.uniform(0, TAU), radius * math.sqrt(rng.random())
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        pts.append((x, y, height(x, y) + z_off, rng.uniform(0, TAU), rng.uniform(*scale)))
    return fl.scatter_instances(coll, src, pts, prefix)


def red_umbrella(name, coll, h=2.45, r=0.88):
    """The royal umbrella in red (kit colour="red"; older kits: the white parasol with its materials swapped)."""
    try:
        return sk.make_royal_umbrella(name, coll, h=h, r=r, colour="red")
    except TypeError:
        pass
    u = sk.make_royal_umbrella(name, coll, h=h, r=r)
    for i, m in enumerate(u.data.materials):
        if m is None:
            continue
        if m.name == "ahom_white":
            u.data.materials[i] = kit.mat("flag_red")
        elif m.name == "ahom_red":
            u.data.materials[i] = kit.mat("gold")
    return u


def key_const(ob, data_path, frame, value, index=-1):
    setattr(ob, data_path, value)
    ob.keyframe_insert(data_path, frame=frame, index=index)


# ================================================================== GARHGAON
def build_garhgaon(coll_root, rig_c, F, end, rng_seed=11):
    """F keys used: army_walk0 (frame the marching column starts), party0 (king's party starts), rain0 (rain starts)."""
    rng = random.Random(rng_seed)
    fl.register_palette()
    sk.register_court_palette()
    c_terr = kit.new_collection("GH_Terrain", coll_root)
    c_flora = kit.new_collection("GH_Flora", coll_root)
    c_town = kit.new_collection("GH_Town", coll_root)
    c_army = kit.new_collection("GH_Army", coll_root)
    c_lib = kit.new_collection("GH_Lib", coll_root)
    c_sky = kit.new_collection("GH_Sky", coll_root)
    info = {}
    info["terrain"] = make_terrain(c_terr)

    lib = fl.build_library(c_lib, nvar=4)
    src_fence_pal = sk.make_palisade_fence("Lib_Palisade", c_lib, length=5.0, h=2.5, pointed=True, seed=2)
    src_fence_pic = sk.make_palisade_fence("Lib_Picket", c_lib, length=5.0, h=1.25, pointed=False, seed=3)
    src_bush = [sk.make_round_bush(f"Lib_Bush{i}", c_lib, seed=i, size=1.0) for i in range(4)]
    for ob in (src_fence_pal, src_fence_pic, *src_bush):
        kit.hide_source(ob)

    # ---- the palace on its plinth, a picket fence round the top, the stair
    palace = sk.make_ahom_palace("Palace", c_town, w=14.0, d=7.0, seed=1)
    palace.location = (gw.PALACE_AT[0], gw.PALACE_AT[1], gw.PLINTH_Z)
    palace.rotation_euler.z = math.pi
    palace.scale = (1.35, 1.35, 1.35)
    px0, px1, py0, py1 = -15.2, 9.6, -1.4, 19.5
    for name, p0, p1 in (("FenceFrontL", (px0, py0), (0.2, py0)), ("FenceFrontR", (4.8, py0), (px1, py0)),
                         ("FenceRight", (px1, py0), (px1, py1)), ("FenceBack", (px1, py1), (px0, py1)),
                         ("FenceLeft", (px0, py1), (px0, py0))):
        gw._fence_segments(c_town, src_fence_pic, p0, p1, name, lift=0.0)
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

    # ---- the palisade with its gate (the troops mass in front of it)
    gx, gy = gw.GATE_AT
    gate = sk.make_gatehouse("Gate", c_town, w=3.2, deck_z=4.8)
    gate.location = (gx, gy, height(gx, gy) - 0.05)
    gate.rotation_euler.z = math.pi
    gw._fence_segments(c_town, src_fence_pal, (-12.0, gy), (gx - 3.6, gy), "PalL")
    gw._fence_segments(c_town, src_fence_pal, (gx + 3.6, gy), (gx + 11.0, gy), "PalR")
    gw._fence_segments(c_town, src_fence_pal, (-12.0, gy), (-12.0, gy + 8.5), "PalLBack")
    banner_g = sk.make_banner_pole("Lib_BannerG", c_lib, colour="flag_green", h=5.4, seed=0)
    kit.hide_source(banner_g)
    banners = []

    def banner(x, y, rot, scale=1.0, nm="Banner"):
        b = kit.instance(banner_g, f"{nm}{len(banners)}", c_army, (x, y, height(x, y)), rot_z=rot, scale=scale)
        gw._flutter(b, rng, 1, end, 0.07)
        banners.append(b)
        return b
    banner(gx - 5.0, gy - 1.2, math.pi + 0.1)
    banner(gx + 5.2, gy - 1.2, math.pi - 0.1)

    # ---- trees in clumps (never a forest), only where the shots need them
    for ctr, n, rad in (((-30, -2), 9, 6), ((-26, 18), 8, 6), ((-36, 34), 10, 8), ((26, 9), 7, 5), ((38, 26), 9, 7),
                        ((20, 30), 8, 6), ((-8, 36), 8, 6), ((60, 18), 9, 8), ((52, -4), 8, 6), ((-44, -18), 9, 7),
                        ((70, 40), 10, 8), ((82, 52), 9, 7), ((48, 44), 8, 6)):
        clump(c_flora, rng, lib.tree, ctr, n, rad, (0.40, 0.58), "Tree")
    clump(c_flora, rng, lib.areca, (28, 14), 5, 4, (0.35, 0.5), "Palm")
    clump(c_flora, rng, lib.areca, (-24, 8), 5, 4, (0.35, 0.5), "Palm")
    clump(c_flora, rng, lib.bamboo, (-21, 22), 4, 3, (0.4, 0.5), "Bamboo")
    # roadside clumps for the king's walk: two on each side so the road reads as a forest road
    for i, (x, y) in enumerate(gw.ROAD[6:12]):
        for side in (-1, 1):
            nx, ny = (-1, 1) if side < 0 else (1, -1)
            ox, oy = x + side * 7.5 * 0.7, y - side * 7.5 * 0.7
            clump(c_flora, rng, lib.tree, (ox, oy), 3, 3.5, (0.36, 0.5), f"RoadTree{i}_{side}")
    pts_b = []
    for i in range(36):
        x, y = rng.uniform(-30, 90), rng.uniform(-8, 60)
        if gw.road_dist(x, y) < 3.0 or gw._rect_dist(x, y, gw.PLINTH_LO) < 3.0:
            continue
        pts_b.append((x, y, height(x, y) - 0.1, rng.uniform(0, TAU), rng.uniform(1.2, 2.2)))
    fl.scatter_instances(c_flora, src_bush, pts_b, "Bush")

    # ---- THE ARMY (H shot): blocks of green Mughal soldiers (crowd.formation) massed in the yard in front of the gate
    blocks = [(-17.0, -26.0, 7, 9), (-4.5, -26.0, 7, 9), (8.0, -26.0, 7, 9), (-17.0, -40.0, 7, 9), (-4.5, -40.0, 7, 9),
              (8.0, -40.0, 7, 9), (-10.5, -17.5, 3, 6), (8.2, -17.5, 3, 6)]
    n_sold = 0
    for bi, (bx, by, rows, cols) in enumerate(blocks):
        frm = crowd.formation(c_army, "mughal", rows=rows, cols=cols, spacing=(1.4, 1.45), origin=(bx, by + rows * 0.7, height(bx, by)),
                              heading=math.pi, jitter=0.1, seed=bi, action="idle", scale=1.05, banners=0.06, name=f"Block{bi}")
        n_sold += rows * cols
        if rows >= 7:
            banner(bx - (cols - 1) / 2 * 1.25 - 0.9, by + 1.4, math.pi + rng.uniform(-0.1, 0.1))
    info["n_soldiers"] = n_sold
    # a column marching in from the east along the front edge of the yard
    mcol = crowd.formation(c_army, "mughal", rows=3, cols=10, spacing=(1.4, 1.45), origin=(46.0, -21.0, 0.0), heading=-math.pi / 2,
                           jitter=0.1, seed=99, action="march", scale=1.05, banners=0.05, name="MarchColumn")
    crowd.move_formation(mcol, [(46.0, -21.0), (12.0, -21.0)], 1, F["h_end"], dust=False)
    info["march"] = [mcol]
    # a Mughal officer on a horse in front of each of the two centre blocks
    horses = []
    for i, (hx, hy) in enumerate(((-4.5, -20.5), (8.0, -20.5), (-17.0, -20.5))):
        coat = ("horse_brown", "horse_white", "horse_brown")[i]
        try:
            hm = sk.make_mughal_horseman(f"Lib_Officer{i}", c_lib, coat=coat, seed=i)
        except Exception as e:                                                  # noqa: BLE001
            print("horseman failed", e)
            hm = sk.make_mounted(f"Lib_Officer{i}", c_lib, rider="mughal", coat=coat, seed=i, armed=True)
        kit.hide_source(hm)
        h = kit.instance(hm, f"Officer{i}", c_army, (hx, hy, height(hx, hy)), rot_z=math.pi + 0.1 * (i - 1))
        kit.animate_idle(h, rng, 1, end, amount=0.02)
        horses.append(h)
    info["officers"] = horses
    # soldiers on the gate deck
    deck = []
    for i, dx in enumerate((-0.9, 1.0)):
        ob = kit.make_figure(f"Deck{i}", c_army, "mughal", seed=90 + i, pose="stand_as")
        ob.location = (gx + dx, gy + 0.1, height(gx, gy) - 0.05 + 4.85)
        ob.rotation_euler.z = math.pi + 0.1
        kit.animate_idle(ob, rng, 1, end, amount=0.02)
        deck.append(ob)

    # ---- the king's party on the forest road (G shot): the king under a red umbrella, bearer, guards, attendants
    path = [(26.0, -8.5), (33, -3), (38, 8), (46, 20), (58, 31), (74, 40), (94, 50), (118, 66)]
    info["road_path"] = path
    party = []
    members = [("ahom_king", (0.0, 0.0), "King"), ("ahom", (-0.45, -1.1), "Bearer"), ("ahom", (1.2, -2.0), "GuardR"),
               ("ahom", (-1.5, -2.4), "GuardL"), ("ahom", (0.1, -3.2), "AttA"), ("ahom", (-1.0, -4.3), "AttB")]

    def frame_pts(ox, oy):
        """Waypoints offset (right, forward) from the path in the travel frame (so the party keeps its shape on bends)."""
        out = []
        for i, (x, y) in enumerate(path):
            a = Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])
            tg = a.normalized()
            out.append((x + tg.y * ox + tg.x * oy, y - tg.x * ox + tg.y * oy))
        return out
    for kind, (ox, oy), nm in members:
        way = frame_pts(ox, oy)
        if kind == "ahom_king":
            rig = sk.make_king(f"Party_{nm}", c_army, rig=True, armed=False)
        else:
            rig = sk.make_actor(f"Party_{nm}", c_army, kind, seed=5 + len(party), armed=False)
        root = rig.root
        root.location = (way[0][0], way[0][1], height(*way[0]))
        root.rotation_euler.z = math.atan2(way[1][1] - way[0][1], way[1][0] - way[0][0]) - math.pi / 2
        ln = sum(math.hypot(way[i + 1][0] - way[i][0], way[i + 1][1] - way[i][1]) for i in range(len(way) - 1))
        sk.animate_walk_path(rig, [(p[0], p[1]) for p in way], F["party0"], F["party0"] + int(ln / 1.55 * 24), action="walk", ground=height)
        party.append(root)
        if nm == "Bearer":
            umb = red_umbrella("Parasol", c_army, h=2.5, r=0.95)
            umb.parent = root
            umb.location = (0.0, 0.0, 0.0)
            umb.rotation_euler = (-0.40, 0.17, 0.0)
        if nm in ("GuardL", "GuardR"):
            sk.give_prop(rig, "spear", hand="armR")
    info["party"] = party

    # ---- the rain camp (R shot), a little east of the yard centre: sagging Mughal tents, huddled soldiers, puddles
    tent_src = [sk.make_sag_tent(f"Lib_Tent{i}", c_lib, w=3.8, length=4.8, h=2.5, sag=0.4, seed=i) for i in range(3)]
    for t in tent_src:
        kit.hide_source(t)
    tents = []
    spots = [(34.0, -26.5, 2.35, 1.15, 0), (42.5, -30.0, 2.7, 1.1, 1), (21.5, -26.0, 1.9, 1.05, 2), (47.5, -22.5, 2.5, 1.0, 0),
             (39.0, -38.5, 2.3, 1.0, 1)]
    huddled = []
    for i, (x, y, rot, sc, si) in enumerate(spots):
        tent = kit.instance(tent_src[si], f"Tent{i}", c_town, (x, y, height(x, y) - 0.05), rot_z=rot, scale=sc)
        tents.append(tent)
        fwd = Vector((-math.sin(rot), math.cos(rot)))
        side = Vector((fwd.y, -fwd.x))
        for k, off in enumerate((-0.6, 0.55)):
            p = Vector((x, y)) + fwd * (2.45 * sc + 0.15) + side * off * sc
            s = kit.make_figure(f"Huddle{i}_{k}", c_army, "mughal", seed=40 + i * 2 + k, pose="sit_hunch", armed=False)
            s.location = (p.x, p.y, height(p.x, p.y))
            s.rotation_euler.z = rot + math.pi + rng.uniform(-0.35, 0.35)
            kit.animate_idle(s, rng, 1, end, amount=0.03)
            huddled.append(s)
    info["tents"], info["huddled"] = tents, huddled
    # a standing sentry in a long dark-green coat, a trudging soldier crossing, puddles
    sentry = []
    for i, (x, y, rot) in enumerate(((38.5, -31.5, 2.2), (30.5, -29.0, 1.2))):
        ob = kit.make_figure(f"Sentry{i}", c_army, "mughal", seed=70 + i, pose="stand_as", armed=True)
        ob.location = (x, y, height(x, y))
        ob.rotation_euler.z = rot
        kit.animate_idle(ob, rng, 1, end, amount=0.03)
        sentry.append(ob)
    walkers = []
    for i, (a_, b_) in enumerate((((22.0, -37.0), (47.0, -35.0)), ((47.0, -38.5), (24.0, -38.0)))):
        rig = sk.make_actor(f"Trudge{i}", c_army, "mughal", seed=77 + i, armed=True)
        rig.root.location = (a_[0], a_[1], height(*a_))
        sk.animate_walk_path(rig, [a_, b_], 1, 1 + int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / 0.9 * 24), action="walk", ground=height)
        walkers.append(rig.root)
    info["walkers"] = walkers
    src_puddle = [sk.make_puddle(f"Lib_Puddle{i}", c_lib, r=1.0, seed=i) for i in range(3)]
    src_mud = [sk.make_puddle(f"Lib_Mud{i}", c_lib, r=1.0, seed=10 + i, mud=True) for i in range(2)]
    for p in src_puddle + src_mud:
        kit.hide_source(p)
    pud = []
    for i, (x, y, r) in enumerate(((31, -30, 1.5), (38, -34.5, 1.3), (44, -26.5, 1.6), (28, -26, 1.2), (36, -22, 1.4),
                                   (24, -31, 1.5), (45, -33, 1.2), (33, -36, 1.8), (41, -24, 1.0), (30.5, -24.0, 1.1))):
        pud.append(kit.instance(src_puddle[i % 3], f"Puddle{i}", c_town, (x, y, height(x, y) + 0.06),
                                rot_z=rng.uniform(0, 3), scale=r))
    for i, (x, y, r) in enumerate(((40, -28, 2.4), (32, -33, 2.0), (36, -25.5, 2.2), (46, -29, 1.8))):
        pud.append(kit.instance(src_mud[i % 2], f"Mud{i}", c_town, (x, y, height(x, y) + 0.05), rot_z=rng.uniform(0, 3),
                                scale=r))
    info["puddles"] = pud
    # cooking fire kept out: rain. A banner in the camp
    banner(30.0, -37.5, math.pi * 0.62)
    info["rain"] = make_rain(c_town, rng)

    # ---- a few big soft clouds (faceted)
    clouds = []
    for i in range(7):
        c = kit.make_cloud(f"Cloud{i}", c_sky, seed=i, size=rng.uniform(1.6, 2.6))
        c.location = (rng.uniform(-160, 260), rng.uniform(140, 320), rng.uniform(70, 130))
        c.rotation_euler.z = rng.uniform(0, 3)
        c.visible_shadow = False
        clouds.append(c)
    info["clouds"] = clouds
    info["banners"] = banners
    return info


def make_rain(coll, rng, centre=(36.0, -30.0), half=30.0, count=7000, keep=((27.0, -33.5, 4.5), (23.0, -24.0, 4.0))):
    """Rain streaks in a (2*half)^2 field, stacked twice (0-45, 45-90 m) so it scrolls down 45 m and loops seamlessly.
    Alpha is keyed by the film script (hidden in the dry shots)."""
    m = kit.mat("rain_v2", (0.80, 0.84, 0.90))
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = 0.0
    b.inputs["Emission Color"].default_value = (*kit.srgb_to_linear((0.80, 0.84, 0.90)), 1)
    b.inputs["Emission Strength"].default_value = 0.25
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    mb = MB()
    for _ in range(count):
        x, y, z = rng.uniform(-half, half), rng.uniform(-half, half), rng.uniform(0, 45.0)
        if any(math.hypot(centre[0] + x - kx, centre[1] + y - ky) < kr for kx, ky, kr in keep):
            continue
        ln = rng.uniform(0.9, 1.7)
        for stack in (0.0, 45.0):
            mb.box(T(x, y, z + stack) @ Rx(0.12) @ S(0.02, 0.02, ln), "rain_v2")
    ob = mb.obj("Rain", coll)
    ob.location = (centre[0], centre[1], 0.0)
    ob.visible_shadow = False
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.keyframe_insert("location", index=2, frame=1)
    ob.location.z = -45.0
    ob.keyframe_insert("location", index=2, frame=1 + 90)
    gw._linear_cycle(ob, "location", 2)
    return ob


# ================================================================== THE HALL
def build_hall(coll_root, rig_c, Fh, end, seed=5):
    rng = random.Random(seed)
    sk.register_court_palette()
    sk.register_court_poses()
    cwd.Ctx.coll = coll_root
    cwd.Ctx.root = bpy.data.objects.new("HallRoot", None)
    coll_root.objects.link(cwd.Ctx.root)
    cwd.Ctx.root.location = (HX, 0.0, 0.0)
    cwd.build_shell(rng)
    throne = cwd.build_dais_and_throne()
    stands = cwd.build_furnishings(rng)
    build_outside(rng)
    cwd.build_lights(rig_c, stands)
    info = build_people(rng, Fh, end)
    return info


def build_outside(rng):
    """Simplified view through the doors and windows: warm green ground, a few clumps of trees, far faceted hills."""
    P = cwd.P
    coll = cwd.Ctx.coll
    g = MB()
    g.box(T(0, 0, -0.55) @ S(900, 900, 0.3), "gh_grass")
    P(g.obj("OutsideGround", coll))
    d = MB()
    d.box(T(-cwd.W - 3.5, 5.9, -0.38) @ S(7.0, 3.4, 0.05), "road_dirt")
    d.box(T(0, -cwd.L - 4.0, -0.38) @ S(3.4, 8.0, 0.05), "road_dirt")
    P(d.obj("OutsidePaths", coll))
    lib = fl.build_library(coll, nvar=3)
    for lst in lib.kinds().values():
        for o in lst:
            o.parent = cwd.Ctx.root
    pts = []
    # trees in two clumps flanking the west door view, plus a few more around
    for (cx, cy, n, r) in ((-cwd.W - 16, 2.0, 5, 4.0), (-cwd.W - 15, 17.0, 6, 4.5), (-cwd.W - 28, 9.0, 8, 6.0),
                           (-14, 34, 7, 7.0), (14, 36, 7, 7.0), (22, -4, 6, 6.0), (-8, -34, 7, 7.0), (18, -30, 6, 6.0)):
        for _ in range(n):
            a, rr = rng.uniform(0, TAU), r * math.sqrt(rng.random())
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, -0.5, rng.uniform(0, TAU), rng.uniform(0.34, 0.5)))
    for o in fl.scatter_instances(coll, lib.tree, pts, "HTree"):
        P(o)
    for i in range(9):
        a = math.radians(-170 + i * 40)
        r = rng.uniform(150, 230)
        hill = MB()
        hill.ico(T(0, 0, 0) @ S(1.0, 0.8, 0.28), "gh_hill_far" if i % 2 else "gh_hill", r=rng.uniform(60, 90), sub=2,
                 jitter=0.18, rng=rng)
        o = P(hill.obj(f"HHill{i}", coll))
        o.location = (math.cos(a) * r, math.sin(a) * r, -5)
        o.visible_shadow = False


def at_hip(ob, hz):
    ob.data.transform(Matrix.Translation((0, 0, -hz)))
    return ob


def hero(fn, *a, **kw):
    """Call a kit named-character function with hero=True (close-up model) when the kit has it, else without."""
    try:
        return fn(*a, hero=True, **kw)
    except TypeError:
        return fn(*a, **kw)


SEAT_DZ = 0.40                                   # root height above the dais for a king seated on the throne (tuned by eye)


def rig_objs(rig):
    root = rig.root if hasattr(rig, "root") else rig
    return [root] + list(root.children_recursive)


def key_visible(objs, frame, visible):
    for ob in objs:
        ob.hide_render = not visible
        ob.keyframe_insert("hide_render", frame=frame)


def build_people(rng, Fh, end):
    """Everyone in the hall; per-shot staging by hide_render / location keys at the cuts (Fh holds the cut frames).
    Characters are the kit's named rigs: make_king, make_lachit, make_noble(rig=True) with animate_action."""
    P, coll = cwd.P, cwd.Ctx.coll
    out = {}
    floor_z = cwd.floor_z
    # ---- the pleading nobles (S10 shots 2-3): kneeling, hands raised, pleading
    plead = [((-1.7, 5.6), 0.12, 1), ((-0.4, 5.0), 0.04, 2), ((0.9, 5.7), -0.06, 6), ((2.1, 4.9), -0.14, 3),
             ((-2.8, 4.6), 0.22, 4), ((-0.3, 6.5), 0.0, 5)]
    out["kneelers"] = []
    for i, ((x, y), rot, seed) in enumerate(plead):
        rig = hero(sk.make_noble, f"Pleader{i}", coll, seed=seed, pose="plead", variant=(i + 1) % 4, rig=True, face="pleading")
        rig.root.location = (x, y, 0.0)
        rig.root.rotation_euler = (0.0, 0.0, rot)
        P(rig.root)
        sk.animate_action(rig, "plead", Fh["nobles"], Fh["lachit_go"] - 6, speed=0.8 + 0.1 * (i % 3), phase=i / 6.0)
        objs = rig_objs(rig)
        key_visible(objs, 1, False)
        key_visible(objs, Fh["nobles"], True)
        key_visible(objs, Fh["lachit_go"] - 6, False)
        out["kneelers"].append(rig)
    # ---- standing nobles along the pillar rows (watching)
    rows = [(-2.9, y, -math.pi / 2) for y in (-8.0, -5.5, -3.0, -0.5)]
    rows += [(-5.6, y, -math.pi / 2) for y in (-8.0, -5.0, -2.0, 1.0, 4.0, 6.5)]
    rows += [(2.9, y, math.pi / 2) for y in (-8.0, -5.5, -3.0, -0.5, 2.5)]
    rows += [(5.6, y, math.pi / 2) for y in (-8.0, -5.0, -2.0, 1.0, 4.0, 6.5)]
    standing = []
    for i, (x, y, rot) in enumerate(rows):
        pose = "hands_joined" if i % 2 == 0 else "stand_as"
        ob = sk.make_noble(f"Noble{i}", coll, seed=20 + i, pose=pose, variant=i % 4,
                           gold="noble_gold" if i % 3 else "belt_gold")
        ob.location = (x, y, floor_z(x, y))
        ob.rotation_euler.z = rot + rng.uniform(-0.12, 0.12)
        kit.animate_idle(ob, rng, 1, end, amount=0.02)
        P(ob)
        standing.append(ob)
    out["standing"] = standing
    # ---- guards with spears and shields
    spear = sk.make_spear("Lib_Spear", coll)
    shield = sk.make_round_shield("Lib_Shield", coll)
    kit.hide_source(spear)
    kit.hide_source(shield)
    for i, (x, y, rot) in enumerate(((-5.7, 7.3, -math.pi / 2), (-5.7, 11.3, -math.pi / 2), (-3.4, 10.6, math.pi),
                                     (3.4, 10.6, math.pi), (-1.9, -10.6, 0.0), (1.9, -10.6, 0.0))):
        g = kit.make_figure(f"Guard{i}", coll, "ahom", seed=60 + i, pose="stand_as", armed=False)
        g.location = (x, y, cwd.DAIS_H if 2 <= i < 4 else 0.0)
        g.rotation_euler.z = rot
        P(g)
        sp = kit.instance(spear, f"Spear{i}", coll, (-0.31, 0.06, 0.0))
        sp.parent = g
        sh = kit.instance(shield, f"Shield{i}", coll, (0.36, 0.08, 1.0))
        sh.parent = g
        kit.animate_idle(g, rng, 1, end, amount=0.015)

    # ---- the king: seated rig on the throne until Fh['rise'], then the kit's standing king (rig) with gestures
    try:
        sking = sk.make_king("KingSeated", coll, pose="bench", rig=True, armed=False, hero=True, face="calm")
    except TypeError:
        sking = sk.make_king("KingSeated", coll, pose="bench", rig=True, armed=False)
    root = sking.root
    root.location = (0, 11.12, cwd.DAIS_H + SEAT_DZ)
    root.rotation_euler.z = math.pi
    P(root)
    sk.animate_action(sking, "idle", 1, Fh["rise"] - 6, amp=0.4)
    seated_objs = rig_objs(sking)
    key_visible(seated_objs, 1, True)
    key_visible(seated_objs, Fh["rise"], False)
    out["king_seated"] = root

    king = hero(sk.make_king, "KingStanding", coll, rig=True, armed=False, face="stern")
    kroot = king.root
    kroot.location = (0, 10.0, cwd.DAIS_H)
    kroot.rotation_euler.z = math.pi
    P(kroot)
    kobjs = rig_objs(king)
    key_visible(kobjs, 1, False)
    key_visible(kobjs, Fh["rise"], True)
    kroot.keyframe_insert("location", frame=Fh["rise"])
    kroot.keyframe_insert("rotation_euler", frame=Fh["rise"])
    kroot.scale = (1.0, 1.0, 0.62)
    kroot.keyframe_insert("scale", frame=Fh["rise"])
    kroot.scale = (1.0, 1.0, 1.0)
    kroot.keyframe_insert("scale", frame=Fh["rise"] + 9)
    sk.animate_action(king, "idle", Fh["rise"] + 9, Fh["s10_end"], amp=0.6)
    # S11: located at the step at the cut, then offers the sword
    kroot.location = (0, 10.0, cwd.DAIS_H)
    kroot.keyframe_insert("location", frame=Fh["s11_start"] - 1)
    kroot.location = (0.0, 7.55, floor_z(0, 7.55))
    kroot.keyframe_insert("location", frame=Fh["s11_start"])
    a0, a1 = Fh["hand0"], Fh["hand1"]
    sk.animate_action(king, "idle", Fh["s11_start"], a0 - 12, amp=0.6)
    sk.animate_action(king, "offer", a0 - 12, a0 + 10)
    out["king"] = king

    # the red umbrella beside the throne: a noble bearer holds it over the king; follows to the step in S11
    bearer = hero(sk.make_noble, "Bearer", coll, seed=15, pose="stand", variant=2, face="calm")
    bearer.location = (1.15, 11.2, cwd.DAIS_H)
    bearer.rotation_euler.z = math.pi + 0.1
    P(bearer)
    umb = red_umbrella("KingUmbrella", coll, h=2.55, r=0.95)
    umb.parent = bearer
    umb.location = (0.0, 0.0, 0.0)
    umb.rotation_euler = (0.0, 0.43, 0.0)
    kit.animate_idle(bearer, rng, 1, end, amount=0.012)
    out["bearer"] = bearer
    bearer.keyframe_insert("location", frame=Fh["s11_start"] - 1)
    bearer.location = (-0.95, 8.75, floor_z(0, 8.75))
    bearer.keyframe_insert("location", frame=Fh["s11_start"])
    umb.keyframe_insert("rotation_euler", frame=Fh["s11_start"] - 1)
    umb.rotation_euler = (0.0, -0.43, 0.0)
    umb.keyframe_insert("rotation_euler", frame=Fh["s11_start"])

    # ---- Lachit (kit rig): walks in from the west door (S10 shot 4), walks up the hall (S11 shot a), kneels (shot b)
    lach = hero(sk.make_lachit, "Lachit", coll, rig=True, sword=False, face="stern")
    lroot = lach.root
    P(lroot)
    w1 = [(-4.9, 8.2), (-3.9, 6.6), (-1.2, 6.3)]
    l1 = sum(math.hypot(w1[i + 1][0] - w1[i][0], w1[i + 1][1] - w1[i][1]) for i in range(2))
    f_a, f_b = Fh["lachit_go"], Fh["lachit_go"] + int(l1 / 1.65 * 24)
    lroot.location = (w1[0][0], w1[0][1], 0.0)
    sk.animate_walk_path(lach, w1, f_a, f_b, action="walk", ground=floor_z)
    way2 = [(0.0, -3.0), (0.0, 1.0), (0.0, 6.35)]
    f_c, f_d = Fh["s11_start"], Fh["kneel"] + 4
    lroot.keyframe_insert("location", frame=Fh["s11_start"] - 1)
    sk.animate_walk_path(lach, way2, f_c, f_d, action="walk", ground=floor_z)
    lobjs = rig_objs(lach)
    key_visible(lobjs, 1, True)
    key_visible(lobjs, Fh["kneel"], False)                       # the walker is gone at the kneel cut
    lk = hero(sk.make_lachit, "LachitKneeling", coll, pose="kneel_receive", rig=True, sword=False, face="stern")
    lk.root.location = (0.0, 6.35, 0.0)
    lk.root.rotation_euler = (0.0, 0.0, 0.0)
    P(lk.root)
    kobj = rig_objs(lk)
    key_visible(kobj, 1, False)
    key_visible(kobj, Fh["kneel"], True)
    sk.animate_action(lk, "idle", Fh["kneel"], end, amp=0.5)
    out["lachit_kneeling"] = lk
    out["lachit"] = lach

    # ---- the hengdang: appears in the king's hands, passes into Lachit's
    sw = sk.make_hengdang("Hengdang", coll)
    P(sw)
    sw.scale = (1.1, 1.1, 1.1)
    hold_k = Vector((-0.5, 7.42, 1.40))
    hold_l = Vector((-0.5, 6.6, 0.88))
    sw.rotation_euler = (0.0, 0.0, -math.pi / 2)
    sw.hide_render = True
    sw.keyframe_insert("hide_render", frame=1)
    sw.hide_render = False
    sw.keyframe_insert("hide_render", frame=a0 + 8)
    sw.location = hold_k
    sw.keyframe_insert("location", frame=a0 + 8)
    sw.keyframe_insert("location", frame=a1 - 6)
    sw.location = hold_l
    sw.keyframe_insert("location", frame=a1 + 26)
    sw.keyframe_insert("location", frame=end)
    sw.rotation_euler = (0.0, 0.0, -math.pi / 2)
    sw.keyframe_insert("rotation_euler", frame=a0 + 8)
    out["sword"] = sw
    return out
