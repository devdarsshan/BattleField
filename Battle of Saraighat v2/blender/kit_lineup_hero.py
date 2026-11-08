"""Hero (close-up) figures for kit_lineup: full-size 1280x720 close-ups from G-shot distance.

  LINEUP_RES=1280x720 bash bl.sh -b -P kit_lineup.py -- hh_lachit hh_lachit_face hh_lying hh_attend ...
Camera 1.2-2.5 m away, 35 mm, like the S01 close shot."""
import math

import bpy

PI = math.pi


def register(lu):
    sk, kit = lu.sk, lu.kit
    c = bpy.data.collections["Kit"]
    shots, frames = {}, {}
    Y = 500.0
    items = [
        ("lachit", lambda n: sk.make_lachit(n, c, hero=True)),
        ("uncle", lambda n: sk.make_uncle(n, c, hero=True)),
        ("king", lambda n: sk.make_king(n, c, umbrella=True, hero=True)),
        ("ram", lambda n: sk.make_ram_singh(n, c, mounted=False, hero=True)),
        ("envoy", lambda n: sk.make_envoy(n, c, hero=True)),
        ("atan", lambda n: sk.make_atan(n, c, hero=True)),
        ("uday", lambda n: sk.make_udayaditya(n, c, hero=True)),
        ("soldier", lambda n: sk.make_ahom_soldier(n, c, hero=True)),
    ]
    for i, (k, f) in enumerate(items):
        ob = f("HERO_" + k)
        ob.location = (i * 3.0, Y, 0)
        ob.rotation_euler.z = PI + 0.25
        shots[f"hh_{k}"] = ((i * 3.0 + 1.1, Y - 2.4, 1.3), (i * 3.0, Y, 1.0), 35.0)
        shots[f"hh_{k}_face"] = ((i * 3.0 + 0.55, Y - 1.25, 1.72), (i * 3.0, Y, 1.62), 35.0)
    # Ram Singh at a low desk, bowed Lachit, mounted Ram Singh
    dx, dy = 12.0, Y + 12.0
    desk = kit.MB()
    desk.box(kit.T(0, 0, 0.2) @ kit.S(1.2, 0.7, 0.4), "post")
    desk.box(kit.T(0, 0, 0.42) @ kit.S(1.3, 0.8, 0.04), "plank")
    d_ = desk.obj("HERO_desk", c)
    d_.location = (dx, dy + 0.65, 0)
    rd = sk.make_ram_singh("HERO_ramdesk", c, mounted=False, pose="desk_bow", hero=True, face="stern")
    rd.location = (dx, dy + 1.5, 0)
    rd.rotation_euler.z = PI
    shots["hh_desk"] = ((dx + 1.1, dy - 0.7, 1.15), (dx, dy + 1.5, 0.8), 35.0)
    bw = sk.make_lachit("HERO_bow", c, rig=True, hero=True, face="calm")
    bw.root.location = (dx + 6, dy, 0)
    bw.root.rotation_euler.z = PI + 0.3
    sk.animate_action(bw, "bow_head", 10, 80, amp=1.3)
    shots["hh_bow"] = ((dx + 6 + 1.2, dy - 2.6, 0.8), (dx + 6, dy, 1.1), 35.0)
    frames["hh_bow"] = 50
    rm = sk.make_ram_singh("HERO_ramhorse", c, hero=True)
    rm.location = (dx + 12, dy, 0)
    rm.rotation_euler.z = PI + 0.7
    shots["hh_ramhorse"] = ((dx + 12 + 3.4, dy - 4.6, 1.7), (dx + 12, dy, 2.2), 35.0)
    sw = sk.make_hengdang("HERO_sword", c)
    sw.location = (-40.0, Y, 0.5)
    sw.rotation_euler = (0, 0, 0.3)
    sc_ = sk.make_hengdang("HERO_sheath", c, scabbard=True)
    sc_.location = (-40.0, Y + 0.3, 0.2)
    sc_.rotation_euler = (0, 0, 0.3)
    shots["hh_sword"] = ((-39.2, Y - 1.3, 1.1), (-39.8, Y + 0.5, 0.35), 40.0)
    # S01 group: Lachit lying on the mat, two attendants
    gx, gy = -20.0, Y
    lie = sk.make_lachit("HERO_lie", c, sick=True, pose="lie", hero=True)
    lie.location = (gx, gy, 0)
    lie.rotation_euler.z = -PI / 2
    a1 = sk.make_actor("HERO_att1", c, "ahom", seed=7, armed=False, pose="kneel_tend", hero=True, face="calm")
    a1.root.location = (gx - 1.03, gy + 0.80, 0.03)
    a1.root.rotation_euler.z = PI
    sk.animate_action(a1, "wipe_brow", 1, 120)
    a2 = sk.make_actor("HERO_att2", c, "ahom", seed=8, armed=False, pose="sit_bowl", hero=True, face="calm")
    a2.root.location = (gx + 1.9, gy + 0.8, 0.03)
    a2.root.rotation_euler.z = 1.75
    pot = sk.make_clay_pot("HERO_pot", c, scale=0.8)
    pot.location = (gx + 1.15, gy + 1.15, 0.03)
    shots["hh_lying"] = ((gx - 1.6, gy - 1.9, 1.3), (gx - 0.4, gy + 0.2, 0.3), 35.0)
    shots["hh_lying_face"] = ((gx - 0.6, gy - 1.5, 0.8), (gx - 1.0, gy, 0.25), 35.0)
    shots["hh_attend"] = ((gx + 0.2, gy - 2.4, 1.6), (gx + 0.2, gy + 0.6, 0.5), 35.0)
    shots["hh_lying_top"] = ((gx + 0.4, gy - 2.6, 2.6), (gx + 0.2, gy + 0.2, 0.2), 35.0)
    rec = sk.make_lachit("HERO_rec", c, sick=True, pose="recline", hero=True)
    rec.location = (gx - 8, gy, 0)
    rec.rotation_euler.z = -PI / 2
    shots["hh_recline"] = ((gx - 8 - 1.5, gy - 2.2, 1.4), (gx - 8, gy + 0.1, 0.45), 35.0)
    for k in list(shots):
        if k.startswith("hh_attend"):
            frames[k] = 30
    return shots, frames
