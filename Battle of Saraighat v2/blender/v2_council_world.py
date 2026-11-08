"""v2 council set: Ahom palace hall in Garhgaon for beat S24 (the king doubts; meet Atan Burhagohain).

Reuses the court hall from v2_court_world.py / court_world.py (same hall, same king Chakradhwaj Singha).
Staging for S24:
  - King Chakradhwaj Singha on the throne on the dais, holding the thin unrolled letter at chest height.
  - Atan Burhagohain (chief minister: older, grey beard, plain white robe with red-edged vest, calm).
  - Standing nobles in rows along the pillars.
  - Royal red umbrella over the throne on its own stand (no confusing figures behind the throne).
  - Guards at the dais and doors.
  - Letter prop: thin unrolled cream paper sheet with curled top/bottom edges, held in both hands.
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
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import saraighat_kit as sk                      # noqa: E402
import colachel_kit as kit                      # noqa: E402
import assam_flora as fl                        # noqa: E402
import court_world as cwd                        # noqa: E402
import v2_court_world as w2                      # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz   # noqa: E402

HX = cwd.HX
DAIS_H = cwd.DAIS_H
SEAT_DZ = w2.SEAT_DZ
floor_z = cwd.floor_z


# ------------------------------------------------------------------ letter prop
def make_letter(name, coll, w=0.30, h=0.22):
    """Small unrolled letter: thin blank cream paper sheet with gentle curls at top and bottom."""
    mb = MB(bevel=0.0)
    m = kit.mat("paper_cream", (0.95, 0.86, 0.64))
    if hasattr(m, "node_tree") and m.node_tree:
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Roughness"].default_value = 0.88
            bsdf.inputs["Specular IOR Level"].default_value = 0.15

    # Build thin curved sheet: double-sided quads across height with gentle curls
    ny = 12
    hw = w / 2.0
    hh = h / 2.0
    verts = []
    for i in range(ny + 1):
        v = (i / ny) * 2.0 - 1.0  # -1 to +1
        y = v * hh
        if v > 0.6:
            cv = (v - 0.6) / 0.4
            z = cv * cv * 0.016
        elif v < -0.6:
            cv = (-v - 0.6) / 0.4
            z = -cv * cv * 0.014
        else:
            z = 0.0
        verts.append((y, z))

    for i in range(ny):
        y0, z0 = verts[i]
        y1, z1 = verts[i + 1]
        p1 = (-hw, y0, z0)
        p2 = (hw, y0, z0)
        p3 = (hw, y1, z1)
        p4 = (-hw, y1, z1)
        mb.face([mb.bm.verts.new(p) for p in (p1, p2, p3, p4)], "paper_cream")
        mb.face([mb.bm.verts.new(p) for p in (p4, p3, p2, p1)], "paper_cream")

    ob = mb.obj(name, coll)
    return ob



def make_light_shaft(name, coll, y0=8.5, y1=10.3, z_top=3.0, alpha=0.22):
    """A soft warm sunbeam from the west door slanting down to the floor (sun travels (0.85, -0.1, -0.5)): three
    translucent emissive planes (top, two sides). Hall-local coordinates."""
    d = Vector((0.85, -0.10, -0.50))
    t = z_top / 0.5
    far = d * t
    kit.mat("paper_cream", (0.95, 0.86, 0.64))
    mb = MB(bevel=0.0)
    m = bpy.data.materials.new("light_shaft")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.82, 0.50, 1.0)
    em.inputs["Strength"].default_value = 1.6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = alpha
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    m.use_backface_culling = False
    X0 = -6.45
    a0, a1 = Vector((X0, y0, z_top)), Vector((X0, y1, z_top))
    b0, b1 = a0 + far, a1 + far
    c0, c1 = Vector((X0, y0, 0.15)), Vector((X0, y1, 0.15))
    for quad in ((a0, a1, b1, b0), (a0, b0, c0, c0 + Vector((0.01, 0, 0))), (a1, b1, c1, c1 + Vector((0.01, 0, 0)))):
        mb.face([mb.bm.verts.new(p) for p in quad], "paper_cream")
    ob = mb.obj(name, coll)
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob

# ------------------------------------------------------------------ hall set
def build_hall(coll_root, rig_c, seed=5):
    """Build the Garhgaon Ahom palace hall (shell, dais, throne, furnishings, outside view, lights)."""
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
    w2.build_outside(rng)
    cwd.build_lights(rig_c, stands)
    return cwd.Ctx.root


# ------------------------------------------------------------------ people & staging
def rig_objs(rig):
    root = rig.root if hasattr(rig, "root") else rig
    return [root] + list(root.children_recursive)


def hand_pt(rig, side):
    """World position of a rig's hand (side 'L'/'R'): the lower-arm vertex farthest from the shoulder, at the current frame."""
    arm, lo = rig.parts["arm" + side], rig.parts["arm" + side + "_lo"]
    sh = arm.matrix_world.translation
    mw = lo.matrix_world
    return max((mw @ v.co for v in lo.data.vertices), key=lambda p: (p - sh).length)


def crowd_heading(p0, p1):
    """rot_z that makes a kit figure (faces +Y at 0) look from p0 toward p1."""
    return math.atan2(-(p1[0] - p0[0]), (p1[1] - p0[1]))


def hero_noble(name, coll, seed, pose, face):
    return sk.make_noble(name, coll, seed=seed, pose=pose, variant=seed % 4, rig=True, hero=True, face=face)


def build_council_people(rng_in, F_shots, end):
    """Set up the king, Atan Burhagohain, nobles, guards, and the letter for S24."""
    rng = random.Random(7)
    P, coll = cwd.P, cwd.Ctx.coll
    out = {}

    f_cut1 = F_shots["shot2"]   # Atan introduction: steps toward camera
    f_cut2 = F_shots["shot3"]   # Two-shot: Atan at foot of seat speaks, King leans forward
    f_cut3 = F_shots["shot4"]   # Close on King: lowers letter, frown eases; Atan soft in background
    S = math.sin

    # ---- Standing nobles along the pillar rows (watching)
    rows = [(-2.9, y, -math.pi / 2) for y in (-8.0, -5.5, -3.0, -0.5, 2.0, 4.2)]
    rows += [(-5.6, y, -math.pi / 2) for y in (-8.0, -5.0, -2.0, 1.0, 4.0, 6.5)]
    rows += [(2.9, y, math.pi / 2) for y in (-8.0, -5.5, -3.0, -0.5, 2.0, 4.2)]
    rows += [(5.6, y, math.pi / 2) for y in (-8.0, -5.0, -2.0, 1.0, 4.0, 6.5)]
    standing = []
    for i, (x, y, rot) in enumerate(rows):
        pose = "hands_joined" if i % 2 == 0 else "stand_as"
        ob = sk.make_noble(f"Noble{i}", coll, seed=20 + i, pose=pose, variant=i % 4,
                           gold="noble_gold" if i % 3 else "belt_gold")
        ob.location = (x, y, floor_z(x, y))
        ob.rotation_euler.z = rot + rng.uniform(-0.10, 0.10)
        kit.animate_idle(ob, rng, 1, end, amount=0.015)
        P(ob)
        standing.append(ob)
    out["standing"] = standing

    # ---- the court lines: nobles on the dais flanks (seen in shot 1 and behind the king) and a line in front of the dais
    def court_noble(name, x, y, face_to, seed, face="calm", pose="stand"):
        n = hero_noble(name, coll, seed, pose, face)
        n.root.location = (x, y, floor_z(x, y))
        n.root.rotation_euler.z = crowd_heading((x, y), face_to)
        P(n.root)
        sk.animate_action(n, "idle", 1, end, amp=0.55, phase=(seed * 0.173) % 1.0, speed=0.8 + 0.07 * (seed % 4))
        return n
    flank = [(-1.75, 10.4, 40), (-2.55, 9.8, 42), (1.75, 10.4, 44), (2.55, 9.7, 46), (3.0, 10.9, 48)]
    for i, (x, y, sd) in enumerate(flank):
        n = court_noble(f"Flank{i}", x, y, (0.0, 9.0), sd, pose="hands_joined")
        if i < 2:                                   # the west flank would sit beside the shot-3 camera: hide it there
            ob_ = rig_objs(n)
            for ob in ob_:
                for fr_, vis in ((1, True), (f_cut2, False), (f_cut3, True)):
                    ob.hide_render = not vis
                    ob.keyframe_insert("hide_render", frame=fr_)
    line = [(-3.7, 7.0, 52), (-3.1, 7.1, 54), (1.1, 7.15, 56), (1.9, 7.0, 58), (2.7, 7.0, 60), (3.5, 7.0, 62)]
    for i, (x, y, sd) in enumerate(line):
        court_noble(f"Line{i}", x, y, (0.0, 4.0), sd, pose="hands_joined")

    # ---- Guards with spears and shields
    spear = sk.make_spear("Lib_Spear", coll)
    shield = sk.make_round_shield("Lib_Shield", coll)
    kit.hide_source(spear)
    kit.hide_source(shield)
    for i, (x, y, rot) in enumerate(((-5.7, 7.3, -math.pi / 2), (-5.7, 11.3, -math.pi / 2),
                                     (-3.4, 10.6, math.pi), (3.4, 10.6, math.pi),
                                     (-1.9, -10.6, 0.0), (1.9, -10.6, 0.0))):
        g = kit.make_figure(f"Guard{i}", coll, "ahom", seed=60 + i, pose="stand_as", armed=False)
        g.location = (x, y, DAIS_H if 2 <= i < 4 else 0.0)
        g.rotation_euler.z = rot
        P(g)
        sp = kit.instance(spear, f"Spear{i}", coll, (-0.31, 0.06, 0.0))
        sp.parent = g
        sh = kit.instance(shield, f"Shield{i}", coll, (0.36, 0.08, 1.0))
        sh.parent = g
        kit.animate_idle(g, rng, 1, end, amount=0.015)

    # ---- King Chakradhwaj Singha on the throne
    king = sk.make_king("KingSeated", coll, pose="bench", rig=True, armed=False, hero=True, face="stern")
    kroot = king.root
    kroot.location = (0.0, 11.12, DAIS_H + SEAT_DZ)
    kroot.rotation_euler.z = math.pi  # facing south (-Y)
    P(kroot)
    out["king"] = king

    # poses are offsets from the seated rest pose: arms forward + elbows bent = hands up at chest height
    def hold(lean=0.12, rx=0.10, el=0.60, spread=0.04, yaw=0.0, roll=0.0, dz=0.0):
        return {"body": {"lean": lean, "yaw": yaw, "roll": roll, "dz": dz},
                "armL": (rx, -spread, 0.0), "armR": (rx, spread, 0.0), "elbL": el, "elbR": el}

    def king_pose(f):
        if f < f_cut1:                        # shot 1: reads the letter, frowning, a slow lean in
            k = (f - 1) / max(1, f_cut1 - 2)
            return hold(lean=0.14 + 0.05 * k + 0.012 * S(f * 0.21), rx=0.12 + 0.02 * S(f * 0.3), el=0.62)
        if f < f_cut2:                        # shot 2 (king off screen): letter lowered a little
            return hold(lean=0.05, rx=0.0, el=0.35)
        if f < f_cut3:                        # shot 3: leans toward Atan (his right), listens
            k = min(1.0, (f - f_cut2) / 20.0)
            return hold(lean=0.05 + 0.14 * k + 0.01 * S(f * 0.2), rx=0.0, el=0.35, yaw=-0.20 * k, roll=0.05 * k)
        k = min(1.0, (f - f_cut3) / 42.0)     # shot 4: the letter lowers from chest to lap, the frown eases
        k = k * k * (3 - 2 * k)
        return hold(lean=0.10 * (1 - k) + 0.03 * k, rx=0.12 * (1 - k) - 0.05 * k, el=0.62 * (1 - k) + 0.25 * k, yaw=-0.08 * (1 - k))
    for f in sorted(set(list(range(1, end + 1, 4)) + [f_cut1 - 1, f_cut1, f_cut2 - 1, f_cut2, f_cut3 - 1, f_cut3, end])):
        sk._set_pose(king, f, king_pose(f))

    # ---- Royal umbrella held over the throne by a bearer (as in S10/S11)
    bearer = hero_noble("Bearer", coll, 16, "stand", "calm")
    bearer.root.location = (1.15, 11.2, DAIS_H)
    bearer.root.rotation_euler.z = math.pi + 0.1
    P(bearer.root)
    sk.animate_action(bearer, "idle", 1, end, amp=0.4)
    umb = w2.red_umbrella("KingUmbrella", coll, h=2.55, r=0.95)
    umb.parent = bearer.root
    umb.location = (0.0, 0.0, 0.0)
    umb.rotation_euler = (0.0, 0.43, 0.0)

    # ---- warm sunbeam from the west door (hidden in the shot-3 two-shot, where the camera stands inside it)
    shaft = make_light_shaft("DoorShaft", coll)
    P(shaft)
    for fr_, vis in ((1, True), (f_cut2, False), (f_cut3, False)):
        shaft.hide_render = not vis
        shaft.keyframe_insert("hide_render", frame=fr_)

    # ---- The Letter (thin parchment sheet between the king's hands)
    letter = make_letter("RoyalLetter", coll)
    P(letter)
    out["letter"] = letter

    # ---- Atan Burhagohain (make_atan, hero=True, grey beard, plain white robe with red-edged vest)
    atan = sk.make_atan("Atan", coll, rig=True, hero=True, face="calm")
    aroot = atan.root
    P(aroot)
    out["atan"] = atan

    a_line = (-1.95, 7.0)
    aroot.location = (a_line[0], a_line[1], 0.0)
    aroot.rotation_euler.z = crowd_heading(a_line, (0.0, 4.0))
    aroot.keyframe_insert("location", frame=1)
    aroot.keyframe_insert("rotation_euler", frame=1)
    sk.animate_action(atan, "idle", 1, f_cut1 - 1, amp=0.5)
    aroot.keyframe_insert("location", frame=f_cut1 - 1)
    aroot.keyframe_insert("rotation_euler", frame=f_cut1 - 1)

    # Shot 2 ("Meet Atan"): steps out of the line TOWARD CAMERA into a clear close shot
    w_atan = [(a_line[0], a_line[1]), (-1.55, 6.5), (-1.2, 6.2)]
    f_step_end = min(f_cut2 - 8, f_cut1 + 50)
    sk.animate_walk_path(atan, w_atan, f_cut1, f_step_end, action="walk", ground=floor_z)
    ROT_Z_ATAN_INTRO = -2.46
    aroot.location = (-1.2, 6.2, 0.0)
    aroot.keyframe_insert("location", frame=f_step_end)
    aroot.keyframe_insert("location", frame=f_cut2 - 1)
    aroot.rotation_euler = (0.0, 0.0, ROT_Z_ATAN_INTRO)
    aroot.keyframe_insert("rotation_euler", frame=f_step_end)
    aroot.keyframe_insert("rotation_euler", frame=f_cut2 - 1)
    sk.animate_action(atan, "idle", f_step_end, f_cut2 - 1, amp=0.4)

    # Shot 3 (two-shot): Atan at the FOOT of the raised seat, side-on to the west camera, one hand raised, speaking
    ROT_Z_ATAN_TWOSHOT = -0.39
    aroot.location = (-1.00, 8.70, 0.0)
    aroot.rotation_euler = (0.0, 0.0, ROT_Z_ATAN_TWOSHOT)
    aroot.keyframe_insert("location", frame=f_cut2)
    aroot.keyframe_insert("rotation_euler", frame=f_cut2)
    aroot.keyframe_insert("location", frame=end)
    aroot.keyframe_insert("rotation_euler", frame=end)

    def atan_talk(f):
        t = (f - f_cut2) / 24.0
        beat = max(0.0, S(t * 5.2))
        beat2 = max(0.0, S(t * 3.7 + 1.0))
        return {"body": {"lean": 0.03 + 0.02 * beat, "yaw": 0.06 * S(t * 1.9), "roll": 0.02 * S(t * 2.3)},
                "armR": (1.25 + 0.30 * beat, -0.25 + 0.1 * S(t * 2.0), 0.10), "elbR": 0.65 + 0.35 * beat,
                "armL": (0.25 + 0.25 * beat2, 0.05, 0.0), "elbL": 0.45 + 0.35 * beat2}
    for f in list(range(f_cut2, f_cut3 - 1, 3)) + [f_cut3 - 1]:
        sk._set_pose(atan, f, atan_talk(f))
    sk.animate_action(atan, "idle", f_cut3, end, amp=0.5)       # shot 4: he waits quietly (soft focus)

    # ---- the letter follows the king's hands: key its position from the two hand points every few frames
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    for f in sorted(set(list(range(1, end + 1, 3)) + [f_cut1 - 1, f_cut1, f_cut2 - 1, f_cut2, f_cut3 - 1, f_cut3, end])):
        sc.frame_set(f)
        pl, pr = hand_pt(king, "L"), hand_pt(king, "R")
        mid = (pl + pr) / 2
        letter.location = mid - Vector((HX, 0.0, 0.0)) + Vector((0.0, -0.02, 0.03))   # hall root is a pure x translation
        letter.rotation_euler = (1.85 if (f < f_cut1 or f >= f_cut3) else 1.55, 0.0, 0.0)
        letter.keyframe_insert("location", frame=f)
        letter.keyframe_insert("rotation_euler", frame=f)
    sc.frame_set(1)
    return out
