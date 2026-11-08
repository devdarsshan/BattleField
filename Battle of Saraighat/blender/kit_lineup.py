"""Lineup scene for saraighat_kit.py: every asset side by side on plain ground / flat river water,
house sky + warm sun from colachel_world, small EEVEE stills.

Run headless (writes renders/kit_*.png next to this file):
  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --factory-startup -P kit_lineup.py
Only some shots:  ... -P kit_lineup.py -- figs_a boats
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import saraighat_kit as sk          # noqa: E402  (also puts the Colachel kit on sys.path)
import colachel_kit as kit          # noqa: E402
import colachel_world as cw         # noqa: E402
import saraighat_look as film_look  # noqa: E402

T, S, Rz = kit.T, kit.S, kit.Rz
OUT = os.path.join(HERE, "renders")
os.makedirs(OUT, exist_ok=True)

WATER_Y = (150.0, 290.0)            # the river strip (world Y); everything else is land
for k, v in {"ground_lineup": (0.55, 0.56, 0.33), "river": (0.50, 0.56, 0.50)}.items():
    kit.PALETTE.setdefault(k, v)


def ground(coll):
    mb = kit.MB()
    big = 400.0
    y0, y1 = WATER_Y
    mb.box(T(0, (-big + y0) / 2, -0.15) @ S(2 * big, y0 + big, 0.3), "ground_lineup")
    mb.box(T(0, (y1 + big) / 2, -0.15) @ S(2 * big, big - y1, 0.3), "ground_lineup")
    ob = mb.obj("Ground", coll)
    w = kit.MB()
    w.box(T(0, (y0 + y1) / 2, -0.5) @ S(2 * big, y1 - y0, 1.0), "river")
    w.obj("Water", coll)
    return ob


def look_at(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_camera(coll, loc, target, lens=35.0):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.clip_end = 2000
    cam = bpy.data.objects.new("Cam", cd)
    coll.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    bpy.context.scene.camera = cam
    return cam


def put(ob, loc, rot=0.0):
    ob.location = loc
    ob.rotation_euler.z = rot
    return ob


def build():
    kit.reset_scene()
    sk.register_palette()
    root = kit.new_collection("Lineup")
    rig = kit.new_collection("Rig", root)
    cw.setup_world()
    sun = cw.add_sun(rig, direction=(0.45, 0.6, -0.55), energy=6.5)
    ground(root)
    c = kit.new_collection("Kit", root)

    # ---- zone A: named characters (y = 0), facing the camera (rot_z = pi turns +Y toward -Y)
    A0 = (0.0, 0.0)
    for i, (nm, kind) in enumerate([("Lachit", "lachit"), ("Chakradhwaj", "ahom_king"), ("Udayaditya", "ahom_prince"),
                                    ("Atan", "atan"), ("RamSingh", "ram_singh")]):
        f = kit.make_figure(nm, c, kind, seed=1, pose="stand")
        put(f, (A0[0] + i * 2.0 - 7.2, A0[1], 0), math.pi + 0.15)
    m = sk.make_munawwar("Munawwar", c)
    put(m, (A0[0] + 5 * 2.0 - 5.8, A0[1] + 0.2, 0), math.pi + 0.2)

    # ---- zone B: soldiers, sick Lachit, mounted riders (y = 40)
    B0 = (0.0, 40.0)
    x = -9.5
    f = kit.make_figure("AhomSoldier", c, "ahom", seed=3); put(f, (x, B0[1], 0), math.pi + 0.1); x += 1.8
    f = kit.make_figure("AhomRower", c, "ahom_rower", seed=3, pose="sit"); put(f, (x, B0[1], 0.5), math.pi + 0.1); x += 1.8
    f = kit.make_figure("MughalSoldier", c, "mughal", seed=4); put(f, (x, B0[1], 0), math.pi + 0.15); x += 1.8
    f = kit.make_figure("RajputFoot", c, "rajput", seed=5); put(f, (x, B0[1], 0), math.pi + 0.15); x += 2.8
    f = sk.make_lachit_sick("LachitSick", c); put(f, (x + 0.3, B0[1] + 0.9, 0.0), math.pi / 2 + 0.0)  # bolster at the viewer's left
    x += 3.6
    mh = sk.make_mounted("Rajput", c, rider="rajput", coat="horse_brown"); put(mh, (x + 0.6, B0[1], 0), math.pi + 0.5); x += 3.4
    mh = sk.make_mounted("RamSinghHorse", c, rider="ram_singh", coat="horse_white"); put(mh, (x + 0.8, B0[1], 0), math.pi + 0.5)

    # ---- zone C: works (y = -60 .. ) shelter, rampart, fort, ladder, torch
    C0 = (0.0, -60.0)
    sh = sk.make_thatch_shelter("Shelter", c, mat_floor=False); put(sh, (C0[0] - 20, C0[1], 0), 0.0)
    sick = sk.make_lachit_sick("ShelterLachit", c); put(sick, (C0[0] - 19.9, C0[1] + 0.05, 0.12), -math.pi / 2)
    att1 = kit.make_figure("Attendant1", c, "ahom", seed=7, pose="sit_lean", armed=False); put(att1, (C0[0] - 21.25, C0[1] + 1.0, 0.12), math.pi + 0.15)
    att2 = kit.make_figure("Attendant2", c, "ahom", seed=8, pose="sit", armed=False); put(att2, (C0[0] - 18.3, C0[1] + 0.85, 0.12), math.pi + 0.55)
    rp = sk.make_palisade_rampart("Rampart", c, length=26, gap=(2.0, 6.5), workers=True); put(rp, (C0[0] - 4, C0[1] + 6, 0), -math.pi / 2)
    ft = sk.make_hill_fort("Fort", c, flag="red"); put(ft, (C0[0] + 17, C0[1] + 4, 0), 0.0)
    ft2 = sk.make_hill_fort("FortG", c, flag="green", w=10, d=8); put(ft2, (C0[0] + 40, C0[1] + 4, 0), 0.0)
    ld = sk.make_ladder("Ladder", c); put(ld, (C0[0] + 10, C0[1] - 8, 0)); ld.rotation_euler.x = -0.3
    tc = sk.make_torch("Torch", c); put(tc, (C0[0] + 12, C0[1] - 8, 0))

    # ---- zone D: boats on the river
    D0 = (0.0, 200.0)
    mu, _ = sk.make_mughal_boat("MughalBoat", c); put(mu, (D0[0], D0[1], 0), -math.pi / 2)
    ah, _ = sk.make_ahom_boat("AhomBoat", c, length=9.0, prow_kind="lachit"); put(ah, (D0[0] + 24, D0[1] - 22, 0), math.pi / 2 + 0.25)
    ah2, _ = sk.make_ahom_boat("AhomBoat2", c, length=9.0, seed=5); put(ah2, (D0[0] + 33, D0[1] - 27, 0), math.pi / 2 + 0.18)
    ah3, _ = sk.make_ahom_boat("AhomBoat3", c, length=9.0, seed=6); put(ah3, (D0[0] + 30, D0[1] - 17, 0), math.pi / 2 + 0.3)
    br, _ = sk.make_boat_bridge("Bridge", c, n=5, seed=3); put(br, (D0[0] - 25, D0[1] + 40, 0), 0.0)

    # ---- zone E: figure close-ups (y = -200): every kind in a row, and the S01a sickbed group
    E0 = (0.0, -200.0)
    row = [("ahom", "stand", 3), ("ahom", "point", 4), ("ahom_rower", "sit", 5), ("lachit", "stand", 1),
           ("ahom_king", "stand", 1), ("ahom_prince", "stand", 1), ("atan", "stand", 1), ("ram_singh", "stand", 1),
           ("mughal", "stand", 4), ("rajput", "stand", 5)]
    for i, (kind, pose, sd) in enumerate(row):
        f = kit.make_figure(f"Row_{kind}_{pose}_{i}", c, kind, seed=sd, pose=pose)
        put(f, (E0[0] - 7.0 + i * 1.55, E0[1], 0.5 if pose == "sit" else 0.0), math.pi + 0.15)
    g = (E0[0] + 20.0, E0[1])                                                    # sickbed group (S01a layout)
    sick = sk.make_lachit_sick("GroupLachit", c, sword=True); put(sick, (g[0] + 0.1, g[1] + 0.1, 0.0), -math.pi / 2)
    a1 = kit.make_figure("GroupAtt1", c, "ahom", seed=7, pose="kneel_tend", armed=False)    # hand to his forehead
    put(a1, (g[0] - 1.03, g[1] + 0.80, 0.03), math.pi)
    a2 = kit.make_figure("GroupAtt2", c, "ahom", seed=8, pose="sit_bowl", armed=False)
    put(a2, (g[0] + 1.9, g[1] + 0.8, 0.03), 1.75)
    pot = sk.make_clay_pot("GroupPot", c, scale=0.8); put(pot, (g[0] + 1.15, g[1] + 1.15, 0.03))
    # poses by name (extra row, behind the sickbed group)
    for i, pose in enumerate(["kneel", "kneel_tend", "kneel_tend_L", "sit_cross", "sit_bowl", "sit_rest", "row", "bench"]):
        f = kit.make_figure(f"Pose_{pose}", c, "ahom", seed=9 + i, pose=pose, armed=False)
        put(f, (E0[0] - 7.0 + i * 1.7, E0[1] + 14.0, 0.0), math.pi + 0.15)
    for i, pose in enumerate(["kneel_tend", "sit_bowl", "row"]):                  # solo figures for side views
        f = kit.make_figure(f"Solo_{pose}", c, "lachit" if i == 2 else "ahom", seed=9, pose=pose, armed=False)
        put(f, (E0[0] - 12.0 - 3.0 * i, E0[1] + 40.0, 0.0), math.pi)
    return c


SHOTS = {
    "figs_side0": ((-12.0 + 4.5, -160.0, 0.9), (-12.0, -160.0, 0.8), 35.0),
    "figs_side1": ((-15.0 + 4.5, -160.0, 0.7), (-15.0, -160.0, 0.5), 35.0),
    "figs_side2": ((-18.0 + 4.5, -160.0, 0.9), (-18.0, -160.0, 0.6), 35.0),
    "figs_row": ((-1.5, -208.0, 1.7), (-1.5, -200.0, 1.0), 35.0),
    "figs_row_a": ((-4.5, -204.0, 1.9), (-4.5, -200.0, 1.0), 40.0),
    "figs_row_b": ((2.5, -204.0, 1.9), (2.5, -200.0, 1.0), 40.0),
    "figs_group": ((20.0 - 1.2, -200.0 - 3.6, 2.9), (20.0 + 0.2, -199.4, 0.3), 35.0),
    "figs_poses": ((-1.0, -196.0, 1.8), (-1.0, -186.0, 0.5), 24.0),
    "figs_row_L": ((-4.0, -209.0, 1.6), (-4.0, -200.0, 1.0), 36.0),
    "figs_row_R": ((3.0, -209.0, 1.6), (3.0, -200.0, 1.0), 36.0),
    "figs_group_side": ((20.0 - 1.9, -200.0 + 5.0, 1.5), (20.0 - 1.1, -199.8, 0.45), 40.0),
    "figs_s01a": ((20.0 + 2.1, -200.0 - 3.3, 2.9), (20.0 + 0.35, -199.5, 0.3), 36.0),
    "figs_face": ((-7.0 + 0.55, -200.0 - 1.5, 1.68), (-7.0, -200.0, 1.62), 55.0),
    "figs_lface": ((19.25 + 0.2, -200.0 - 1.1, 0.95), (19.25, -199.9, 0.25), 45.0),
    "figs_soldier": ((-7.0 + 1.3, -200.0 - 4.2, 1.2), (-7.0, -200.0, 0.95), 40.0),
    "figs_group_close": ((20.0 - 1.0, -200.0 - 2.9, 2.0), (20.0 - 0.1, -199.5, 0.35), 40.0),
    # name: (camera location, target, lens)
    "figs_a": ((0.0, -13.0, 1.9), (0.0, 0.0, 1.1), 27.0),
    "figs_mun": ((5.0, -6.0, 1.6), (4.2, 0.0, 1.1), 35.0),
    "figs_c": ((-3.0, -6.0, 1.6), (-3.0, 0.0, 1.2), 35.0),
    "figs_b": ((0.0, 17.5, 3.2), (0.0, 40.0, 1.3), 35.0),
    "boats": ((14.0, 138.0, 11.0), (14.0, 200.0, 3.0), 35.0),
    "boats_close": ((10.0, 168.0, 5.0), (6.0, 190.0, 3.0), 35.0),
    "boats_3q": ((30.0, 172.0, 13.0), (-2.0, 198.0, 3.0), 35.0),
    "figs_b1": ((-6.8, 33.0, 1.6), (-6.8, 40.0, 1.0), 35.0),
    "figs_b2": ((5.0, 31.0, 3.0), (5.0, 40.0, 0.9), 30.0),
    "sick": ((-1.0, 36.0, 3.0), (-1.0, 40.9, 0.2), 35.0),
    "ahom_close": ((24.0, 166.0, 2.6), (24.0, 178.0, 0.6), 35.0),
    "shelter": ((-20.0, -70.0, 2.4), (-20.0, -60.0, 1.2), 30.0),
    "bridge": ((-36.0, 215.0, 15.0), (-25.0, 240.0, 0.5), 35.0),
    "shelter_scene": ((-20.0, -66.5, 1.3), (-20.0, -59.8, 0.55), 28.0),
    "workers": ((-3.0, -74.0, 9.0), (-3.0, -54.0, 1.0), 35.0),
    "house_boats": ((-34.0, 226.0, 11.0), (2.0, 196.0, 3.0), 35.0),
    "works": ((6.0, -112.0, 11.0), (6.0, -56.0, 2.0), 35.0),
    "works_close": ((-10.0, -84.0, 3.5), (-8.0, -60.0, 1.5), 35.0),
}


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(SHOTS)
    names = names or list(SHOTS)
    build()
    sc = cw.setup_render(960, 540, 16)
    film_look.apply(sc, "outdoor")
    sc.eevee.use_volumetric_shadows = False
    rig = bpy.data.collections["Rig"]
    cam = None
    sun = bpy.data.objects["Sun"]
    sun0 = (sun.rotation_euler.copy(), sun.data.energy)
    for n in names:
        loc, tgt, lens = SHOTS[n]
        haze = None
        if n.startswith("house"):                       # the house sky, sun and haze box from colachel_world
            sun.rotation_euler = Vector((0.7, -0.45, -0.38)).normalized().to_track_quat("-Z", "Y").to_euler()
            sun.data.energy = 8.0
            haze = cw.add_haze(rig, density=0.0008)
        else:
            sun.rotation_euler, sun.data.energy = sun0
        if cam:
            bpy.data.objects.remove(cam, do_unlink=True)
        cam = add_camera(rig, loc, tgt, lens)
        sc.render.filepath = os.path.join(OUT, f"kit_{n}.png")
        bpy.ops.render.render(write_still=True)
        if haze:
            bpy.data.objects.remove(haze, do_unlink=True)
        print("rendered", sc.render.filepath)


if __name__ == "__main__":
    main()
