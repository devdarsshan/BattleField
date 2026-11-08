"""Extra lineup scenes for kit_lineup.py: action strip (in-place actions, rendered at several frames), horses, crowds, boats.
kit_lineup.main() calls register(lineup_module) and merges the shots it returns."""
import math
import os
import sys

import bpy

PI = math.pi


def register(lu):
    sk, kit = lu.sk, lu.kit
    c = bpy.data.collections["Kit"]
    shots, frames = {}, {}

    # ------------------------------------------------------------ action strip (y = 200): one in-place actor per action
    Y = 200.0
    spec = [  # (label, factory, action, kwargs)
        ("walk", lambda: sk.make_actor("A_walk", c, "ahom"), "walk", {}),
        ("march", lambda: sk.make_actor("A_march", c, "mughal"), "march", {}),
        ("run", lambda: sk.make_actor("A_run", c, "ahom"), "run", {}),
        ("carry", lambda: sk.make_actor("A_carry", c, "ahom", armed=False, pose="carry"), "carry", {}),
        ("dig", lambda: sk.make_actor("A_dig", c, "ahom", armed=False, pose="dig"), "dig", {}),
        ("raise", lambda: sk.make_lachit("A_raise", c, rig=True), "raise_sword", {}),
        ("argue", lambda: sk.make_envoy("A_argue", c, rig=True), "argue", {}),
        ("bow", lambda: sk.make_ahom_soldier("A_bow", c, rig=True, armed=False), "bow_head", {}),
    ]
    n = len(spec)
    for i, (label, fac, act, kw) in enumerate(spec):
        rig = fac()
        rig.root.location = ((i - (n - 1) / 2) * 1.7, Y, 0.0)
        rig.root.rotation_euler.z = PI + (0.35 if i % 2 else -0.35)
        sk.animate_action(rig, act, 1, 160, **kw)
    shots["actions"] = ((0.0, Y - 11.5, 1.5), (0.0, Y, 0.95), 35.0)
    for f in (1, 7, 13, 19, 25, 31, 45, 70):
        shots[f"actions_f{f}"] = shots["actions"]
        frames[f"actions_f{f}"] = f

    # ------------------------------------------------------------ kneeling / seated actors (y = 230)
    Y2 = 230.0
    spec2 = [
        ("plead", lambda: sk.make_noble("P_plead", c, pose="plead"), None),
    ]
    pl = sk.make_actor("R_plead", c, "ahom", armed=False, pose="plead")
    pl.root.location = (-2.5, Y2, 0.0)
    pl.root.rotation_euler.z = PI + 0.3
    sk.animate_action(pl, "plead", 1, 160)
    wb = sk.make_actor("R_wipe", c, "ahom", armed=False, pose="kneel_tend")
    wb.root.location = (0.0, Y2, 0.0)
    wb.root.rotation_euler.z = PI - 0.3
    sk.animate_action(wb, "wipe_brow", 1, 160)
    rw = sk.make_actor("R_row", c, "ahom_rower", armed=False, pose="row")
    rw.root.location = (2.5, Y2, 0.5)
    rw.root.rotation_euler.z = PI + 0.2
    sk.animate_action(rw, "row", 1, 160)
    shots["seated"] = ((0.0, Y2 - 8.0, 1.3), (0.0, Y2, 0.7), 35.0)
    for f in (1, 11, 21, 31):
        shots[f"seated_f{f}"] = shots["seated"]
        frames[f"seated_f{f}"] = f

    # ------------------------------------------------------------ horses (y = 260)
    Y3 = 260.0
    for i, (rd, coat, act, ph) in enumerate([("rajput", "horse_brown", "gallop", 0.0), ("ram_singh", "horse_white", "trot", 0.0),
                                              ("mughal", "horse_brown", "gallop", 0.37)]):
        h = sk.make_mounted_rig(f"H_{i}", c, rider=rd, coat=coat)
        h.root.location = ((i - 1) * 4.0, Y3, 0.0)
        h.root.rotation_euler.z = PI + 0.9
        sk.animate_action(h, act, 1, 160, phase=ph)
    shots["horses"] = ((0.0, Y3 - 11.0, 2.2), (0.0, Y3, 1.2), 35.0)
    for f in (1, 5, 9, 13):
        shots[f"horses_f{f}"] = shots["horses"]
        frames[f"horses_f{f}"] = f

    # ------------------------------------------------------------ hero shots (G size, 640x360 judgement) at y = 300
    HX, HY = -100.0, 300.0
    lach = sk.make_lachit("H_lachit", c, rig=True)
    lach.root.location = (HX, HY, 0)
    lach.root.rotation_euler.z = PI - 0.3
    sk.animate_action(lach, "raise_sword", 10, 160)
    kng = sk.make_king("H_king", c, umbrella=True, rig=True)
    kng.root.location = (HX + 8, HY, 0)
    kng.root.rotation_euler.z = PI + 0.25
    sk.animate_action(kng, "idle", 1, 160)
    mu = sk.make_mughal_soldier("H_mughal", c, rig=True)
    mu.root.location = (HX + 14, HY, 0)
    mu.root.rotation_euler.z = PI + 0.2
    sk.animate_action(mu, "march", 1, 160)
    aho = sk.make_ahom_soldier("H_ahom", c, rig=True)
    aho.root.location = (HX + 16, HY, 0)
    aho.root.rotation_euler.z = PI - 0.4
    sk.animate_action(aho, "run", 1, 160)
    rs = sk.make_ram_singh("H_ram", c, rig=True)
    rs.root.location = (HX + 24, HY, 0)
    rs.root.rotation_euler.z = PI + 0.6
    sk.animate_action(rs, "trot", 1, 160)
    shots["hero_lachit"] = ((HX + 2.2, HY - 5.2, 1.5), (HX, HY, 1.15), 35.0, 3.5)
    shots["hero_king"] = ((HX + 8 + 1.8, HY - 5.6, 1.6), (HX + 8, HY, 1.2), 35.0, 3.5)
    shots["hero_duel"] = ((HX + 15, HY - 6.5, 1.5), (HX + 15, HY, 1.1), 35.0, 3.5)
    shots["hero_ram"] = ((HX + 24 + 3.5, HY - 7.5, 1.8), (HX + 24, HY, 1.4), 35.0, 3.5)
    for k, f in (("hero_lachit", 40), ("hero_king", 10), ("hero_duel", 20), ("hero_ram", 20)):
        frames[k] = f

    # ------------------------------------------------------------ props in hands + climbing (y = 340)
    PY = 340.0
    b1 = sk.make_ahom_soldier("P_banner", c, rig=True, armed=False)
    sk.give_prop(b1, "banner", colour="flag_red")
    b1.root.location = (-4.5, PY, 0)
    b1.root.rotation_euler.z = PI - 0.3
    sk.animate_action(b1, "wave_banner", 1, 160)
    b2 = sk.make_mughal_soldier("P_banner2", c, rig=True, armed=False)
    sk.give_prop(b2, "banner", colour="flag_green")
    b2.root.location = (-2.5, PY, 0)
    b2.root.rotation_euler.z = PI + 0.3
    sk.animate_action(b2, "wave_banner", 1, 160, phase=0.4)
    t1 = sk.make_ahom_soldier("P_torch", c, rig=True, armed=False)
    sk.give_prop(t1, "torch", hand="armL")
    t1.root.location = (-0.5, PY, 0)
    t1.root.rotation_euler.z = PI + 0.5
    sk.animate_action(t1, "march", 1, 160)
    e1 = sk.make_envoy("P_scroll", c, rig=True)
    sk.give_prop(e1, "scroll")
    e1.root.location = (1.5, PY, 0)
    e1.root.rotation_euler.z = PI - 0.4
    sk.animate_action(e1, "argue", 1, 160)
    lad = sk.make_ladder("P_ladder", c, length=4.5)
    lad.location = (4.0, PY + 0.3, 0)
    lad.rotation_euler = (-0.25, 0, 0)
    lad.rotation_euler.z = 0
    cl = sk.make_ahom_soldier("P_climb", c, rig=True, armed=False)
    cl.root.location = (4.0, PY + 0.55, 1.5)
    cl.root.rotation_euler = (-0.25, 0, PI)
    sk.animate_action(cl, "climb", 1, 160)
    shots["props"] = ((0.0, PY - 9.5, 1.6), (0.0, PY, 1.3), 35.0)
    shots["props_f"] = shots["props"]
    for f in (1, 12, 24):
        shots[f"props_f{f}"] = shots["props"]
        frames[f"props_f{f}"] = f

    # ------------------------------------------------------------ gun effects, sick recline, old vs young (y = 380)
    GY = 380.0
    for i, fn in enumerate(["uncle", "udayaditya", "envoy", "lachit"]):
        f = getattr(sk, "make_" + fn)(f"O_{fn}", c)
        f.location = (-8.0 + i * 1.6, GY, 0)
        f.rotation_euler.z = PI + 0.15
    shots["old_young"] = ((-5.6, GY - 5.5, 1.5), (-5.6, GY, 1.1), 50.0)
    shots["uncle_face"] = ((-8.0 + 0.7, GY - 2.3, 1.75), (-8.0, GY, 1.7), 55.0)
    rec = sk.make_lachit("O_rec", c, sick=True, pose="recline")
    rec.location = (6.0, GY, 0)
    rec.rotation_euler.z = -PI / 2
    shots["recline"] = ((6.0 - 0.2, GY - 4.0, 2.6), (6.0, GY + 0.3, 0.5), 40.0)
    shots["recline_side"] = ((6.0 + 3.6, GY + 0.1, 1.2), (6.0, GY + 0.1, 0.5), 40.0)
    cn = kit.make_cannon("O_cannon", c)
    cn.location = (14.0, GY, 0)
    cn.rotation_euler.z = PI / 2
    fl, puffs = sk.fire_gun(c, (14.0 - 1.65, GY, 0.955), (-1, 0, 0), frame=10, size=1.6)
    shots["fire"] = ((14.0 - 3.5, GY - 7.0, 1.6), (14.0 - 2.0, GY, 1.0), 35.0)
    for k, f in (("fire_f10", 10), ("fire_f12", 12), ("fire_f30", 30), ("fire_f60", 60)):
        shots[k] = shots["fire"]
        frames[k] = f

    try:
        import kit_lineup_hero as kh
        s3, f3 = kh.register(lu)
        shots.update(s3)
        frames.update(f3)
    except ImportError:
        pass
    try:
        import kit_lineup_crowd as kc
        s2, f2 = kc.register(lu)
        shots.update(s2)
        frames.update(f2)
    except ImportError:
        pass
    return {"shots": shots, "frames": frames}
