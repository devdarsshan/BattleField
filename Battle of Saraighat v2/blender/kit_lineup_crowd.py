"""Crowd / fleet scenes for kit_lineup (H shots)."""
import math
import importlib
import os

import bpy

PI = math.pi


def register(lu):
    cm = importlib.import_module("crowd_dev" if os.environ.get("KIT_DEV") == "1" else "crowd")
    c = bpy.data.collections["Kit"]
    shots, frames = {}, {}
    X0, Y0 = 400.0, 0.0                       # a plain area away from the other lineup rows
    # Ahom block marching east -> faces +X; Mughal block facing it; Rajput cavalry charging in from the south
    a = cm.formation(c, "ahom", rows=14, cols=30, spacing=(1.0, 1.05), origin=(X0 - 30, Y0, 0), heading=-PI / 2, jitter=0.15,
                     seed=1, action="march", scale=1.3)
    m = cm.formation(c, "mughal", rows=12, cols=30, spacing=(1.05, 1.1), origin=(X0 + 14, Y0, 0), heading=PI / 2, jitter=0.15,
                     seed=2, action="idle", scale=1.3)
    r = cm.formation(c, "rajput_cav", rows=3, cols=16, spacing=(2.0, 3.0), origin=(X0 - 10, Y0 - 60, 0), heading=0.0, jitter=0.25,
                     seed=3, action="gallop", scale=1.25)
    cm.move_formation(a, [(X0 - 30, Y0), (X0 - 8, Y0)], 1, 120)
    cm.move_formation(r, [(X0 - 10, Y0 - 60), (X0 - 10, Y0 - 20)], 1, 120, dust=True)
    w = cm.formation(c, "worker", rows=3, cols=12, spacing=(1.6, 1.6), origin=(X0 + 60, Y0 - 40, 0), heading=PI, seed=4, action="dig")
    cm.formation(c, "worker", rows=2, cols=10, spacing=(1.6, 1.6), origin=(X0 + 60, Y0 - 52, 0), heading=-PI / 2, seed=5, action="carry")
    cm.move_formation(cm.formation(c, "ahom_cav", rows=2, cols=6, spacing=(2.4, 3.2), origin=(X0 + 20, Y0 - 90, 0), heading=0.0, seed=6, action="trot"),
                      [(X0 + 20, Y0 - 90), (X0 + 20, Y0 - 60)], 1, 120)
    shots["crowd_H"] = ((X0 - 10, Y0 - 70, 45.0), (X0 - 10, Y0 - 5, 0.0), 40.0, 1.0)
    shots["crowd_H2"] = ((X0 - 10, Y0 - 100, 16.0), (X0 - 10, Y0 - 40, 0.0), 35.0, 1.4)
    frames["crowd_H2"] = 70
    shots["crowd_G"] = ((X0 - 8.0, Y0 - 44, 2.6), (X0 - 10, Y0 - 18, 1.0), 30.0)
    shots["crowd_foot"] = ((X0 - 20, Y0 - 16, 3.5), (X0 - 14, Y0, 1.2), 30.0)
    shots["crowd_work"] = ((X0 + 60, Y0 - 62, 6.0), (X0 + 60, Y0 - 44, 0.8), 35.0)
    for k in ("crowd_H", "crowd_G", "crowd_foot", "crowd_work"):
        frames[k] = 61
    # ---- boats on a river patch (x = 700)
    BX, BY = 700.0, 0.0
    w = lu.kit.MB()
    w.box(lu.T(BX, BY, -0.45) @ lu.S(400, 400, 1.0), "river")
    w.obj("RiverPatch", c)
    ab, aoars = lu.sk.make_ahom_boat("AB_main", c, length=9.0, prow_kind="lachit")
    ab.location = (BX - 8, BY - 20, 0)
    ab.rotation_euler.z = PI / 2 + 0.3
    lu.sk.animate_boat_rowing(ab, aoars, 1, 200)
    mb_, moars = lu.sk.make_mughal_boat("MB_main", c)
    mb_.location = (BX + 4, BY + 15, 0)
    mb_.rotation_euler.z = -PI / 2 + 0.25
    lu.sk.animate_boat_rowing(mb_, moars, 1, 200)
    cm.fleet(c, "ahom", n=14, origin=(BX - 30, BY + 120, 0), heading=PI / 2, spacing=(7, 12), cols=7, seed=3, f0=1, f1=200,
             path=[(BX - 30, BY + 120), (BX - 90, BY + 120)])
    shots["boats_G"] = ((BX - 8 - 6, BY - 32, 2.4), (BX - 8, BY - 20, 0.9), 28.0, 3.0)
    shots["boats_Gm"] = ((BX - 30, BY - 10, 8.0), (BX + 4, BY + 15, 3.0), 30.0, 3.0)
    shots["boats_H"] = ((BX - 30, BY + 40, 60.0), (BX - 40, BY + 118, 0.0), 40.0, 1.0)
    for k in ("boats_G", "boats_Gm", "boats_H"):
        frames[k] = 50
    print("crowd objects", cm.triangles("ahom", "march"), cm.triangles("mughal"), cm.triangles("rajput_cav", "gallop"))
    return shots, frames
