"""Crowds for the Saraighat film: hundreds to thousands of low-poly figures that render fast, and fleets of rowing boats.

    import crowd
    c = bpy.data.collections.new("Armies"); scene.collection.children.link(c)
    block = crowd.formation(c, "mughal", rows=12, cols=30, spacing=(1.5, 1.6), origin=(0, 0, 0),
                            heading=0.0, jitter=0.25, seed=1, action="march")        # 360 musketeers marching toward +Y
    crowd.move_formation(block, [(0, 0), (0, 60), (40, 100)], f0=1, f1=240, dust=True)  # march along a path
    cav = crowd.formation(c, "rajput_cav", rows=4, cols=40, spacing=(2.4, 3.2), origin=(0, 200), heading=3.14,
                          action="gallop")                                           # a Rajput charge toward -Y
    crowd.move_formation(cav, [(0, 200), (0, 120)], 1, 120, dust=True)
    crowd.fleet(c, "ahom", n=12, origin=(0, 0), heading=-1.57, spacing=(14, 5), f0=1, f1=240, path=[(0, 0), (-80, 0)])

Kinds (low-poly, about 250 triangles on foot, 500-600 mounted):
    "ahom"        white tunic, red sash, white headcloth, dao                    actions: idle march walk run dig carry
    "mughal"      green coat, white sash, green turban with a white band, beard  actions: idle march walk run
    "rajput"      saffron coat, saffron turban, lance and round shield           actions: idle march walk run
    "worker"      Ahom labourer (bare chest, red sash)                           actions: idle walk carry dig
    "ahom_cav", "mughal_cav", "rajput_cav"   horse + rider                       actions: idle trot gallop

How it works: each (kind, action) has a hidden library of mesh poses (2 costume variants x 4 stride poses). A formation is ONE
object (a points mesh with a Geometry Nodes modifier) that instances those poses; the pose index changes with the frame
(so legs scissor, arms swing, riders bob) with a random phase per figure. Moving the object moves the whole block.
Everything animates from the scene frame, so nothing needs keyframes except the block's own location (move_formation).

Heading: rotation about Z in radians exactly like kit rot_z (0 faces +Y, -pi/2 faces +X, pi faces -Y).
heading_to(p0, p1) gives the heading that faces from p0 to p1.
"""
import importlib
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

sk = importlib.import_module("saraighat_kit_dev" if os.environ.get("KIT_DEV") == "1" else "saraighat_kit")
import colachel_kit as kit  # noqa: E402

T, S, Rx, Ry, Rz, MB = kit.T, kit.S, kit.Rx, kit.Ry, kit.Rz, kit.MB
PI = math.pi
K = 4                                         # stride poses per cycle

sk.register_palette()
for _k, _v in {"skin_as_dk": (0.45, 0.31, 0.23), "skin_as_lt": (0.66, 0.50, 0.38), "horse_dark": (0.25, 0.16, 0.11),
               "horse_grey": (0.62, 0.60, 0.57), "dust_puff": (0.84, 0.74, 0.58)}.items():
    kit.PALETTE.setdefault(_k, _v)

# kind -> (actions allowed, base cycle frames at 24 fps, metres per cycle, default spacing (across, deep))
_BASE = {"march": (24, 1.5), "walk": (28, 1.4), "run": (16, 3.2), "dig": (36, 0.0), "carry": (30, 1.3), "idle": (24, 0.0),
         "trot": (24, 3.0), "gallop": (16, 5.5)}
_SPACING = {"ahom": (1.2, 1.3), "mughal": (1.3, 1.4), "rajput": (1.3, 1.4), "worker": (1.4, 1.5),
            "ahom_cav": (2.2, 3.0), "mughal_cav": (2.2, 3.0), "rajput_cav": (2.2, 3.0)}
CAV = ("ahom_cav", "mughal_cav", "rajput_cav")
_LIB = {}                                                # (kind, action) -> (collection, K poses)


# ============================================================================ cheap figures
def _pose(action, k):
    """(leg swing, arm swing, lean, dz, arm raise) for stride pose k (0 = stride A, 1 = passing, 2 = stride B, 3 = passing)."""
    c = math.cos(2 * PI * k / K)
    up = 1.0 if k % 2 else 0.0
    if action == "idle":
        return 0.0, 0.0, 0.0, 0.0, 0.0
    if action in ("march", "walk"):
        return 0.5 * c, 0.4 * c, 0.03, 0.045 * up, 0.0
    if action == "run":
        return 0.95 * c, 0.9 * c, 0.26, 0.09 * up, 0.0
    if action == "carry":
        return 0.42 * c, 0.0, 0.02, 0.04 * up, 2.9
    if action == "dig":
        return 0.0, [-0.9, 0.2, 1.0, 0.2][k], [0.0, 0.15, 0.4, 0.15][k], 0.0, 0.0
    return 0.0, 0.0, 0.0, 0.0, 0.0


def _limb(mb, p0, ang, ln, r0, r1, m, sides=5, x=0.0):
    """Leg / arm from p0 swung by angle `ang` about X (forward positive)."""
    p1 = Vector((p0[0] + x, p0[1] + math.sin(ang) * ln, p0[2] - math.cos(ang) * ln))
    mb.seg(p0, p1, r0, r1, m, sides=sides)
    return p1


def _foot_figure(mb, kind, variant, action, k):
    leg, arm, lean, dz, raise_ = _pose(action, k)
    skin = ("skin_as", "skin_as_dk")[variant % 2] if kind in ("ahom", "worker") else ("skin_as_lt", "skin_as")[variant % 2]
    L = Matrix.Identity(4)                                                  # lean about the hips
    if lean:
        L = T(0, 0, 0.88) @ Rx(-lean) @ T(0, 0, -0.88)
    Z = T(0, 0, dz)
    BL = Z @ L                                                              # upper body transform
    # legs (stay planted at the feet: hips follow the bob); the knee bends as the leg swings back
    for sx, sgn in ((1, 1), (-1, -1)):
        hip = Vector((sx * 0.11, 0, 0.88 + dz))
        a = leg * sgn
        lo = a - 0.95 * max(0.0, -a) - 0.12 * max(0.0, a)
        if kind in ("ahom", "worker"):
            knee = _limb(mb, hip, a, 0.4, 0.12, 0.1, "ahom_white", sides=5)
            _limb(mb, knee, lo, 0.5, 0.09, 0.07, skin, sides=5)
        elif kind == "mughal":
            knee = _limb(mb, hip, a, 0.45, 0.12, 0.1, "mughal_white", sides=5)
            _limb(mb, knee, lo, 0.45, 0.1, 0.08, "black", sides=5)
        else:
            knee = _limb(mb, hip, a, 0.45, 0.12, 0.1, "mughal_white", sides=5)
            _limb(mb, knee, lo, 0.45, 0.1, 0.08, "boot", sides=5)
    # torso, coat / tunic, sash
    coat = {"ahom": "ahom_white", "worker": "ahom_white", "mughal": "mughal_green", "rajput": "saffron"}[kind]
    if kind == "worker":
        mb.cone(BL @ T(0, 0, 1.14) @ S(1.0, 0.78, 1.0), skin, segments=6, r1=0.23, r2=0.28, depth=0.56)
    else:
        mb.cone(BL @ T(0, 0, 1.14) @ S(1.0, 0.78, 1.0), coat, segments=6, r1=0.23, r2=0.28, depth=0.56)
    if kind in ("mughal", "rajput"):
        mb.cone(BL @ T(0, 0, 0.72) @ S(1.0, 0.8, 1.0), coat, segments=6, r1=0.34, r2=0.26, depth=0.46)
    else:
        mb.cone(BL @ T(0, 0, 0.8) @ S(1.0, 0.8, 1.0), "ahom_white", segments=6, r1=0.27, r2=0.24, depth=0.3)
    mb.cone(BL @ T(0, 0, 0.98) @ S(1.0, 0.82, 1.0), {"ahom": "ahom_red", "worker": "ahom_red", "mughal": "mughal_white",
                                                      "rajput": "mughal_white"}[kind], segments=6, r1=0.25, r2=0.25, depth=0.14)
    # head + headgear (a big readable ball and a big wrap)
    mb.ico(BL @ T(0, 0.01, 1.64), skin, r=0.19, sub=0)
    if kind in ("ahom", "worker"):
        mb.cone(BL @ T(0, 0, 1.76) @ S(1, 1.05, 1), "ahom_white", segments=6, r1=0.2, r2=0.2, depth=0.1)
        mb.ico(BL @ T(0, 0.0, 1.84) @ S(1, 1, 0.55), "ahom_red", r=0.15, sub=0)                      # red cap top: red dots from above
        mb.seg(BL @ Vector((-0.24, 0.02, 1.42)), BL @ Vector((0.26, 0.04, 0.98)), 0.075, 0.075, "ahom_red", sides=4)   # red cross-belt
    elif kind == "mughal":
        mb.ico(BL @ T(0, 0, 1.78) @ S(1.1, 1.1, 0.95), "mughal_green", r=0.21, sub=0)
        mb.cone(BL @ T(0, 0, 1.7), "mughal_white", segments=6, r1=0.22, r2=0.22, depth=0.06)
        mb.ico(BL @ T(0, 0.1, 1.55) @ S(1, 0.7, 1), "black", r=0.12, sub=0)                   # beard
    else:
        mb.ico(BL @ T(0, 0, 1.78) @ S(1.1, 1.1, 0.95), "saffron", r=0.21, sub=0)
        mb.cone(BL @ T(0, 0, 1.7), "saffron_dk", segments=6, r1=0.22, r2=0.22, depth=0.06)
    # arms and what they hold
    sleeve = {"ahom": skin, "worker": skin, "mughal": "mughal_green", "rajput": "saffron"}[kind]
    sh = {1: BL @ Vector((0.3, 0, 1.38)), -1: BL @ Vector((-0.3, 0, 1.38))}
    hands = {}
    for sx, sgn in ((1, 1), (-1, -1)):
        a = arm * sgn if action not in ("dig",) else arm
        if raise_:
            a = 2.9
        p = sh[sx]
        am = sleeve if kind in ("mughal", "rajput") else skin
        if raise_:
            hands[sx] = _limb(mb, p, a, 0.62, 0.1, 0.08, am, sides=5, x=sx * 0.03)
        else:
            elb = _limb(mb, p, a, 0.32, 0.1, 0.085, am, sides=5, x=sx * 0.02)
            flex = 0.55 + 0.5 * max(0.0, a) if action != "dig" else 0.3
            hands[sx] = _limb(mb, elb, a + flex, 0.32, 0.085, 0.07, am, sides=5, x=sx * 0.01)
    hr = hands[-1]
    if variant == 2:                                                       # standard bearer: tall pole with a flag
        col = {"ahom": "flag_red", "mughal": "flag_green", "rajput": "flag_green", "worker": "flag_red"}[kind]
        top = Vector((hr.x, hr.y + 0.05, 3.5))
        mb.seg(Vector((hr.x, hr.y + 0.05, hr.z - 1.2)), top, 0.03, 0.022, "post", sides=4)
        sway = 0.12 * math.cos(2 * PI * k / K)
        for sgn in (1, -1):
            pts = [top + Vector((0, 0, 0)), top + Vector((0, 0.0, -0.75)), top + Vector((1.0 * sgn, sway, -0.4))]
        mb.face([mb.bm.verts.new(top + Vector((0, 0, 0))), mb.bm.verts.new(top + Vector((0, 0, -0.8))),
                 mb.bm.verts.new(top + Vector((1.1, sway, -0.4)))], col)
        mb.face([mb.bm.verts.new(top + Vector((0, 0, 0))), mb.bm.verts.new(top + Vector((1.1, sway, -0.4))),
                 mb.bm.verts.new(top + Vector((0, 0, -0.8)))], col)
    elif action == "dig":
        mb.seg(hands[-1] + Vector((0, -0.1, 0.25)), Vector((0, 0.95, 0.1)) if k == 2 else hands[-1] + Vector((0, 0.5, -0.9)),
               0.03, 0.03, "post", sides=4)
        mb.box(T(hands[-1] + Vector((0, 0.5, -0.95))) @ S(0.22, 0.05, 0.2), "iron")
    elif action == "carry" or raise_:
        mb.cone(T(0, 0, 2.0 + dz), "bamboo_dk", segments=6, r1=0.24, r2=0.34, depth=0.24)
        mb.cone(T(0, 0, 2.15 + dz), "earth", segments=6, r1=0.3, r2=0.2, depth=0.1)
    elif kind in ("ahom", "worker"):
        if kind == "ahom":
            mb.seg(hr + Vector((0, -0.05, 0.05)), hr + Vector((0, 0.5, 0.2)), 0.025, 0.012, "steel", sides=4)
    elif kind == "mughal":
        mb.seg(hr + Vector((-0.02, -0.4, 0.25)), hr + Vector((-0.02, 0.7, 0.55)), 0.03, 0.02, "post", sides=4)   # matchlock
    else:
        mb.seg(hr + Vector((0, 0.0, -0.8)), hr + Vector((0, 0.05, 1.3)), 0.025, 0.02, "post", sides=4)             # lance
        mb.cone(T(hr + Vector((0, 0.05, 1.35))) @ Rx(PI / 2), "steel", segments=4, r1=0.05, r2=0.0, depth=0.22)
        mb.cone(T(hands[1] + Vector((0.12, 0.15, 0.0))) @ Ry(PI / 2), "shield", segments=8, r1=0.28, r2=0.28, depth=0.05)
        mb.cone(T(hands[1] + Vector((0.15, 0.15, 0.0))) @ Ry(PI / 2), "gold", segments=6, r1=0.08, r2=0.05, depth=0.05)


def _cav_figure(mb, kind, variant, action, k):
    """Horse (body, neck, head, four two-part legs, tail, blanket) with a rider; poses cycle gallop / trot."""
    rider = {"ahom_cav": "ahom", "mughal_cav": "mughal", "rajput_cav": "rajput"}[kind]
    coat = ("horse_brown", "horse_dark")[variant % 2] if kind != "ahom_cav" else "horse_white"
    blanket = {"mughal": "mughal_green", "rajput": "saffron", "ahom": "ahom_red"}[rider]
    ph = k / K
    g = action == "gallop"
    amp = 0.85 if g else (0.55 if action == "trot" else 0.0)
    bob = (0.1 if g else 0.04) * (1.0 if k % 2 else 0.0) if amp else 0.0
    pitch = (-0.06 if k in (0, 1) else 0.06) if g else 0.0
    B = T(0, 0, bob) @ T(0, 0, 1.2) @ Rx(pitch) @ T(0, 0, -1.2)
    mb.ico(B @ T(0, 0, 1.28) @ S(0.34, 1.05, 0.42), coat, r=1.0, sub=1)
    mb.seg(B @ Vector((0, 0.7, 1.35)), B @ Vector((0, 1.22, 1.98)), 0.24, 0.13, coat, sides=5)
    mb.seg(B @ Vector((0, 1.18, 2.0)), B @ Vector((0, 1.58, 1.76)), 0.14, 0.09, coat, sides=5)
    mb.seg(B @ Vector((0, -1.0, 1.42)), B @ Vector((0, -1.3, 0.7)), 0.07, 0.12, "mane", sides=4)
    mb.box(B @ T(0, 0.0, 1.66) @ S(0.58, 0.8, 0.05), blanket)
    mb.box(B @ T(0, 0.72, 1.82) @ Rx(-0.5) @ S(0.06, 0.12, 0.34), "mane")                      # mane
    # legs: (pivot, phase offset, front?)
    legs = (((0.19, 0.7, 1.12), 0.0, True), ((-0.19, 0.7, 1.12), 0.08 if g else 0.5, True),
            ((0.2, -0.7, 1.15), 0.5, False), ((-0.2, -0.7, 1.15), 0.58 if g else 0.0, False))
    for piv, off, front in legs:
        a = amp * math.cos(2 * PI * (ph + off)) * (1.0 if front else -0.8)
        bend = (0.9 * max(0.0, -a / max(amp, 1e-3)) if amp else 0.0) * (1 if front else -1)
        p0 = Vector(piv) + Vector((0, 0, bob))
        up = 0.6 if front else 0.55
        p1 = p0 + Vector((0, math.sin(a) * up, -math.cos(a) * up))
        p2 = p1 + Vector((0, math.sin(a - bend) * 0.56, -math.cos(a - bend) * 0.56))
        mb.seg(p0, p1, 0.11 if front else 0.14, 0.07, coat, sides=4)
        mb.seg(p1, p2, 0.06, 0.05, coat, sides=4)
    # rider (sitting, with a lance for rajput / mughal)
    zb = 1.68 + bob + 0.03
    skin = ("skin_as_lt", "skin_as")[variant % 2]
    coatc = {"ahom": "ahom_white", "mughal": "mughal_green", "rajput": "saffron"}[rider]
    for sx in (1, -1):
        mb.seg(Vector((sx * 0.14, -0.1, zb + 0.15)), Vector((sx * 0.3, 0.12, zb - 0.55)), 0.11, 0.08, "mughal_white", sides=4)
    mb.cone(T(0, -0.1, zb + 0.5), coatc, segments=6, r1=0.22, r2=0.27, depth=0.6)
    mb.ico(T(0, -0.08, zb + 1.0), skin, r=0.19, sub=0)
    turban = {"ahom": "ahom_white", "mughal": "mughal_green", "rajput": "saffron"}[rider]
    mb.ico(T(0, -0.08, zb + 1.14) @ S(1.1, 1.1, 0.9), turban, r=0.21, sub=0)
    if rider == "mughal":
        mb.cone(T(0, -0.08, zb + 1.06), "mughal_white", segments=6, r1=0.22, r2=0.22, depth=0.06)
        mb.ico(T(0, 0.02, zb + 0.88) @ S(1, 0.7, 1), "black", r=0.12, sub=0)
    for sx in (1, -1):
        mb.seg(Vector((sx * 0.3, -0.1, zb + 0.78)), Vector((sx * 0.3, 0.3, zb + 0.35)), 0.09, 0.07, coatc if rider != "ahom" else skin, sides=4)
    mb.seg(Vector((-0.3, 0.3, zb - 0.5)), Vector((-0.3, 0.3, zb + 1.7)), 0.025, 0.02, "post", sides=4)             # lance
    if rider == "mughal":
        mb.box(T(-0.3, 0.12, zb + 1.45) @ S(0.02, 0.34, 0.2), "mughal_green")
    else:
        mb.cone(T(0.4, 0.2, zb + 0.5) @ Ry(PI / 2), "shield", segments=8, r1=0.26, r2=0.26, depth=0.05)
    mb.cone(T(-0.3, 0.3, zb + 1.75), "steel", segments=4, r1=0.05, r2=0.0, depth=0.22)


def _library(kind, action):
    """Hidden pose library for (kind, action): objects V<v>K<k> for v in 0..1, k in 0..K-1 (in that order)."""
    key = (kind, action)
    if key in _LIB and _LIB[key][0].name in bpy.data.collections:
        return _LIB[key]
    coll = bpy.data.collections.new(f"CrowdLib_{kind}_{action}")
    bpy.context.scene.collection.children.link(coll)
    lc = bpy.context.view_layer.layer_collection.children.get(coll.name)
    if lc:
        lc.exclude = True                                   # Collection Info still reads it; it never renders by itself
    for v in range(3):                                      # 0, 1 = costume variants, 2 = standard bearer
        for k in range(K):
            mb = MB(bevel=0.0)
            if kind in CAV:
                _cav_figure(mb, kind, v, action, k)
            else:
                _foot_figure(mb, kind, v, action, k)
            ob = mb.obj(f"V{v}K{k}", coll)
    _LIB[key] = (coll, K)
    return _LIB[key]


def triangles(kind, action="idle"):
    """Triangle count of one figure of `kind` (for budgeting)."""
    coll, _ = _library(kind, action)
    return sum(len(p.vertices) - 2 for p in coll.objects[0].data.polygons)


# ============================================================================ geometry-nodes formation
def _new_group(name, lib, period, rate_default=1.0):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Moving", in_out="INPUT", socket_type="NodeSocketFloat")
    ng.interface.new_socket("Rate", in_out="INPUT", socket_type="NodeSocketFloat")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ci = N.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = lib
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    st = N.new("GeometryNodeInputSceneTime")
    iop = N.new("GeometryNodeInstanceOnPoints")
    iop.inputs["Pick Instance"].default_value = True
    L.new(gi.outputs["Geometry"], iop.inputs["Points"])
    L.new(ci.outputs[0], iop.inputs["Instance"])

    def attr(nm, dt):
        n = N.new("GeometryNodeInputNamedAttribute")
        n.data_type = dt
        n.inputs["Name"].default_value = nm
        return n.outputs["Attribute"]

    def math(op, a, b=None):
        n = N.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = float(v)
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    # stride = floor(frame * Rate * K / period + phase * K) mod K, forced to pose 1 (passing) when not Moving
    fr = st.outputs["Frame"]
    t = math("MULTIPLY", math("MULTIPLY", fr, gi.outputs["Rate"]), K / float(period))
    t = math("ADD", t, math("MULTIPLY", attr("phase", "FLOAT"), float(K)))
    stride = math("MODULO", math("FLOOR", t), float(K))
    moving = math("GREATER_THAN", gi.outputs["Moving"], 0.5)
    stride = math("ADD", math("MULTIPLY", stride, moving), math("SUBTRACT", 1.0, moving))      # idle = passing pose 1
    idx = math("ADD", math("MULTIPLY", attr("variant", "FLOAT"), float(K)), stride)
    L.new(idx, iop.inputs["Instance Index"])
    rot = N.new("ShaderNodeCombineXYZ")
    L.new(attr("yaw", "FLOAT"), rot.inputs["Z"])
    L.new(rot.outputs[0], iop.inputs["Rotation"])
    sc = N.new("ShaderNodeCombineXYZ")
    sv = attr("scale", "FLOAT")
    for ax in ("X", "Y", "Z"):
        L.new(sv, sc.inputs[ax])
    L.new(sc.outputs[0], iop.inputs["Scale"])
    L.new(iop.outputs["Instances"], go.inputs[0])
    return ng


def heading_to(p0, p1):
    """rot_z that makes a +Y-facing object face from p0 toward p1."""
    return math.atan2(p1[1] - p0[1], p1[0] - p0[0]) - PI / 2


def formation(coll, kind, rows=10, cols=20, spacing=None, origin=(0, 0, 0), heading=0.0, jitter=0.2, seed=0, action=None,
              f0=1, f1=240, name=None, points=None, ground=None, scale=1.0, phase_spread=1.0, banners=None, speed=1.0, ragged=1.0):
    """A block of `rows` x `cols` figures as ONE object. Front rank at +Y (the direction it faces). spacing = metres between
    figures (across, deep) or one number; jitter = random offset in metres; action in the kind's action list (default 'idle' for
    foot kinds, 'idle' for cavalry); points = optional list of local (x, y) positions instead of the grid; ground(x, y) -> z
    for uneven terrain (static blocks); scale = size multiplier (1 = life size; use 1.15 to make a block read from high up);
    phase_spread 0 = all figures in step, 1 = random. f0/f1 are only used to key 'Moving' on (formation stays still when
    action is idle; for marching blocks use move_formation). Returns the object (extra: obj['kind'], obj['action'])."""
    if banners is None:
        banners = 0.07 if kind in ("ahom", "worker") else 0.04
    assert kind in _SPACING, f"kind must be one of {sorted(_SPACING)}"
    action = action or "idle"
    period, mps = _BASE[action]
    if spacing is None:
        spacing = _SPACING[kind]
    if not isinstance(spacing, (tuple, list)):
        spacing = (spacing, spacing)
    lib, _ = _library(kind, action)
    name = name or f"Crowd_{kind}_{action}"
    rng = random.Random(seed)
    stragglers = set()
    if points is None:
        pts = []
        sp0, sp1 = spacing
        for r in range(rows):
            rowx = rng.uniform(-0.3, 0.3) * sp0 * ragged                       # each rank shifted a little sideways
            rowy = rng.uniform(-0.15, 0.15) * sp1 * ragged
            trim_l = rng.randint(0, 2) if (ragged and (r == rows - 1 or rng.random() < 0.3)) else 0   # ragged ends / short last rank
            trim_r = rng.randint(0, 2) if (ragged and (r == rows - 1 or rng.random() < 0.3)) else 0
            x = 0.0
            for c in range(cols):
                x += sp0 * (1.0 + rng.uniform(-0.28, 0.35) * ragged)              # uneven gaps along the rank
                if c < trim_l or c >= cols - trim_r or rng.random() < 0.035 * ragged:     # missing men
                    continue
                y = (rows - 1 - r - (rows - 1) / 2) * sp1 + rowy + math.sin(c * 0.45 + r * 1.7) * 0.2 * sp1 * ragged
                if rng.random() < 0.04 * ragged:                                  # a straggler lags behind the rank
                    y -= rng.uniform(1.5, 5.0) * sp1 / 1.3
                    stragglers.add(len(pts))
                pts.append((x - sp0 * cols / 2 - sp0 * 0.5 + rowx, y))
    else:
        pts = [tuple(p[:2]) for p in points]
    jitter = jitter * (1.0 + 1.5 * ragged)
    ox, oy, oz = (origin[0], origin[1], origin[2] if len(origin) > 2 else 0.0)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts)
    phase, variant, yaw, scl = [], [], [], []
    for (x, y) in pts:
        jx, jy = rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter)
        z = 0.0
        if ground:
            wx = ox + (x + jx) * math.cos(heading) - (y + jy) * math.sin(heading)
            wy = oy + (x + jx) * math.sin(heading) + (y + jy) * math.cos(heading)
            z = ground(wx, wy) - oz
        bm.verts.new((x + jx, y + jy, z))
        phase.append(rng.random() * phase_spread)
        variant.append(2.0 if (rng.random() < banners and kind not in CAV and action != "dig") else float(rng.randrange(2)))
        yaw.append(rng.uniform(-0.12, 0.12) * (1 + 1.5 * ragged) if kind not in CAV else rng.uniform(-0.05, 0.05) * (1 + 2 * ragged))
        scl.append(scale * rng.uniform(0.93, 1.08))
    bm.to_mesh(me)
    bm.free()
    for nm, vals in (("phase", phase), ("variant", variant), ("yaw", yaw), ("scale", scl)):
        a = me.attributes.new(nm, "FLOAT", "POINT")
        a.data.foreach_set("value", vals)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = (ox, oy, oz)
    ob.rotation_euler = (0, 0, heading)
    ng = _new_group(name + "_GN", lib, period)
    mod = ob.modifiers.new("Crowd", "NODES")
    mod.node_group = ng
    ids = {s.name: s.identifier for s in ng.interface.items_tree if getattr(s, "in_out", "") == "INPUT"}
    ob["id_moving"], ob["id_rate"] = ids["Moving"], ids["Rate"]
    moving = 1.0 if action != "idle" else 0.0
    _set_input(ob, ids["Moving"], moving)
    _set_input(ob, ids["Rate"], float(speed))
    xs = [p[0] for p in pts] or [0.0]
    ys = [p[1] for p in pts] or [0.0]
    ob["half_w"], ob["half_d"] = (max(xs) - min(xs)) / 2 + 1.0, (max(ys) - min(ys)) / 2 + 1.5
    ob["kind"], ob["action"], ob["count"] = kind, action, n
    ob["base_period"], ob["stride_m"] = float(period), float(mps)
    return ob


def _input_path(ob, ident):
    return f'modifiers["Crowd"].properties.inputs["{ident}"]["value"]'


def _set_input(ob, ident, value):
    """Set a Geometry Nodes modifier input (Blender 5.2 keeps them under modifier.properties.inputs[id]['value'])."""
    mod = ob.modifiers["Crowd"]
    try:
        mod.properties.inputs[ident]["value"] = value
    except (AttributeError, KeyError, TypeError):
        mod[ident] = value


def _key_socket(ob, which, frame, value):
    ident = ob["id_moving" if which == "moving" else "id_rate"]
    _set_input(ob, ident, value)
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "CONSTANT"
    try:
        try:
            ob.keyframe_insert(data_path=_input_path(ob, ident), frame=frame)
        except TypeError:
            ob.keyframe_insert(data_path=f'modifiers["Crowd"]["{ident}"]', frame=frame)
    finally:
        prefs.keyframe_new_interpolation_type = old


def set_moving(form, frame, on):
    """Key whether the block is stepping (1) or standing (0) at `frame`."""
    _key_socket(form, "moving", frame, 1.0 if on else 0.0)


def move_formation(form, points, f0, f1, dust=False, ground=None, stride=None, face=True, turn=10, dust_density=1.0, seed=0):
    """Move the whole block along waypoints [(x, y) | (x, y, z), ...] at constant speed from f0 to f1 (it faces along each leg),
    stepping while it moves (cycle rate matched to the ground speed), standing before f0 and after f1. dust=True throws a dust
    trail behind the rear rank (soft low-poly puffs; best for cavalry and fast marches)."""
    pts = [Vector((p[0], p[1], p[2] if len(p) > 2 else 0.0)) for p in points]
    lens = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    total = sum(lens) or 1.0
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        t, last_h = float(f0), None
        for i, p in enumerate(pts):
            z = ground(p.x, p.y) if ground else p.z
            form.location = (p.x, p.y, z)
            form.keyframe_insert("location", frame=round(t))
            if i == len(pts) - 1:
                break
            d = pts[i + 1] - p
            lf = lens[i] / total * (f1 - f0)
            if face:
                h = math.atan2(d.y, d.x) - PI / 2
                if last_h is not None:
                    h = last_h + ((h - last_h + PI) % (2 * PI) - PI)
                    form.rotation_euler.z = last_h
                    form.keyframe_insert("rotation_euler", frame=round(t))
                    form.rotation_euler.z = h
                    form.keyframe_insert("rotation_euler", frame=round(t + min(turn, lf * 0.5)))
                else:
                    form.rotation_euler.z = h
                    form.keyframe_insert("rotation_euler", frame=round(t))
                last_h = h
                form.rotation_euler.z = h
                form.keyframe_insert("rotation_euler", frame=round(t + lf))
            t += lf
    finally:
        prefs.keyframe_new_interpolation_type = old
    mps = stride or form["stride_m"] or 1.5
    v = total / max(1.0, (f1 - f0) / kit.FPS)
    rate = (v / mps) * form["base_period"] / kit.FPS
    _key_socket(form, "rate", f0, max(0.2, rate))
    if form["action"] == "idle":
        pass
    set_moving(form, max(1, f0 - 1), False)
    set_moving(form, f0, True)
    set_moving(form, f1, True)
    set_moving(form, f1 + 1, False)
    if dust:
        _dust_trail(form, pts, f0, f1, total, density=dust_density, seed=seed)
    return form


def _dust_trail(form, pts, f0, f1, total, density=1.0, seed=0):
    return dust_trail(form.users_collection[0], pts, f0, f1, half_w=max(1.0, form["half_w"]), behind=max(0.0, form["half_d"] - 2.0), density=density, seed=seed)


def _soft_material(m, alpha=0.5):
    """Make the puff material semi-transparent (principled mixed with transparent) so dust reads as a haze, not a rock."""
    if m is None or m.get("soft"):
        return
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    out = nt.nodes.get("Material Output")
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    m["soft"] = True


def dust_trail(coll, pts, f0, f1, half_w=0.6, behind=1.5, density=1.0, seed=0):
    """A soft continuous dust cloud along a path [(x, y[, z]), ...] travelled at constant speed from f0 to f1: many small
    overlapping semi-transparent puffs, low to the ground behind what raises it, each growing, drifting up and back and shrinking
    away. half_w = half the width of what raises it (0.6 for one horse, a block's half width for an army); behind = how far behind
    the path point the dust starts; density scales the puff count."""
    rng = random.Random(seed)
    pts = [Vector((p[0], p[1], p[2] if len(p) > 2 else 0.0)) for p in pts]
    total = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)) or 1.0
    src = bpy.data.objects.get("CrowdDustSrc")
    if src is None:
        mb = MB(bevel=0.0)
        mb.ico(T(0, 0, 0), "dust_puff", r=1.0, sub=2, jitter=0.12, rng=random.Random(5))
        src = mb.obj("CrowdDustSrc", coll)
        _soft_material(src.data.materials[0])
        for pl in src.data.polygons:
            pl.use_smooth = True
        src.visible_shadow = False
        src.hide_render = True
        src.hide_viewport = True
        src.location = (0, 0, -500)
    step = max(1, int(round(2 / max(0.2, density))))
    nper = max(2, int(round((1.5 + half_w / 2.2) * density)))
    f = f0
    while f < f1:
        u = (f - f0) / max(1, f1 - f0)
        for _ in range(nper):
            s_ = min(total, max(0.0, (u + rng.uniform(-0.01, 0.0)) * total))             # spread puffs along the path, not on the frame
            i, ss = 0, s_
            while i < len(pts) - 2 and ss > (pts[i + 1] - pts[i]).length:
                ss -= (pts[i + 1] - pts[i]).length
                i += 1
            a_, b_ = pts[i], pts[i + 1]
            d = b_ - a_
            dl = d.length or 1.0
            fwd = d / dl
            p = a_.lerp(b_, min(1.0, ss / dl))
            right = Vector((fwd.y, -fwd.x, 0))
            off = right * rng.gauss(0, half_w * 0.55) - fwd * (behind + abs(rng.gauss(0, 1.4)))
            ob = kit.instance(src, f"Dust_{f}_{_}", coll, (0, 0, -500))
            ob.hide_render = False
            ob.hide_viewport = False
            ob.rotation_euler = (0, 0, rng.uniform(0, 6.28))
            ob.visible_shadow = False
            life = rng.randint(34, 58)
            sz = rng.uniform(0.6, 1.1) * (0.45 + 0.07 * min(10.0, half_w))
            x0 = Vector((p.x + off.x, p.y + off.y, p.z + rng.uniform(0.15, 0.5)))
            vel = Vector((-fwd.x * 0.03 + rng.uniform(-0.03, 0.03) + right.x * rng.uniform(-0.03, 0.03),
                          -fwd.y * 0.03 + rng.uniform(-0.03, 0.03) + right.y * rng.uniform(-0.03, 0.03), rng.uniform(0.012, 0.03)))
            keys = ((f, 0.05, 0.0), (f + 6, sz * 0.7, 6), (f + int(life * 0.55), sz * 1.15, life * 0.55),
                    (f + life, sz * 0.25, life), (f + life + 1, 0.001, life))
            for ff, sc_, tt in keys:
                ob.location = x0 + vel * tt
                ob.scale = (sc_, sc_, sc_ * 0.55)
                ob.keyframe_insert("location", frame=ff)
                ob.keyframe_insert("scale", frame=ff)
        f += step


# ============================================================================ fleets
def _clone_tree(src, name, coll, parent=None):
    """Linked duplicate of an object hierarchy (meshes shared), returns the new root."""
    ob = bpy.data.objects.new(name + "_" + src.name.split("_", 1)[-1] if parent else name, src.data)
    ob.matrix_basis = src.matrix_basis.copy()
    ob.rotation_mode = src.rotation_mode
    ob.hide_render = False
    ob.hide_viewport = False
    ob.parent = parent
    coll.objects.link(ob)
    for ch in src.children:
        _clone_tree(ch, name, coll, ob)
    return ob


def _gather(ob, out=None):
    out = out if out is not None else []
    out.append(ob)
    for c in ob.children:
        _gather(c, out)
    return out


def fleet(coll, kind="ahom", n=8, origin=(0, 0, 0), heading=0.0, spacing=(14.0, 4.0), cols=None, jitter=0.25, seed=0,
          f0=1, f1=240, path=None, length=None, period=40, ground_z=0.0, bob=True):
    """A fleet of `n` rowing boats (kind 'ahom' or 'mughal') as linked duplicates of one master boat, laid out in rows of `cols`
    (default: all in one line abreast) with spacing (across, back). They row (oars sweep, rowers rock) from f0 to f1 and, with
    path=[(x, y), ...] (the whole fleet's centre), travel along it keeping formation, rocking gently on the water. Bows point along
    `heading` (kit rot_z: 0 = +Y). Returns the list of boat roots. Waterline at z = ground_z."""
    rng = random.Random(seed)
    cols = cols or n
    master_name = f"CrowdFleetMaster_{kind}"
    master = bpy.data.objects.get(master_name)
    if master is None:
        if kind == "ahom":
            m, oars = sk.make_ahom_boat(master_name, coll, length=length or 9.0, seed=seed)
        else:
            m, oars = sk.make_mughal_boat(master_name, coll, length=length or 32.0, seed=seed)
        for o in _gather(m):
            o.hide_render = True
            o.hide_viewport = True
        m.location = (0, 0, -600)
        master = m
    boats = []
    for i in range(n):
        r, c = divmod(i, cols)
        row_n = min(cols, n - r * cols)
        x = (c - (row_n - 1) / 2) * spacing[0] + rng.uniform(-jitter, jitter) * spacing[0] * 0.3
        y = -r * spacing[1] + rng.uniform(-jitter, jitter) * spacing[1]
        root = _clone_tree(master, f"{kind.title()}Boat{i}", coll)
        root.location = (0, 0, 0)
        oars = [o for o in _gather(root) if "_Oar" in o.name]
        pairs = []
        for o in oars:
            side = 1 if o.matrix_basis.translation.x > 0 else -1
            pairs.append((o, side))
        # layout: a parent empty places the boat; the path moves the empty
        anchor = bpy.data.objects.new(f"{kind}_fleet_slot{i}", None)
        coll.objects.link(anchor)
        root.parent = anchor
        root.location = (0, 0, ground_z)
        anchor.location = (origin[0], origin[1], 0)
        # offset in fleet frame -> world through heading
        ox = x * math.cos(heading) - y * math.sin(heading)
        oy = x * math.sin(heading) + y * math.cos(heading)
        anchor.location = (origin[0] + ox, origin[1] + oy, origin[2] if len(origin) > 2 else 0.0)
        anchor.rotation_euler.z = heading + rng.uniform(-0.03, 0.03)
        ph = rng.random()
        sk.animate_boat_rowing(root, pairs, f0, f1, period=period, phase=ph)
        if path:
            sub = [(p[0] + ox, p[1] + oy) for p in path]
            sk.animate_move(anchor, [(*p, origin[2] if len(origin) > 2 else 0.0) for p in sub], f0, f1)
        if bob:
            bp = rng.random() * 40
            for ff in range(f0, f1 + 1, 24):
                root.rotation_euler = (0.012 * math.sin((ff + bp) / 20.0), 0.01 * math.sin((ff + bp) / 31.0), 0)
                root.keyframe_insert("rotation_euler", frame=ff)
        boats.append(root)
    return boats
