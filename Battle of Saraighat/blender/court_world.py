"""Set D of the Saraighat film: the Ahom court hall (S10a/b, S11a/b).

Laid out to match frames/S10a, S10b, S11a, S11b: a long timber hall with two rows of carved pillars, a plank floor with
mats and a carpet, a raised dais with a carved throne, plastered walls with a carved dado and frieze, barred windows and a
doorway through which the sunlit forest shows, hangings, fire stands, a thatch-and-rafter roof seen from inside.
Interior light: a warm low sun entering the west door and windows, a cool soft fill under the roof, a warm spot on the
throne and the glow of the fire stands. Outside the doors: a lit forest floor, trees, hills and sky (the shared world sky).

Coordinates are hall-local metres (floor z = 0, x across, +y toward the throne wall) and everything hangs under one empty
at x = HX, far from Garhgaon, so the two sets share one scene and one sun. People: Lachit (kit 'lachit'), the king (kit
'ahom_king', seated rig then walker), nobles (kit.make_noble), guards (kit 'ahom' + spear). All parts come from
saraighat_kit.

  build(coll, Fh, rig_coll) -> info dict   build the hall and its people; Fh = key frames (see court_film.py)
  HX, HALL_SUN_DIR, ...                    where the hall is and how the sun lights it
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

import saraighat_kit as sk                      # noqa: E402
import colachel_kit as kit                      # noqa: E402
import assam_flora as fl                        # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz   # noqa: E402

HX = 4000.0
HALL_SUN_DIR = (0.85, -0.1, -0.5)                # light travels east and a little north, 30 deg above the horizon
HALL_SUN_ENERGY = 5.0
HALL_SUN_COLOUR = (1.0, 0.80, 0.55)

W = 6.5                                         # half width (x)
L = 12.0                                        # half length (y)
WALL_H = 4.3
RIDGE_H = 8.4
PIL_X = 4.0
PIL_Y = (-9.0, -4.5, 0.0, 4.5, 9.0)
PIL_Y_E = (-9.0, -4.5, 0.0, 7.5)                # the east row is staggered so no pillar stands in the S10a sight line
PIL_H = 4.5
DAIS_Y0, DAIS_H, DAIS_D, DAIS_W = 8.6, 0.6, 3.4, 6.8
THICK = 0.4
WEST_DOOR = (8.2, 10.6)
WEST_WIN = ((-8.6, -7.4), (-4.3, -3.1), (0.8, 2.0), (4.6, 5.8))
EAST_WIN = ((-8.6, -7.4), (-4.3, -3.1), (0.2, 1.4), (4.0, 5.2), (8.0, 9.2))
SOUTH_DOOR = (-1.4, 1.4)
SOUTH_WIN = ((-5.2, -3.8), (3.8, 5.2))
WIN_Z = (1.3, 2.9)
DOOR_H = 3.2
FRIEZE = (3.4, 3.95)


def floor_z(x, y):
    """Floor height with the dais steps (for walkers)."""
    if abs(x) <= DAIS_W / 2 - 0.3:
        if y >= DAIS_Y0:
            return DAIS_H
        for i in (2, 1, 0):
            if y >= DAIS_Y0 - (3 - i) * 0.5:
                return DAIS_H * (i + 1) / 4
    return 0.0


# ------------------------------------------------------------------ small helpers
class Ctx:
    root = None
    coll = None


def P(ob):
    """Hang an object (and its children keep their parent) under the hall root."""
    ob.parent = Ctx.root
    return ob


def inst(src, name, loc, rot=0.0, scale=1.0):
    return P(kit.instance(src, name, Ctx.coll, loc, rot_z=rot, scale=scale))


def mesh(mb, name):
    return P(mb.obj(name, Ctx.coll))


def at_hip(ob, hz):
    """Move the object's origin up to hip height (so rotating it bows the body from the hips). Place it afterwards with
    location z = floor + hz."""
    ob.data.transform(Matrix.Translation((0, 0, -hz)))
    return ob


def wall_run(mb, axis, c, a0, a1, h, openings, m, thick=THICK):
    """A wall of height h along axis 'y' (at x = c) or 'x' (at y = c) from a0 to a1 with rectangular openings
    [(lo, hi, z0, z1)] cut out."""
    cur = a0
    for (lo, hi, z0, z1) in sorted(openings):
        for (p0, p1, zz0, zz1) in ((cur, lo, 0.0, h), (lo, hi, 0.0, z0), (lo, hi, z1, h)):
            if p1 - p0 > 1e-4 and zz1 - zz0 > 1e-4:
                mid, ln = (p0 + p1) / 2, p1 - p0
                if axis == "y":
                    mb.box(T(c, mid, (zz0 + zz1) / 2) @ S(thick, ln, zz1 - zz0), m)
                else:
                    mb.box(T(mid, c, (zz0 + zz1) / 2) @ S(ln, thick, zz1 - zz0), m)
        cur = hi
    if a1 - cur > 1e-4:
        mid, ln = (cur + a1) / 2, a1 - cur
        if axis == "y":
            mb.box(T(c, mid, h / 2) @ S(thick, ln, h), m)
        else:
            mb.box(T(mid, c, h / 2) @ S(ln, thick, h), m)


# ------------------------------------------------------------------ shell
def build_shell(rng):
    # flagstone floor (irregular slabs of three greys-browns) over a dark base
    mb = MB()
    mb.box(T(0, 0, -0.2) @ S(2 * W + 1.2, 2 * L + 1.2, 0.3), "dark")
    y = -L
    while y < L - 0.2:
        y1 = min(y + rng.uniform(1.0, 1.5), L)
        x = -W
        while x < W - 0.2:
            x1 = min(x + rng.uniform(1.2, 2.0), W)
            mb.box(T((x + x1) / 2, (y + y1) / 2, -0.02) @ S(x1 - x - 0.05, y1 - y - 0.05, 0.06 + rng.uniform(0, 0.025)),
                   rng.choice(("hall_stone", "hall_stone_dk", "hall_stone_lt", "hall_stone")))
            x = x1
        y = y1
    mesh(mb, "HallFloor")

    # walls: plaster, with the doors and windows cut out
    mb = MB()
    wz = lambda lst: [(a, b, WIN_Z[0], WIN_Z[1]) for a, b in lst]
    wall_run(mb, "y", -W - THICK / 2, -L, L, WALL_H, wz(WEST_WIN) + [(WEST_DOOR[0], WEST_DOOR[1], 0.0, DOOR_H)], "hall_wall")
    wall_run(mb, "y", W + THICK / 2, -L, L, WALL_H, wz(EAST_WIN), "hall_wall")
    wall_run(mb, "x", -L - THICK / 2, -W - THICK, W + THICK, WALL_H, wz(SOUTH_WIN) + [(SOUTH_DOOR[0], SOUTH_DOOR[1], 0.0, 3.6)],
             "hall_wall")
    wall_run(mb, "x", L + THICK / 2, -W - THICK, W + THICK, WALL_H, [], "hall_wall")
    # gable walls above the wall plates
    for sy, yy in ((-1, -L - THICK / 2), (1, L + THICK / 2)):
        pts = [(-W - THICK, yy, WALL_H), (W + THICK, yy, WALL_H), (0, yy, RIDGE_H + 0.25)]
        mb.face([mb.bm.verts.new(p) for p in pts], "hall_wall_dk")
        mb.face([mb.bm.verts.new(p) for p in pts[::-1]], "hall_wall_dk")
    mesh(mb, "HallWalls")

    # carved dado, frieze and a gold line on every wall (overlays on the inner faces)
    mb = MB(bevel=0.0)
    for (axis, c, a0, a1, sgn, gaps) in (("y", -W, -L, L, 1, [WEST_DOOR]), ("y", W, -L, L, -1, []),
                                         ("x", -L, -W, W, 1, [SOUTH_DOOR]), ("x", L, -W, W, -1, [])):
        runs, cur = [], a0
        for lo, hi in sorted(gaps):
            runs.append((cur, lo))
            cur = hi
        runs.append((cur, a1))
        for (p0, p1) in runs:
            mid, ln = (p0 + p1) / 2, p1 - p0
            for (zc, zh, m) in ((0.55, 1.1, "hall_wood_dk"), (FRIEZE[0] + 0.275, 0.55, "hall_wood"), (1.14, 0.1, "hall_wood"),
                                (FRIEZE[1] + 0.03, 0.08, "hall_wood_dk")):
                if axis == "y":
                    mb.box(T(c + sgn * 0.03, mid, zc) @ S(0.07, ln, zh), m)
                else:
                    mb.box(T(mid, c + sgn * 0.03, zc) @ S(ln, 0.07, zh), m)
            # dado panel battens and frieze diamonds
            k = max(2, int(ln / 0.6))
            for i in range(k):
                s = p0 + (i + 0.5) * ln / k
                if axis == "y":
                    mb.box(T(c + sgn * 0.075, s, 0.6) @ S(0.04, 0.07, 1.0), "hall_wood_lt")
                    mb.box(T(c + sgn * 0.075, s, FRIEZE[0] + 0.275) @ Rx(math.pi / 4) @ S(0.05, 0.26, 0.26), "hall_wood_dk")
                else:
                    mb.box(T(s, c + sgn * 0.075, 0.6) @ S(0.07, 0.04, 1.0), "hall_wood_lt")
                    mb.box(T(s, c + sgn * 0.075, FRIEZE[0] + 0.275) @ Ry(math.pi / 4) @ S(0.26, 0.05, 0.26), "hall_wood_dk")
    mesh(mb, "HallTrim")

    # door frames and window frames with bars (instances of one barred window)
    win = sk.make_barred_window("Lib_Window", Ctx.coll, w=1.2, h=1.6, bars=5)
    kit.hide_source(win)
    for (lo, hi) in WEST_WIN:
        inst(win, "WinW", (-W + 0.05, (lo + hi) / 2, WIN_Z[0]), rot=-math.pi / 2)
    for (lo, hi) in EAST_WIN:
        inst(win, "WinE", (W - 0.05, (lo + hi) / 2, WIN_Z[0]), rot=math.pi / 2)
    for (lo, hi) in SOUTH_WIN:
        inst(win, "WinS", ((lo + hi) / 2, -L + 0.05, WIN_Z[0]), rot=0.0)
    mb = MB(bevel=0.01)
    lo, hi = WEST_DOOR                                                          # the west door: frame, sill and an open leaf
    for yy in (lo, hi):
        mb.box(T(-W + 0.0, yy, DOOR_H / 2) @ S(0.5, 0.26, DOOR_H + 0.1), "hall_wood_dk")
    mb.box(T(-W + 0.0, (lo + hi) / 2, DOOR_H + 0.1) @ S(0.5, hi - lo + 0.5, 0.28), "hall_wood")
    mb.box(T(-W - 0.1, (lo + hi) / 2, 0.0) @ S(0.75, hi - lo, 0.04), "hall_wood_lt")
    mb.box(T(-W + 0.45, hi + 0.12, DOOR_H / 2) @ Rz(-0.5) @ S(0.07, 1.35, DOOR_H), "hall_wood_lt")      # leaf standing open
    for z in (0.7, 1.6, 2.5):
        mb.box(T(-W + 0.46, hi + 0.14, z) @ Rz(-0.5) @ S(0.09, 1.3, 0.12), "hall_wood_dk")
    lo, hi = SOUTH_DOOR                                                         # the south doorway
    for xx in (lo, hi):
        mb.box(T(xx, -L, 1.9) @ S(0.3, 0.5, 3.8), "hall_wood_dk")
    mb.box(T(0, -L, 3.7) @ S(hi - lo + 0.6, 0.5, 0.3), "hall_wood")
    mb.box(T(0, -L - 0.2, 0.0) @ S(hi - lo, 0.9, 0.05), "hall_wood_lt")
    mesh(mb, "HallDoors")

    # roof from inside: tie beams, rafters, mat panels between them, an outer thatch shell above
    mb = MB(bevel=0.0)
    wp = W + 0.55                                                               # eave overhang
    zl = WALL_H - 0.15
    for sgn in (-1, 1):
        eave = Vector((sgn * wp, 0, zl))
        top = Vector((0, 0, RIDGE_H))
        # outer thatch shell (one-sided in practice, two quads for safety)
        for (y0, y1) in ((-L - 0.7, L + 0.7),):
            quad = [(sgn * wp * 1.12, y0, zl - 0.35), (0, y0, RIDGE_H + 0.22), (0, y1, RIDGE_H + 0.22), (sgn * wp * 1.12, y1, zl - 0.35)]
            q = quad if sgn < 0 else quad[::-1]
            mb.face([mb.bm.verts.new(p) for p in q], "thatch_pal_a")
            mb.face([mb.bm.verts.new(p) for p in q[::-1]], "thatch_pal_b")
        # mat panels on the underside: 6 up the slope x 16 bays
        ny, ns = 16, 6
        for j in range(ns):
            for i in range(ny):
                ya, yb = -L + 2 * L * i / ny + 0.04, -L + 2 * L * (i + 1) / ny - 0.04
                ta, tb = j / ns + 0.012, (j + 1) / ns - 0.012
                pa, pb = eave.lerp(top, ta), eave.lerp(top, tb)
                quad = [(pa.x, ya, pa.z - 0.04), (pa.x, yb, pa.z - 0.04), (pb.x, yb, pb.z - 0.04), (pb.x, ya, pb.z - 0.04)]
                q = quad if sgn > 0 else quad[::-1]
                mb.face([mb.bm.verts.new(p) for p in q], ("rafter", "hall_wood", "rafter", "hall_wood")[(i * 3 + j * 5) % 4])
        # rafters every bay
        for i in range(ny + 1):
            y = -L + 2 * L * i / ny
            mb.seg((sgn * wp, y, zl - 0.06), (0, y, RIDGE_H - 0.06), 0.09, 0.09, "rafter", sides=4)
        for t in (0.34, 0.68):                                                  # purlins
            p = eave.lerp(top, t)
            mb.seg((p.x, -L - 0.3, p.z - 0.1), (p.x, L + 0.3, p.z - 0.1), 0.1, 0.1, "hall_wood_dk", sides=4)
    mb.seg((0, -L - 0.3, RIDGE_H - 0.16), (0, L + 0.3, RIDGE_H - 0.16), 0.15, 0.15, "hall_wood_dk", sides=4)       # ridge beam
    # longitudinal beams on the pillars and tie beams across, king posts and braces at each pillar line
    for sgn in (-1, 1):
        mb.box(T(sgn * PIL_X, 0, PIL_H + 0.22) @ S(0.46, 2 * L, 0.46), "hall_wood_dk")
        mb.box(T(sgn * (W + 0.05), 0, WALL_H - 0.05) @ S(0.4, 2 * L, 0.38), "hall_wood_dk")
    for y in PIL_Y:
        mb.box(T(0, y, PIL_H + 0.22) @ S(2 * W + 0.3, 0.38, 0.44), "hall_wood")
        mb.box(T(0, y, PIL_H + 0.62) @ S(0.3, 0.3, 0.5), "hall_wood_dk")
        mb.seg((0, y, PIL_H + 0.7), (0, y, RIDGE_H - 0.2), 0.14, 0.12, "hall_wood", sides=4)
        for sgn in (-1, 1):
            mb.seg((sgn * PIL_X, y, PIL_H + 0.4), (0, y, RIDGE_H - 0.9), 0.1, 0.1, "hall_wood", sides=4)
            mb.seg((sgn * (PIL_X - 0.2), y, PIL_H + 0.45), (sgn * PIL_X * 0.55, y, PIL_H + 1.75), 0.09, 0.08, "hall_wood_dk", sides=4)
    mesh(mb, "HallRoof")


def build_dais_and_throne():
    dais = sk.make_dais("Dais", Ctx.coll, w=DAIS_W, d=DAIS_D, h=DAIS_H, steps=3, step_d=0.5)
    dais.location = (0, DAIS_Y0, 0)
    P(dais)
    throne = sk.make_ahom_throne("Throne", Ctx.coll)
    throne.location = (0, 11.1, DAIS_H)
    throne.rotation_euler.z = math.pi
    P(throne)
    # carved back panel on the north wall: a framed niche with an arch, flanked by carved panels
    mb = MB(bevel=0.01)
    yw = L - 0.03
    mb.box(T(0, yw, 2.15) @ S(5.4, 0.1, 3.5), "hall_wood")
    mb.box(T(0, yw - 0.04, 2.1) @ S(4.7, 0.08, 3.0), "hall_wood_dk")
    mb.box(T(0, yw - 0.07, 2.1) @ S(4.1, 0.06, 2.5), "hall_wall_dk")
    for k in range(7):
        mb.box(T(-1.8 + 0.6 * k, yw - 0.1, 1.2) @ Rx(math.pi / 4) @ S(0.05, 0.3, 0.3), "hall_wood_lt")
        mb.box(T(-1.8 + 0.6 * k, yw - 0.1, 3.0) @ Rx(math.pi / 4) @ S(0.05, 0.3, 0.3), "hall_wood_lt")
    for sx in (-1, 1):
        mb.box(T(sx * 4.4, yw, 2.1) @ S(1.5, 0.1, 3.0), "hall_wood_dk")
        for k in range(5):
            mb.box(T(sx * 4.4, yw - 0.06, 0.9 + k * 0.5) @ Rx(math.pi / 4) @ S(0.05, 0.28, 0.28), "hall_wood_lt")
        mb.box(T(sx * 2.45, yw - 0.02, 2.1) @ S(0.22, 0.12, 3.5), "hall_wood_dk")
    for k in range(13):
        mb.box(T(-2.4 + 0.4 * k, yw - 0.06, 3.9 + 0.55 * math.sin(math.pi * k / 12)) @ Ry(math.pi / 4) @ S(0.2, 0.05, 0.2),
               "hall_wood_lt")
    mesh(mb, "ThronePanel")
    return throne


def build_furnishings(rng):
    pillar = [sk.make_carved_pillar(f"Lib_Pillar{i}", Ctx.coll, h=PIL_H, r=0.3, seed=i) for i in range(1)]
    kit.hide_source(pillar[0])
    for sgn in (-1, 1):
        for y in (PIL_Y if sgn < 0 else PIL_Y_E):
            inst(pillar[0], "Pillar", (sgn * PIL_X, y, 0.0), rot=rng.uniform(0, 1.5))
    # carpets and mats
    c1 = sk.make_carpet("CarpetRunner", Ctx.coll, w=2.6, d=11.4, main="carpet_ochre", border="carpet_brown", band="carpet_cream")
    c1.location = (0, -3.0, 0.0)
    P(c1)
    c2 = sk.make_carpet("CarpetFront", Ctx.coll, w=5.2, d=3.6, main="carpet_brown", border="carpet_ochre", band="carpet_cream")
    c2.location = (0, 5.4, 0.0)
    P(c2)
    mats = []
    for (x, y, rot, wd, dd, main) in ((-2.9, 4.5, 0.2, 2.1, 1.4, "carpet_ochre"), (-1.6, 6.5, -0.1, 1.9, 1.3, "carpet_cream"),
                                      (2.3, 5.3, 0.15, 2.0, 1.4, "carpet_ochre"), (1.6, 7.0, 0.0, 1.9, 1.3, "carpet_cream"),
                                      (-4.9, 6.0, 0.0, 1.8, 3.0, "carpet_ochre")):
        m = sk.make_carpet("Mat", Ctx.coll, w=wd, d=dd, main=main, border="carpet_brown", band="carpet_cream")
        m.location = (x, y, 0.1)
        m.rotation_euler.z = rot
        P(m)
        mats.append(m)
    # fire stands
    stand = sk.make_fire_stand("Lib_Stand", Ctx.coll, h=1.3)
    flame = [c for c in stand.children][0]
    stands = []
    for (x, y) in ((-3.0, 8.15), (3.0, 8.15), (5.7, 5.8), (-5.6, -5.4), (5.6, -6.0), (-3.0, -10.8)):
        s = inst(stand, "Stand", (x, y, 0.0), rot=rng.uniform(0, 3))
        f = kit.instance(flame, "StandFlame", Ctx.coll, (0, 0, 0))
        f.parent = s
        f.visible_shadow = False
        kit.animate_flicker(f, rng, 1, 1400, amount=0.22)
        stands.append((x, y))
    kit.hide_source(stand)
    flame.hide_render = True
    # wall hangings
    hang = []
    for (nm, c) in (("A", "hang_red"), ("B", "hang_white")):
        h = sk.make_wall_hanging(f"Lib_Hang{nm}", Ctx.coll, w=1.0, h=2.0, colour=c)
        kit.hide_source(h)
        hang.append(h)
    spots = [(-W + 0.27, -5.9, -math.pi / 2), (-W + 0.27, -1.1, -math.pi / 2), (-W + 0.27, 3.3, -math.pi / 2),
             (-W + 0.27, 7.0, -math.pi / 2), (W - 0.27, -6.0, math.pi / 2), (W - 0.27, -2.0, math.pi / 2),
             (W - 0.27, 2.6, math.pi / 2), (W - 0.27, 6.6, math.pi / 2), (W - 0.27, 10.6, math.pi / 2),
             (-2.9, -L + 0.27, 0.0), (2.9, -L + 0.27, 0.0), (-6.0, L - 0.27, math.pi), (6.0, L - 0.27, math.pi)]
    for i, (x, y, r) in enumerate(spots):
        inst(hang[i % 2], "Hanging", (x, y, 3.2), rot=r)
    # pots, a lamp and baskets along the walls for density
    pots = [sk.make_clay_pot(f"Lib_Pot{i}", Ctx.coll, scale=1.0 + 0.2 * i) for i in range(3)]
    for p in pots:
        kit.hide_source(p)
    for i, (x, y) in enumerate(((-6.0, -10.5), (6.0, -10.2), (-6.0, 11.0), (6.0, 11.2), (5.9, 7.8), (-6.0, 2.8), (6.0, -2.6),
                                (-6.0, -2.5))):
        inst(pots[i % 3], "Pot", (x, y, 0.0), rot=rng.uniform(0, 3), scale=1.0)
    lamp = kit.make_brass_lamp("Lib_Lamp", Ctx.coll, h=1.5, lit=False)
    kit.hide_source(lamp)
    for (x, y) in ((-4.8, 9.6), (4.8, 9.6)):
        inst(lamp, "Lamp", (x, y, 0.0), rot=0.0)
    return stands


# ------------------------------------------------------------------ outside: ground, forest, hills (seen through the openings)
def build_outside(rng):
    g = MB()
    g.box(T(0, 0, -0.55) @ S(900, 900, 0.3), "gh_grass")
    mesh(g, "OutsideGround")
    # the forest floor round the hall and a few paths of dirt at the doors
    d = MB()
    d.box(T(-W - 3.5, 5.9, -0.38) @ S(7.0, 3.4, 0.05), "road_dirt")
    d.box(T(0, -L - 4.0, -0.38) @ S(3.4, 8.0, 0.05), "road_dirt")
    d.box(T(-W - 9.0, 5.9, -0.37) @ S(8.0, 2.6, 0.05), "road_dirt_dk")
    mesh(d, "OutsidePaths")
    lib = fl.build_library(Ctx.coll, nvar=5)
    for lst in lib.kinds().values():
        for o in lst:
            o.parent = Ctx.root
    bush = [sk.make_round_bush(f"Lib_HBush{i}", Ctx.coll, seed=i) for i in range(5)]
    for b in bush:
        kit.hide_source(b)
    pts_t, pts_p, pts_b, pts_g = [], [], [], []
    tries = 0
    while len(pts_t) < 120 and tries < 3000:
        tries += 1
        x, y = rng.uniform(-90, 60), rng.uniform(-70, 70)
        if abs(x) < W + 3.5 and abs(y) < L + 3.5:
            continue
        if x < -W - 2 and WEST_DOOR[0] - 2.5 < y < WEST_DOOR[1] + 2.5 and x > -W - 14:
            continue                                                         # keep the view out of the west door clear
        if abs(x) < 3.5 and y < -L - 2 and y > -L - 16:
            continue
        pts_t.append((x, y, -0.5, rng.uniform(0, 6.3), rng.uniform(0.32, 0.5)))
    for k in range(3):                                                       # a few trees close to the west door, framing it
        pts_t.append((-W - 9.0 - k * 2.5, WEST_DOOR[0] - 4.0 - k * 2.0, -0.5, rng.uniform(0, 6.3), 0.34))
        pts_t.append((-W - 10.0 - k * 2.0, WEST_DOOR[1] + 4.0 + k * 2.5, -0.5, rng.uniform(0, 6.3), 0.36))
    tries = 0
    while len(pts_p) < 24 and tries < 2000:
        tries += 1
        x, y = rng.uniform(-60, 40), rng.uniform(-50, 50)
        if abs(x) < W + 2.5 and abs(y) < L + 2.5:
            continue
        if x < -W - 2 and WEST_DOOR[0] - 2 < y < WEST_DOOR[1] + 2 and x > -W - 12:
            continue
        pts_p.append((x, y, -0.5, rng.uniform(0, 6.3), rng.uniform(0.45, 0.6)))
    for i in range(70):
        x, y = rng.uniform(-70, 50), rng.uniform(-60, 60)
        if abs(x) < W + 1.5 and abs(y) < L + 1.5:
            continue
        pts_b.append((x, y, -0.5, rng.uniform(0, 6.3), rng.uniform(1.3, 2.8)))
    for i in range(120):
        x, y = rng.uniform(-60, 40), rng.uniform(-50, 50)
        if abs(x) < W + 1.0 and abs(y) < L + 1.0:
            continue
        pts_g.append((x, y, -0.5, rng.uniform(0, 6.3), rng.uniform(0.3, 0.5)))
    objs = []
    for lst, src, pre in ((pts_t, lib.tree, "HTree"), (pts_p, lib.areca, "HPalm"), (pts_b, bush, "HBush"), (pts_g, lib.grass, "HGrass")):
        for o in fl.scatter_instances(Ctx.coll, src, lst, pre):
            P(o)
            objs.append(o)
    for o in objs:
        if o.name.startswith("HGrass"):
            o.visible_shadow = False
    # distant hills, seen through the doors
    for i in range(9):
        a = math.radians(-170 + i * 40)
        r = rng.uniform(150, 230)
        hill = MB()
        hill.ico(T(0, 0, 0) @ S(1.0, 0.8, 0.28), "gh_hill_far" if i % 2 else "gh_hill", r=rng.uniform(60, 90), sub=2, jitter=0.18, rng=rng)
        o = mesh(hill, f"HHill{i}")
        o.location = (math.cos(a) * r, math.sin(a) * r, -5)
        o.visible_shadow = False


# ------------------------------------------------------------------ lights
def build_lights(rig_coll, stands):
    def light(name, kind, loc, energy, colour, rot=None, **kw):
        ld = bpy.data.lights.new(name, kind)
        ld.energy = energy
        ld.color = colour
        for k, v in kw.items():
            setattr(ld, k, v)
        ob = bpy.data.objects.new(name, ld)
        rig_coll.objects.link(ob)
        ob.location = loc
        if rot is not None:
            ob.rotation_euler = rot
        P(ob)
        return ob
    fill = light("HallFill", "AREA", (-2.6, 0, 6.4), 90.0, (1.0, 0.70, 0.40), shape="RECTANGLE", size=4.5, size_y=20.0)
    fill2 = light("HallFill2", "AREA", (2.6, 0, 6.4), 90.0, (1.0, 0.70, 0.40), shape="RECTANGLE", size=4.5, size_y=20.0)
    fill2.data.use_shadow = False
    fill.data.use_shadow = False
    spot = light("ThroneSpot", "SPOT", (-1.0, 4.0, 6.2), 330.0, (1.0, 0.82, 0.58), spot_size=math.radians(55), spot_blend=0.6)
    spot.rotation_euler = (Vector((0.0, 9.0, 1.4)) - Vector((-1.0, 4.0, 6.2))).to_track_quat("-Z", "Y").to_euler()
    spot.data.shadow_soft_size = 0.4
    for i, (x, y) in enumerate(stands):
        light(f"FireGlow{i}", "POINT", (x, y, 1.95), 45.0, (1.0, 0.58, 0.25), shadow_soft_size=0.3)
    # warm glow from the open west door onto the floor (bounce of the lit forest)
    light("DoorBounce", "AREA", (-W + 0.2, 9.4, 1.8), 90.0, (1.0, 0.85, 0.6), rot=(0, math.pi / 2, 0), shape="RECTANGLE",
          size=2.6, size_y=3.2).data.use_shadow = False


# ------------------------------------------------------------------ people
def build_people(rng, Fh, end, throne):
    out = {}
    # ---- the nobles kneeling and pleading in the west half of the hall (S10a), bowing; the aisle stays clear
    plead = [((3.2, 3.4), 0.3, 1), ((4.1, 4.7), 0.32, 2), ((4.3, 6.2), 0.3, 6), ((-2.4, 2.2), -0.2, 3), ((-2.9, 4.6), -0.25, 4), ((-2.2, 6.8), -0.15, 5)]
    out["kneelers"] = []
    for i, ((x, y), rot, seed) in enumerate(plead):
        ob = sk.make_noble(f"Pleader{i}", Ctx.coll, seed=seed, pose="plead", variant=(i + 1) % 4)
        at_hip(ob, 0.46)
        ob.location = (x, y, 0.46)
        ob.rotation_euler = (0.0, 0.0, rot)
        P(ob)
        f = 1 + rng.randint(0, 40) + Fh["start"]
        amt = rng.uniform(0.1, 0.2)
        while f < Fh["s10_end"]:
            for fx, a in ((f, -0.02), (f + rng.randint(30, 44), -amt)):
                ob.rotation_euler = (a, 0.0, rot)
                ob.keyframe_insert("rotation_euler", frame=fx)
            f += rng.randint(70, 110)
        out["kneelers"].append(ob)
    # ---- standing nobles watching (rows against the walls and a few on the west inner row)
    standing = []
    rows = [(-2.7, y, -math.pi / 2) for y in (-8.0, -6.0, -4.0, -2.0)]
    rows += [(-5.5, y, -math.pi / 2) for y in (-9.0, -7.0, -5.0, -3.0, -1.0, 1.0, 3.0, 5.0)]
    rows += [(2.7, y, math.pi / 2) for y in (-8.0, -6.0, -4.0, -2.0)]
    rows += [(5.5, y, math.pi / 2) for y in (-9.0, -7.2, -5.5, 9.6)]
    rows += [(-3.0, 9.3, -0.5), (3.0, 9.3, 0.5)]
    for i, (x, y, rot) in enumerate(rows):
        pose = "hands_joined" if i % 2 == 0 else "stand_as"
        ob = sk.make_noble(f"Noble{i}", Ctx.coll, seed=20 + i, pose=pose, variant=i % 4,
                           gold="noble_gold" if i % 3 else "belt_gold")
        ob.location = (x, y, DAIS_H if (abs(y - 9.3) < 0.2) else floor_z(x, y))
        ob.rotation_euler.z = rot + rng.uniform(-0.12, 0.12)
        kit.animate_idle(ob, rng, 1, end, amount=0.02)
        P(ob)
        standing.append(ob)
    out["standing"] = standing
    # ---- guards with spears and shields at the west door, the dais and the south door
    guards = []
    spear = sk.make_spear("Lib_Spear", Ctx.coll)
    shield = sk.make_round_shield("Lib_Shield", Ctx.coll)
    kit.hide_source(spear)
    kit.hide_source(shield)
    for i, (x, y, rot) in enumerate(((-5.7, 7.3, -math.pi / 2), (-5.7, 11.3, -math.pi / 2), (-3.1, 10.2, math.pi),
                                     (3.1, 10.2, math.pi), (-1.9, -10.6, 0.0), (1.9, -10.6, 0.0))):
        g = kit.make_figure(f"Guard{i}", Ctx.coll, "ahom", seed=60 + i, pose="stand_as", armed=False)
        g.location = (x, y, DAIS_H if 2 <= i < 4 else 0.0)
        g.rotation_euler.z = rot
        P(g)
        sp = kit.instance(spear, f"Spear{i}", Ctx.coll, (-0.31, 0.06, 0.0))
        sp.parent = g
        sh = kit.instance(shield, f"Shield{i}", Ctx.coll, (0.36, 0.08, 1.0))
        sh.parent = g
        kit.animate_idle(g, rng, 1, end, amount=0.015)
        guards.append(g)
    out["guards"] = guards

    # ---- the king: seated rig (S10a) -> rises (blended over 9 frames) -> standing walker who comes down for the sword
    root, parts = kit.make_rig("KingSeated", Ctx.coll, "ahom_king", seed=3, seated=True, armed=False)
    root.location = (0, 11.1, DAIS_H)
    root.rotation_euler.z = math.pi
    P(root)
    kit.key_pose(parts, 1, kit.ARM_REST_SEATED)

    def key_arm(f, armR=None, armL=None, head=None):
        pose = {}
        if armR:
            pose["armR"] = armR
        if armL:
            pose["armL"] = armL
        if head:
            pose["head"] = head
        kit.key_pose(parts, f, pose)
    t = Fh["start"]
    for (f, a) in ((t + 40, (0.62, 0.1, 0.0)), (t + 95, (1.15, 0.25, 0.25)), (t + 120, (1.15, 0.25, 0.25)), (t + 150, (0.62, 0.1, 0.0))):
        key_arm(f, armR=a)
    for (f, h_) in ((t + 100, (0.0, 0.0, 0.0)), (t + 205, (0.0, 0.0, 0.25)), (t + 245, (0.0, 0.0, -0.25)), (t + 285, (0.0, 0.0, 0.0)),
                    (Fh["rise"] - 12, (0.0, 0.0, 0.0))):
        key_arm(f, head=h_)
    for (f, a) in ((t + 190, (0.62, -0.1, 0.0)), (t + 215, (1.0, -0.4, 0.0)), (t + 260, (0.62, -0.1, 0.0)),
                   (Fh["rise"] - 14, (0.62, -0.1, 0.0)), (Fh["rise"] - 4, (0.7, -0.1, 0.0))):
        key_arm(f, armL=a)
    kit.animate_rig_idle(parts, random.Random(5), t, Fh["rise"] - 16, body=0.012, head=0.0, skip=("head",))
    for ob in [root] + list(parts.values()):
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=1)
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=Fh["rise"])
    out["king_seated"] = root

    kroot, kparts = sk.make_walker_as("KingStanding", Ctx.coll, "ahom_king", seed=3, armed=False)
    kroot.location = (0, 10.1, DAIS_H)
    kroot.rotation_euler.z = math.pi
    P(kroot)
    for ob in [kroot] + list(kparts.values()):
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=1)
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=Fh["rise"])
    kroot.keyframe_insert("location", frame=Fh["rise"])
    kroot.keyframe_insert("rotation_euler", frame=Fh["rise"])
    # the standing king grows up out of the seat over 9 frames (no pop): a low crouch that straightens
    kroot.scale = (1.0, 1.0, 0.62)
    kroot.keyframe_insert("scale", frame=Fh["rise"])
    kroot.scale = (1.0, 1.0, 1.0)
    kroot.keyframe_insert("scale", frame=Fh["rise"] + 9)
    kparts["body"].rotation_euler = (-0.0, 0, 0)
    kparts["body"].keyframe_insert("rotation_euler", frame=Fh["rise"])
    f_walk0 = Fh["king_down"]
    way = [(0.0, 10.1), (0.0, 7.35)]
    kit.animate_walk(kroot, kparts, way, floor_z, start=f_walk0, end=f_walk0 + 100, stride_frames=22, swing=0.28, speed=0.95)
    out["king"] = (kroot, kparts)
    a0, a1 = Fh["hand0"], Fh["hand1"]
    for key, ang in (("armL", 1.05), ("armR", 1.05)):
        kparts[key].rotation_euler = (0.0, 0, 0)
        kparts[key].keyframe_insert("rotation_euler", frame=a0 - 24)
        kparts[key].rotation_euler = (ang, 0.0, 0.0)
        kparts[key].keyframe_insert("rotation_euler", frame=a0 + 10)
        kparts[key].keyframe_insert("rotation_euler", frame=a1 + 18)
        kparts[key].rotation_euler = (0.25, 0.0, 0.0)
        kparts[key].keyframe_insert("rotation_euler", frame=a1 + 54)

    # ---- Lachit: waits behind the east pillars, steps in on "Meet Lachit", stops in the aisle facing the room, walks
    #      up to the dais on "Now the king makes Lachit..." and kneels (the walker crouches over 8 frames before the swap)
    lroot, lparts = sk.make_walker_as("LachitWalker", Ctx.coll, "lachit", seed=1, armed=False)
    P(lroot)
    way1 = [(5.0, 3.0), (2.0, 2.6), (0.2, 2.0)]
    lroot.location = (way1[0][0], way1[0][1], 0.0)
    lroot.rotation_euler.z = math.atan2(way1[1][1] - way1[0][1], way1[1][0] - way1[0][0]) - math.pi / 2
    lroot.keyframe_insert("location", frame=1)
    lroot.keyframe_insert("rotation_euler", frame=1)
    sp1 = 1.5
    n1 = int((math.hypot(3.0, 0.4) + math.hypot(1.8, 0.6)) / sp1 * 24)
    kit.animate_walk(lroot, lparts, way1, floor_z, start=Fh["lachit_go"], end=Fh["lachit_go"] + 200, stride_frames=20,
                     swing=0.3, speed=sp1)
    w2_start = Fh["lachit_walk2"]
    way2 = [(0.2, 2.0), (0.0, 5.9)]
    lroot.location = (way1[-1][0], way1[-1][1], 0.0)
    lroot.keyframe_insert("location", frame=w2_start - 1)
    face_cam = math.atan2(-7.5, 0.1) - math.pi / 2
    lroot.keyframe_insert("rotation_euler", frame=Fh["lachit_go"] + n1)
    lroot.rotation_euler.z = face_cam
    lroot.keyframe_insert("rotation_euler", frame=Fh["lachit_go"] + n1 + 18)
    lroot.keyframe_insert("rotation_euler", frame=w2_start - 14)
    kit.animate_walk(lroot, lparts, way2, floor_z, start=w2_start, end=w2_start + 160, stride_frames=22, swing=0.3, speed=1.2)
    n_walk2 = int(math.hypot(0.2, 3.9) / 1.2 * 24)
    f_kneel = w2_start + n_walk2 + 10
    lroot.scale = (1.0, 1.0, 1.0)
    lroot.keyframe_insert("scale", frame=f_kneel - 10)
    lroot.scale = (1.0, 1.0, 0.64)
    lroot.keyframe_insert("scale", frame=f_kneel - 1)
    for ob in [lroot] + list(lparts.values()):
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=f_kneel - 1)
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=f_kneel)
    lk = kit.make_figure("LachitKneeling", Ctx.coll, "lachit", seed=1, pose="kneel_receive", armed=False)
    at_hip(lk, 0.46)
    lk.location = (0.0, 5.9, 0.46)
    lk.rotation_euler = (0.0, 0.0, 0.0)
    P(lk)
    lk.hide_render = True
    lk.keyframe_insert("hide_render", frame=1)
    lk.hide_render = False
    lk.keyframe_insert("hide_render", frame=f_kneel)
    lk.rotation_euler = (-0.0, 0.0, 0.0)
    lk.keyframe_insert("rotation_euler", frame=f_kneel)
    lk.rotation_euler = (-0.1, 0.0, 0.0)
    lk.keyframe_insert("rotation_euler", frame=f_kneel + 22)
    lk.rotation_euler = (-0.02, 0.0, 0.0)
    lk.keyframe_insert("rotation_euler", frame=f_kneel + 50)
    lk.rotation_euler = (-0.0, 0.0, 0.0)
    lk.keyframe_insert("rotation_euler", frame=f_kneel + 80)
    out["lachit"] = (lroot, lparts, lk)
    out["f_kneel"] = f_kneel

    # ---- the hengdang: hidden, appears in the king's hands, then passes into Lachit's
    sw = sk.make_hengdang("Hengdang", Ctx.coll)
    P(sw)
    sw.rotation_euler = (0.0, 0.0, -math.pi / 2)
    sw.scale = (1.25, 1.25, 1.25)
    hold_k = Vector((-0.02, 7.35 - 0.62, DAIS_H * 0.25 + 1.2))
    hold_l = Vector((0.0, 5.9 + 0.55, 0.78))
    sw.hide_render = True
    sw.keyframe_insert("hide_render", frame=1)
    sw.hide_render = False
    sw.keyframe_insert("hide_render", frame=a0 + 6)
    sw.location = hold_k
    sw.keyframe_insert("location", frame=a0 + 6)
    sw.keyframe_insert("location", frame=a1 - 6)
    sw.location = hold_l
    sw.keyframe_insert("location", frame=a1 + 22)
    sw.keyframe_insert("location", frame=end)
    sw.rotation_euler = (0.0, 0.0, -math.pi / 2)
    sw.keyframe_insert("rotation_euler", frame=a0 + 6)
    out["sword"] = sw
    return out


# ------------------------------------------------------------------ build
def build(coll_root, Fh, rig_coll, seed=5):
    rng = random.Random(seed)
    sk.register_court_palette()
    sk.register_court_poses()
    Ctx.coll = coll_root
    Ctx.root = bpy.data.objects.new("HallRoot", None)
    coll_root.objects.link(Ctx.root)
    Ctx.root.location = (HX, 0.0, 0.0)
    end = Fh["end"]
    info = {}
    build_shell(rng)
    throne = build_dais_and_throne()
    stands = build_furnishings(rng)
    build_outside(rng)
    build_lights(rig_coll, stands)
    info.update(build_people(rng, Fh, end, throne))
    return info
