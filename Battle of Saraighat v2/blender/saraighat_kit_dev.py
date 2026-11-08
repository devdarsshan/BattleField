"""Reusable low-poly asset kit for the Battle of Saraighat film (Blender 5.x, EEVEE).

Built on top of the Colachel kit (flat-shaded bmesh builds, library objects instanced with
kit.instance, materials by palette name). Import this file instead of colachel_kit and you get
both: every Colachel function is still reachable as `kit.<name>` (this module re-exports the
kit as `kit`). Assets face +Y, sit with the origin on the ground at (0, 0, 0), and boats float
with their WATERLINE at z = 0 (place a boat at z = 0 on a water surface at z = 0).

Contents
  materials     AHOM_* / MUGHAL_* colour constants, register_palette()
  figures       new kinds for kit.make_figure / make_walker / make_rig:
                  ahom, ahom_rower, mughal, rajput, lachit, ahom_king (Chakradhwaj),
                  ahom_prince (Udayaditya), atan, ram_singh
                pose 'lie' (Lachit sick on a mat), 'calm'
                make_munawwar, make_horse, make_mounted, make_lachit_sick, make_hengdang
  boats         make_ahom_boat, make_mughal_boat, make_boat_bridge
  works         make_palisade_rampart, make_hill_fort, make_ladder, make_torch
  shelter       make_thatch_shelter
"""
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

_HERE = os.path.dirname(os.path.abspath(__file__))
_COLACHEL = os.path.normpath(os.path.join(_HERE, "..", "..", "Battle of Colachel", "blender"))
if _COLACHEL not in sys.path:
    sys.path.insert(0, _COLACHEL)

import colachel_kit as kit                                    # noqa: E402
from colachel_kit import MB, T, S, Rx, Ry, Rz, mat, instance, hide_source   # noqa: E402

PI = math.pi

# ============================================================================ palette
AHOM_WHITE = (0.93, 0.91, 0.86)
AHOM_RED = (0.78, 0.13, 0.10)
MUGHAL_GREEN = (0.11, 0.36, 0.17)
MUGHAL_GREEN_DK = (0.07, 0.25, 0.11)
SAFFRON = (0.93, 0.66, 0.12)
SAFFRON_DK = (0.82, 0.50, 0.10)
PALE_GOLD = (0.94, 0.85, 0.52)

_NEW_COLOURS = {
    "skin_as":     (0.66, 0.46, 0.34),       # warm medium brown (cast sheet), checked under the saraighat_look grade
    "eye":         (0.10, 0.06, 0.045),
    "mouth":       (0.33, 0.17, 0.12),
    "bowl_clay":   (0.60, 0.34, 0.24),
    "pot_clay":    (0.60, 0.33, 0.24),
    "bowl_water":  (0.45, 0.50, 0.50),
    "bolster_dk":  (0.66, 0.54, 0.36),
    "mat_c":       (0.84, 0.74, 0.52),
    "ahom_white":  AHOM_WHITE,
    "ahom_red":    AHOM_RED,
    "mughal_green": MUGHAL_GREEN,
    "mughal_green_dk": MUGHAL_GREEN_DK,
    "mughal_white": (0.90, 0.89, 0.84),
    "saffron":     SAFFRON,
    "saffron_dk":  SAFFRON_DK,
    "pale_gold":   PALE_GOLD,
    "pale_gold_dk": (0.84, 0.72, 0.38),
    "ahom_fold":   (0.82, 0.80, 0.74),
    "grey_hair":   (0.74, 0.74, 0.72),
    "boot":        (0.30, 0.20, 0.13),
    "belt_gold":   (0.62, 0.44, 0.22),
    "hull_dug":    (0.33, 0.23, 0.16),        # Ahom dugout: dark wet timber
    "hull_dug_in": (0.45, 0.33, 0.23),
    "hull_mu":     (0.27, 0.21, 0.17),        # Mughal war boat planking
    "hull_mu_dk":  (0.18, 0.14, 0.11),
    "hull_wale":   (0.33, 0.26, 0.20),
    "cannon":      (0.20, 0.20, 0.22),
    "bamboo":      (0.78, 0.69, 0.30),
    "bamboo_dk":   (0.55, 0.47, 0.20),
    "bamboo_gr":   (0.50, 0.58, 0.22),
    "thatch_gold": (0.84, 0.68, 0.32),
    "thatch_gold2": (0.74, 0.58, 0.27),
    "bolster":     (0.78, 0.66, 0.47),
    "mat_a":       (0.78, 0.66, 0.44),
    "mat_b":       (0.70, 0.58, 0.38),
    "clay_pot":    (0.70, 0.36, 0.22),
    "horse_brown": (0.46, 0.25, 0.15),
    "horse_white": (0.91, 0.89, 0.84),
    "mane":        (0.13, 0.09, 0.07),
    "flag_green":  MUGHAL_GREEN,
    "flag_red":    (0.80, 0.12, 0.09),
    "palisade":    (0.66, 0.52, 0.28),
    "palisade_dk": (0.52, 0.40, 0.22),
    "earth":       (0.66, 0.45, 0.23),
    "rampart_top": (0.74, 0.53, 0.27),
    "earth_dk":    (0.55, 0.36, 0.19),
    "ditch":       (0.28, 0.20, 0.14),
    "dry_grass":   (0.62, 0.58, 0.28),
    "torch_flame": (1.0, 0.62, 0.15),
    "skin_shade":  (0.52, 0.34, 0.25),
    "scabbard_dk": (0.16, 0.10, 0.08),
    "skin_hero":   (0.62, 0.42, 0.30),
    "ahom_red_dk": (0.58, 0.09, 0.07),
    "shawl_grey":  (0.66, 0.66, 0.64),
    "shawl_grey_dk": (0.50, 0.50, 0.50),
    "mouth_dk":    (0.40, 0.20, 0.16),
    "skin_shade_sick": (0.55, 0.44, 0.40),
    "eye_white":   (0.90, 0.88, 0.83),
}


def register_palette():
    """Add the Saraighat colours to kit.PALETTE (idempotent)."""
    for k, v in _NEW_COLOURS.items():
        kit.PALETTE.setdefault(k, v)


register_palette()


# ============================================================================ small helpers
def _lib(name, collection, factory):
    """Get-or-create a hidden library object (shared mesh for instances)."""
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = factory(name, collection)
        hide_source(ob)
    return ob


def _recalc(mb):
    bmesh.ops.recalc_face_normals(mb.bm, faces=list(mb.bm.faces))


def _flag(mb, base, w, h, m, style="rect", rng=None, wave=0.12):
    """Double-sided flag in the XZ plane hanging from a pole at `base` (pole top). Flies toward +X."""
    base = Vector(base)
    rng = rng or random.Random(1)
    n = 4
    if style == "pennant":                      # long triangle
        top = [Vector((0, 0, 0)), Vector((w, wave * 1.2, -h * 0.5))]
        for side in (1, -1):
            pts = [base + Vector((0, 0, 0)), base + Vector((0, 0, -h)), base + Vector((w, wave, -h * 0.5))]
            mb.face([mb.bm.verts.new(p) for p in (pts if side > 0 else pts[::-1])], m)
        return
    cols = []
    for i in range(n + 1):
        u = i / n
        y = math.sin(u * 3.0) * wave * w
        cols.append((base + Vector((u * w, y, 0)), base + Vector((u * w, y, -h))))
    for i in range(n):
        a, b = cols[i], cols[i + 1]
        quad = [a[0], b[0], b[1], a[1]]
        mb.face([mb.bm.verts.new(p) for p in quad], m)
        mb.face([mb.bm.verts.new(p) for p in quad[::-1]], m)


def _ngon_ring(mb, centre, r, z0, z1, m, sides=6):
    mb.cone(T(centre[0], centre[1], (z0 + z1) / 2), m, segments=sides, r1=r, r2=r, depth=z1 - z0)


# ============================================================================ FIGURES
# Smooth low-poly people (v2): natural proportions (head about 1/7 of the height), faceted rounded heads,
# tapered 6-sided limbs, an 8-sided tapered torso, flared 8-sided cloth skirts, wedge hands and feet.
# Figures are built from kit primitives only (box / cone / ico / seg) so kit._SplitMB (rigs) still works.
# A pose dict may carry extra keys the drawing code reads through get(): "mode" (leg shape: stand, cross,
# kneel, bench, ride, lie), "bendL"/"bendR" ((forward, inward) elbow bend in radians) and "prop".
LACHIT_LIKE = ("lachit", "uncle", "envoy")          # the white jacket / dhoti cut
AS_KINDS = {"ahom", "ahom_rower", "mughal", "rajput", "lachit", "ahom_king", "ahom_prince", "atan",
            "ram_singh", "uncle", "envoy"}
LIMB_K = 1.2                # limb thickness factor (clear silhouettes at 640x360)
HEAD_SCALE = 1.28           # head is about 0.26 m tall on a 1.8 m figure (1/7), a touch bigger than life
_NECK = 1.47
_HM = T(0, 0, _NECK) @ S(HEAD_SCALE, HEAD_SCALE, HEAD_SCALE) @ T(0, 0, -_NECK)
_DEPTH = 0.75               # torso front-to-back / side-to-side ratio
SEG = 12                    # sides of the torso
SEG_S = 10                  # sides of skirts and sashes


_PROF = [(0.90, 0.158), (1.06, 0.168), (1.24, 0.215), (1.36, 0.248), (1.41, 0.232)]   # (z, radius) of the torso
# hero (close-up) tier: set by the hero=True figure functions around the drawing call
_HERO = [False]
_FACE = ["auto"]
_HPROF = [(0.90, 0.152), (1.00, 0.142), (1.12, 0.140), (1.26, 0.186), (1.36, 0.212), (1.41, 0.19)]   # waist, rounded chest, real shoulders


def _prof():
    return _HPROF if _HERO[0] else _PROF


def _hk():
    """Radius factor for garments (skirts, sashes) over the slimmer hero torso."""
    return 0.9 if _HERO[0] else 1.0


def _hs():
    """Head scale: 1.28 for crowds and H shots, 1.1 for hero close-ups."""
    return 1.15 if _HERO[0] else HEAD_SCALE


def _chest_r(z, slim=1.0):
    P = _prof()
    z = max(P[0][0], min(P[-1][0], z))
    for (z0, r0), (z1, r1) in zip(P, P[1:]):
        if z <= z1:
            return (r0 + (r1 - r0) * (z - z0) / (z1 - z0)) * slim
    return P[-1][1] * slim


def _surf_y(z, x=0.0, slim=1.0):
    """Front surface y of the torso at height z and sideways offset x (for placing straps and trims)."""
    r = _chest_r(z, slim)
    return _DEPTH * r * math.sqrt(max(0.0, 1.0 - (x / r) ** 2)) * 0.97


def _pk(get, key, default=None):
    """Read an extra key from the pose dict (get is the per-part getter; extra keys return (mb, value))."""
    try:
        return get(key)[1]
    except (KeyError, TypeError, IndexError):
        return default


def _lm(put, part, p0, p1, r0, r1, m, sides=6, fx=1.0, fy=1.0, spin=0.0):
    """Tapered n-sided limb from p0 to p1 (radius r0 -> r1), optionally flattened (fx across, fy front-back)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ln = d.length
    if ln < 1e-5:
        return
    up = "Y" if abs(d.x) > 0.95 * ln else "X"
    q = d.to_track_quat("Z", up).to_matrix().to_4x4()
    put(part, "cone", T((p0 + p1) / 2) @ q @ S(fx, fy, 1.0) @ Rz(spin), m, segments=sides, r1=r0, r2=r1, depth=ln)


def _head(h, skin="skin_as", beard=None, moustache=True, stern=False, brow="hair", stache="hair"):
    """Head drawn through h (the head-scaled drawing function): neck, faceted skull, jaw, ears, bold brows,
    clear dark eyes, a wedge nose, moustache and beard. Features are oversized so they read at 640x360."""
    h("cone", T(0, 0.005, 1.505), skin, segments=8, r1=0.056, r2=0.05, depth=0.13)                  # neck
    h("cone", T(0, 0.0, 1.465), skin, segments=8, r1=0.088, r2=0.058, depth=0.05)                    # neck base (trapezius)
    h("ico", T(0, -0.005, 1.64) @ S(0.1, 0.118, 0.128), skin, r=1.0, sub=2)                       # skull
    h("cone", T(0, 0.03, 1.567), skin, segments=6, r1=0.048, r2=0.092, depth=0.066)               # jaw / chin
    for sx in (-1, 1):
        h("box", T(sx * 0.1, -0.005, 1.632) @ S(0.02, 0.04, 0.058), skin)                         # ears
        h("box", T(sx * 0.04, 0.1, 1.652) @ S(0.026, 0.012, 0.022), "eye")                        # big dark eyes
        tilt = -sx * (0.3 if stern else 0.06)
        h("box", T(sx * 0.042, 0.099, 1.682) @ Ry(tilt) @ S(0.05, 0.012, 0.012), brow)            # bold brows
    h("cone", T(0, 0.098, 1.622) @ Rx(-PI / 2) @ Rz(-PI / 2), skin, segments=3, r1=0.034, r2=0.004, depth=0.07)
    h("box", T(0, 0.101, 1.556) @ S(0.036, 0.008, 0.007), "mouth")                                # mouth line
    if moustache:
        _moustache(h, stache)
    if beard:
        h("ico", T(0, 0.036, 1.532) @ S(0.108, 0.1, 0.086), beard, r=1.0, sub=1)
        h("cone", T(0, 0.064, 1.48), beard, segments=6, r1=0.034, r2=0.085, depth=0.1)
        _moustache(h, beard)



# face presets for the hero tier: eye openness (1 open, 0 shut), brow tilt (+ inner ends raised), brow height, mouth curve (+ smile), eye bags
FACES = {
    "neutral":  dict(o=0.82, tilt=0.05, bz=0.0, mc=0.0, bags=0.0),
    "sick":     dict(o=0.36, tilt=0.30, bz=0.003, mc=-0.25, bags=1.0),
    "stern":    dict(o=0.95, tilt=-0.10, bz=-0.006, mc=-0.06, bags=0.0),
    "pleading": dict(o=1.0, tilt=0.40, bz=0.008, mc=-0.35, bags=0.3),
    "calm":     dict(o=0.62, tilt=0.12, bz=0.002, mc=0.22, bags=0.0),
    "shut":     dict(o=0.03, tilt=0.10, bz=0.0, mc=-0.05, bags=0.6),
    "speak":    dict(o=1.0, tilt=0.18, bz=0.004, mc=-0.1, bags=0.0, open=1.0),   # mouth open: arguing, calling out
    "plead_open": dict(o=1.0, tilt=0.42, bz=0.008, mc=-0.3, bags=0.3, open=0.6),
}
_HKIND = [None]          # kind being drawn (so the face can shape its moustache)


def _head_hero(h, skin="skin_as", beard=None, moustache=True, stern=False, brow="hair", stache="hair"):
    """Hero (close-up) head, drawn through h (head-scaled about the neck, 1.1x): visible neck, rounded skull, jaw and chin, ears, a nose
    with a bridge and wings, eyes with sclera, iris and an upper lid that sets how open they are, thin brows, a lip line, and a moustache /
    beard shaped to the character. The expression comes from _FACE[0]: neutral, sick, stern, pleading, calm, shut (or 'auto')."""
    face = _FACE[0]
    if face == "auto":
        face = "stern" if stern else "neutral"
    F = FACES.get(face, FACES["neutral"])
    sick = face == "sick" or skin == "skin_sick"
    shade = "skin_shade_sick" if sick else "skin_shade"
    h("cone", T(0, 0.005, 1.505), skin, segments=8, r1=0.054, r2=0.05, depth=0.13)                      # neck
    h("cone", T(0, 0.0, 1.462), skin, segments=8, r1=0.082, r2=0.056, depth=0.05)                       # neck base
    h("ico", T(0, -0.004, 1.642) @ S(0.093, 0.108, 0.117), skin, r=1.0, sub=2)                         # skull
    h("cone", T(0, 0.026, 1.574) @ S(1.0, 0.92, 1.0), skin, segments=8, r1=0.058, r2=0.088, depth=0.07)  # jaw
    h("ico", T(0, 0.05, 1.54) @ S(0.042, 0.032, 0.03), skin, r=1.0, sub=1)                            # chin
    for sx in (-1, 1):
        h("ico", T(sx * 0.094, -0.006, 1.634) @ S(0.012, 0.024, 0.036), skin, r=1.0, sub=1)             # ears
    # nose: bridge, tip and wings
    h("cone", T(0, 0.108, 1.628) @ Rx(-PI / 2 + 0.35) @ Rz(PI / 6), skin, segments=4, r1=0.015, r2=0.019, depth=0.06)
    h("ico", T(0, 0.127, 1.604) @ S(1.0, 0.9, 0.85), skin, r=0.019, sub=1)
    for sx in (-1, 1):
        h("ico", T(sx * 0.02, 0.115, 1.601) @ S(1, 0.8, 0.8), skin, r=0.011, sub=1)
    # eyes
    ez, ex, ey = 1.659, 0.037, 0.091
    o = F["o"]
    for sx in (-1, 1):
        x = sx * ex
        h("ico", T(x, ey - 0.002, ez) @ S(1.35, 0.55, 0.95), shade, r=0.0225, sub=1)                    # soft socket
        h("ico", T(x, ey + 0.003, ez) @ S(1.0, 0.5, 0.62), "eye_white", r=0.0205, sub=1)                # sclera
        h("ico", T(x - sx * 0.0015, ey + 0.0075, ez - 0.0015) @ S(1, 0.45, 1), "eye", r=0.0112, sub=1)  # iris / pupil
        top = ez + 0.0128
        cover = 0.0256 * (1.0 - o)
        lh = cover + 0.007
        h("box", T(x, ey + 0.0085, top + 0.0045 - lh / 2) @ S(0.047, 0.012, lh), skin)                   # upper lid
        if F["bags"]:
            h("box", T(x, ey + 0.003, ez - 0.0185) @ S(0.04, 0.008, 0.007 + 0.004 * F["bags"]), shade)    # tired shadow under the eye
        tilt = sx * F["tilt"] * 0.9
        h("box", T(x * 1.02, ey + 0.007, 1.689 + F["bz"] + 0.002 * abs(F["tilt"])) @ Ry(tilt) @ S(0.045, 0.0075, 0.0068), brow)   # thin brow
    # mouth
    mc = F["mc"]
    for sx in (-1, 1):
        h("box", T(sx * 0.0165, 0.1, 1.5585 + abs(mc) * 0.002) @ Ry(-sx * mc * 0.9) @ S(0.0175, 0.005, 0.0055), "mouth_dk")
    if F.get("open"):                                                    # open mouth: dark gap, teeth line, dropped lower lip
        op = F["open"]
        h("box", T(0, 0.099, 1.553) @ S(0.034, 0.008, 0.014 * op + 0.004), "mouth_dk")
        h("box", T(0, 0.1035, 1.5605 + 0.003 * op) @ S(0.026, 0.004, 0.004), "eye_white")
        h("box", T(0, 0.098, 1.5425 - 0.002 * op) @ S(0.026, 0.006, 0.006), "mouth")
    # facial hair, shaped by the character
    kind = _HKIND[0]
    thick = {"lachit": 0.55, "uncle": 1.5, "envoy": 1.6, "ahom_king": 0.8, "ahom_prince": 0.45, "ahom": 0.0}.get(kind, 1.0)
    if moustache and thick > 0:
        t = 0.012 * thick
        h("box", T(0, 0.1085, 1.577) @ S(0.038 + 0.01 * thick, 0.008, t), stache)
        for sx in (-1, 1):
            h("box", T(sx * (0.03 + 0.004 * thick), 0.104, 1.571 - 0.002 * thick) @ Ry(sx * (0.4 + 0.12 * thick)) @ S(0.034 + 0.008 * thick, 0.008, t), stache)
    if beard:
        h("ico", T(0, 0.04, 1.532) @ S(0.098, 0.086, 0.074), beard, r=1.0, sub=2)
        h("cone", T(0, 0.062, 1.488), beard, segments=6, r1=0.03, r2=0.07, depth=0.09)
        for sx in (-1, 1):
            h("ico", T(sx * 0.07, 0.01, 1.585) @ S(0.02, 0.05, 0.05), beard, r=1.0, sub=1)               # sideburns
        h("box", T(0, 0.106, 1.576) @ S(0.075, 0.01, 0.014), beard)


def _moustache(h, m):
    """Faceted strip that follows the upper lip and droops a little at the ends."""
    h("box", T(0, 0.104, 1.578) @ S(0.04, 0.012, 0.012), m)
    for sx in (-1, 1):
        h("box", T(sx * 0.04, 0.1, 1.572) @ Ry(sx * 0.45) @ S(0.04, 0.012, 0.012), m)


def _hair(h, m="hair"):
    """Faceted hair cap: top and back of the skull, leaving the forehead and face clear."""
    h("ico", T(0, -0.03, 1.668) @ S(0.107, 0.122, 0.118), m, r=1.0, sub=2)


def _turban(h, cloth, trim=None, tall=False, jewel=None, plume=None, pointed=False, fold=None):
    """Wrapped turban sitting on the skull: lower wrap, tilted fold, crown, knot. Drawn 14 percent wider than life
    (about the base of the wrap) so the turban colour reads at a distance."""
    fold = fold or cloth
    _h0 = h
    _TB = T(0, 0, 1.70) @ (S(0.97, 0.97, 0.8) if _HERO[0] else S(1.16, 1.16, 0.86)) @ T(0, 0, -1.70)

    def h(prim, M, m, **kw):
        _h0(prim, _TB @ M, m, **kw)

    h("ico", T(0, -0.005, 1.742) @ S(0.132, 0.138, 0.078), cloth, r=1.0, sub=2)
    h("ico", T(0, -0.01, 1.805) @ Rx(-0.12) @ Rz(0.35) @ S(0.118, 0.122, 0.072), fold, r=1.0, sub=2)
    h("ico", T(0, -0.01, 1.865) @ S(0.092, 0.096, 0.07), cloth, r=1.0, sub=1)
    h("ico", T(0.125, 0.0, 1.765) @ S(1, 1, 1.2), cloth, r=0.036, sub=1)                          # knot
    if tall:                                                                                       # royal tall folded turban
        h("ico", T(0, -0.01, 1.93) @ S(0.088, 0.09, 0.075), cloth, r=1.0, sub=1)
        h("ico", T(0, -0.012, 1.995) @ Rz(0.5) @ S(0.075, 0.075, 0.06), fold, r=1.0, sub=1)
    if pointed:                                                                                    # wrapped crown with a small top knot
        h("ico", T(0, -0.005, 1.875) @ S(0.095, 0.098, 0.07), cloth, r=1.0, sub=2)
        h("ico", T(0.02, -0.005, 1.935) @ Rz(0.4) @ S(0.05, 0.05, 0.05), fold, r=1.0, sub=1)
    if trim:                                                                                       # clear band round the wrap
        h("cone", T(0, -0.005, 1.722) @ S(0.134, 0.14, 1.0) @ Rz(PI / 10), trim, segments=10, r1=1.0, r2=1.0, depth=0.032)
    if jewel:
        h("ico", T(0, 0.138, 1.775), jewel, r=0.03, sub=1)
        h("box", T(0, 0.134, 1.775) @ S(0.06, 0.02, 0.06), "gold")
    if plume:
        h("box", T(0.0, 0.12, 1.88) @ Rx(-0.2) @ S(0.03, 0.02, 0.16), plume)
        h("box", T(0.0, 0.105, 1.96) @ Rx(-0.45) @ S(0.045, 0.02, 0.09), plume)


def _headcloth(h, rng):
    """White head band with a knot and two short tails (Ahom soldier / rower); hair shows above it."""
    h("cone", T(0, -0.008, 1.717) @ S(0.094, 0.11, 1.0) @ Rz(PI / 8), "ahom_white", segments=8, r1=1.0, r2=1.0, depth=0.046)
    side = rng.choice((-1, 1))
    h("ico", T(side * 0.055, 0.1, 1.728) @ S(1, 0.8, 1), "ahom_white", r=0.03, sub=1)
    h("box", T(side * 0.075, -0.1, 1.68) @ Rx(0.2) @ S(0.032, 0.014, 0.1), "ahom_white")


def _torso(body, m, slim=1.0):
    """Rounded 12-sided torso built from stacked tapered rings (belly, chest, shoulders) so the silhouette is
    chamfered rather than a box, with sloping shoulders up to the neck."""
    P = _prof()
    dep = 0.8 if _HERO[0] else _DEPTH
    for (z0, r0), (z1, r1) in zip(P, P[1:]):
        body("cone", T(0, 0, (z0 + z1) / 2) @ S(1.0, dep, 1.0), m, segments=SEG,
             r1=r0 * slim, r2=r1 * slim, depth=z1 - z0)
    body("cone", T(0, 0, 1.435) @ S(1.0, dep, 1.0), m, segments=SEG,
         r1=P[-1][1] * slim, r2=0.07 if _HERO[0] else 0.09, depth=0.05)
    if _HERO[0]:                                                       # shoulder yoke: real shoulders joining the arms to the chest
        body("ico", T(0, 0, 1.372) @ S(1.0, 0.42, 0.25), m, r=0.285 * slim, sub=2)


def _strip(body, p0, p1, w, t, m, w1=None):
    """A flat tapered band (width w at p0, w1 at p1, thickness t) laid between two points: cloth sashes,
    shawls, hanging sash ends."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    w1 = w if w1 is None else w1
    up = "Y" if abs(d.x) > 0.95 * d.length else "X"
    q = d.to_track_quat("Z", up).to_matrix().to_4x4()
    k = 1.0 / math.sqrt(2.0)
    body("cone", T((p0 + p1) / 2) @ q @ S(1.0, t / max(w, w1), 1.0) @ Rz(PI / 4), m, segments=4,
         r1=w * k, r2=w1 * k, depth=d.length)


def _strap(body, x0, z0, x1, z1, m, w=0.05, t=0.022, off=0.02, back=False, n=4):
    """Diagonal cross-belt that follows the curved torso surface (n short bands from (x0,z0) to (x1,z1))."""
    sgn = -1.0 if back else 1.0
    pts = []
    for i in range(n + 1):
        u = i / n
        x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * u
        pts.append((x, sgn * (_surf_y(z, x) + off), z))
    for a, b in zip(pts, pts[1:]):
        _strip(body, a, b, w, t, m)


def _skirt(body, z0, z1, rb, rt, m, sy=0.8, hem=None, zb=None):
    """Flared 8-sided cloth skirt (hem radius rb at z0, waist radius rt at z1) with a twisted lower tier so
    the hem zigzags like folded cloth. zb: optional lower limit (seated figures)."""
    if zb is not None:
        z0 = max(z0, zb)
    rb, rt = rb * (1.0 if _hk() == 1.0 else 0.94), rt * _hk()
    h = z1 - z0
    body("cone", T(0, 0, z0 + h / 2) @ S(1.0, sy, 1.0) @ Rz(PI / SEG_S), m, segments=SEG_S, r1=rb, r2=rt, depth=h)
    th = min(0.16, h * 0.4)
    body("cone", T(0, 0, z0 + th / 2) @ S(1.0, sy, 1.0), m, segments=SEG_S, r1=rb * 1.05, r2=rb * (1.0 - 0.02), depth=th)
    if hem:
        body("cone", T(0, 0, z0 + 0.018) @ S(1.0, sy, 1.0), hem, segments=SEG_S, r1=rb * 1.055, r2=rb * 1.055, depth=0.04)


def _folds(body, z0, z1, rb, rt, m, sy=0.8, xs=(-0.09, 0.0, 0.1), t=0.02):
    """A few tapered fold ridges down the front of a skirt (a slightly different tone of the same cloth)."""
    for x in xs:
        pts = []
        for z in (z1 - 0.04, z0 + 0.03):
            r = rt + (rb - rt) * (z1 - z) / max(1e-6, z1 - z0)
            xx = x * r / rt
            pts.append((xx, sy * r * math.sqrt(max(0.0, 1.0 - (xx / r) ** 2)) * 0.97 + 0.012, z))
        _strip(body, pts[0], pts[1], 0.028, t, m, w1=0.06)


def _sash(body, z, h, r, m, slim=1.0):
    r = r * _hk()
    body("cone", T(0, 0, z) @ S(1.0, _DEPTH + 0.04, 1.0) @ Rz(PI / SEG_S), m, segments=SEG_S, r1=r * slim, r2=r * slim, depth=h)


def _panel(body, x, z0, z1, w, t, m, n=4, skirt=None):
    """Vertical cloth panel (width w across, thickness t) hugging the front of the torso from z1 (top) down to z0, in n steps so it follows the
    chest curve. skirt = (z_top_of_skirt, y_waist, y_hem) continues it over a flared skirt."""
    zs = [z1 + (z0 - z1) * i / n for i in range(n + 1)]
    for za, zb in zip(zs, zs[1:]):
        zm = (za + zb) / 2
        if skirt and zm < skirt[0]:
            u = (skirt[0] - zm) / max(1e-6, skirt[0] - z0)
            y = skirt[1] + (skirt[2] - skirt[1]) * u
        else:
            y = _surf_y(zm, x)
        body("box", T(x, y + t / 2, zm) @ Rx(0.0) @ S(w, t, abs(za - zb) * 1.04), m)


def _hero_band(body, m, dk, edge=None, w=0.085, tail=True):
    """Hero shawl: a thin folded band over the left shoulder, across the chest to the right hip, with fold planes, an optional contrasting
    edge, a short tail hanging at the hip and a band down the back."""
    p0, p1 = Vector((0.2, 0.152, 1.43)), Vector((-0.17, 0.158, 0.9))
    if edge:
        _strip(body, p0 + Vector((0, -0.006, 0)), p1 + Vector((0, -0.006, 0)), w + 0.032, 0.03, edge, w1=w * 1.1 + 0.032)
    _strip(body, p0, p1, w, 0.04, m, w1=w * 1.12)
    for t, sgn in ((0.28, 1), (0.52, -1), (0.76, 1)):                   # fold planes across the band
        c = p0.lerp(p1, t)
        _strip(body, c + Vector((-0.045, 0.02, 0.02 * sgn)), c + Vector((0.045, 0.02, -0.02 * sgn)), 0.028, 0.02, dk, w1=0.02)
    body("ico", T(0.205, 0.04, 1.40) @ S(1.0, 1.2, 0.55), m, r=0.085, sub=1)                    # bunched on the shoulder
    if tail:
        if edge:
            _strip(body, p1 + Vector((0.0, -0.006, 0.0)), p1 + Vector((-0.02, 0.018, -0.34)), w * 1.1 + 0.03, 0.03, edge, w1=w * 1.3 + 0.03)
        _strip(body, p1, p1 + Vector((-0.02, 0.02, -0.34)), w * 1.1, 0.04, m, w1=w * 1.3)
    q0, q1 = Vector((0.19, -0.12, 1.42)), Vector((-0.1, -0.13, 0.78))
    if edge:
        _strip(body, q0 + Vector((0, 0.006, 0)), q1 + Vector((0, 0.006, 0)), w + 0.032, 0.03, edge, w1=w * 1.2 + 0.032)
    _strip(body, q0, q1, w, 0.04, m, w1=w * 1.2)


def _shawl(body, m, slim=1.0, wide=False):
    """Draped faceted shawl: a rounded cap over the left shoulder, a band across the chest to the right hip,
    a band over the back and a hanging tail. wide=True (the king): a broad red cloth with a hanging side panel."""
    k = 1.5 if wide else 1.0
    body("ico", T(0.2 * slim, 0.0, 1.41) @ S(1.0, 1.1, 0.6), m, r=0.2 * (1.15 if wide else 1.0), sub=1)
    _strip(body, (0.2 * slim, 0.15, 1.43), (-0.2 * slim, 0.185, 0.82), 0.2 * k, 0.06, m, w1=0.17 * k)
    _strip(body, (0.2 * slim, -0.15, 1.43), (-0.12 * slim, -0.185, 0.9), 0.2 * k, 0.06, m, w1=0.17 * k)
    _strip(body, (-0.2 * slim, 0.19, 0.86), (-0.25 * slim, 0.2, 0.42), 0.17 * k, 0.05, m, w1=0.2 * k)
    if wide:                                                              # cloth hanging from the left shoulder, front and side
        _strip(body, (0.27 * slim, 0.02, 1.4), (0.33 * slim, 0.0, 0.5), 0.3, 0.07, m, w1=0.36)
        _strip(body, (0.22 * slim, -0.17, 1.38), (0.2 * slim, -0.22, 0.6), 0.3, 0.06, m, w1=0.34)


def _leg_joints(mode, sx):
    """Knee, ankle and toe of one leg, relative to its hip pivot (sx = +1 for the x>0 leg)."""
    if mode == "cross":                                    # thigh out and forward, shin tucked under the other
        return ((sx * 0.2, 0.27, -0.07), (-sx * 0.06, 0.34, -0.1 if sx > 0 else -0.06),
                (-sx * 0.14, 0.4, -0.105 if sx > 0 else -0.07))
    if mode == "kneel":                                    # knees on the ground, shins and feet flat behind
        return ((0.0, 0.16, -0.42), (0.0, -0.2, -0.385), (0.0, -0.42, -0.43))
    if mode == "bench":                                    # seated on a thwart: knees up, feet down
        return ((0.0, 0.40, 0.10), (0.0, 0.50, -0.28), (0.0, 0.70, -0.31))
    if mode == "ride":
        return ((0.0, 0.15, -0.42), (0.0, 0.0, -0.80), (0.0, 0.19, -0.85))
    if mode == "lie":                                      # feet fall outward
        return ((0.0, 0.03, -0.45), (0.0, 0.0, -0.83), (sx * 0.17, 0.09, -0.86))
    return ((0.0, 0.03, -0.45), (0.0, 0.0, -0.83), (0.0, 0.19, -0.865))


def _draw_as(get, kind, rng, cloth="cloth_w", armed=True):
    """Saraighat figure kinds. Same part layout as kit._draw_figure (pivots at hip / shoulder)."""
    def put(part, prim, M, m, **kw):
        mb, P = get(part)
        getattr(mb, prim)(P @ M, m, **kw)

    def body(prim, M, m, **kw):
        put("body", prim, M, m, **kw)

    hero = _HERO[0]
    _HKIND[0] = kind
    LK = 1.0 if hero else LIMB_K
    PAD = 0.7 if hero else 1.0
    head_fn = _head_hero if hero else _head
    nod, turn = _pk(get, "nod", 0.0), _pk(get, "turn", 0.0)
    HS_ = _hs()
    HM = T(0, 0, _NECK) @ Rz(turn) @ Rx(-nod) @ S(HS_, HS_, HS_) @ T(0, 0, -_NECK)

    def hb(prim, M, m, **kw):                         # head parts: scaled up about the neck (nod: bow forward)
        put("body", prim, HM @ M, m, **kw)

    def seg(part, p0, p1, r0, r1, m, **kw):
        mb, P = get(part)
        mb.seg(P @ Vector(p0), P @ Vector(p1), r0, r1, m, **kw)

    def lm(part, p0, p1, r0, r1, m, **kw):
        _lm(put, part, p0, p1, r0, r1, m, **kw)

    def _rk(part):                                          # hero: slimmer arms and legs (real proportions)
        return LK * ((0.8 if part.startswith("arm") else 0.92) if hero else 1.0)

    def lb(part, p0, p1, r0, r1, m, **kw):                 # body limb: thicker than life so it reads at 640x360
        k_ = _rk(part)
        _lm(put, part, p0, p1, r0 * k_, r1 * k_, m, **kw)

    EL = Vector((0, 0.02, -0.28))                           # elbow, in arm space

    def low(part, pivot):
        """put-function drawing into a limb's lower segment (forearm / shin) when the rig has one, else None."""
        try:
            lmb, LP = get(part + "_lo")
        except (KeyError, TypeError, IndexError):
            return None
        if lmb is None:
            return None
        sh = T(-Vector(pivot))

        def putl_(_p, prim, M, m, **kw):
            getattr(lmb, prim)(LP @ sh @ M, m, **kw)
        return putl_

    def lbl(part, pivot, p0, p1, r0, r1, m, **kw):         # lower body limb (thicker than life)
        pl = low(part, pivot)
        k_ = _rk(part)
        _lm(pl or put, part, p0, p1, r0 * k_, r1 * k_, m, **kw)

    def lml(part, p0, p1, r0, r1, m, **kw):                # weapon / held item on the forearm
        pl = low(part, EL)
        _lm(pl or put, part, p0, p1, r0, r1, m, **kw)

    def putl(part, prim, M, m, **kw):
        pl = low(part, EL)
        (pl or put)(part, prim, M, m, **kw)

    sk = "skin_hero" if hero else "skin_as"
    mode = _pk(get, "mode", "stand")
    sitting = mode in ("cross", "kneel", "bench")
    royal = kind in ("ahom_king", "ahom_prince")
    slim = 0.9 if kind == "ahom_prince" else 1.0
    robe_len = kind in ("ahom_king", "ahom_prince", "atan")
    zb = 0.8 if sitting else None                      # seated: no long skirt hanging to the ground

    # ------------------------------------------------------------------ legs
    for leg, sx in (("legL", 1), ("legR", -1)):
        K, A, TO = (Vector(v) for v in _leg_joints(mode, sx))
        hip = Vector((0, 0, 0))
        bent = (K - hip).normalized().dot((A - K).normalized()) < 0.93
        if kind in ("ahom", "ahom_rower"):
            lb(leg, hip, K * 0.78, 0.112, 0.1, "ahom_white", sides=8)                          # dhoti to the knee
            lb(leg, K * 0.76, K * 0.9, 0.104, 0.104, "ahom_red", sides=8)                        # red hem band
            lb(leg, K * 0.85, K, 0.08, 0.072, sk)
            kc = K + (A - K) * 0.3
            lbl(leg, K, K, kc, 0.072, 0.08, sk)                                                      # calf
            lbl(leg, K, kc, A, 0.08, 0.048, sk)
            shoe = sk
        elif kind in LACHIT_LIKE:
            mid = K * 0.5
            lb(leg, hip, mid, 0.112, 0.104, "ahom_white", sides=8)                               # baggy trousers, folded
            lb(leg, mid, K, 0.108, 0.09, "ahom_white", sides=8, spin=PI / 8)
            km = (K + A) * 0.5
            lbl(leg, K, K, km, 0.094, 0.082, "ahom_white", sides=8, spin=PI / 8)
            lbl(leg, K, km, A, 0.084, 0.058, "ahom_white", sides=8)
            for fx_, z0_, z1_ in ((0.0, -0.1, -0.42), (sx * 0.055, -0.14, -0.38)):                # dhoti fold ridges
                lb(leg, (fx_, 0.112, z0_), (fx_ * 1.2, 0.098, z1_), 0.026, 0.014, "ahom_fold", sides=4, fx=0.7)
            lbl(leg, K, A + (K - A).normalized() * 0.1, A + (K - A).normalized() * 0.04, 0.062, 0.06, "ahom_red", sides=8)
            shoe = "boot"
        elif robe_len:
            lb(leg, hip, K, 0.09, 0.075, "ahom_white", sides=8)
            lbl(leg, K, K, A, 0.075, 0.05, "ahom_white", sides=8)
            shoe = sk
        else:                                                                                    # mughal / rajput / ram_singh
            lb(leg, hip, K, 0.11, 0.092, "mughal_white", sides=8)
            lbl(leg, K, K, A + (K - A).normalized() * 0.15, 0.092, 0.07, "mughal_white", sides=8)
            lbl(leg, K, A + (K - A).normalized() * 0.17, A, 0.064, 0.05, "boot" if kind != "mughal" else "black")
            shoe = "boot" if kind != "mughal" else "black"
        if bent:                                                                                 # knee joint ball
            if kind in ("ahom", "ahom_rower"):
                put(leg, "ico", T(K), sk, r=0.072 * LK, sub=1)
            else:
                put(leg, "ico", T(K), "ahom_white" if kind in LACHIT_LIKE or robe_len else "mughal_white", r=0.085 * LK, sub=1)
        heel = A + Vector((0, -0.04, -0.03))
        toe = TO
        if mode == "kneel":
            heel = A + Vector((0, 0.03, -0.0))
        lbl(leg, K, heel, toe, 0.052, 0.04, shoe, sides=4, fx=1.0, fy=0.72, spin=PI / 4)

    # ------------------------------------------------------------------ arms
    sleeve = {"lachit": "ahom_white", "uncle": "ahom_white", "envoy": "ahom_white", "atan": "ahom_white", "ahom_king": "ahom_white", "ahom_prince": "ahom_white",
              "mughal": "mughal_green", "rajput": "saffron", "ram_singh": "saffron"}.get(kind)
    cuff = {"mughal": "mughal_white", "ram_singh": "gold", "rajput": "mughal_white", "lachit": "ahom_red", "uncle": "ahom_fold", "envoy": "gold",
            "atan": "ahom_white"}.get(kind, "gold")
    fat = 1.1 if kind in ("mughal", "rajput", "ram_singh") else 1.0
    short = kind in ("ahom", "ahom_rower") and not armed        # unarmed Ahom (attendants): short tunic sleeves
    hands = {}
    for arm, s in (("armL", 1), ("armR", -1)):
        beta, gamma = _pk(get, "bend" + arm[-1], (0.18, 0.0))
        el = Vector((0, 0.02, -0.28))
        v = (Rz(s * gamma) @ Rx(beta)).to_3x3() @ Vector((0, 0, -1))
        wr = el + v * 0.25
        he = wr + v * 0.13
        hands[arm] = (wr + v * 0.06, v)
        d1 = Vector((0, 0.008, -0.14))
        if sleeve is None:                                                                       # bare arm
            if short and hero:                                                                   # short, tapered tunic sleeve
                put(arm, "ico", T(0, 0, 0.0) @ S(1, 1, 0.85), "ahom_white", r=0.078, sub=1)
                lb(arm, (0, 0, 0.02), (0, 0.01, -0.17), 0.074, 0.082, "ahom_white", sides=8)
                lb(arm, (0, 0.01, -0.165), el, 0.056, 0.05, sk, sides=8)
            elif short:                                                                          # short flared tunic sleeve
                put(arm, "ico", T(s * 0.02, 0, -0.05) @ S(1, 1, 0.8), "ahom_white", r=0.088 * LK * PAD, sub=2)
                lb(arm, (0, 0, -0.04), (0, 0.01, -0.2), 0.086, 0.104, "ahom_white", sides=8)
                lb(arm, (0, 0.01, -0.19), el, 0.058, 0.054, sk, sides=8)
            else:
                put(arm, "ico", T(s * 0.02, 0, -0.05) @ S(1, 1, 0.8), sk, r=0.086 * LK * PAD, sub=2)       # deltoid
                lb(arm, (0, 0, -0.04), d1, 0.086, 0.076, sk, sides=8)                              # deltoid taper
                lb(arm, d1, el, 0.076, 0.058, sk, sides=8)
            lbl(arm, EL, el, wr, 0.06, 0.044, sk)
            if beta > 0.35:
                put(arm, "ico", T(el), sk, r=0.056 * LK, sub=1)
        else:
            put(arm, "ico", T(s * 0.02, 0, -0.05) @ S(1, 1, 0.8), sleeve, r=0.088 * fat * LK * PAD, sub=2)
            lb(arm, (0, 0, -0.04), d1, 0.086 * fat, 0.076 * fat, sleeve, sides=8)
            lb(arm, d1, el, 0.076 * fat, 0.062 * fat, sleeve, sides=8)
            lbl(arm, EL, el, wr, 0.066 * fat, 0.054 * fat, sleeve, sides=8 if fat > 1 else 6)
            if beta > 0.35:
                put(arm, "ico", T(el), sleeve, r=0.068 * fat * LK, sub=1)
            lbl(arm, EL, wr - v * 0.045, wr + v * 0.005, 0.06 * fat, 0.06 * fat, cuff)
            if royal:
                lb(arm, (0, 0, -0.13), (0, 0.01, -0.17), 0.082, 0.082, "gold")                   # gold armlet
        if hero:                                                                                         # mitten hand with a thumb
            side = Vector((s * -1.0, 0, 0))
            vc = (v + Vector((0, 0.5, 0))).normalized()                                                    # fingers curl a little toward the palm
            lbl(arm, EL, wr - v * 0.015, wr + v * 0.03, 0.036, 0.05, sk, sides=7, fx=1.15, fy=0.9)           # wrist
            putl(arm, "ico", T(wr + v * 0.085 + Vector((0, 0.008, 0))) @ S(1.0, 0.62, 1.25), sk, r=0.056, sub=1)   # rounded palm
            for fi, fx_ in enumerate((-0.026, -0.009, 0.009, 0.026)):                                      # four fingers as one mitten with grooves
                pass
            lbl(arm, EL, wr + v * 0.12 + Vector((0, 0.0, 0)), wr + v * 0.145 + vc * 0.07, 0.056, 0.04, sk, sides=7, fx=1.15, fy=0.62)   # curled fingers
            lbl(arm, EL, wr + v * 0.02 + side * 0.04 + Vector((0, 0.016, 0)), wr + v * 0.105 + side * 0.055 + Vector((0, 0.04, 0)),
                0.03, 0.02, sk, sides=6)                                                                 # thumb
        else:
            lbl(arm, EL, wr, he, 0.046, 0.032, sk, sides=5, fx=0.7, fy=1.0)                              # hand wedge
            lbl(arm, EL, wr + v * 0.01 + Vector((s * -0.012, 0.025, 0)), wr + v * 0.065 + Vector((s * -0.012, 0.035, 0)),
                0.016, 0.012, sk, sides=4)                                                            # thumb

    # ------------------------------------------------------------------ body + head per kind
    if kind in ("ahom", "ahom_rower"):
        shirt = rng.random() < 0.92
        _torso(body, "ahom_white" if shirt else sk)
        _skirt(body, 0.72, 0.96, 0.215, 0.175, "ahom_white", sy=0.76, zb=zb)                    # tunic / dhoti hips
        _sash(body, 1.0, 0.12, 0.188, "ahom_red")                                                  # wide red sash
        _strip(body, (0.12, 0.158, 0.97), (0.15, 0.15, 0.6), 0.075, 0.025, "ahom_red", w1=0.1)     # hanging end
        _strip(body, (0.14, 0.15, 0.97), (0.2, 0.14, 0.66), 0.06, 0.022, "ahom_red", w1=0.08)
        _strap(body, -0.15, 1.4, 0.15, 0.97, "cloth_t")                                           # carrying strap
        _strap(body, -0.15, 1.4, 0.15, 0.97, "cloth_t", back=True)
        head_fn(hb, sk, moustache=rng.random() < 0.5)
        _hair(hb)
        _headcloth(hb, rng)
        if armed:                                                                               # dao in the right hand
            H, v = hands["armR"]
            d = Vector((0, 0.72, -0.69)).normalized()
            lml("armR", H - d * 0.03, H + d * 0.82, 0.024, 0.014, "steel", sides=4, fx=0.3, fy=1.0, spin=PI / 4)
            lml("armR", H - d * 0.07, H + d * 0.07, 0.026, 0.026, "post", sides=5)
    elif kind in LACHIT_LIKE:
        # lachit: white jacket + dhoti, red sash and turban band. uncle: older, plainer (cream sash, grey moustache).
        # envoy: the king's messenger (gold trim, pale-gold shawl, heavy black moustache).
        acc = {"lachit": "ahom_red", "uncle": "ahom_fold", "envoy": "gold"}[kind]
        _torso(body, "ahom_white", 0.95 if kind == "lachit" else 1.0)
        _skirt(body, 0.66, 0.97, 0.235, 0.19, "ahom_white", sy=0.78, zb=zb)                     # jacket skirt
        if not sitting:
            _folds(body, 0.7, 0.96, 0.235, 0.19, "ahom_fold", sy=0.78, xs=(-0.07, 0.07))
        body("cone", T(0, 0, 1.47) @ S(1, 1, 1), "ahom_white", segments=8, r1=0.072, r2=0.066, depth=0.06)    # collar
        _strip(body, (0.04, _surf_y(1.4, 0.04) + 0.01, 1.4), (0.05, _surf_y(0.97, 0.05) + 0.012, 0.97), 0.02, 0.012, "ahom_fold")
        _sash(body, 1.0, 0.16, 0.205, acc)                                                       # sash
        _strip(body, (0.09, 0.16, 0.97), (0.12, 0.15, 0.56), 0.1, 0.025, acc, w1=0.13)            # sash tails
        _strip(body, (-0.04, 0.16, 0.97), (-0.1, 0.14, 0.64), 0.08, 0.025, acc, w1=0.11)
        if kind == "envoy":
            if hero:
                _hero_band(body, "pale_gold", "pale_gold_dk", edge="gold")
            else:
                _shawl(body, "pale_gold")
        if kind == "uncle":
            if hero:
                _hero_band(body, "shawl_grey", "shawl_grey_dk", w=0.1)
            head_fn(hb, sk, stern=False, brow="grey_hair", stache="grey_hair")
            hb("box", T(0, 0.108, 1.572) @ S(0.085, 0.016, 0.02), "grey_hair")                            # fuller grey moustache
            for sx in (-1, 1):
                hb("box", T(sx * 0.05, 0.103, 1.556) @ Ry(sx * 0.6) @ S(0.045, 0.014, 0.016), "grey_hair")
            hb("ico", T(0, -0.03, 1.668) @ S(0.107, 0.122, 0.118), "grey_hair", r=1.0, sub=2)
            _turban(hb, "ahom_white")
        else:
            head_fn(hb, sk, stern=(kind == "lachit"))
            _hair(hb)
            _turban(hb, "ahom_white", trim=("ahom_red" if kind == "lachit" else "gold"))
        if armed:                                                                                # gold-handled sword
            H, v = hands["armR"]
            d = Vector((0, 0.72, -0.69)).normalized()
            if hero:                                                                             # curved hengdang, red-wrapped grip
                side_ = Vector((1, 0, 0)).cross(d).normalized()
                def _hs_seg(a, b, r0, r1, m, sd, fx=1.0):
                    M_ = d.to_track_quat("Y", "Z").to_matrix().to_4x4()
                    lml("armR", H + M_ @ a, H + M_ @ b, r0, r1, m, sides=sd, fx=fx, fy=1.0, spin=PI / 4)
                _hengdang_parts(_hs_seg, lambda c, sz, m: lml("armR", H + d.to_track_quat("Y", "Z").to_matrix() @ (c - Vector((sz.x / 2, 0, 0))),
                                H + d.to_track_quat("Y", "Z").to_matrix() @ (c + Vector((sz.x / 2, 0, 0))), 0.02, 0.02, m, sides=4),
                                lambda c, r, m: lml("armR", H + d.to_track_quat("Y", "Z").to_matrix() @ c, H + d.to_track_quat("Y", "Z").to_matrix() @ c + d * 0.02, r, r, m, sides=6))
            else:
                lml("armR", H - d * 0.03, H + d * 0.95, 0.05, 0.022, "steel", sides=4, fx=0.55, fy=1.0, spin=PI / 4)
            if not hero:
                lml("armR", H - d * 0.09, H + d * 0.07, 0.03, 0.03, "gold", sides=6)
                lml("armR", H + d * 0.07 - Vector((0.06, 0, 0)), H + d * 0.07 + Vector((0.06, 0, 0)), 0.018, 0.018, "gold", sides=4)
    elif royal:
        sh = "ahom_red" if kind == "ahom_king" else "pale_gold"
        robe = "ahom_white" if kind == "ahom_king" else "pale_gold"
        _torso(body, "ahom_white", slim)
        _skirt(body, 0.13, 0.99, 0.29 * slim, 0.2, robe, sy=0.8, hem="gold", zb=zb)
        if not sitting:
            _folds(body, 0.2, 0.95, 0.29 * slim, 0.2, "ahom_fold" if kind == "ahom_king" else "pale_gold_dk", sy=0.8,
                   xs=(-0.12, 0.12, 0.0) if kind == "ahom_king" else (-0.12, 0.12))
        if kind == "ahom_prince":
            _strip(body, (0, 0.2 * slim, 0.95), (0, 0.24 * slim, 0.2), 0.16, 0.025, "ahom_white", w1=0.22)
        else:
            _strip(body, (0, 0.2, 0.95), (0, 0.245, 0.22), 0.14, 0.025, "ahom_white", w1=0.2)
            _strip(body, (0, 0.22, 0.4), (0, 0.245, 0.3), 0.22, 0.03, "gold", w1=0.24)
        _sash(body, 0.99, 0.1, 0.21 * slim, "gold")
        if hero:                                                                                 # thin folded cloak band (not a slab) + a cape behind
            _hero_band(body, sh, "ahom_red_dk" if kind == "ahom_king" else "pale_gold_dk", edge="gold", w=0.15 if kind == "ahom_king" else 0.1)
            if kind == "ahom_king":
                body("box", T(0, -0.185, 1.0) @ Rx(0.04) @ S(0.44, 0.035, 0.9), "ahom_red_dk")
                body("box", T(0, -0.19, 0.55) @ S(0.46, 0.03, 0.04), "gold")
        else:
            _shawl(body, sh, slim, wide=(kind == "ahom_king"))
        for z, r in ((1.43, 0.15), (1.34, 0.185)):
            body("cone", T(0, 0.02, z) @ Rx(-0.25), "gold", segments=10, r1=r * slim, r2=r * slim, depth=0.022)
        head_fn(hb, sk)
        _hair(hb)
        _turban(hb, "ahom_white", trim="gold", tall=True, plume="ahom_white" if kind == "ahom_king" else "pale_gold",
                jewel="red" if kind == "ahom_prince" else None)
        if armed:
            for i in range(4):                                                                  # curved dao at the hip
                body("box", T(0.27 + 0.03 * i, 0.12 - 0.2 * i, 0.82 - 0.06 * i) @ Rx(-0.5 + i * 0.22)
                     @ S(0.03, 0.22, 0.05), "steel")
            body("box", T(0.26, 0.24, 0.9) @ S(0.05, 0.12, 0.05), "gold")
    elif kind == "atan":
        _torso(body, "ahom_white")
        _skirt(body, 0.1, 0.95, 0.285, 0.19, "ahom_white", sy=0.8, hem="ahom_red", zb=zb)
        if not sitting:
            _folds(body, 0.2, 0.92, 0.285, 0.19, "ahom_fold", sy=0.8, xs=(0.0,), t=0.018)
        for sx in (-1, 1):                                                                       # red-edged open vest
            _strip(body, (sx * 0.075, _surf_y(1.43, sx * 0.075) + 0.012, 1.43), (sx * 0.115, _surf_y(1.0, 0.1) + 0.018, 1.0),
                   0.022, 0.014, "ahom_red")
            _strip(body, (sx * 0.115, _surf_y(1.0, 0.1) + 0.018, 1.0), (sx * 0.125, 0.255, 0.16), 0.022, 0.014, "ahom_red")
            _strip(body, (sx * 0.175, 0.0, 1.45), (sx * 0.075, _surf_y(1.43, sx * 0.075) + 0.012, 1.43), 0.022, 0.014, "ahom_red")
        head_fn(hb, sk, beard="grey_hair")
        hb("ico", T(0, -0.03, 1.668) @ S(0.107, 0.122, 0.118), "grey_hair", r=1.0, sub=2)
        _turban(hb, "ahom_white")
    elif kind == "mughal":
        _torso(body, "mughal_green")
        _skirt(body, 0.5, 0.98, 0.29, 0.2, "mughal_green", sy=0.8, zb=zb)                        # knee-length coat
        if not sitting:
            _folds(body, 0.55, 0.95, 0.29, 0.2, "mughal_green_dk", sy=0.8, xs=(-0.13, 0.13))
        _sash(body, 1.0, 0.15, 0.225, "mughal_white")                                            # broad white sash
        _strip(body, (0.1, 0.17, 0.97), (0.12, 0.215, 0.62), 0.1, 0.03, "mughal_white", w1=0.13)
        _strip(body, (0.0, _surf_y(1.4) + 0.012, 1.4), (0.0, _surf_y(1.12) + 0.014, 1.12), 0.03, 0.014, "mughal_green_dk")
        body("cone", T(0, 0, 1.47), "mughal_white", segments=8, r1=0.07, r2=0.066, depth=0.04)
        head_fn(hb, sk, beard="hair")
        _turban(hb, "mughal_green", trim="mughal_white", pointed=True)
        if armed and mode == "ride":                                                             # cavalry: lance, green pennon
            H, v = hands["armR"]
            lml("armR", H + Vector((0, 0.0, -0.9)), H + Vector((0, 0.0, 1.45)), 0.024, 0.018, "post", sides=5)
            lml("armR", H + Vector((0, 0.0, 1.45)), H + Vector((0, 0.0, 1.75)), 0.05, 0.0, "steel", sides=4)
            putl("armR", "box", T(H + Vector((0.0, -0.17, 1.28))) @ S(0.02, 0.34, 0.2), "mughal_green")
        elif armed:                                                                              # matchlock, butt to the ground
            seg("body", (-0.38, 0.09, 0.04), (-0.38, 0.1, 1.4), 0.038, 0.03, "post", sides=5)
            seg("body", (-0.38, 0.1, 1.3), (-0.38, 0.11, 2.1), 0.024, 0.02, "steel", sides=4)
            body("box", T(-0.38, 0.14, 1.2) @ S(0.04, 0.05, 0.1), "iron")
    elif kind in ("ram_singh", "rajput"):
        rp = kind == "ram_singh"
        _torso(body, "saffron")
        _skirt(body, 0.46, 0.98, 0.31, 0.2, "saffron", sy=0.8, hem="gold", zb=zb)                # jama to the knee
        if not sitting:
            _folds(body, 0.52, 0.95, 0.31, 0.2, "saffron_dk", sy=0.8, xs=(-0.15, 0.15))
        _strip(body, (0, _surf_y(1.42) + 0.012, 1.42), (0, _surf_y(1.0) + 0.016, 1.0), 0.15, 0.02, "mughal_white", w1=0.18)
        for sx in (-1, 1):
            _strip(body, (sx * 0.075, _surf_y(1.42) + 0.016, 1.42), (sx * 0.09, _surf_y(1.0) + 0.02, 1.0), 0.022, 0.014, "gold")
        _sash(body, 1.0, 0.13, 0.205, "belt_gold" if rp else "mughal_white")                    # belt / sash
        if hero and rp:                                                                           # saffron coat over a cream under-robe, collar and borders
            _panel(body, 0.0, 1.0, 1.43, 0.17, 0.03, "mughal_white", n=6)                                # cream front of the under-robe
            for sx in (-1, 1):
                _panel(body, sx * 0.1, 1.0, 1.43, 0.03, 0.04, "saffron_dk", n=3)                        # lapel borders
                _panel(body, sx * 0.07, 0.5, 0.96, 0.024, 0.03, "gold", n=3, skirt=(0.96, 0.19, 0.29))   # gold edge down the skirt front
            _panel(body, 0.0, 0.5, 0.96, 0.14, 0.02, "mughal_white", n=3, skirt=(0.96, 0.19, 0.29))      # cream panel down the skirt
            body("cone", T(0, 0, 1.475), "gold", segments=10, r1=0.09, r2=0.082, depth=0.04)               # collar
        if rp:
            _strip(body, (0, 0.17, 1.0), (0, 0.18, 1.0), 0.28, 0.02, "gold")
        head_fn(hb, sk, beard="hair" if rp else None)
        _hair(hb)
        _turban(hb, "saffron", trim="gold", jewel="red" if rp else None, plume="mughal_white" if rp else None)
        if rp:
            seg("body", (0.28, 0.0, 1.0), (0.38, 0.52, 0.28), 0.032, 0.03, "black", sides=4)       # sheathed sword
            putl("armL", "cone", T(0.1, 0.0, -0.36) @ Ry(PI / 2), "shield", segments=12, r1=0.3, r2=0.3, depth=0.05)
            putl("armL", "cone", T(0.125, 0.0, -0.36) @ Ry(PI / 2), "brass", segments=12, r1=0.31, r2=0.31, depth=0.02)
            putl("armL", "cone", T(0.15, 0.0, -0.36) @ Ry(PI / 2), "brass", segments=8, r1=0.08, r2=0.04, depth=0.06)
        elif armed:                                                                              # lance and a small round shield
            H, v = hands["armR"]
            lml("armR", H + Vector((0, 0.0, -0.9)), H + Vector((0, 0.0, 1.45)), 0.022, 0.017, "post", sides=5)
            lml("armR", H + Vector((0, 0.0, 1.45)), H + Vector((0, 0.0, 1.75)), 0.05, 0.0, "steel", sides=4)
            putl("armL", "cone", T(0.1, 0.0, -0.36) @ Ry(PI / 2), "shield", segments=12, r1=0.25, r2=0.25, depth=0.05)
            putl("armL", "cone", T(0.125, 0.0, -0.36) @ Ry(PI / 2), "gold", segments=8, r1=0.07, r2=0.04, depth=0.05)

    # ------------------------------------------------------------------ props carried by pose
    prop = _pk(get, "prop")
    if prop == "bowl":                                                                           # bowl held in both hands
        try:
            PB, PL, PR = get("body")[1], get("armL")[1], get("armR")[1]
            mid = (PL @ hands["armL"][0] + PR @ hands["armR"][0]) / 2
            Mb = T(PB.inverted() @ (mid + Vector((0, 0, 0.0)))) @ PB.inverted().to_3x3().to_4x4()
        except (TypeError, ValueError, AttributeError):
            Mb = T(0, 0.43, 1.06)
        body("cone", Mb @ T(0, 0, -0.01), "bowl_clay", segments=10, r1=0.04, r2=0.085, depth=0.075)
        body("cone", Mb @ T(0, 0, 0.028), "bowl_water", segments=10, r1=0.074, r2=0.074, depth=0.008)
    elif prop in ("cloth_R", "cloth_L"):                                                         # folded cloth in a hand
        arm = "armR" if prop == "cloth_R" else "armL"
        H, v = hands[arm]
        putl(arm, "box", T(H + v * 0.04) @ S(0.09, 0.1, 0.035), "canvas")
        putl(arm, "box", T(H + v * 0.04 + Vector((0, 0.01, 0.025))) @ Rz(0.5) @ S(0.075, 0.085, 0.03), "ahom_white")


# ---- hook into the kit so make_figure / make_walker / make_rig know the new kinds
def _install():
    cur = kit._draw_figure
    if getattr(cur, "_saraighat", False):
        return

    def _draw_figure(get, kind, rng, cloth="cloth_w", armed=True):
        if kind in AS_KINDS:
            return _draw_as(get, kind, rng, cloth, armed=armed)
        return cur(get, kind, rng, cloth, armed=armed)
    _draw_figure._saraighat = True
    kit._draw_figure = _draw_figure

    cur_legs = kit._rig_seated_legs

    def _seated_legs(mb, kind):
        if kind not in AS_KINDS:
            return cur_legs(mb, kind)
        hz = kit.SEAT_H + 0.09
        thigh, shin, shoe = {"ahom": ("ahom_white", "skin_as", "skin_as"),
                             "ahom_rower": ("ahom_white", "skin_as", "skin_as"),
                             "mughal": ("mughal_white", "mughal_white", "black")}.get(
            kind, ("ahom_white", "ahom_white", "skin_as"))
        for sx in (-1, 1):
            x = sx * 0.1
            mb.seg((x, 0.0, hz), (x, 0.42, hz + 0.02), 0.1, 0.085, thigh, sides=8)
            mb.seg((x, 0.42, hz + 0.02), (x, 0.5, 0.07), 0.075, 0.05, shin, sides=6)
            mb.cone(T(x, 0.57, 0.04) @ S(1.0, 1.0, 0.7), shoe, segments=4, r1=0.06, r2=0.06, depth=0.2) \
                if False else mb.box(T(x, 0.57, 0.04) @ S(0.11, 0.24, 0.07), shoe)
    _seated_legs._saraighat = True
    kit._rig_seated_legs = _seated_legs

    cur_mf = kit.make_figure
    # pose names the existing callers use, mapped to the better looking Saraighat poses
    remap = {"stand": "stand_as", "point": "point_as"}

    def _make_figure(name, collection, kind, seed=0, cloth="cloth_w", pose="stand", armed=True):
        if kind in AS_KINDS:
            if pose == "sit":
                pose = "row" if kind == "ahom_rower" else ("bench" if kind == "mughal" else "sit_cross")
            pose = remap.get(pose, pose)
        old = kit.FIG_BEVEL
        kit.FIG_BEVEL = 0.0 if kind in AS_KINDS else old       # smooth low-poly: no edge bevels (keeps faces low)
        try:
            return cur_mf(name, collection, kind, seed=seed, cloth=cloth, pose=pose, armed=armed)
        finally:
            kit.FIG_BEVEL = old
    _make_figure._saraighat = True
    kit.make_figure = _make_figure


_install()

# ---------------------------------------------------------------- poses (same dict as kit.POSES)
# Pose dict: part -> matrix (body, legL, legR, armL, armR) plus optional "mode", "bendL", "bendR", "prop".
# Every dict is built around the hip pivot (z = 0.88 standing) and shoulder pivots (+-0.27, 0, 1.4).
_ST = {"legL": T(0.1, 0, 0.88), "legR": T(-0.1, 0, 0.88)}
_SH = {"armL": (0.27, 0, 0.52), "armR": (-0.27, 0, 0.52)}      # shoulder pivots relative to the hip height


def _mk(hz, lean, arms, mode, legx=0.1, **extra):
    """Pose around hip height hz (metres above the ground), leaning forward by `lean` rad about the hips.
    arms = {"armL": (swing_x, swing_y, bendL), "armR": ...}: swing in radians (Rx forward, Ry outward)."""
    L = T(0, 0, hz) @ Rx(-lean)
    d = {"body": L @ T(0, 0, -0.88), "legL": T(legx, 0, hz), "legR": T(-legx, 0, hz), "mode": mode}
    for a in ("armL", "armR"):
        fwd, out, bend = arms[a]
        sgn = 1 if a == "armL" else -1
        d[a] = L @ T(*_SH[a]) @ Rx(fwd) @ Ry(-sgn * out)
        d["bend" + a[-1]] = bend
    d.update(extra)
    return d


# lying on his back on a mat, head toward -Y, face up
_LIEBASE = T(0, 0, 0.2) @ Rx(PI / 2)
LIE = {"body": _LIEBASE, "legL": T(0.1, -0.88, 0.2) @ Rx(PI / 2) @ Ry(-0.06),
       "legR": T(-0.1, -0.88, 0.2) @ Rx(PI / 2) @ Ry(0.06), "mode": "lie",
       "armL": T(0.27, -1.4, 0.2) @ Rx(PI / 2) @ Ry(-0.12), "bendL": (0.1, 0.0),
       "armR": T(-0.27, -1.4, 0.2) @ Rx(PI / 2) @ Ry(0.1), "bendR": (1.2, PI / 2)}          # right hand on the belly
RECLINE_E = math.radians(50)               # elevation of the back above the mat
RECLINE_TH = PI / 2 - RECLINE_E
_RB = T(0, -0.88, 0.2) @ Rx(RECLINE_TH) @ T(0, 0, -0.88)       # body pivots about the hip, lying legs unchanged
RECLINE = {"body": _RB, "legL": LIE["legL"], "legR": LIE["legR"], "mode": "lie", "nod": 0.45,
           "armL": _RB @ T(0.27, 0, 1.4) @ Rx(0.32) @ Ry(-0.1), "bendL": (0.55, 0.0),
           "armR": _RB @ T(-0.27, 0, 1.4) @ Rx(0.85) @ Ry(0.1), "bendR": (1.1, 0.9)}
CALM = {"body": Matrix.Identity(4), **_ST, "mode": "stand",
        "armL": T(0.27, 0, 1.4) @ Rx(0.3) @ Ry(0.3), "armR": T(-0.27, 0, 1.4) @ Rx(0.3) @ Ry(-0.3)}
STAND_AS = {"body": Matrix.Identity(4), **_ST, "mode": "stand",
            "armL": T(0.27, 0, 1.4) @ Ry(-0.05) @ Rx(0.04), "armR": T(-0.27, 0, 1.4) @ Ry(0.05) @ Rx(0.04),
            "bendL": (0.22, 0.0), "bendR": (0.22, 0.0)}
# arm raised forward, pointing (right arm), left hand down
POINT_AS = {"body": Matrix.Identity(4), **_ST, "mode": "stand",
            "armL": T(0.27, 0, 1.4) @ Ry(-0.05) @ Rx(0.05), "bendL": (0.3, 0.0),
            "armR": T(-0.27, 0, 1.4) @ Rx(1.42) @ Ry(0.2), "bendR": (0.0, 0.0)}
# sitting cross-legged on the ground, hands on the knees
SIT_CROSS = _mk(0.14, 0.05, {"armL": (0.42, 0.08, (0.25, 0.0)), "armR": (0.42, 0.08, (0.25, 0.0))}, "cross", legx=0.09)
# cross-legged, both hands at the lap holding a bowl
SIT_BOWL = _mk(0.14, 0.2, {"armL": (0.55, 0.0, (1.0, 0.8)), "armR": (0.55, 0.0, (1.0, 0.8))}, "cross", legx=0.09,
               prop="bowl", nod=0.25)
# kneeling upright, hands on the thighs
KNEEL = _mk(0.46, 0.05, {"armL": (0.35, 0.05, (0.75, 0.2)), "armR": (0.35, 0.05, (0.75, 0.2))}, "kneel")
# kneeling and leaning over a patient: right hand forward at head height with a cloth, left hand on the thigh
KNEEL_TEND = _mk(0.46, 0.62, {"armL": (0.85, 0.05, (0.9, 0.3)), "armR": (1.2, -0.1, (0.15, 0.0))}, "kneel",
                 prop="cloth_R", nod=0.5)
KNEEL_TEND_L = _mk(0.46, 0.62, {"armR": (0.85, 0.05, (0.9, 0.3)), "armL": (1.2, -0.1, (0.15, 0.0))}, "kneel",
                   prop="cloth_L", nod=0.5)
# seated on a thwart, knees up, arms forward to the oar
ROW = _mk(0.1, -0.1, {"armL": (1.1, 0.12, (0.05, 0.0)), "armR": (1.1, 0.12, (0.05, 0.0))}, "bench")
# seated on a bench / thwart, hands on the thighs
BENCH = _mk(0.1, 0.0, {"armL": (0.5, 0.05, (0.9, 0.2)), "armR": (0.5, 0.05, (0.9, 0.2))}, "bench")
# resting on the ground, leaning forward (labourer)
SIT_REST = _mk(0.14, 0.3, {"armL": (0.5, 0.05, (0.5, 0.3)), "armR": (0.5, 0.05, (0.5, 0.3))}, "cross", legx=0.09)
# relaxed standing (hero): soft elbows, hips tilted with weight on the right leg, left knee eased, small head tilt and turn
_SR_B = T(0, 0, 0.88) @ Ry(0.035) @ Rx(-0.02) @ T(0, 0, -0.88)
STAND_RELAXED = {"body": _SR_B, "legL": T(0.1, 0, 0.88) @ Rx(0.17) @ Ry(0.02), "legR": T(-0.1, 0, 0.88) @ Ry(-0.01), "mode": "stand",
                 "armL": _SR_B @ T(0.27, 0, 1.4) @ Rx(0.12) @ Ry(-0.07), "bendL": (0.6, 0.0),
                 "armR": _SR_B @ T(-0.27, 0, 1.4) @ Rx(0.06) @ Ry(0.07), "bendR": (0.5, 0.0), "nod": 0.05, "turn": 0.1}
kit.POSES["stand_relaxed"] = STAND_RELAXED
# an older man: slight stoop, head forward, hands loosely at the sides
STAND_OLD = _mk(0.88, 0.1, {"armL": (0.12, 0.05, (0.35, 0.0)), "armR": (0.1, 0.05, (0.35, 0.0))}, "stand", nod=0.18)
kit.POSES["stand_old"] = STAND_OLD
# Ram Singh at a low desk (S14): cross-legged, head bowed and turned a little toward the camera, left hand to the brow, right hand on the desk
DESK_BOW = _mk(0.14, 0.3, {"armL": (0.75, 0.5, (2.0, 0.0)), "armR": (1.2, -0.05, (0.25, 0.0))}, "cross", legx=0.09, nod=0.3, turn=-0.25)
kit.POSES["desk_bow"] = DESK_BOW
# bending to dig with a hoe
_DIG = T(0, 0, 0.88) @ Rx(-0.55)
DIG = {"body": _DIG @ T(0, 0, -0.88), **_ST, "mode": "stand",
       "armL": _DIG @ T(0.27, 0, 0.52) @ Rx(1.5) @ Ry(-0.1), "bendL": (-0.15, 0.0),
       "armR": _DIG @ T(-0.27, 0, 0.52) @ Rx(1.5) @ Ry(0.1), "bendR": (-0.15, 0.0)}
# standing with a basket balanced on the head, both arms up
CARRY = {"body": Matrix.Identity(4), **_ST, "mode": "stand",
         "armL": T(0.27, 0, 1.4) @ Rx(PI) @ Ry(0.25), "bendL": (-0.3, 0.9),
         "armR": T(-0.27, 0, 1.4) @ Rx(PI) @ Ry(-0.25), "bendR": (-0.3, 0.9)}
for _n, _p in (("stand_as", STAND_AS), ("point_as", POINT_AS), ("sit_cross", SIT_CROSS), ("sit_bowl", SIT_BOWL),
               ("kneel", KNEEL), ("kneel_tend", KNEEL_TEND), ("kneel_tend_L", KNEEL_TEND_L), ("row", ROW),
               ("bench", BENCH), ("sit_rest", SIT_REST), ("dig", DIG), ("carry", CARRY), ("lie", LIE),
               ("calm", CALM)):
    kit.POSES[_n] = _p
kit.POSES["recline"] = RECLINE
HLIE = dict(LIE)                                    # hero lying pose: head turned a little toward the camera, a slight nod
HLIE["turn"] = -0.5
HLIE["nod"] = 0.1


def _recline_pose(th, hero=False):
    """Reclining pose propped at body angle `th` (about the hip), legs flat; hero adds a turned head."""
    B = T(0, -0.88, 0.2) @ Rx(th) @ T(0, 0, -0.88)
    d = {"body": B, "legL": LIE["legL"], "legR": LIE["legR"], "mode": "lie", "nod": 0.35 if hero else 0.45,
         "armL": B @ T(0.27, 0, 1.4) @ Rx(0.32) @ Ry(-0.1), "bendL": (0.55, 0.0),
         "armR": B @ T(-0.27, 0, 1.4) @ Rx(0.85) @ Ry(0.1), "bendR": (1.1, 0.9)}
    if hero:
        d["turn"] = 0.4
    return d
kit.POSES["sit_lean"] = KNEEL_TEND        # the old hook_world attendant pose: now a kneeling tender


def hand_point(pose, arm="armR"):
    """Where the hand of `arm` ends up in figure space (origin on the ground between the feet, +Y forward) for
    a pose name: use it to place a figure so its hand touches a target (e.g. the kneeling attendant's cloth)."""
    P = kit.POSES[pose]
    beta, gamma = P.get("bend" + arm[-1], (0.18, 0.0))
    sgn = 1 if arm == "armL" else -1
    v = (Rz(sgn * gamma) @ Rx(beta)).to_3x3() @ Vector((0, 0, -1))
    return P[arm] @ (Vector((0, 0.02, -0.28)) + v * 0.31 + v * 0.04)


def make_figure(name, collection, kind, seed=0, pose="stand", armed=True, cloth="cloth_w"):
    """kit.make_figure with the Saraighat kinds (static single mesh).
    Poses: stand, point, sit (cross-legged; rowers: row; Mughal: bench), sit_cross, sit_bowl, kneel,
    kneel_tend (+ kneel_tend_L mirrored), sit_lean (= kneel_tend), row, bench, sit_rest, lie, calm."""
    return kit.make_figure(name, collection, kind, seed=seed, cloth=cloth, pose=pose, armed=armed)


def _hengdang_parts(add_seg, add_box, add_ico, length=0.9, scabbard=False, bend=0.12):
    """Geometry callbacks for the hengdang along +Y from the hilt end at the origin (blade curves toward -Z, edge down)."""
    def pt(t):
        return Vector((0, 0.1 + length * t, -bend * t * t))
    n = 8
    for i in range(n):
        a, b = pt(i / n), pt((i + 1) / n)
        w = 0.05 - 0.012 * (i / n)
        if scabbard:
            add_seg(a, b, w * 0.62, w * 0.55, "scabbard_dk", 6)
        else:
            add_seg(a, b, w * 0.5, w * 0.42, "steel", 4, 0.28)
    if scabbard:
        add_seg(pt(0.0), pt(0.12), 0.034, 0.034, "gold", 6)
        add_seg(pt(0.88), pt(1.0), 0.03, 0.026, "gold", 6)
    add_box(Vector((0, 0.1, 0)), Vector((0.14, 0.03, 0.04)), "gold")                               # guard
    add_seg(Vector((0, 0.1, 0)), Vector((0, -0.17, 0.02)), 0.026, 0.024, "gold", 6)                  # handle
    for k in range(5):                                                                              # red cloth wrapped round the grip
        y0 = 0.05 - 0.045 * k
        add_seg(Vector((0, y0, 0.002)), Vector((0, y0 - 0.03, 0.004)), 0.031, 0.031, "ahom_red", 6)
    add_ico(Vector((0, -0.19, 0.02)), 0.034, "gold")                                                # pommel


def make_hengdang(name, collection, scabbard=False, length=0.9):
    """The hengdang: a curved, single-edged blade with a gold guard and handle wrapped in red cloth and a gold pommel. Lies along +Y with
    the hilt end at the origin (blade curves down to -Z). scabbard=True gives the sheathed sword (dark lacquer sheath, gold throat and tip)."""
    mb = MB(bevel=0.0)
    _hengdang_parts(lambda a, b, r0, r1, m, sd, fx=1.0: mb.seg(a, b, r0, r1, m, sides=sd),
                    lambda c, sz, m: mb.box(T(c) @ S(sz.x, sz.y, sz.z), m),
                    lambda c, r, m: mb.ico(T(c), m, r=r, sub=1), length=length, scabbard=scabbard)
    return mb.obj(name, collection)


def make_worker(name, collection, tool="hoe", seed=0, kind="ahom"):
    """Rampart labourer (S16b): tool = 'hoe' (bent over digging), 'basket' (earth basket on the head),
    'rest' (sitting, leaning), 'stand'. One static mesh, faces +Y."""
    rng = random.Random(seed)
    mb = MB(bevel=0.0)
    pose = {"hoe": DIG, "basket": CARRY, "rest": SIT_REST, "stand": STAND_AS}[tool]
    off = T(0, 0, 0.02) if tool == "rest" else Matrix.Identity(4)
    kit._draw_figure(lambda p: (mb, off @ pose[p] if isinstance(pose[p], Matrix) else pose[p]), kind, rng, armed=False)
    if tool == "hoe":
        mb.seg((0, 0.62, 1.08), (0, 1.22, 0.06), 0.03, 0.03, "post", sides=5)
        mb.box(T(0, 1.26, 0.06) @ Rx(-0.5) @ S(0.24, 0.05, 0.2), "iron")
        mb.ico(T(0.1, 1.5, 0.06) @ S(1, 1, 0.55), "earth", r=0.2, sub=1)
    elif tool == "basket":
        mb.cone(T(0, 0, 2.0), "bamboo_dk", segments=8, r1=0.24, r2=0.34, depth=0.24)
        mb.cone(T(0, 0, 2.13), "earth", segments=8, r1=0.3, r2=0.2, depth=0.1)
        mb.ico(T(0, 0, 2.2) @ S(1, 1, 0.6), "earth", r=0.22, sub=1)
    return mb.obj(name, collection)


def _draw_sword(mb, M, blade=0.85):
    """Hengdang (Ahom sword) lying along +Y from the hilt at the local origin: faceted blade, gold guard
    and hilt."""
    mb.cone(M @ T(0, 0.05 + blade / 2, 0.0) @ Rx(-PI / 2) @ S(1.0, 0.35, 1.0) @ Rz(PI / 4), "steel", segments=4,
            r1=0.034, r2=0.008, depth=blade)
    mb.box(M @ T(0, 0.04, 0.0) @ S(0.15, 0.025, 0.035), "gold")
    mb.cone(M @ T(0, -0.1, 0.0) @ Rx(-PI / 2), "gold", segments=6, r1=0.022, r2=0.02, depth=0.2)
    mb.ico(M @ T(0, -0.21, 0.0), "gold", r=0.03, sub=1)


def make_lachit_sick(name, collection, seed=0, mat_size=(1.5, 3.0), sword=True, sword_side=1, shawl=True, pale=True, pose="lie", hero=False, face="sick"):
    """Lachit Borphukan lying ill on a woven mat, head toward -Y (so the mat points at the viewer's left when
    the figure's feet face +Y), a rolled bolster at his head and his sword lying beside him. One mesh for
    the man, a child '<name>_Mat' for the mat, bolster and sword; origin at the mat centre.
    sword=False leaves the sword out (hook_world adds its own Hengdang).
    pose="recline": half sitting, propped on a wedge of bolsters at about 50 degrees with the shawl wrapped round his shoulders
    and his hands in his lap (S01 close-ups); the default "lie" is flat on his back."""
    rng = random.Random(seed)
    mb = MB(bevel=0.0)
    recline = pose == "recline"
    e_ = math.radians(30) if (recline and hero) else RECLINE_E          # hero recline: propped about 30 degrees
    th_ = PI / 2 - e_
    if recline:
        pose = RECLINE if not hero else _recline_pose(th_, hero=True)
    else:
        pose = HLIE if hero else LIE
    with hero_mode(hero, face):
        kit._draw_figure(lambda p: (mb, T(0, 0.8, 0.0) @ pose[p] if isinstance(pose[p], Matrix) else pose[p]),
                         "lachit", rng, armed=False)
    ob = mb.obj(name, collection)
    if pale:
        _recolor(ob, {"skin_as": "skin_sick", "skin_hero": "skin_sick"})                          # drawn, pale face and hands
        if hero:
            nt = kit.mat("skin_sick").node_tree.nodes.get("Principled BSDF")
            nt.inputs["Roughness"].default_value = 0.42                                         # a slight sweaty sheen
    # mat + bolster + sword (own mesh, joined)
    m2 = MB(bevel=0.0)
    shawl_ob = None
    if hero and shawl:                                                                           # hero: a draped, faceted shawl that covers him
        sm = MB(bevel=0.0)
        pivot = Vector((0.0, -0.3, 0.03))
        if recline:
            hipw = Vector((0.0, -0.08, 0.2))
            a_ = Vector((0, -math.sin(th_), math.cos(th_)))
            n_ = Vector((0, math.cos(th_), math.sin(th_)))
            sts = [(hipw + a_ * sv, n_, 0.285 - 0.01 * i, 0.13, 0.02) for i, sv in enumerate((0.22, 0.30, 0.38, 0.46, 0.53, 0.58))]
            _drape(sm, sts, rng=rng, hem=1, shift=pivot)                                        # wrapped round the chest and shoulders
            _bed_blanket(sm, rng, y0=-0.02) if False else None
            sts2 = [(Vector((0.0, y, 0.03)), (0, 0, 1), w, H - 0.03, 0.0) for (y, H, w) in _BED_ST if y >= 0.0]
            _drape(sm, sts2, rng=rng, hem=1, shift=pivot)                                       # blanket over hips and legs
        else:
            sts = [(Vector((0.0, y, 0.03)), (0, 0, 1), w, H - 0.03, 0.0) for (y, H, w) in _BED_ST]
            _drape(sm, sts, rng=rng, hem=2, shift=pivot)                                        # chest to feet like a blanket
        shawl_ob = sm.obj(name + "_Shawl", collection, parent=ob)
        shawl_ob.location = pivot
    if hero and shawl:
        pass
    elif recline and shawl:                                                                      # shawl wrapped round the shoulders, blanket over the legs
        th = RECLINE_TH
        Sh = T(0, -0.41, 0.63) @ Rx(th)
        m2.ico(Sh @ S(0.43, 0.25, 0.19), "shawl_sick", r=1.0, sub=2, jitter=0.03, rng=rng)
        m2.ico(Sh @ T(0, 0, 0.02) @ S(0.44, 0.255, 0.07), "shawl_sick_dk", r=1.0, sub=1)
        m2.ico(T(0, 0.38, 0.30) @ S(0.33, 0.42, 0.14), "shawl_sick", r=1.0, sub=2, jitter=0.03, rng=rng)
        m2.ico(T(0, 0.38, 0.30) @ S(0.335, 0.2, 0.142), "shawl_sick_dk", r=1.0, sub=1)
        m2.ico(T(0, 0.0, 0.31) @ S(0.3, 0.2, 0.1), "shawl_sick", r=1.0, sub=1)                  # tucked over the lap
    elif shawl:                                                                                  # wrapped in a blue-grey shawl: over the shoulders and the legs
        m2.ico(T(0, 0.38, 0.30) @ S(0.33, 0.42, 0.14), "shawl_sick", r=1.0, sub=2, jitter=0.03, rng=rng)        # draped over the legs
        m2.ico(T(0, 0.38, 0.30) @ S(0.335, 0.2, 0.142), "shawl_sick_dk", r=1.0, sub=1)                             # a darker woven band
        m2.ico(T(0.0, -0.52, 0.31) @ S(0.37, 0.2, 0.12), "shawl_sick", r=1.0, sub=2, jitter=0.03, rng=rng)         # wrapped over the shoulders
        m2.ico(T(0.0, -0.52, 0.31) @ S(0.375, 0.07, 0.122), "shawl_sick_dk", r=1.0, sub=1)
    _woven_mat(m2, T(0, 0, 0.0), mat_size[0], mat_size[1], rng)
    # rolled bolster: soft tan cloth, slightly squashed, ends gathered and rounded, a spiral seam and two ties
    by, bz, br = -1.1, 0.1, 0.115
    if hero and not recline:
        by, bz, br = -0.99, 0.12, 0.125                                                          # his head rests on the bolster
    if recline:                                                                                  # a wedge of bolsters holds him up
        by, bz, br = -0.98, 0.45, 0.14
        if hero:                                                                                 # lower, shallower wedge for 30 degrees
            by, bz, br = -1.0, 0.2, 0.14
        for k_, (cy, cz, ln) in enumerate(((-0.55, 0.30, 0.55), (-0.86, 0.52, 0.5))):             # two stacked soft bolsters
            m2.ico(T(0, cy, cz * (0.65 if hero else 1.0)) @ Rx(-e_) @ S(0.3, ln / 2, 0.13), "bolster" if k_ else "bolster_dk", r=1.0, sub=2)
        by, bz = -1.32, 0.17
    sq = S(1.0, 1.0, 0.86)                                                                       # a little flattened
    m2.cone(T(0, by, bz) @ sq @ Ry(PI / 2), "bolster", segments=10, r1=br, r2=br, depth=0.52)
    for sx in (-1, 1):
        m2.cone(T(sx * 0.29, by, bz) @ sq @ Ry(PI / 2), "bolster", segments=10, r1=br * 0.98, r2=br * 0.72, depth=0.07)
        m2.cone(T(sx * 0.335, by, bz) @ sq @ Ry(PI / 2), "bolster_dk", segments=10, r1=br * 0.72, r2=br * 0.38, depth=0.03)
        m2.ico(T(sx * 0.355, by, bz) @ S(1.0, 1.0, 0.86), "bolster_dk", r=br * 0.3, sub=1)
        m2.cone(T(sx * 0.19, by, bz) @ sq @ Ry(PI / 2), "bolster_dk", segments=10, r1=br * 1.03, r2=br * 1.03, depth=0.03)   # ties
    m2.seg((-0.22, by + 0.02, bz + br * 0.84), (0.22, by - 0.02, bz + br * 0.84), 0.012, 0.012, "bolster_dk", sides=4)   # seam
    if sword:
        _draw_sword(m2, T(sword_side * 0.56, -0.4, 0.045) @ Rz(0.03))
    m2.obj(name + "_Mat", collection, parent=ob)
    return ob


def _woven_mat(mb, M, w, d, rng, nx=14, ny=8, fine=True):
    """Woven mat laid at M: a fine diagonal twill of narrow straw strips in three tones (one flat quad per
    weave cell, so it stays low-poly), on a straw base with a bound edge. fine=False gives the old coarse checker."""
    mb.box(M @ T(0, 0, 0.012) @ S(w + 0.08, d + 0.08, 0.024), "mat_b")
    if fine:
        ni, nj = max(4, int(round(w / 0.05))), max(4, int(round(d / 0.15)))
        cw, cd = w / ni, d / nj
        tones = ("mat_a", "mat_a", "mat_b", "mat_c")
        for i in range(ni):
            for j in range(nj):
                tone = tones[(i + 3 * j) % 4]
                if rng.random() < 0.06:
                    tone = rng.choice(tones)
                x0, y0 = -w / 2 + cw * i, -d / 2 + cd * j
                pts = [M @ Vector((x0 + 0.004, y0 + 0.006, 0.027)), M @ Vector((x0 + cw - 0.004, y0 + 0.006, 0.027)),
                       M @ Vector((x0 + cw - 0.004, y0 + cd - 0.006, 0.027)), M @ Vector((x0 + 0.004, y0 + cd - 0.006, 0.027))]
                mb.face([mb.bm.verts.new(p) for p in pts], tone)
        for sx in (-1, 1):                                                                       # bound edge
            mb.box(M @ T(sx * (w / 2 + 0.005), 0, 0.03) @ S(0.06, d + 0.1, 0.03), "thatch_gold2")
        for sy in (-1, 1):
            mb.box(M @ T(0, sy * (d / 2 + 0.005), 0.03) @ S(w + 0.1, 0.06, 0.03), "thatch_gold2")
        return
    cw, cd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            if (i + j) % 2 == 0:
                mb.box(M @ T(-w / 2 + cw * (i + 0.5), -d / 2 + cd * (j + 0.5), 0.028) @ S(cw * 0.96, cd * 0.96, 0.012),
                       "mat_a")
    mb.box(M @ T(0, d / 2 + 0.01, 0.03) @ S(w + 0.1, 0.07, 0.03), "thatch_gold2")
    mb.box(M @ T(0, -d / 2 - 0.01, 0.03) @ S(w + 0.1, 0.07, 0.03), "thatch_gold2")


def make_clay_pot(name, collection, scale=1.0):
    """Round-bellied clay water pot (as in S01a): faceted belly, short neck and a flared rim. Origin on the ground."""
    mb = MB(bevel=0.0)
    mb.ico(T(0, 0, 0.3 * scale) @ S(1, 1, 0.95), "pot_clay", r=0.28 * scale, sub=2)
    mb.cone(T(0, 0, 0.55 * scale), "pot_clay", segments=10, r1=0.17 * scale, r2=0.13 * scale, depth=0.12 * scale)
    mb.cone(T(0, 0, 0.64 * scale), "pot_clay", segments=10, r1=0.16 * scale, r2=0.2 * scale, depth=0.07 * scale)
    mb.cone(T(0, 0, 0.7 * scale), "bowl_water", segments=10, r1=0.15 * scale, r2=0.15 * scale, depth=0.01 * scale)
    mb.cone(T(0, 0, 0.03 * scale), "pot_clay", segments=8, r1=0.12 * scale, r2=0.12 * scale, depth=0.06 * scale)
    return mb.obj(name, collection)


# ---------------------------------------------------------------- Munawwar Khan (seated, carpet, hookah)
def make_munawwar(name, collection, carpet=True, hookah=True, seed=0):
    """Mughal admiral Munawwar Khan: heavy-set, green and gold coat, green-and-white turban, black beard,
    cross-legged on a red carpet beside a brass hookah. Faces +Y, origin on the carpet at the centre."""
    rng = random.Random(seed)
    mb = MB(bevel=0.0)
    sk = "skin_as"
    if carpet:
        mb.box(T(0, 0.15, 0.02) @ S(2.2, 1.9, 0.04), "gold")
        mb.box(T(0, 0.15, 0.035) @ S(2.06, 1.76, 0.04), "carpet_red")
        mb.box(T(0, 0.15, 0.058) @ S(1.5, 1.2, 0.02), "carpet_gold")
        mb.box(T(0, 0.15, 0.062) @ S(1.4, 1.1, 0.02), "carpet_red")
        for sx in (-1, 1):
            mb.box(T(sx * 1.03, 0.15, 0.05) @ S(0.07, 1.9, 0.05), "gold")
    # crossed legs
    for sgn in (-1, 1):
        mb.box(T(sgn * 0.12, 0.33, 0.19) @ Rz(sgn * 0.5) @ S(0.8, 0.2, 0.2), "mughal_white")
        mb.ico(T(sgn * 0.5, 0.18, 0.24), "mughal_white", r=0.16, sub=1)
        mb.box(T(sgn * 0.3, 0.55, 0.1) @ S(0.2, 0.28, 0.08), sk)                               # bare feet
    # lap skirts and a round, heavy torso (squashed spheres, so it reads soft and wide)
    mb.cone(T(0, 0.02, 0.3), "mughal_green", segments=9, r1=0.62, r2=0.5, depth=0.36)
    mb.cone(T(0, 0.04, 0.34), "gold", segments=9, r1=0.625, r2=0.625, depth=0.04)
    mb.ico(T(0, 0.0, 0.92) @ S(1.0, 0.86, 1.12), "mughal_green", r=0.5, sub=2)
    mb.ico(T(0, 0.0, 1.2) @ S(1.0, 0.8, 0.55), "mughal_green", r=0.46, sub=1)                    # shoulders
    mb.cone(T(0, 0.0, 0.66), "mughal_white", segments=9, r1=0.5, r2=0.5, depth=0.17)            # sash
    mb.box(T(0, 0.38, 0.9) @ S(0.2, 0.05, 0.7), "mughal_white")
    for sx in (-1, 1):
        mb.box(T(sx * 0.13, 0.42, 0.95) @ Rz(0) @ S(0.05, 0.04, 0.72), "gold")                  # gold coat edge
    for sx in (-1, 1):                                                                         # arms to the knees
        mb.seg((sx * 0.45, 0.0, 1.15), (sx * 0.58, 0.36, 0.52), 0.16, 0.13, "mughal_green", sides=6)
        mb.seg((sx * 0.57, 0.33, 0.56), (sx * 0.59, 0.4, 0.5), 0.15, 0.15, "gold", sides=6)
        mb.cone(T(sx * 0.59, 0.46, 0.45) @ Rx(PI / 2 - 0.3), sk, segments=5, r1=0.1, r2=0.075, depth=0.2)
    # head and turban: the standard figure head (kit proportions) scaled up with his heavy build
    def hh(prim, M, m, **kw):
        getattr(mb, prim)(T(0, 0.05, 1.25) @ S(2.2, 2.2, 2.2) @ T(0, 0, -1.47) @ M, m, **kw)
    _head(hh, sk, beard="hair", stern=False)
    _hair(hh)
    _turban(hh, "mughal_green", trim="mughal_white", fold="mughal_green_dk")
    if hookah:
        hx, hy = 0.95, 0.5
        mb.ico(T(hx, hy, 0.24) @ S(1, 1, 0.8), "brass", r=0.26, sub=1)
        mb.cone(T(hx, hy, 0.5), "brass", segments=8, r1=0.1, r2=0.06, depth=0.34)
        for z, r in ((0.36, 0.13), (0.62, 0.09), (0.78, 0.11)):
            mb.cone(T(hx, hy, z), "gold", segments=8, r1=r, r2=r, depth=0.04)
        mb.cone(T(hx, hy, 0.88), "brass", segments=8, r1=0.17, r2=0.1, depth=0.12)
        mb.cone(T(hx, hy, 0.98), "gold", segments=8, r1=0.1, r2=0.12, depth=0.06)
        pts = [(hx - 0.1, hy - 0.02, 0.3), (hx - 0.3, hy - 0.2, 0.18), (hx - 0.5, hy - 0.2, 0.12),
               (hx - 0.62, hy - 0.05, 0.3), (0.62, 0.42, 0.52)]
        for a, b in zip(pts, pts[1:]):
            mb.seg(a, b, 0.028, 0.028, "carpet_red", sides=5)
    return mb.obj(name, collection)


# ---------------------------------------------------------------- horses and riders
def make_horse(name, collection, coat="horse_brown", seed=0, tack=True, blanket="saffron"):
    """Low-poly horse facing +Y, feet on the ground, back (saddle) at z = 1.68 (SADDLE_Z)."""
    rng = random.Random(seed)
    mb = MB(bevel=0.012)
    c = coat
    mb.ico(T(0, 0.0, 1.28) @ S(0.31, 0.95, 0.40), c, r=1.0, sub=2, jitter=0.03, rng=rng)
    mb.ico(T(0, 0.68, 1.32) @ S(0.29, 0.4, 0.44), c, r=1.0, sub=1)
    mb.ico(T(0, -0.68, 1.32) @ S(0.32, 0.4, 0.43), c, r=1.0, sub=1)
    mb.seg((0, 0.7, 1.35), (0.16, 1.44, 1.97), 0.22, 0.12, c, sides=6)                             # neck
    mb.seg((0.16, 1.4, 1.99), (0.33, 1.88, 1.6), 0.13, 0.08, c, sides=6)                            # head
    mb.box(T(0.34, 1.92, 1.56) @ Rx(-0.7) @ S(0.15, 0.16, 0.14), c)
    for sx in (-1, 1):
        mb.cone(T(0.16 + sx * 0.07, 1.34, 2.13) @ Rx(-0.1), c, segments=4, r1=0.04, r2=0.01, depth=0.14)
        mb.box(T(0.26 + sx * 0.085, 1.58, 1.84) @ S(0.02, 0.03, 0.03), "black")
    for i in range(5):                                                                          # mane
        t = i / 4
        p = Vector((0.16 * t, 0.74 + 0.62 * t, 1.5 + 0.47 * t))
        mb.box(T(p.x, p.y - 0.06, p.z + 0.05) @ Rx(-0.5) @ S(0.05, 0.12, 0.2), "mane")
    for sx in (-1, 1):
        x = sx * 0.19
        mb.seg((x, 0.7, 1.12), (x, 0.74, 0.55), 0.11, 0.065, c, sides=6)                        # forelegs
        mb.seg((x, 0.74, 0.55), (x, 0.72, 0.09), 0.06, 0.05, c, sides=6)
        mb.box(T(x, 0.73, 0.04) @ S(0.11, 0.14, 0.09), "mane")
        x = sx * 0.2
        mb.seg((x, -0.7, 1.15), (x, -0.84, 0.62), 0.16, 0.075, c, sides=6)                      # hind legs
        mb.seg((x, -0.84, 0.62), (x, -0.72, 0.09), 0.065, 0.05, c, sides=6)
        mb.box(T(x, -0.72, 0.04) @ S(0.11, 0.14, 0.09), "mane")
    mb.seg((0, -1.02, 1.42), (0, -1.28, 0.62), 0.07, 0.12, "mane", sides=5)                      # tail
    if tack:
        mb.box(T(0, 0.0, 1.66) @ S(0.56, 0.7, 0.04), blanket)
        mb.box(T(0, 0.0, 1.655) @ S(0.58, 0.72, 0.02), "gold")
        mb.box(T(0, -0.12, 1.7) @ S(0.3, 0.38, 0.07), "boot")
        mb.seg((0.3, 1.74, 1.66), (0, 0.5, 1.72), 0.012, 0.012, "boot", sides=3)                    # reins
    return mb.obj(name, collection)


SADDLE_Z = 1.68
RIDE = {"body": T(0, -0.02, 0.0), "mode": "ride",
        "legL": T(0.12, -0.02, 0.88) @ Ry(-0.45) @ Rx(0.22), "legR": T(-0.12, -0.02, 0.88) @ Ry(0.45) @ Rx(0.22),
        "armL": T(0.27, 0, 1.4) @ Rx(0.7) @ Ry(0.15), "bendL": (0.5, 0.2),
        "armR": T(-0.27, 0, 1.4) @ Rx(0.2), "bendR": (0.4, 0.0)}


def make_mounted(name, collection, rider="rajput", coat="horse_brown", seed=0, armed=True, blanket=None, hero=False, face="auto"):
    """Horse + rider in one mesh. rider: 'rajput' (saffron, lance, round shield, brown horse) or
    'ram_singh' (white horse by default: pass coat='horse_white'). Faces +Y."""
    rng = random.Random(seed)
    horse = make_horse(name + "_h", collection, coat=coat, seed=seed, blanket=blanket or {"ram_singh": "gold", "mughal": "mughal_green"}.get(rider, "saffron"))
    mb = MB(bevel=0.0)
    z0 = SADDLE_Z + 0.04 - 0.88
    off = T(0, -0.1, z0)
    with hero_mode(hero, face):
        kit._draw_figure(lambda p: (mb, off @ RIDE[p] if isinstance(RIDE[p], Matrix) else RIDE[p]), rider, rng, armed=armed)
    rider_ob = mb.obj(name + "_r", collection)
    # join horse into the rider mesh so there is one object
    bpy.ops.object.select_all(action="DESELECT") if bpy.context.object else None
    for ob in (horse, rider_ob):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = rider_ob
    bpy.ops.object.join()
    rider_ob.name = name
    rider_ob.data.name = name
    for p in rider_ob.data.polygons:
        p.use_smooth = False
    return rider_ob


# ============================================================================ BOAT HULLS
class _Hull:
    """Station-based hull: width, top and keel curves along the length, plus a cross-section."""

    def __init__(self, length, beam, freeboard, draft, wfun, rise, lift, section, wall):
        self.L, self.beam, self.fb, self.dr = length, beam, freeboard, draft
        self.wfun, self.rise, self.lift, self.sec, self.wall = wfun, rise, lift, section, wall

    def y(self, t):
        return (t - 0.5) * self.L

    def t(self, y):
        return y / self.L + 0.5

    def hw(self, t):
        return max(0.03, self.beam / 2 * self.wfun(max(0.0, min(1.0, t))))

    def zg(self, t):
        return self.fb + self.rise(t)

    def zk(self, t):
        return -self.dr + self.lift(t)

    def x_out(self, y, z):
        """Outer hull surface x (>=0) at world y, z."""
        t = max(0.0, min(1.0, self.t(y)))
        hw, zg, zk = self.hw(t), self.zg(t), self.zk(t)
        f = max(0.0, min(1.0, (z - zk) / max(1e-6, zg - zk)))
        pts = self.sec                                    # (fx, fz) from the top down
        for (fx0, fz0), (fx1, fz1) in zip(pts, pts[1:]):
            if fz1 <= f <= fz0:
                u = (f - fz1) / max(1e-6, fz0 - fz1)
                return hw * (fx1 + (fx0 - fx1) * u)
        return hw

    def build(self, mb, n, outer_mats, rim_mat, inner_mat, cap_mat):
        sec = self.sec
        m = len(sec)

        def ring(t, inner):
            y = self.y(t)
            hw, zg, zk = self.hw(t), self.zg(t), self.zk(t)
            if inner:
                w = min(self.wall, hw * 0.5)
                hw -= w
                zk = zk + self.wall
            left = [mb.bm.verts.new((-fx * hw, y, zk + fz * (zg - zk))) for fx, fz in sec]
            right = [mb.bm.verts.new((fx * hw, y, zk + fz * (zg - zk))) for fx, fz in reversed(sec[:-1])]
            return left + right

        outer = [ring(i / n, False) for i in range(n + 1)]
        inner = [ring(i / n, True) for i in range(n + 1)]
        k = 2 * m - 1
        for i in range(n):
            for j in range(k - 1):
                s = min(j, k - 2 - j)
                mb.face([outer[i][j], outer[i][j + 1], outer[i + 1][j + 1], outer[i + 1][j]], outer_mats[s])
                mb.face([inner[i][j + 1], inner[i][j], inner[i + 1][j], inner[i + 1][j + 1]], inner_mat)
            for j in (0, k - 1):
                a, b = (outer, inner) if j == 0 else (inner, outer)
                mb.face([a[i][j], a[i + 1][j], b[i + 1][j], b[i][j]], rim_mat)
        for r in (0, n):
            for j in range(k - 1):
                mb.face([outer[r][j], outer[r][j + 1], inner[r][j + 1], inner[r][j]], cap_mat)
        _recalc(mb)


def _slab(mb, shape, y0, y1, z0, z1, shrink, m, inset=0.0):
    """Deck slab filling the hull between two y stations (follows the hull width)."""
    r = bmesh.ops.create_cube(mb.bm, size=1.0)
    for v in r["verts"]:
        y = y1 if v.co.y > 0 else y0
        x = (shape.hw(shape.t(y)) - shrink) * (1 if v.co.x > 0 else -1)
        v.co = Vector((x, y, z1 if v.co.z > 0 else z0))
    mb._assign(r["verts"], m)


# ============================================================================ AHOM WAR BOAT
def make_ahom_boat(name, collection, length=9.0, beam=None, seed=0, crew=True, rowers=None,
                   pennant=True, prow_kind=None, steersman=True):
    """Long, narrow, low dugout-style Ahom war boat along +Y (bow at +Y), waterline z = 0.
    rowers: number of rowers (even, 8-16; default from length). Seated in pairs facing aft, oars out.
    A small raised stern deck with a red pennant. crew=False gives the bare hull.
    prow_kind: e.g. 'lachit' puts a standing figure of that kind in the bow.
    Returns (boat, oars): oars = [(ob, side)] (works with kit.animate_oars); all parts are children of boat."""
    rng = random.Random(seed)
    L = length
    B = beam or max(0.95, L * 0.145)
    freeboard, draft = 0.42, 0.22

    def wf(t):
        s = min(t / 0.10, (1 - t) / 0.2, 1.0)
        return 0.14 + 0.86 * math.sin(s * PI / 2) ** 0.8
    h = _Hull(L, B, freeboard, draft, wf,
              rise=lambda t: 0.36 * t ** 3.5 + 0.2 * (1 - t) ** 4,
              lift=lambda t: 0.4 * (0.36 * t ** 3.5 + 0.2 * (1 - t) ** 4) + 0.12 * (t > 0.8) * ((t - 0.8) / 0.2) ** 2,
              section=[(1.0, 1.0), (0.93, 0.55), (0.72, 0.15), (0.0, 0.0)], wall=0.06)
    mb = MB(bevel=0.012)
    h.build(mb, 18, ["hull_dug", "hull_dug", "hull_dug"], "hull_dug_in", "hull_dug_in", "plank")
    # raised stern deck
    y0, y1 = -L / 2 + 0.55, -L / 2 + 1.75
    zd = 0.58
    _slab(mb, h, y0, y1, zd - 0.06, zd, 0.0, "plank")
    for yy in (y0 + 0.05, y1 - 0.05):
        for sx in (-1, 1):
            mb.seg((sx * (h.hw(h.t(yy)) - 0.06), yy, -0.1), (sx * (h.hw(h.t(yy)) - 0.06), yy, zd + 0.7), 0.03, 0.028,
                   "bamboo", sides=5)
    for sx in (-1, 1):
        xx = sx * (h.hw(h.t(y1)) - 0.06)
        mb.box(T(xx, (y0 + y1) / 2, zd + 0.5) @ S(0.04, y1 - y0, 0.04), "bamboo")
    # seats
    n_pairs = (rowers // 2) if rowers else max(4, min(8, int(round((L - 2.4) / 1.0))))
    ya, yb = y1 + 0.55, L / 2 - 1.5
    ys = [ya + (yb - ya) * i / max(1, n_pairs - 1) for i in range(n_pairs)]
    zt = 0.06
    for y in ys:
        wi = h.hw(h.t(y)) - 0.05
        mb.box(T(0, y, zt - 0.03) @ S(2 * wi, 0.24, 0.06), "plank")
    # bow: small stem post
    mb.box(T(0, L / 2 - 0.05, h.zg(1.0) + 0.04) @ S(0.07, 0.3, 0.14), "hull_dug")
    boat = mb.obj(name, collection)
    oars = []
    if pennant:
        pm = MB()
        pm.seg((0, y0 + 0.15, zd), (0, y0 + 0.15, zd + 2.1), 0.025, 0.018, "bamboo", sides=5)
        _flag(pm, (0, y0 + 0.15, zd + 2.1), 0.85, 0.3, "flag_red", style="pennant", rng=rng)
        pm.seg((0, L / 2 - 0.35, h.zg(0.98)), (0, L / 2 - 0.35, h.zg(0.98) + 1.1), 0.02, 0.015, "bamboo", sides=5)
        _flag(pm, (0, L / 2 - 0.35, h.zg(0.98) + 1.1), 0.55, 0.2, "flag_red", style="pennant", rng=rng)
        pm.obj(name + "_Pennants", collection, parent=boat)
    if crew:
        oar_src = _lib("LibAhomOar", collection, lambda nm, c: kit.make_oar(nm, c, length=2.7))
        sits = [_lib(f"LibAhomRower{i}", collection,
                     lambda nm, c, i=i: kit.make_figure(nm, c, "ahom_rower", seed=40 + i, pose="sit"))
                for i in range(3)]
        stand = _lib("LibAhomStand", collection, lambda nm, c: kit.make_figure(nm, c, "ahom", seed=50))
        for r, y in enumerate(ys):
            for sx in (-1, 1):
                x = sx * 0.3
                fig = instance(sits[(r * 2 + (sx > 0)) % 3], f"{name}_Man{r}{'LR'[sx > 0]}", collection,
                               (x, y, zt), rot_z=PI + rng.uniform(-0.1, 0.1))
                fig.parent = boat
                hwv = h.hw(h.t(y))
                oar = instance(oar_src, f"{name}_Oar{r}{'LR'[sx > 0]}", collection,
                               (sx * (hwv + 0.02), y + 0.1, h.zg(h.t(y)) + 0.02),
                               rot_z=0.0 if sx > 0 else PI)
                oar.rotation_euler = (0.0, 0.3 + rng.uniform(-0.05, 0.05), oar.rotation_euler.z)
                oar.parent = boat
                oars.append((oar, sx))
        if steersman:
            fig = instance(stand, f"{name}_Steer", collection, (0.0, (y0 + y1) / 2 + 0.1, zd), rot_z=rng.uniform(-0.2, 0.2))
            fig.parent = boat
        if prow_kind:
            pk = _lib(f"LibStand_{prow_kind}", collection,
                      lambda nm, c: kit.make_figure(nm, c, prow_kind, seed=3))
            t = h.t(L / 2 - 1.1)
            fig = instance(pk, f"{name}_Prow", collection, (0.0, L / 2 - 1.1, h.zk(t) + 0.08), rot_z=0.0)
            fig.parent = boat
    boat["hull_halfwidth"] = B / 2
    return boat, oars


# ============================================================================ MUGHAL WAR BOAT
def make_big_oar(name, collection, length=12.0):
    """Heavy sweep for the Mughal boats: along +X from the pivot (handle inboard 1.4 m), a gentle bow
    in the shaft and a broad blade."""
    mb = MB()
    n = 5
    pts = [(-1.4 + (length) * i / n, 0.0, -0.45 * math.sin(PI * i / n) ** 1.2) for i in range(n + 1)]
    for a_, b_ in zip(pts, pts[1:]):
        mb.seg(a_, b_, 0.11, 0.09, "plank", sides=6)
    mb.box(T(length - 1.2, 0, -0.0) @ Ry(0.12) @ S(2.2, 0.5, 0.1), "plank")
    mb.box(T(length - 1.2, 0, 0.0) @ Ry(0.12) @ S(2.2, 0.08, 0.14), "hull_mu_dk")
    mb.seg((-1.4, 0, 0), (-1.0, 0, 0), 0.14, 0.14, "hull_mu_dk", sides=6)
    return mb.obj(name, collection)


def make_mughal_boat(name, collection, length=32.0, beam=None, guns=16, seed=0, crew=True, oars_per_side=9,
                     flag=True, cabin=True):
    """HUGE tall high-sided Mughal war boat (the S17b look): about 3.5x the length, 6x the beam and 10x the
    height of an Ahom boat, no sails. Flat-sided wooden hull with horizontal wales, a balustraded main deck
    full of green-clad troops, a row of cannon muzzles along each side (guns = total, split evenly, up to
    16), a row of long oars below them, a three-tier wooden stern cabin, an open carpeted canopy in front
    of it, and a tall plain green flag. Bow at +Y, waterline z = 0. Returns (boat, oars)."""
    rng = random.Random(seed)
    L = length
    B = beam or L * 0.27
    fb, dr = 4.4, 1.9

    def wf(t):
        if t < 0.5:
            s = 1 - t / 0.5
            return 1 - 0.22 * s ** 3
        s = (t - 0.5) / 0.5
        return max(0.1, (1 - s ** 2.6) ** 0.6)
    h = _Hull(L, B, fb, dr, wf,
              rise=lambda t: 1.6 * (1 - t) ** 2.6 + 1.0 * t ** 3.2,
              lift=lambda t: 0.9 * (1 - t) ** 3 + 0.8 * t ** 3 + (0.8 * ((t - 0.8) / 0.2) ** 2 if t > 0.8 else 0.0),
              section=[(1.0, 1.0), (0.985, 0.88), (0.975, 0.76), (0.96, 0.64), (0.94, 0.52), (0.9, 0.4),
                       (0.82, 0.26), (0.62, 0.1), (0.0, 0.0)], wall=0.3)
    mb = MB(bevel=0.05)
    h.build(mb, 26, ["hull_wale", "hull_mu", "hull_wale", "hull_mu", "hull_mu", "hull_mu_dk", "hull_mu_dk", "hull_mu_dk"],
            "hull_in", "hull_wale", "hull_mu_dk")
    # horizontal strakes (raised planks) and vertical ribs following the hull sides
    ysx = [-L / 2 + 0.7 + (L - 1.8) * k / 16 for k in range(17)]
    for sx in (-1, 1):
        for f, mname in ((0.12, "hull_mu_dk"), (0.22, "hull_wale"), (0.34, "hull_mu_dk"), (0.46, "hull_wale"),
                         (0.58, "hull_mu_dk"), (0.7, "hull_wale"), (0.82, "hull_mu_dk")):
            for a, b in zip(ysx, ysx[1:]):
                za = h.zk(h.t(a)) + f * (h.zg(h.t(a)) - h.zk(h.t(a)))
                zb = h.zk(h.t(b)) + f * (h.zg(h.t(b)) - h.zk(h.t(b)))
                mb.seg((sx * (h.x_out(a, za) + 0.04), a, za), (sx * (h.x_out(b, zb) + 0.04), b, zb), 0.075, 0.075, mname, sides=4)
        for y in ysx[1:-1:2]:
            zs = [h.zk(h.t(y)) + f * (h.zg(h.t(y)) - h.zk(h.t(y))) for f in (0.1, 0.3, 0.55, 0.8, 0.98)]
            for za, zb in zip(zs, zs[1:]):
                mb.seg((sx * (h.x_out(y, za) + 0.07), y, za), (sx * (h.x_out(y, zb) + 0.07), y, zb), 0.1, 0.1, "hull_wale", sides=4)
    bul = 1.0                                                  # balustrade height above the main deck
    zdeck = fb - bul
    ys0, ys1 = -L / 2 + 0.1, L / 2 - 1.2
    _slab(mb, h, ys0 + 0.1, ys1, zdeck - 0.2, zdeck, 0.3, "plank")
    yy = ys0 + 0.6
    while yy < ys1 - 0.3:
        mb.box(T(0, yy, zdeck + 0.005) @ S(2 * (h.hw(h.t(yy)) - 0.35), 0.04, 0.012), "hull_mu_dk")
        yy += 1.0
    # transom, beak, wales
    wst = h.hw(0.0)
    mb.box(T(0, -L / 2 - 0.02, (h.zk(0.0) + h.zg(0.0)) / 2) @ S(2 * wst, 0.4, h.zg(0.0) - h.zk(0.0)), "hull_mu")
    for z in (fb * 0.3, fb * 0.7):
        mb.box(T(0, -L / 2 - 0.2, z + h.rise(0) * 0.5) @ S(2 * wst + 0.1, 0.12, 0.2), "hull_band")
    stem = [(L / 2 - 0.1 + 2.4 * u ** 2.3, -dr + 0.9 + (h.zg(1.0) + 1.5 + dr - 0.9) * u) for u in [i / 7 for i in range(8)]]
    for (ya, za), (yb, zb) in zip(stem, stem[1:]):                                       # curved prow stem
        mb.seg((0, ya, za), (0, yb, zb), 0.3, 0.26, "hull_mu_dk", sides=6)
    mb.ico(T(0, stem[-1][0] + 0.1, stem[-1][1] + 0.1), "gold", r=0.2, sub=1)
    mb.seg((0, -L / 2 + 0.4, -dr + 0.2), (0, -L / 2 - 0.1, -dr - 0.3), 0.3, 0.3, "hull_mu_dk", sides=4)     # rudder post
    for zw in (zdeck + 1.7, zdeck + 0.2, zdeck - 1.3):                                            # stern windows
        for xw in (-wst * 0.55, 0.0, wst * 0.55):
            mb.box(T(xw, -L / 2 - 0.24, zw) @ S(0.9, 0.08, 0.7), "hull_wale")
            mb.box(T(xw, -L / 2 - 0.27, zw) @ S(0.7, 0.08, 0.5), "dark")
    # balustrade: posts and a double rail all round the deck edge
    yy = ys0 + 0.5
    while yy < ys1:
        for sx in (-1, 1):
            xo = h.x_out(yy, h.zg(h.t(yy)) - 0.01) - 0.18
            mb.box(T(sx * xo, yy, zdeck + bul / 2 + 0.07) @ S(0.17, 0.17, bul + 0.14), "hull_wale")
        yy += 1.0
    for sx in (-1, 1):
        pts = [ys0 + 0.5 + (ys1 - ys0 - 0.5) * k / 6 for k in range(7)]
        for z in (zdeck + bul, zdeck + bul * 0.55):
            for a, b in zip(pts, pts[1:]):
                xa = h.x_out(a, h.zg(h.t(a)) - 0.01) - 0.18
                xb = h.x_out(b, h.zg(h.t(b)) - 0.01) - 0.18
                mb.seg((sx * xa, a, z), (sx * xb, b, z), 0.075, 0.075, "hull_wale", sides=5)
    # --- gun ports and cannon muzzles (just under the deck)
    ng = max(0, min(16, guns)) // 2
    zp = zdeck - 1.05
    port_y = [(-L * 0.12 + (L * 0.5) * i / max(1, ng - 1)) if ng > 1 else 0.0 for i in range(ng)]
    for y in port_y:
        for sx in (-1, 1):
            xo = h.x_out(y, zp)
            mb.box(T(sx * (xo + 0.01), y, zp) @ S(0.2, 1.5, 1.25), "hull_band")
            mb.box(T(sx * (xo + 0.1), y, zp) @ S(0.16, 1.2, 0.95), "dark")
            mb.seg((sx * (xo - 0.3), y, zp - 0.04), (sx * (xo + 1.5), y, zp), 0.32, 0.26, "cannon", sides=8)
            mb.seg((sx * (xo + 1.3), y, zp), (sx * (xo + 1.8), y, zp), 0.36, 0.36, "cannon", sides=8)
    # --- stern castle: raised deck, three-tier wooden cabin, stairs
    zc = zdeck + 1.0
    c0, c1 = -L / 2 + 0.3, -L / 2 + 10.5
    _slab(mb, h, c0, c1, zc - 0.2, zc, 0.3, "plank")
    cp = [c0 + 0.4 + (c1 - c0 - 0.6) * k / 3 for k in range(4)]
    for sx in (-1, 1):
        for z in (zc + 0.9, zc + 0.5):
            for a, b in zip(cp, cp[1:]):
                xa = h.hw(h.t(a)) - 0.4
                xb = h.hw(h.t(b)) - 0.4
                mb.seg((sx * xa, a, z), (sx * xb, b, z), 0.045, 0.045, "hull_band", sides=4)
    for yy in [c0 + 0.5 + k * 1.0 for k in range(int((c1 - c0) / 1.0))]:
        for sx in (-1, 1):
            xo = h.hw(h.t(yy)) - 0.4
            mb.box(T(sx * xo, yy, zc + 0.45) @ S(0.11, 0.11, 0.9), "hull_band")
    for sx in (-1, 1):                                                                              # stairs to the castle
        for k in range(4):
            mb.box(T(sx * (h.hw(h.t(c1)) - 1.2), c1 + 0.2 + 0.3 * (3 - k), zdeck + 0.25 * (k + 0.5)) @ S(1.0, 0.36, 0.25 * (k + 1)), "plank")
    if cabin:
        cy0 = c0 + 0.6
        tiers = [(7.0, 5.0, 1.8), (5.8, 4.0, 1.7), (4.4, 3.0, 1.5)]
        z = zc
        yc = cy0
        for ti, (cw, cl, ch) in enumerate(tiers):
            cwm = min(cw, 2 * h.hw(h.t(c0 + 2.5)) - 1.0)
            mb.box(T(0, yc + cl / 2, z + ch / 2) @ S(cwm, cl, ch), "hull_mu" if ti % 2 == 0 else "hull_mu_dk")
            for fz in (0.12, ch - 0.14):
                mb.box(T(0, yc + cl / 2, z + fz) @ S(cwm + 0.12, cl + 0.12, 0.12), "hull_band")
            for sx in (-1, 1):                                                                    # windows on the sides
                for k in range(3):
                    mb.box(T(sx * (cwm / 2 + 0.02), yc + cl * (0.2 + 0.3 * k), z + ch * 0.55) @ S(0.1, 0.6, 0.7), "dark")
            for k in range(2):                                                                    # windows toward the bow
                mb.box(T((k - 0.5) * cwm * 0.45, yc + cl + 0.02, z + ch * 0.55) @ S(0.8, 0.1, 0.7), "dark")
            for sx in (-1, 1):                                                                    # gallery rails
                mb.box(T(sx * (cwm / 2 + 0.3), yc + cl / 2, z + 0.5) @ S(0.06, cl + 0.6, 0.07), "hull_band")
                mb.box(T(sx * (cwm / 2 + 0.3), yc + cl / 2, z + 0.15) @ S(0.06, cl + 0.6, 0.07), "hull_band")
            mb.box(T(0, yc + cl + 0.3, z + 0.5) @ S(cwm + 0.6, 0.06, 0.07), "hull_band")
            z += ch
            yc += 0.5
        mb.cone(T(0, cy0 + 2.9, z + 0.4) @ Rz(PI / 4) @ S(1.0, 0.8, 1.0), "hull_mu_dk", segments=4,
                r1=4.6 * 0.72, r2=0.35, depth=0.95)                                                  # pyramid roof
        # open canopy with carpet in front of the cabin
        cwm = 4.6
        cy = cy0 + 5.0 + 0.6
        for sx in (-1, 1):
            for sy in (0, 1):
                mb.seg((sx * cwm / 2, cy + sy * 3.4, zc), (sx * cwm / 2, cy + sy * 3.4, zc + 2.3), 0.1, 0.1, "hull_band", sides=6)
        mb.box(T(0, cy + 1.7, zc + 2.4) @ S(cwm + 0.8, 4.2, 0.14), "hull_mu_dk")
        mb.box(T(0, cy + 3.8, zc + 2.15) @ S(cwm + 0.8, 0.06, 0.4), "mughal_green")
        for sx in (-1, 1):
            mb.box(T(sx * (cwm / 2 + 0.4), cy + 1.7, zc + 2.15) @ S(0.06, 4.2, 0.4), "mughal_green")
        mb.box(T(0, cy + 1.7, zc + 0.02) @ S(cwm - 0.4, 3.6, 0.04), "gold")
        mb.box(T(0, cy + 1.7, zc + 0.045) @ S(cwm - 0.6, 3.4, 0.04), "carpet_red")
        mb.box(T(0, cy + 0.5, zc + 0.3) @ S(2.0, 0.6, 0.5), "mughal_green_dk")
    # bow deck house
    mb.box(T(0, L / 2 - 4.0, zdeck + 0.8) @ S(2.4, 2.6, 1.6), "hull_mu_dk")
    mb.box(T(0, L / 2 - 4.0, zdeck + 1.7) @ S(2.8, 3.0, 0.14), "hull_band")
    boat = mb.obj(name, collection)
    if flag:
        fm = MB()
        px, py, pz = 0.0, c0 + 0.9, zc
        fz = 11.5
        fm.seg((px, py, pz), (px, py, pz + fz), 0.1, 0.07, "hull_mu_dk", sides=5)
        fm.ico(T(px, py, pz + fz + 0.1), "gold", r=0.14, sub=1)
        _flag(fm, (px, py, pz + fz - 0.2), 3.4, 2.0, "flag_green", style="rect", rng=rng, wave=0.1)
        bz = h.zg(1.0)
        fm.seg((0, L / 2 - 0.8, bz), (0, L / 2 - 0.8, bz + 3.6), 0.05, 0.04, "hull_mu_dk", sides=5)
        _flag(fm, (0, L / 2 - 0.8, bz + 3.55), 1.5, 0.8, "flag_green", style="pennant", rng=rng)
        fm.obj(name + "_Flags", collection, parent=boat)
    oars = []
    if crew:
        oar_src = _lib("LibMughalOar", collection, lambda nm, c: make_big_oar(nm, c, length=12.5))
        zo = zdeck - 2.3
        for i in range(oars_per_side):
            y = -L * 0.12 + (L * 0.5) * i / max(1, oars_per_side - 1)
            for sx in (-1, 1):
                xo = h.x_out(y, zo)
                oar = instance(oar_src, f"{name}_Oar{i}{'LR'[sx > 0]}", collection,
                               (sx * (xo + 0.1), y + 0.1, zo), rot_z=0.0 if sx > 0 else PI)
                u = i / max(1, oars_per_side - 1)
                yaw = -0.62 + 0.55 * u + rng.uniform(-0.08, 0.08)           # sweep: forward oars angle less aft
                oar.rotation_euler = (0.0, 0.42 + rng.uniform(-0.07, 0.09), yaw if sx > 0 else PI - yaw)
                oar.parent = boat
                oars.append((oar, sx))
        sold = [_lib(f"LibMughal{i}", collection,
                     lambda nm, c, i=i: kit.make_figure(nm, c, "mughal", seed=70 + i)) for i in range(3)]
        sold += [_lib("LibMughalPoint", collection, lambda nm, c: kit.make_figure(nm, c, "mughal", seed=74, pose="point")),
                 _lib("LibMughalSit", collection, lambda nm, c: kit.make_figure(nm, c, "mughal", seed=75, pose="sit")),
                 _lib("LibMughalFire", collection, lambda nm, c: kit.make_figure(nm, c, "mughal", seed=76, pose="point", armed=False))]
        placed = []

        def spot(x0, x1, y0, y1, tries=30, gap=0.85):
            for _ in range(tries):
                p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
                if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > gap ** 2 for q in placed):
                    placed.append(p)
                    return p
            return None
        k = 0
        n_deck = int(L * 1.5)
        for _ in range(n_deck):
            y = rng.uniform(-L * 0.02, L * 0.42)
            hw_ = h.hw(h.t(y)) - 0.9
            side = rng.random() < 0.55
            if side:                                                      # crowding the bulwark and the gun deck rail
                sgn = rng.choice((-1, 1))
                p = spot(sgn * (hw_ - 0.9), sgn * hw_, y - 0.4, y + 0.4)
            else:
                p = spot(-hw_ * 0.8, hw_ * 0.8, y - 0.5, y + 0.5)
            if not p:
                continue
            lib = sold[rng.choices(range(6), weights=(3, 3, 3, 1.2, 1.0, 1.0))[0]]
            face = (PI / 2 if p[0] < 0 else -PI / 2) if abs(p[0]) > hw_ * 0.5 else rng.uniform(-PI, PI)
            fig = instance(lib, f"{name}_Crew{k}", collection, (p[0], p[1], zdeck + (0.12 if lib.name.endswith("Sit") else 0.0)),
                           rot_z=face + rng.uniform(-0.5, 0.5), scale=rng.uniform(0.96, 1.05))
            fig.parent = boat
            k += 1
        for j in range(10):                                                  # on the stern castle
            p = spot(-3.2, 3.2, c1 - 3.0, c1 - 0.6, gap=0.9)
            if not p:
                continue
            fig = instance(sold[rng.randrange(6)], f"{name}_Castle{j}", collection, (p[0], p[1], zc),
                           rot_z=rng.uniform(-PI, PI))
            fig.parent = boat
    return boat, oars


# ============================================================================ BOAT BRIDGE
def make_boat_bridge(name, collection, n=7, boat_length=9.0, gap=0.3, seed=0, crew=True, bands=3):
    """N Ahom boats lashed side by side (along X, all pointing +Y) with plank decks across them and rope
    lashings. Centred on the origin, waterline z = 0. crew=True puts a few soldiers on the planks.
    Returns (root, boats): root is an empty (move/rotate the bridge with it)."""
    rng = random.Random(seed)
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 1.0
    collection.objects.link(root)
    boats = []
    B = max(0.95, boat_length * 0.145)
    pitch = B + gap
    x0 = -(n - 1) * pitch / 2
    for i in range(n):
        bt, _ = make_ahom_boat(f"{name}_Boat{i}", collection, length=boat_length * rng.uniform(0.97, 1.03),
                               seed=seed + i, crew=False, pennant=(i % 3 == 0))
        bt.location = (x0 + i * pitch, rng.uniform(-0.25, 0.25), 0.0)
        bt.rotation_euler.z = rng.uniform(-0.015, 0.015)
        bt.parent = root
        boats.append(bt)
    span = (n - 1) * pitch + B + 0.6
    mb = MB(bevel=0.01)
    band_y = [(-0.22 + 0.22 * k - 0.0) * boat_length for k in range(bands)] if bands > 1 else [0.0]
    band_y = [boat_length * (-0.22 + 0.44 * k / max(1, bands - 1)) for k in range(bands)]
    for by in band_y:
        z = 0.5
        yy = by - 0.55
        while yy < by + 0.55:
            mb.box(T(0, yy + 0.14, z) @ S(span, 0.26, 0.07), "plank")
            yy += 0.28
        for i in range(n):                                                            # lashings over each gunwale
            for sx in (-1, 1):
                mb.box(T(x0 + i * pitch + sx * (B / 2 - 0.02), by, z + 0.06) @ S(0.07, 1.2, 0.04), "cloth_t")
        for k in (-1, 1):                                                             # beams under the deck
            mb.box(T(0, by + k * 0.42, z - 0.08) @ S(span - 0.2, 0.06, 0.06), "bamboo_dk")
    mb.obj(name + "_Planks", collection, parent=root)
    if crew:
        stand = _lib("LibAhomStand", collection, lambda nm, c: kit.make_figure(nm, c, "ahom", seed=50))
        for k, by in enumerate(band_y):
            for _ in range(2):
                bx = x0 + rng.randint(0, n - 1) * pitch + rng.uniform(-0.3, 0.3)
                fig = instance(stand, f"{name}_Hand{k}_{_}", collection, (bx, by + rng.uniform(-0.3, 0.3), 0.54),
                               rot_z=rng.uniform(-PI, PI))
                fig.parent = root
    return root, boats


# ============================================================================ EARTHEN RAMPART
def make_palisade_rampart(name, collection, length=30.0, h=2.6, base_w=8.0, top_w=4.6, ditch=True,
                          gap=None, palisade=True, seed=0, ditch_w=2.6, ditch_d=0.9, workers=False):
    """Earthen rampart running along Y (origin on the ground at its centre) with a ditch on the +X
    (enemy) side and a bamboo palisade on the crest. gap=(y0, y1) leaves an UNFINISHED gap: the mound
    sinks to a low heap, there is no palisade, and loose stakes lie about. Ends taper into the ground. workers=True adds labourers with hoes, earth baskets and heaps (S16b)."""
    rng = random.Random(seed)
    mb = MB()
    half = length / 2
    step = 0.75
    n = max(4, int(length / step))
    gy0, gy1 = gap if gap else (1e9, 1e9)

    def hfac(y):
        end = min(1.0, (half - abs(y)) / 2.2)
        e = 0.18 + 0.82 * max(0.0, end)
        if gap:
            d = 0.0 if gy0 <= y <= gy1 else min(abs(y - gy0), abs(y - gy1))
            e *= 0.22 + 0.78 * min(1.0, d / 2.5) if not (gy0 <= y <= gy1) else 0.22
        return e
    rings = []
    ys = []
    for i in range(n + 1):
        y = -half + length * i / n
        ys.append(y)
        e = hfac(y)
        hh = h * e * rng.uniform(0.94, 1.05)
        bw = base_w * (0.7 + 0.3 * e)
        tw = top_w * rng.uniform(0.9, 1.1) * (0.6 + 0.4 * e)
        j = lambda a: rng.uniform(-a, a)
        pts = [(-bw / 2, 0.0), (-tw / 2 + j(0.1), hh), (tw / 2 + j(0.1), hh * rng.uniform(0.96, 1.04)), (bw / 2, 0.0)]
        if ditch:
            dz = ditch_d * (0.5 + 0.5 * min(1.0, e + 0.0)) if not (gap and gy0 <= y <= gy1) else ditch_d * 0.5
            pts += [(bw / 2 + ditch_w * 0.25, -dz * 0.9), (bw / 2 + ditch_w * 0.7, -dz), (bw / 2 + ditch_w, 0.0)]
        else:
            pts += [(bw / 2 + 1.0, 0.0)]
        yv = y + (rng.uniform(-0.1, 0.1) if 0 < i < n else 0)
        rings.append([mb.bm.verts.new((x + j(0.08), yv, z - 0.0 + (j(0.03) if z != 0 else 0.0))) for x, z in pts])
    m = len(rings[0])
    mats = ["earth", "rampart_top", "earth", "earth", "ditch", "ditch", "soil"] if ditch else ["earth", "rampart_top", "earth", "soil"]
    for i in range(n):
        for k in range(m - 1):
            mm = mats[k]
            if k in (0, 2) and rng.random() < 0.18:
                mm = "earth_dk"
            mb.face([rings[i][k], rings[i + 1][k], rings[i + 1][k + 1], rings[i][k + 1]], mm)
        # skirt under the ditch edge so it reads as a solid
    mb.face(rings[0][::-1], "earth")
    mb.face(rings[n], "earth")
    # back edge fill: bottom of the mound
    mb.face([rings[0][0], rings[n][0], rings[n][m - 1], rings[0][m - 1]][::-1], "soil")
    ob_earth = None
    # --- palisade of bamboo stakes
    if palisade:
        y = -half + 1.3
        while y < half - 1.3:
            if gap and gy0 - 0.3 <= y <= gy1 + 0.3:
                y += 0.34
                continue
            e = hfac(y)
            hh = h * e
            ph = rng.uniform(2.1, 2.6)
            xx = top_w * 0.5 * (0.6 + 0.4 * e) - 0.25 + rng.uniform(-0.05, 0.05)
            mb.seg((xx, y, hh - 0.05), (xx, y, hh + ph), 0.085, 0.08, "palisade" if rng.random() > 0.25 else "palisade_dk", sides=5)
            mb.cone(T(xx, y, hh + ph + 0.16), "palisade", segments=5, r1=0.08, r2=0.015, depth=0.32)
            y += 0.24 + rng.uniform(-0.02, 0.02)
        # horizontal rails and corner posts every 4 m
        for z in (0.5, 1.2):
            for seg_y0 in ([(-half + 1.3, half - 1.3)] if not gap else [(-half + 1.3, gy0 - 0.3), (gy1 + 0.3, half - 1.3)]):
                if seg_y1 := seg_y0[1] - seg_y0[0]:
                    if seg_y1 > 0.5:
                        ym = (seg_y0[0] + seg_y0[1]) / 2
                        zz = h * hfac(ym) + z
                        mb.box(T(top_w * 0.5 * 0.7 - 0.25 - 0.1, ym, zz) @ S(0.07, seg_y1, 0.08), "bamboo_dk")
        if gap:                                                      # loose stakes and a pile of bundles in the gap
            yy = gy0 + 0.4
            while yy < gy1 - 0.2:
                mb.seg((rng.uniform(-1.4, 1.4), yy, 0.35), (rng.uniform(-1.6, 1.6), yy + rng.uniform(-0.4, 0.4), 0.45),
                       0.07, 0.06, "palisade", sides=5)
                yy += rng.uniform(0.6, 1.0)
            for _ in range(3):
                bx, by = rng.uniform(-1.8, 1.8), rng.uniform(gy0, gy1)
                mb.cone(T(bx, by, 0.25), "bamboo", segments=6, r1=0.2, r2=0.2, depth=0.5)
    if workers:                                                      # soil heaps, baskets, tools lying about
        for _ in range(int(length / 3)):
            y = rng.uniform(-half + 2, half - 2)
            e = hfac(y)
            mb.ico(T(rng.uniform(-top_w * 0.3, top_w * 0.2), y, h * e + 0.05) @ S(1, 1, 0.5), "earth", r=rng.uniform(0.25, 0.5), sub=1)
            if rng.random() < 0.5:
                mb.cone(T(rng.uniform(-top_w * 0.3, top_w * 0.1), y + 0.8, h * e + 0.14), "bamboo_dk", segments=8, r1=0.2, r2=0.27, depth=0.28)
    ob = mb.obj(name, collection)
    if workers:
        def surf(x, y):
            e = hfac(y)
            hh, bw, tw = h * e, base_w * (0.7 + 0.3 * e), top_w * (0.6 + 0.4 * e)
            ax_ = abs(x)
            if ax_ <= tw / 2:
                return hh
            if ax_ <= bw / 2:
                return hh * (1 - (ax_ - tw / 2) / (bw / 2 - tw / 2))
            return 0.0
        libs = {"hoe": [_lib(f"LibWorkHoe{i}", collection, lambda nm, c, i=i: make_worker(nm, c, "hoe", seed=10 + i)) for i in range(3)],
                "basket": [_lib(f"LibWorkBasket{i}", collection, lambda nm, c, i=i: make_worker(nm, c, "basket", seed=20 + i)) for i in range(3)],
                "rest": [_lib("LibWorkRest", collection, lambda nm, c: make_worker(nm, c, "rest", seed=30))],
                "stand": [_lib(f"LibWorkStand{i}", collection, lambda nm, c, i=i: make_worker(nm, c, "stand", seed=40 + i)) for i in range(2)]}
        k = 0
        for _ in range(int(length / 1.15)):
            y = rng.uniform(-half + 1.5, half - 1.5)
            in_gap = bool(gap) and gy0 - 0.5 <= y <= gy1 + 0.5
            e = hfac(y)
            tw = top_w * (0.6 + 0.4 * e)
            bw = base_w * (0.7 + 0.3 * e)
            r = rng.random()
            if in_gap or r < 0.5:                                      # on the crest (more in the unfinished gap)
                x = rng.uniform(-tw / 2 + 0.3, max(-tw / 2 + 0.4, tw / 2 - 1.1))
                tool = rng.choice(("hoe", "basket", "basket", "stand", "rest"))
            else:                                                      # on the back slope, digging
                x = -rng.uniform(tw / 2 + 0.3, bw / 2 - 0.5)
                tool = rng.choice(("hoe", "hoe", "basket", "rest"))
            fig = instance(rng.choice(libs[tool]), f"{name}_Worker{k}", collection, (x, y, surf(x, y) - 0.02),
                           rot_z=rng.choice((0, PI, PI / 2, -PI / 2)) + rng.uniform(-0.5, 0.5))
            fig.parent = ob
            k += 1
    return ob


# ============================================================================ HILLTOP FORT
def make_ladder(name, collection, length=4.5, width=0.5, rung=0.34):
    """Bamboo ladder standing along +Z from the ground; lean it by rotating about X."""
    mb = MB()
    for sx in (-1, 1):
        mb.seg((sx * width / 2, 0, 0), (sx * width / 2, 0, length), 0.04, 0.035, "bamboo", sides=5)
    z = 0.3
    while z < length - 0.1:
        mb.seg((-width / 2, 0, z), (width / 2, 0, z), 0.028, 0.028, "bamboo_dk", sides=4)
        z += rung
    return mb.obj(name, collection)


def make_torch(name, collection, lit=True, h=0.9):
    """Hand torch: a stick with a wrapped head and a glowing flame (emissive). Origin at the grip."""
    mb = MB()
    mb.seg((0, 0, 0), (0, 0, h), 0.025, 0.03, "post", sides=5)
    mb.cone(T(0, 0, h + 0.05), "dark", segments=6, r1=0.05, r2=0.07, depth=0.12)
    ob = mb.obj(name, collection)
    if lit:
        kit.mat_emit("torch_flame", _NEW_COLOURS["torch_flame"], strength=14.0)
        fl = MB()
        fl.ico(T(0, 0, h + 0.2) @ S(0.55, 0.55, 1.0), "torch_flame", r=0.09, sub=1)
        fl.cone(T(0, 0, h + 0.33), "torch_flame", segments=5, r1=0.05, r2=0.0, depth=0.16)
        fo = fl.obj(name + "_Flame", collection, parent=ob)
        fo.visible_shadow = False
    return ob


def make_hill_fort(name, collection, w=16.0, d=12.0, wall_h=2.7, flag="red", seed=0, gate=2.6,
                   plateau=True, flags_on_all=True):
    """Hilltop wooden palisade fort: log wall, four corner towers with thatched roofs, a gate on the
    -Y side, pennants on the towers and a tall banner mast in the middle. flag: 'red' (Ahom), 'green'
    (Mughal) or None. Origin on the ground at the centre of the fort; the optional `plateau` is a
    low earth pad the walls stand on. Add the hill under it."""
    rng = random.Random(seed)
    mb = MB(bevel=0.01)
    fm = {"red": "flag_red", "green": "flag_green"}.get(flag)
    hw, hd = w / 2, d / 2
    if plateau:
        mb.cone(T(0, 0, -0.05) @ Rz(PI / 4) @ S(1.0, (d + 3.0) / (w + 3.0), 1.0), "earth", segments=4,
                r1=(w + 3.4) / 2 * math.sqrt(2), r2=(w + 1.6) / 2 * math.sqrt(2), depth=0.5)
        mb.cone(T(0, 0, 0.2) @ Rz(PI / 4) @ S(1.0, (d + 1.6) / (w + 1.6), 1.0), "dry_grass", segments=4,
                r1=(w + 1.6) / 2 * math.sqrt(2), r2=(w + 1.5) / 2 * math.sqrt(2), depth=0.02)
    z0 = 0.2 if plateau else 0.0
    tw = 1.7                                           # tower half-size
    sides = [((-hw, -hd), (hw, -hd), (0, 1)), ((hw, -hd), (hw, hd), (-1, 0)),
             ((hw, hd), (-hw, hd), (0, -1)), ((-hw, hd), (-hw, -hd), (1, 0))]

    def wall_stake(p, ang_jit):
        hh = wall_h * rng.uniform(0.92, 1.08)
        mb.seg((p.x, p.y, z0 - 0.1), (p.x, p.y, z0 + hh), 0.1, 0.095, "palisade" if rng.random() > 0.25 else "palisade_dk", sides=5)
        mb.cone(T(p.x, p.y, z0 + hh + 0.15), "palisade", segments=5, r1=0.095, r2=0.02, depth=0.3)
    for si, (a, b, inward) in enumerate(sides):
        a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
        L = (b - a).length
        dv = (b - a).normalized()
        k = int(L / 0.3)
        for i in range(k + 1):
            p = a + dv * (L * i / k)
            if si == 0 and abs(p.x) < gate / 2:
                continue                                                  # the gate
            wall_stake(p, 0)
        for z in (0.7, 1.8):                                              # lashed rails, inside face
            mid = (a + b) / 2 + Vector((inward[0], inward[1], 0)) * 0.12
            ln = L - 2 * tw
            if si == 0:
                for sx in (-1, 1):
                    seg_len = (L / 2 - gate / 2) - tw
                    cx = sx * (gate / 2 + seg_len / 2 + 0.0)
                    mb.box(T(cx + 0.0, mid.y, z0 + z) @ S(seg_len, 0.07, 0.08), "bamboo_dk")
            else:
                mb.box(T(mid.x, mid.y, z0 + z) @ S(*( (ln, 0.07, 0.08) if si in (0, 2) else (0.07, ln, 0.08))), "bamboo_dk")
    # gate posts, lintel and a hanging banner strip
    for sx in (-1, 1):
        mb.seg((sx * (gate / 2 + 0.12), -hd, z0 - 0.1), (sx * (gate / 2 + 0.12), -hd, z0 + wall_h + 0.7), 0.17, 0.15, "post", sides=6)
    mb.box(T(0, -hd, z0 + wall_h + 0.5) @ S(gate + 0.7, 0.25, 0.22), "post")
    mb.box(T(0, -hd, z0 + wall_h + 0.75) @ S(gate + 1.0, 0.3, 0.1), "post")
    # corner towers
    tower_tops = []
    for (cx, cy) in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)):
        th = 4.4
        zp = z0 + 3.2
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.seg((cx + sx * tw / 2, cy + sy * tw / 2, z0 - 0.1), (cx + sx * tw / 2, cy + sy * tw / 2, z0 + th),
                       0.11, 0.1, "palisade_dk", sides=6)
        mb.box(T(cx, cy, zp) @ S(tw + 0.2, tw + 0.2, 0.14), "plank")                           # platform
        for z in (z0 + 1.3, z0 + 2.3):                                                         # cross bracing
            for sx in (-1, 1):
                mb.box(T(cx + sx * tw / 2, cy, z) @ S(0.07, tw, 0.07), "bamboo_dk")
                mb.box(T(cx, cy + sx * tw / 2, z) @ S(tw, 0.07, 0.07), "bamboo_dk")
        for sx in (-1, 1):                                                                     # parapet rails
            mb.box(T(cx + sx * (tw / 2 + 0.05), cy, zp + 0.55) @ S(0.06, tw, 0.07), "bamboo")
            mb.box(T(cx, cy + sx * (tw / 2 + 0.05), zp + 0.55) @ S(tw, 0.06, 0.07), "bamboo")
        mb.cone(T(cx, cy, z0 + th + 0.35) @ Rz(PI / 4), "thatch_gold", segments=4, r1=tw * 0.95, r2=0.08, depth=0.9)
        mb.cone(T(cx, cy, z0 + th - 0.05) @ Rz(PI / 4), "thatch_gold2", segments=4, r1=tw * 1.0, r2=tw * 0.9, depth=0.1)
        tower_tops.append((cx, cy, z0 + th + 0.75))
    # banners
    if fm:
        for i, (cx, cy, zt) in enumerate(tower_tops):
            if not flags_on_all and i not in (1, 2):
                continue
            mb.seg((cx, cy, zt - 0.1), (cx, cy, zt + 1.7), 0.03, 0.022, "bamboo", sides=5)
            _flag(mb, (cx, cy, zt + 1.7), 1.15, 0.5, fm, style="pennant", rng=rng)
        mb.seg((0, hd * 0.4, z0), (0, hd * 0.4, z0 + 7.0), 0.07, 0.05, "palisade_dk", sides=6)
        _flag(mb, (0, hd * 0.4, z0 + 7.0), 2.0, 1.1, fm, style="rect", rng=rng)
    # a couple of interior details: lean-to thatch shed and stacked stakes
    mb.box(T(-hw * 0.55, hd * 0.55, z0 + 0.55) @ S(2.6, 1.8, 1.1), "palisade_dk")
    mb.box(T(-hw * 0.55, hd * 0.55, z0 + 1.3) @ S(3.0, 2.2, 0.18), "thatch_gold")
    for x, y in ((hw * 0.45, hd * 0.5), (hw * 0.5, hd * 0.35)):
        mb.cone(T(x, y, z0 + 0.3), "bamboo", segments=6, r1=0.25, r2=0.25, depth=0.6)
    return mb.obj(name, collection)


# ============================================================================ THATCHED SHELTER
def _straw_fringe(mb, start, end, down, normal, rng, size=(0.2, 0.5, 0.13), mats=("thatch_gold", "thatch_gold2", "mat_a")):
    """Ragged straw ends hanging along an eave / tier edge (jagged, uneven lengths)."""
    start, end = Vector(start), Vector(end)
    along = end - start
    n = max(3, int(along.length / (size[0] * 0.65)))
    ax = along.normalized()
    for i in range(n):
        p = start + along * ((i + 0.5) / n)
        ln = size[1] * rng.uniform(0.45, 1.5)
        M = frame_matrix_safe(p + down * (ln / 2 - 0.06) + normal * rng.uniform(-0.03, 0.06),
                             ax, down, normal) @ Ry(rng.uniform(-0.22, 0.22)) @ Rx(rng.uniform(-0.12, 0.12)) \
            @ S(size[0] * rng.uniform(0.8, 1.3), ln, size[2])
        mb.box(M, rng.choice(mats))


def make_thatch_shelter(name, collection, w=4.2, d=3.6, h=2.5, seed=0, mat_floor=True, pot=True):
    """Open bamboo shelter as in S01a: four jointed bamboo posts, a thick shaggy gable roof of five
    overlapping straw tiers with jagged lower edges and a slight sag, tufts of loose straw, bamboo rafters
    and a straw lining underneath, a packed-earth floor, a woven mat, a bolster, a clay water pot and a
    bowl. Ridge runs along X, origin on the ground at the centre. mat_floor=False leaves the floor clear
    for a patient (see make_lachit_sick)."""
    rng = random.Random(seed)
    mb = MB(bevel=0.012)
    mb.box(T(0, 0, 0.06) @ S(w + 0.8, d + 0.8, 0.12), "soil")                                     # earth floor
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * w / 2, sy * d / 2
            mb.seg((x, y, 0), (x, y, h + 0.14), 0.14, 0.13, "bamboo", sides=6)
            z = 0.4
            while z < h:
                mb.cone(T(x, y, z), "bamboo_dk", segments=6, r1=0.17, r2=0.17, depth=0.07)        # node rings
                z += 0.5
    for sy in (-1, 1):
        mb.seg((-w / 2 - 0.15, sy * d / 2, h), (w / 2 + 0.15, sy * d / 2, h), 0.09, 0.09, "bamboo", sides=5)
    for sx in (-1, 1):
        mb.seg((sx * w / 2, -d / 2 - 0.15, h - 0.18), (sx * w / 2, d / 2 + 0.15, h - 0.18), 0.08, 0.08, "bamboo", sides=5)
        for sy in (-1, 1):                                                                       # corner braces
            mb.seg((sx * w / 2, sy * d / 2, h - 0.7), (sx * (w / 2 - 0.55), sy * d / 2, h), 0.045, 0.045, "bamboo", sides=4)
    # gable roof (ridge along X)
    rh = d * 0.42
    a = math.atan2(rh, d / 2)
    ovx, ov = 0.8, 0.85
    slant = (d / 2) / math.cos(a) + ov
    top = h + 0.14
    ridge = Vector((0, 0, top + rh))
    X = Vector((1, 0, 0))
    length = w + 2 * ovx
    tiers = 5
    nseg = 5
    for s in (-1, 1):
        e = Vector((0, s * math.cos(a), -math.sin(a)))
        n = Vector((0, s * math.sin(a), math.cos(a)))
        fx = X if s > 0 else -X
        for k in range(tiers):
            lt = slant / tiers * 1.5
            t0 = (k + 0.62) / tiers
            sag = 0.06 * math.sin(t0 * PI)
            for i in range(nseg):                                                               # tier built of bundles
                xs = -length / 2 + length * (i + 0.5) / nseg
                c = ridge + e * (slant * t0) + n * (0.14 + 0.08 * k + rng.uniform(-0.03, 0.04)) + X * xs - Vector((0, 0, sag))
                M = frame_matrix_safe(c, fx, e, n) @ Rx(rng.uniform(-0.04, 0.04)) @ S(length / nseg * 1.12, lt * rng.uniform(0.95, 1.1), 0.24)
                mb.box(M, ("thatch_gold", "thatch_gold2", "mat_a")[(i + k + (s > 0)) % 3])
            for q in range(3):                                                                   # straw strands on the tier
                zq = e * (slant * t0 + lt * (q - 1) * 0.3) + n * (0.14 + 0.08 * k + 0.13) - Vector((0, 0, sag))
                mb.seg(ridge + zq - X * length / 2, ridge + zq + X * length / 2, 0.022, 0.022, ("thatch_gold2", "mat_b", "thatch_gold")[q], sides=4)
            edge = ridge + e * (slant * t0 + lt / 2) + n * (0.1 + 0.08 * k) - Vector((0, 0, sag))
            _straw_fringe(mb, edge - X * (length / 2), edge + X * (length / 2), e, n, rng,
                          size=(0.07, 0.36 if k == tiers - 1 else 0.26, 0.05))
        # straw lining + rafters + purlins underneath
        c = ridge + e * (slant * 0.5) - n * 0.09
        mb.box(frame_matrix_safe(c, fx, e, n) @ S(length - 0.05, slant * 1.02, 0.09), "thatch_gold2")
        xs = -w / 2 - 0.5
        while xs <= w / 2 + 0.51:
            mb.seg(ridge + Vector((xs, 0, -0.12)) - n * 0.12, ridge + Vector((xs, 0, -0.12)) + e * slant - n * 0.12, 0.04, 0.04,
                   "bamboo", sides=4)
            xs += 0.7
        for k in range(1, 4):
            mb.seg(ridge + Vector((-length / 2, 0, 0)) + e * (slant * k / 4) - n * 0.14,
                   ridge + Vector((length / 2, 0, 0)) + e * (slant * k / 4) - n * 0.14, 0.04, 0.04, "bamboo_dk", sides=4)
        for _ in range(110):                                                                      # loose straw tufts
            p = ridge + X * rng.uniform(-length / 2, length / 2) + e * rng.uniform(0.2, slant) + n * (0.34 + 0.07 * tiers)
            M = frame_matrix_safe(p, fx, e, n) @ Rx(rng.uniform(-0.5, 0.5)) @ Ry(rng.uniform(-0.5, 0.5)) \
                @ S(rng.uniform(0.04, 0.08), rng.uniform(0.25, 0.5), 0.05)
            mb.box(M, rng.choice(("thatch_gold", "thatch_gold2", "mat_a")))
    mb.box(T(ridge + Vector((0, 0, 0.3))) @ S(length + 0.3, 0.6, 0.38), "thatch_gold2")          # ridge roll
    for i in range(10):
        xs = -length / 2 + length * (i + 0.5) / 10
        mb.box(T(ridge + Vector((xs, 0, 0.55))) @ Ry(rng.uniform(-0.3, 0.3)) @ S(0.1, 0.36, 0.3), "thatch_gold")
    for sx in (-1, 1):                                                                           # gable-end rafters
        mb.seg((sx * w / 2, -d / 2, h), (sx * w / 2, 0, h + rh * 0.85), 0.045, 0.045, "bamboo", sides=4)
        mb.seg((sx * w / 2, d / 2, h), (sx * w / 2, 0, h + rh * 0.85), 0.045, 0.045, "bamboo", sides=4)
    if mat_floor:
        _woven_mat(mb, T(0.1, 0.0, 0.12), w * 0.8, d * 0.62, rng, nx=18, ny=10)
        mb.cone(T(-w * 0.3, -0.05, 0.3) @ Rx(PI / 2), "cloth_t", segments=8, r1=0.17, r2=0.17, depth=0.65)
    if pot:
        mb.ico(T(w * 0.38, d * 0.3, 0.4) @ S(1, 1, 1.1), "clay_pot", r=0.32, sub=1)
        mb.cone(T(w * 0.38, d * 0.3, 0.75), "clay_pot", segments=7, r1=0.15, r2=0.2, depth=0.13)
        mb.ico(T(w * 0.38 + 0.6, d * 0.3 - 0.1, 0.2) @ S(1, 1, 0.5), "clay_pot", r=0.15, sub=1)
    return mb.obj(name, collection)


def frame_matrix_safe(origin, x_axis, y_axis, z_axis):
    """kit.frame_matrix with a right-handed frame (flip x if the handedness is wrong)."""
    xa, ya, za = Vector(x_axis), Vector(y_axis), Vector(z_axis)
    if xa.cross(ya).dot(za) < 0:
        xa = -xa
    return kit.frame_matrix(origin, xa, ya, za)


# ============================================================================ GARHGAON + COURT PARTS (S08, S10, S11)
# Added for garhgaon_world.py / court_world.py (append-only block: nothing above this line was changed).
#   make_ahom_palace      three-tier thatched timber palace (Garhgaon), faces +Y
#   make_palisade_fence   pointed palisade or low picket fence along +X
#   make_gatehouse        palisade gate with a watch deck, faces +Y
#   make_banner_pole      pole + plain-colour banner (green Mughal / red Ahom)
#   make_royal_umbrella   white parasol on a pole
#   make_sag_tent         sagging canvas ridge tent (wet camp)
#   make_puddle           flat glossy puddle / mud patch
#   make_carved_pillar    carved hall pillar with base, bands and a bracket capital
#   make_dais, make_ahom_throne, make_carpet, make_fire_stand, make_barred_window, make_wall_hanging,
#   make_spear, make_round_shield, make_noble, make_walker_as, register_court_poses
_COURT_COLOURS = {
    "wood_pal":      (0.43, 0.27, 0.15),
    "wood_pal_dk":   (0.29, 0.18, 0.10),
    "wood_pal_lt":   (0.55, 0.36, 0.20),
    "hall_wood":     (0.62, 0.42, 0.22),
    "hall_wood_dk":  (0.46, 0.30, 0.15),
    "hall_wood_lt":  (0.72, 0.50, 0.26),
    "hall_floor":    (0.60, 0.40, 0.21),
    "hall_floor_dk": (0.52, 0.34, 0.18),
    "hall_wall":     (0.82, 0.64, 0.42),
    "hall_wall_dk":  (0.70, 0.52, 0.33),
    "hall_ceiling":  (0.78, 0.60, 0.33),
    "rafter":        (0.55, 0.37, 0.19),
    "carpet_ochre":  (0.78, 0.50, 0.20),
    "carpet_brown":  (0.52, 0.31, 0.15),
    "carpet_cream":  (0.74, 0.64, 0.46),
    "cushion_red":   (0.74, 0.12, 0.09),
    "hang_red":      (0.76, 0.12, 0.10),
    "hang_white":    (0.92, 0.90, 0.82),
    "noble_gold":    (0.66, 0.52, 0.24),
    "tent_wet":      (0.76, 0.67, 0.50),
    "tent_wet_dk":   (0.60, 0.51, 0.36),
    "mud":           (0.42, 0.29, 0.16),
    "mud_wet":       (0.31, 0.22, 0.13),
    "puddle":        (0.36, 0.40, 0.43),
    "plinth":        (0.55, 0.40, 0.25),
    "plinth_dk":     (0.46, 0.33, 0.20),
    "sky_blue":      (0.62, 0.78, 0.95),
    "hall_stone":    (0.74, 0.56, 0.34),
    "hall_stone_dk": (0.64, 0.47, 0.28),
    "hall_stone_lt": (0.80, 0.62, 0.40),
    "thatch_pal_a":  (0.80, 0.64, 0.31),
    "thatch_pal_b":  (0.74, 0.58, 0.27),
}


def register_court_palette():
    for k, v in _COURT_COLOURS.items():
        kit.PALETTE.setdefault(k, v)


register_court_palette()


def _quad(mb, a, b, c, d, m):
    mb.face([mb.bm.verts.new(p) for p in (a, b, c, d)], m)


def _frustum(mb, cx, cy, z0, z1, w0, d0, w1, d1, m, cap=True):
    """Four-sided frustum, outward faces: w0 x d0 at z0 tapering to w1 x d1 at z1."""
    b = [(cx - w0 / 2, cy - d0 / 2, z0), (cx + w0 / 2, cy - d0 / 2, z0), (cx + w0 / 2, cy + d0 / 2, z0),
         (cx - w0 / 2, cy + d0 / 2, z0)]
    t = [(cx - w1 / 2, cy - d1 / 2, z1), (cx + w1 / 2, cy - d1 / 2, z1), (cx + w1 / 2, cy + d1 / 2, z1),
         (cx - w1 / 2, cy + d1 / 2, z1)]
    for i in range(4):
        j = (i + 1) % 4
        _quad(mb, b[i], b[j], t[j], t[i], m)
    if cap and w1 > 0.02 and d1 > 0.02:
        mb.face([mb.bm.verts.new(p) for p in t], m)


def _thatch_tier(mb, cx, cy, z0, z1, w0, d0, w1, d1, rng, courses=4, lip=0.14, mats=("thatch_pal_a", "thatch_pal_b"),
                 fringe=True):
    """Hip-roof tier of overlapping straw courses (each course overhangs the one below) with a ragged eave."""
    for i in range(courses):
        a, b = i / courses, (i + 1) / courses
        wa, da = w0 + (w1 - w0) * a, d0 + (d1 - d0) * a
        wb, db = w0 + (w1 - w0) * b, d0 + (d1 - d0) * b
        za, zb = z0 + (z1 - z0) * a, z0 + (z1 - z0) * b
        _frustum(mb, cx, cy, za, zb, wa + lip * 2, da + lip * 2, wb + lip * 0.5, db + lip * 0.5, mats[i % 2],
                 cap=(i == courses - 1))
    if fringe:
        W, D = w0 + lip * 2, d0 + lip * 2
        slope = math.atan2(z1 - z0, max(0.2, (w0 - w1) / 2))
        cs, sn = math.cos(slope), math.sin(slope)
        for (p0, p1, down, nrm) in (
                ((cx - W / 2, cy - D / 2, z0), (cx + W / 2, cy - D / 2, z0), Vector((0, -cs, -sn)), Vector((0, -sn, cs))),
                ((cx + W / 2, cy + D / 2, z0), (cx - W / 2, cy + D / 2, z0), Vector((0, cs, -sn)), Vector((0, sn, cs))),
                ((cx + W / 2, cy - D / 2, z0), (cx + W / 2, cy + D / 2, z0), Vector((cs, 0, -sn)), Vector((sn, 0, cs))),
                ((cx - W / 2, cy + D / 2, z0), (cx - W / 2, cy - D / 2, z0), Vector((-cs, 0, -sn)), Vector((-sn, 0, cs)))):
            _straw_fringe(mb, p0, p1, down, nrm, rng, size=(0.2, 0.34, 0.07), mats=("thatch_pal_a", "thatch_pal_b"))


def _plank_wall(mb, cx, cy, z0, z1, w, d, m, rng, bm="wood_pal_dk", step=0.55):
    """A box wall with vertical battens on all four sides."""
    h = z1 - z0
    mb.box(T(cx, cy, z0 + h / 2) @ S(w, d, h), m)
    for side in (-1, 1):
        n = max(2, int(w / step))
        for i in range(n + 1):
            x = cx - w / 2 + w * i / n
            mb.box(T(x, cy + side * (d / 2 + 0.02), z0 + h / 2) @ S(0.09, 0.05, h * 0.98), bm)
        n = max(2, int(d / step))
        for i in range(n + 1):
            y = cy - d / 2 + d * i / n
            mb.box(T(cx + side * (w / 2 + 0.02), y, z0 + h / 2) @ S(0.05, 0.09, h * 0.98), bm)
    for zz in (z0 + 0.02, z1 - 0.1):
        mb.box(T(cx, cy, zz + 0.05) @ S(w + 0.14, d + 0.14, 0.14), bm)


def _horns(mb, x, y, z, m="wood_pal_dk", along="x", s=1.0):
    """Crossed ridge horns (the V finial of an Ahom roof)."""
    for sgn in (-1, 1):
        if along == "x":
            mb.box(T(x, y, z + 0.5 * s) @ Ry(sgn * 0.5) @ S(0.12 * s, 0.12 * s, 1.5 * s), m)
        else:
            mb.box(T(x, y, z + 0.5 * s) @ Rx(sgn * 0.5) @ S(0.12 * s, 0.12 * s, 1.5 * s), m)


def make_ahom_palace(name, collection, w=14.0, d=7.0, seed=0):
    """Garhgaon palace: a long timber hall with a railed gallery along the front under a big two-tier hipped thatch roof
    (a broad lower hip, a short upper wall with windows, an upper hip-gable with crossed horns) and a small gabled
    porch. Faces +Y, origin at the centre of the footprint on the ground."""
    rng = random.Random(seed)
    mb = MB(bevel=0.0)
    mb.box(T(0, 0, 0.45) @ S(w + 0.8, d + 0.8, 0.9), "wood_pal_dk")
    z0, z1 = 0.9, 3.7
    _plank_wall(mb, 0, 0, z0, z1, w, d, "wood_pal", rng)
    for x in (-5.2, -3.2, -1.2, 0.8, 2.8, 5.0):                                            # windows on the long front
        mb.box(T(x, d / 2 + 0.05, 2.5) @ S(0.8, 0.08, 0.85), "dark")
        mb.box(T(x, d / 2 + 0.07, 2.5) @ S(1.0, 0.06, 0.1), "wood_pal_lt")
    for y in (-2.0, 0.5, 2.8):
        for sx in (-1, 1):
            mb.box(T(sx * (w / 2 + 0.05), y, 2.5) @ S(0.08, 0.8, 0.85), "dark")
    gy = d / 2 + 2.1                                                                       # gallery along the front
    mb.box(T(0, d / 2 + 1.1, 0.78) @ S(w + 0.8, 2.2, 0.16), "wood_pal_lt")
    n = 8
    for i in range(n + 1):
        mb.box(T(-w / 2 - 0.3 + (w + 0.6) * i / n, gy, 2.3) @ S(0.24, 0.24, 3.0), "wood_pal_dk")
    mb.box(T(0, gy, 3.7) @ S(w + 0.8, 0.3, 0.3), "wood_pal_dk")
    mb.box(T(0, gy, 1.78) @ S(w + 0.8, 0.1, 0.12), "wood_pal")
    mb.box(T(0, gy, 1.2) @ S(w + 0.8, 0.08, 0.1), "wood_pal")
    for i in range(int((w + 0.6) / 0.45)):
        mb.box(T(-w / 2 - 0.3 + 0.45 * i + 0.2, gy, 1.3) @ S(0.06, 0.06, 0.95), "wood_pal")
    _thatch_tier(mb, 0, 0.9, 3.55, 6.2, w + 3.6, d + 5.2, w * 0.55, d * 0.4, rng, courses=6, lip=0.18)
    w2, d2 = w * 0.55 - 0.4, d * 0.4
    _plank_wall(mb, 0, 0.9, 6.0, 7.2, w2, d2, "wood_pal", rng)
    for x in (-2.4, 0.0, 2.4):
        mb.box(T(x, 0.9 + d2 / 2 + 0.05, 6.6) @ S(0.6, 0.08, 0.5), "dark")
    _thatch_tier(mb, 0, 0.9, 7.1, 9.6, w2 + 2.8, d2 + 2.8, w2 * 0.4, 0.35, rng, courses=5, lip=0.15)
    for sx in (-1, 1):
        _horns(mb, sx * (w2 * 0.2 + 0.35), 0.9, 9.3, along="x", s=1.1)
    mb.box(T(0, 0.9, 9.65) @ S(w2 * 0.4, 0.3, 0.22), "thatch_pal_b")
    px, py = -(w / 2 - 3.0), d / 2 + 3.2                                                  # porch (front right after the 180 turn)
    mb.box(T(px, py, 0.5) @ S(3.6, 2.6, 0.42), "wood_pal_dk")
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box(T(px + sx * 1.5, py + sy * 1.0, 2.0) @ S(0.22, 0.22, 3.0), "wood_pal_dk")
    _thatch_tier(mb, px, py, 3.0, 5.0, 4.2, 3.6, 0.4, 2.8, rng, courses=3, lip=0.12)
    _horns(mb, px, py + 1.4, 4.6, along="y", s=0.75)
    for i in range(3):
        mb.box(T(px, py + 1.6 + i * 0.5, 0.45 - i * 0.14) @ S(2.2, 0.5, 0.9 - i * 0.28), "wood_pal_dk")
    return mb.obj(name, collection)


def make_palisade_fence(name, collection, length=6.0, h=2.3, pointed=True, seed=0, gap=0.0):
    """Fence of upright stakes along +X from x=0 (origin on the ground at the left end). pointed=True: tall sharpened
    palisade; False: low flat-topped picket fence. gap = clear width at the centre (a doorway)."""
    rng = random.Random(seed)
    mb = MB(bevel=0.0)
    n = max(2, int(length / 0.28))
    for i in range(n + 1):
        x = length * i / n
        if gap and abs(x - length / 2) < gap / 2:
            continue
        hh = h * rng.uniform(0.94, 1.04)
        w = 0.19 if pointed else 0.16
        mb.box(T(x, 0, hh / 2) @ S(w, 0.09, hh), "wood_pal_lt" if i % 3 else "wood_pal")
        if pointed:
            mb.cone(T(x, 0, hh + 0.12) @ Rz(math.pi / 4), "wood_pal_lt", segments=4, r1=w * 0.72, r2=0.0, depth=0.26)
    for z in (h * 0.28, h * 0.72):
        mb.box(T(length / 2, 0.08, z) @ S(length + 0.1, 0.07, 0.11), "wood_pal_dk")
    for x in (0.0, length / 2, length):
        if gap and abs(x - length / 2) < gap / 2 + 0.01:
            continue
        mb.box(T(x, 0.03, h * 0.55) @ S(0.22, 0.17, h * 1.15), "wood_pal")
    return mb.obj(name, collection)


def make_gatehouse(name, collection, w=3.2, deck_z=4.8, seed=0):
    """Palisade gate: two tall posts, a lintel, closed double doors and a railed watch deck on top (faces +Y)."""
    mb = MB(bevel=0.0)
    hw = w / 2
    for sx in (-1, 1):
        mb.box(T(sx * (hw + 0.3), 0, (deck_z + 0.5) / 2) @ S(0.6, 0.6, deck_z + 0.5), "wood_pal")
        mb.box(T(sx * (hw + 0.3), 0, deck_z + 0.55) @ S(0.76, 0.76, 0.14), "wood_pal_dk")
        mb.box(T(sx * (hw + 0.3), 0, 0.2) @ S(0.8, 0.8, 0.4), "wood_pal_dk")
    mb.box(T(0, 0, 3.55) @ S(w + 1.5, 0.55, 0.5), "wood_pal_dk")
    mb.box(T(0, 0, deck_z - 0.15) @ S(w + 1.3, 0.5, 0.35), "wood_pal_dk")
    mb.box(T(-hw / 2, 0.0, 1.7) @ S(hw - 0.04, 0.16, 3.4), "wood_pal_lt")
    mb.box(T(hw / 2, 0.0, 1.7) @ S(hw - 0.04, 0.16, 3.4), "wood_pal_lt")
    for z in (0.7, 1.7, 2.7):
        mb.box(T(0, 0.1, z) @ S(w - 0.1, 0.07, 0.14), "wood_pal_dk")
    mb.box(T(0, 0.1, 1.7) @ S(0.06, 0.07, 3.3), "wood_pal_dk")
    dw, dd = w + 3.0, 2.0
    mb.box(T(0, 0, deck_z) @ S(dw, dd, 0.14), "wood_pal_lt")
    for i in range(7):
        mb.box(T(-dw / 2 + dw * (i + 0.5) / 7, 0, deck_z + 0.075) @ S(dw / 7 - 0.04, dd - 0.06, 0.03), "wood_pal")
    for (cx, cy, lx, ly) in ((0, dd / 2, dw, 0.08), (0, -dd / 2, dw, 0.08), (dw / 2, 0, 0.08, dd), (-dw / 2, 0, 0.08, dd)):
        mb.box(T(cx, cy, deck_z + 1.0) @ S(lx, ly, 0.1), "wood_pal_dk")
        mb.box(T(cx, cy, deck_z + 0.55) @ S(lx, ly, 0.07), "wood_pal_dk")
    for i in range(10):
        x = -dw / 2 + dw * i / 9
        for sy in (-1, 1):
            mb.box(T(x, sy * dd / 2, deck_z + 0.55) @ S(0.07, 0.07, 1.0), "wood_pal")
    for i in range(1, 4):
        y = -dd / 2 + dd * i / 4
        for sx in (-1, 1):
            mb.box(T(sx * dw / 2, y, deck_z + 0.55) @ S(0.07, 0.07, 1.0), "wood_pal")
    return mb.obj(name, collection)


def make_banner_pole(name, collection, colour="flag_green", h=5.0, w=0.95, bh=2.3, seed=0):
    """Pole with a plain-colour vertical banner hung from a cross-arm (no text), a gold border and a pointed tip.
    Banner faces +Y, origin at the foot of the pole."""
    mb = MB(bevel=0.0)
    mb.seg((0, 0, 0), (0, 0, h), 0.07, 0.05, "post", sides=5)
    mb.ico(T(0, 0, h + 0.08), "gold", r=0.1, sub=1)
    top = h - 0.25
    mb.box(T(0, 0, top) @ S(w + 0.2, 0.06, 0.07), "post")
    pts = [(-w / 2, top - 0.04), (w / 2, top - 0.04), (w / 2, top - bh), (0, top - bh - 0.3), (-w / 2, top - bh)]
    mb.face([mb.bm.verts.new((x, 0.04, z)) for x, z in pts][::-1], colour)
    mb.face([mb.bm.verts.new((x, 0.035, z)) for x, z in pts], colour)
    for y in (0.045, 0.03):
        for x in (-w / 2 + 0.06, w / 2 - 0.06):
            mb.box(T(x, y, top - bh / 2) @ S(0.1, 0.012, bh - 0.1), "gold")
        mb.box(T(0, y, top - 0.12) @ S(w, 0.012, 0.14), "gold")
    return mb.obj(name, collection)


def make_royal_umbrella(name, collection, h=2.5, r=0.85, colour="white"):
    """Royal parasol on a pole; origin at the bottom of the pole. colour 'white' (default) or 'red' (the king's red
    umbrella, S08 / S10)."""
    mb = MB(bevel=0.0)
    mb.seg((0, 0, 0), (0, 0, h + 0.2), 0.03, 0.025, "post", sides=5)
    mb.cone(T(0, 0, h), "ahom_red" if colour == "red" else "ahom_white", segments=10, r1=r, r2=0.06, depth=0.42)
    mb.cone(T(0, 0, h - 0.18), "gold", segments=10, r1=r, r2=r, depth=0.05)
    mb.cone(T(0, 0, h - 0.24), "ahom_red", segments=10, r1=r * 0.98, r2=r * 0.98, depth=0.07)
    mb.ico(T(0, 0, h + 0.28), "gold", r=0.07, sub=1)
    return mb.obj(name, collection)


def make_sag_tent(name, collection, w=3.4, length=4.4, h=2.3, sag=0.38, seed=0, trim="mughal_green"):
    """Canvas ridge tent whose roof sags between the poles, a wavy eave, a dark doorway and a green trim band along
    the eaves (Mughal camp). Ridge along Y, open end faces +Y, origin at the centre on the ground."""
    rng = random.Random(seed)
    mb = MB(bevel=0.0)
    n = 6
    ridge = [(0, -length / 2 + length * i / n, h - sag * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    cols = ("tent_wet", "tent_wet_dk")
    for sx in (-1, 1):
        eave = [(sx * w / 2 * rng.uniform(0.95, 1.05), ridge[i][1], 0.12 + 0.25 * abs(math.sin(i * 1.7 + seed)))
                for i in range(n + 1)]
        for i in range(n):
            quad = [ridge[i], ridge[i + 1], eave[i + 1], eave[i]]
            quad = quad if sx > 0 else quad[::-1]
            mb.face([mb.bm.verts.new(p) for p in quad], cols[(i + (sx > 0)) % 2])
            mb.face([mb.bm.verts.new(p) for p in quad[::-1]], "tent_wet_dk")
        mb.box(T(sx * w / 2, 0, 0.14) @ S(0.06, length, 0.28), "tent_wet_dk")
    for yy, mm, sgn in ((length / 2, "tent_wet", 1), (-length / 2, "tent_wet_dk", -1)):
        ztop = ridge[-1][2] if sgn > 0 else ridge[0][2]
        pts = [(-w / 2, yy, 0.1), (w / 2, yy, 0.1), (0, yy, ztop)]
        mb.face([mb.bm.verts.new(p) for p in pts], mm)
        mb.face([mb.bm.verts.new(p) for p in pts[::-1]], mm)
    dpts = [(-0.55, length / 2 + 0.02, 0.1), (0.55, length / 2 + 0.02, 0.1), (0, length / 2 + 0.02, h * 0.72)]
    mb.face([mb.bm.verts.new(p) for p in dpts], "dark")
    for sx in (-1, 1):
        mb.box(T(sx * w / 2 * 0.98, 0, 0.3) @ S(0.05, length * 0.96, 0.16), trim)
    for y in (-length / 2, length / 2):
        mb.seg((0, y, 0), (0, y, h + 0.25), 0.05, 0.04, "post", sides=5)
        for sx in (-1, 1):
            mb.seg((0, y * 1.05, h - 0.2), (sx * (w / 2 + 1.0), y * 1.35, 0.0), 0.012, 0.012, "post", sides=3)
            mb.box(T(sx * (w / 2 + 1.0), y * 1.35, 0.1) @ Rx(0.4) @ S(0.05, 0.05, 0.28), "post")
    return mb.obj(name, collection)


def make_puddle(name, collection, r=1.6, seed=0, mud=False):
    """Flat low-poly puddle (glossy) or mud patch: a squashed jittered disc lying on the ground."""
    rng = random.Random(seed)
    mb = MB(bevel=0.0)
    if not mud:
        mb.ico(T(rng.uniform(-0.2, 0.2) * r, 0, 0.0) @ S(1.25, 0.9, 0.012), "mud_wet", r=r, sub=1, jitter=0.15, rng=rng)
    mb.ico(T(0, 0, 0.012) @ S(1.0, rng.uniform(0.55, 0.8), 0.012), "mud_wet" if mud else "puddle", r=r, sub=1,
           jitter=0.2, rng=rng)
    return mb.obj(name, collection)


# ------------------------------------------------------------------ hall parts
def make_carved_pillar(name, collection, h=4.4, r=0.3, bracket=True, seed=0):
    """Octagonal hall pillar on a flared stepped base with carved diamond bands and a bracket capital that carries
    the beams (origin on the floor at the centre)."""
    mb = MB(bevel=0.008)
    mb.box(T(0, 0, 0.17) @ S(r * 3.0, r * 3.0, 0.34), "hall_wood_dk")
    mb.cone(T(0, 0, 0.5) @ Rz(math.pi / 8), "hall_wood", segments=8, r1=r * 1.55, r2=r * 1.15, depth=0.34)
    mb.cone(T(0, 0, 0.76) @ Rz(math.pi / 8), "hall_wood_lt", segments=8, r1=r * 1.2, r2=r * 1.2, depth=0.1)
    z0, z1 = 0.8, h - 0.75
    mb.cone(T(0, 0, (z0 + z1) / 2) @ Rz(math.pi / 8), "hall_wood", segments=8, r1=r, r2=r * 0.92, depth=z1 - z0)
    for zc in (z0 + 0.35, (z0 + z1) / 2, z1 - 0.3):
        mb.cone(T(0, 0, zc) @ Rz(math.pi / 8), "hall_wood_lt", segments=8, r1=r * 1.1, r2=r * 1.1, depth=0.13)
    for zc, sz in ((z0 + (z1 - z0) * 0.3, 0.2), (z0 + (z1 - z0) * 0.62, 0.2)):
        rr = r * 0.96 * 0.93
        for k in range(8):
            a = k * math.pi / 4
            mb.box(T(math.cos(a) * rr, math.sin(a) * rr, zc) @ Rz(a) @ Rx(math.pi / 4) @ S(0.07, sz, sz), "hall_wood_dk")
            mb.box(T(math.cos(a) * rr, math.sin(a) * rr, zc) @ Rz(a) @ Rx(math.pi / 4) @ S(0.09, sz * 0.45, sz * 0.45),
                   "hall_wood_lt")
    mb.cone(T(0, 0, h - 0.5) @ Rz(math.pi / 8), "hall_wood", segments=8, r1=r * 0.95, r2=r * 1.45, depth=0.34)
    mb.cone(T(0, 0, h - 0.3) @ Rz(math.pi / 8), "hall_wood_lt", segments=8, r1=r * 1.5, r2=r * 1.5, depth=0.1)
    if bracket:
        for ang in (0, math.pi / 2):
            mb.box(T(0, 0, h - 0.15) @ Rz(ang) @ S(r * 4.2, r * 1.0, 0.3), "hall_wood_dk")
            for sx in (-1, 1):
                mb.box(T(0, 0, h - 0.4) @ Rz(ang) @ T(sx * r * 1.4, 0, 0) @ Ry(sx * 0.7) @ S(r * 0.4, r * 0.7, 0.55),
                       "hall_wood")
    return mb.obj(name, collection)


def make_dais(name, collection, w=7.0, d=4.4, h=0.6, steps=3, step_d=0.5):
    """Raised platform. Origin on the floor at the front edge of the top slab (steps run toward -Y); the top slab spans
    y in [0, d]; `steps` risers rise to the top height h."""
    mb = MB(bevel=0.01)
    mb.box(T(0, d / 2, h / 2) @ S(w, d, h), "hall_floor")
    mb.box(T(0, d / 2, h + 0.01) @ S(w - 0.1, d - 0.1, 0.02), "hall_floor_dk")
    mb.box(T(0, d / 2, h - 0.05) @ S(w + 0.1, d + 0.1, 0.1), "hall_wood_dk")
    for i in range(steps):
        hh = h * (i + 1) / (steps + 1)
        y0 = -(steps - i) * step_d
        mb.box(T(0, y0 + step_d / 2 + 0.01, hh / 2) @ S(w * 0.8, step_d, hh), "hall_floor_dk" if i % 2 else "hall_floor")
        mb.box(T(0, y0 + 0.005, hh - 0.04) @ S(w * 0.8 + 0.06, 0.05, 0.1), "hall_wood_dk")
    mb.box(T(0, 0.01, h * 0.8) @ S(w + 0.1, 0.05, 0.05), "noble_gold")
    return mb.obj(name, collection)


def make_ahom_throne(name, collection, w=1.3, d=1.0):
    """Carved wooden throne with a tall pointed back, a red cushion, arms and gold finials (origin on the floor under the
    centre of the seat, faces +Y). Seat top is 0.5 m."""
    mb = MB(bevel=0.012)
    mb.box(T(0, 0, 0.22) @ S(w, d, 0.44), "hall_wood")
    mb.box(T(0, d / 2 + 0.01, 0.22) @ S(w * 0.8, 0.04, 0.3), "hall_wood_dk")
    mb.box(T(0, d / 2 + 0.03, 0.40) @ S(w + 0.06, 0.06, 0.06), "noble_gold")
    mb.box(T(0, 0.02, 0.47) @ S(w * 0.92, d * 0.86, 0.08), "cushion_red")
    by = -d / 2 + 0.1
    mb.box(T(0, by, 1.45) @ S(w * 0.96, 0.16, 1.9), "hall_wood")
    mb.cone(T(0, by, 2.52) @ Rz(math.pi / 4), "hall_wood", segments=4, r1=w * 0.68, r2=0.06, depth=0.34)
    mb.box(T(0, by + 0.1, 1.45) @ S(w * 0.62, 0.06, 1.2), "cushion_red")
    mb.box(T(0, by + 0.1, 2.15) @ S(w * 0.8, 0.07, 0.12), "noble_gold")
    mb.box(T(0, by + 0.11, 0.9) @ S(w * 0.8, 0.07, 0.08), "noble_gold")
    for sx in (-1, 1):
        mb.box(T(sx * (w / 2 - 0.02), 0.0, 0.98) @ S(0.13, d * 0.82, 0.1), "hall_wood_dk")
        mb.box(T(sx * (w / 2 - 0.02), d / 2 - 0.12, 0.7) @ S(0.12, 0.12, 0.62), "hall_wood")
        mb.ico(T(sx * (w / 2 - 0.02), d / 2 - 0.1, 1.05), "noble_gold", r=0.08, sub=1)
        mb.ico(T(sx * (w * 0.46), by, 2.46), "noble_gold", r=0.09, sub=1)
        mb.cone(T(sx * w * 0.5, by, 1.95) @ Rz(math.pi / 4), "hall_wood_lt", segments=4, r1=0.12, r2=0.0, depth=0.3)
    mb.ico(T(0, by, 2.74), "noble_gold", r=0.1, sub=1)
    return mb.obj(name, collection)


def make_carpet(name, collection, w=3.0, d=2.0, main="carpet_ochre", border="carpet_brown", band="carpet_cream"):
    """Flat bordered mat/carpet lying on the floor (origin at the centre)."""
    mb = MB(bevel=0.0)
    mb.box(T(0, 0, 0.012) @ S(w, d, 0.024), border)
    mb.box(T(0, 0, 0.03) @ S(w - 0.16, d - 0.16, 0.026), band)
    mb.box(T(0, 0, 0.044) @ S(w - 0.3, d - 0.3, 0.026), main)
    mb.box(T(0, 0, 0.058) @ S(w - 0.7, d - 0.7, 0.026), border)
    mb.box(T(0, 0, 0.07) @ S(w - 0.84, d - 0.84, 0.026), main)
    return mb.obj(name, collection)


def make_fire_stand(name, collection, h=1.25, lit=True):
    """Iron tripod stand with a brass fire bowl and a glowing flame (the torches of the court hall)."""
    mb = MB(bevel=0.006)
    for k in range(3):
        a = k * math.tau / 3 + 0.4
        mb.seg((math.cos(a) * 0.32, math.sin(a) * 0.32, 0), (math.cos(a) * 0.08, math.sin(a) * 0.08, h), 0.035, 0.03,
               "iron", sides=5)
    mb.cone(T(0, 0, h + 0.1), "brass", segments=10, r1=0.14, r2=0.3, depth=0.22)
    mb.cone(T(0, 0, h + 0.22), "dark", segments=10, r1=0.27, r2=0.27, depth=0.02)
    mb.cone(T(0, 0, h * 0.5), "gold", segments=8, r1=0.2, r2=0.2, depth=0.03)
    ob = mb.obj(name, collection)
    if lit:
        kit.mat_emit("hall_flame", (1.0, 0.55, 0.12), strength=5.0)
        fl = MB()
        fl.ico(T(0, 0, h + 0.38) @ S(0.8, 0.8, 1.25), "hall_flame", r=0.15, sub=1)
        fl.cone(T(0, 0, h + 0.62), "hall_flame", segments=5, r1=0.08, r2=0.0, depth=0.3)
        fo = fl.obj(name + "_Flame", collection, parent=ob)
        fo.visible_shadow = False
    return ob


def make_barred_window(name, collection, w=1.2, h=1.5, bars=5):
    """Window frame with upright bars (no glass), thin so it can be set into a wall opening; faces +Y."""
    mb = MB(bevel=0.006)
    for sx in (-1, 1):
        mb.box(T(sx * (w / 2 + 0.05), 0, h / 2) @ S(0.12, 0.2, h + 0.24), "hall_wood_dk")
    for sz in (0, 1):
        mb.box(T(0, 0, sz * h) @ S(w + 0.3, 0.22, 0.12), "hall_wood_dk")
    for i in range(bars):
        x = -w / 2 + w * (i + 0.5) / bars
        mb.box(T(x, 0, h / 2) @ S(0.07, 0.07, h), "hall_wood_lt")
    mb.box(T(0, 0.08, -0.04) @ S(w + 0.5, 0.34, 0.08), "hall_wood")
    return mb.obj(name, collection)


def make_wall_hanging(name, collection, w=1.0, h=1.8, colour="hang_red"):
    """Plain hanging cloth with a gold border and a rod (no text), flat on the wall, faces +Y; origin at the top centre."""
    mb = MB(bevel=0.0)
    mb.box(T(0, 0, -h / 2) @ S(w, 0.03, h), colour)
    for sx in (-1, 1):
        mb.box(T(sx * (w / 2 - 0.05), 0.02, -h / 2) @ S(0.07, 0.015, h * 0.96), "noble_gold")
    mb.box(T(0, 0.02, -h + 0.07) @ S(w, 0.015, 0.1), "noble_gold")
    mb.box(T(0, 0.02, -0.12) @ S(w, 0.015, 0.1), "noble_gold")
    mb.box(T(0, 0.02, -h / 2) @ S(w * 0.34, 0.012, w * 0.34) @ Ry(math.pi / 4), "hang_white")
    mb.seg((-w / 2 - 0.1, 0.03, 0.0), (w / 2 + 0.1, 0.03, 0.0), 0.025, 0.025, "hall_wood_dk", sides=5)
    return mb.obj(name, collection)


def make_spear(name, collection, h=2.3):
    """Guard spear, point up, origin at the foot."""
    mb = MB(bevel=0.0)
    mb.seg((0, 0, 0), (0, 0, h), 0.022, 0.02, "post", sides=5)
    mb.cone(T(0, 0, h + 0.14), "steel", segments=4, r1=0.05, r2=0.0, depth=0.3)
    mb.cone(T(0, 0, h - 0.06), "ahom_red", segments=6, r1=0.06, r2=0.03, depth=0.16)
    return mb.obj(name, collection)


def make_round_shield(name, collection, r=0.32):
    """Round shield facing +X (disc axis along X), origin at the centre."""
    mb = MB(bevel=0.0)
    mb.cone(T(0, 0, 0) @ Ry(math.pi / 2), "shield", segments=12, r1=r, r2=r, depth=0.05)
    mb.cone(T(0.04, 0, 0) @ Ry(math.pi / 2), "brass", segments=12, r1=r * 1.02, r2=r * 1.02, depth=0.02)
    mb.cone(T(0.07, 0, 0) @ Ry(math.pi / 2), "brass", segments=8, r1=0.09, r2=0.04, depth=0.07)
    return mb.obj(name, collection)


# ------------------------------------------------------------------ people for the court and Garhgaon
_NOBLE_VARIANT = [None]


def _draw_noble(get, kind, rng, cloth="cloth_w", armed=True):
    """The Lachit cut with one of four faces: clean shaven, grey beard, black full beard, heavy moustache."""
    variant = _NOBLE_VARIANT[0]
    if variant is None:
        variant = rng.randrange(4)
    _draw_as(get, "lachit", rng, cloth, armed=False)

    def put(part, prim, M, m, **kw):
        mb, P = get(part)
        getattr(mb, prim)(P @ M, m, **kw)
    nod, turn = _pk(get, "nod", 0.0), _pk(get, "turn", 0.0)
    HS_ = _hs()
    HM = T(0, 0, _NECK) @ Rz(turn) @ Rx(-nod) @ S(HS_, HS_, HS_) @ T(0, 0, -_NECK)

    def hb(prim, M, m, **kw):
        put("body", prim, HM @ M, m, **kw)
    if variant in (1, 2):
        col = "grey_hair" if variant == 1 else "hair"
        hb("ico", T(0, 0.036, 1.538) @ S(0.098, 0.088, 0.07), col, r=1.0, sub=1)
        hb("cone", T(0, 0.062, 1.49), col, segments=6, r1=0.028, r2=0.07, depth=0.085)
        _moustache(hb, col)
    elif variant == 3:
        hb("box", T(0, 0.106, 1.578) @ S(0.075, 0.013, 0.016), "hair")
        for sx in (-1, 1):
            hb("box", T(sx * 0.04, 0.103, 1.568) @ Ry(sx * 0.5) @ S(0.04, 0.012, 0.014), "hair")


def _install_noble():
    cur = kit._draw_figure
    if getattr(cur, "_noble", False):
        return

    def _df(get, kind, rng, cloth="cloth_w", armed=True):
        if kind == "noble":
            return _draw_noble(get, kind, rng, cloth, armed)
        return cur(get, kind, rng, cloth, armed=armed)
    _df._noble = True
    _df._saraighat = True
    kit._draw_figure = _df


_install_noble()


def make_noble(name, collection, seed=0, pose="stand", gold="noble_gold", armed=False, variant=None, rig=False, hero=False, face="auto"):
    """An Ahom nobleman: the Lachit cut (white jacket, white turban, sash) with the red borders turned gold so he can
    stand beside Lachit without being him, and one of four faces (variant 0-3, default from the seed): clean shaven, grey
    beard, black beard, heavy moustache. Static figure; any kit pose name."""
    _NOBLE_VARIANT[0] = variant
    old = kit.FIG_BEVEL
    kit.FIG_BEVEL = 0.0
    try:
        if rig:
            ob = make_actor(name, collection, "noble", seed=seed, armed=armed, pose=pose, hero=hero, face=face)
        else:
            with hero_mode(hero, face):
                ob = kit.make_figure(name, collection, "noble", seed=seed, pose=pose, armed=armed)
    finally:
        kit.FIG_BEVEL = old
        _NOBLE_VARIANT[0] = None
    for o in (list(ob.parts.values()) if rig else [ob]):
        mats = o.data.materials
        for i, m in enumerate(mats):
            if m is not None and m.name == "ahom_red":
                mats[i] = kit.mat(gold)
    return ob


def make_walker_as(name, collection, kind, seed=0, armed=True):
    """kit.make_walker with the Saraighat kinds and the `armed` switch (root empty + body/legs/arms parts)."""
    rng = random.Random(seed)
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 0.3
    collection.objects.link(root)
    mbs = {p: MB(bevel=0.0) for p in kit.PIVOTS}
    kit._draw_figure(lambda p: (mbs[p], Matrix.Identity(4)), kind, random.Random(seed), "cloth_w", armed=armed)
    parts = {}
    for p, mb in mbs.items():
        ob = mb.obj(f"{name}_{p}", collection, parent=root)
        ob.location = kit.PIVOTS[p]
        parts[p] = ob
    return root, parts


def register_court_poses():
    """Extra poses for the court (idempotent): plead (kneeling, hands raised together), kneel_bow (deep bow, hands on
    the floor), kneel_receive (kneeling upright, both hands held out), hands_joined (standing, hands clasped),
    kneel_rest, sit_hunch."""
    P = kit.POSES
    P["plead"] = _mk(0.46, 0.16, {"armL": (0.62, 0.0, (1.35, 0.55)), "armR": (0.62, 0.0, (1.35, 0.55))}, "kneel",
                     nod=0.1)
    P["kneel_bow"] = _mk(0.46, 0.95, {"armL": (1.35, 0.1, (0.15, 0.0)), "armR": (1.35, 0.1, (0.15, 0.0))}, "kneel",
                         nod=0.2)
    P["kneel_receive"] = _mk(0.46, 0.03, {"armL": (1.0, 0.02, (0.55, 0.3)), "armR": (1.0, 0.02, (0.55, 0.3))}, "kneel",
                             nod=0.12)
    P["hands_joined"] = _mk(0.88, 0.0, {"armL": (0.28, 0.0, (1.15, 0.55)), "armR": (0.28, 0.0, (1.15, 0.55))}, "stand")
    P["kneel_rest"] = _mk(0.46, 0.2, {"armL": (0.55, 0.02, (0.4, 0.0)), "armR": (0.55, 0.02, (0.4, 0.0))}, "kneel")
    P["sit_hunch"] = _mk(0.14, 0.45, {"armL": (0.55, 0.05, (0.9, 0.5)), "armR": (0.55, 0.05, (0.9, 0.5))}, "cross",
                         legx=0.09, nod=0.3)


register_court_poses()


def make_round_bush(name, collection, seed=0, size=1.0):
    """Rounded faceted shrub (two or three squashed 20-face blobs, darker below) as in the foreground of the Garhgaon
    stills. Origin on the ground."""
    rng = random.Random(seed)
    mb = MB(bevel=0.0)
    pal = (("leaf_a", "leaf_b"), ("leaf_c", "leaf_a"), ("leaf_b", "leaf_d"))[seed % 3]
    for k in range(rng.randint(2, 3)):
        off = Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0)) * size
        r = size * rng.uniform(0.8, 1.15)
        mb.ico(T(off + Vector((0, 0, r * 0.62))) @ S(1, 1, 0.82) @ Rz(rng.uniform(0, 3)), pal[k % 2], r=r, sub=1,
               jitter=0.16, rng=rng)
    return mb.obj(name, collection)


# ============================================================================ v2: NAMED CHARACTERS
# One function per named character, identical in every shot. Static meshes by default (pose = any kit.POSES name);
# pass rig=True for a posable Rig (see the ACTIONS section) that animate_action can drive.
SICK_SKIN = (0.72, 0.62, 0.56)       # pale, drawn skin for Lachit when ill
_NEW_COLOURS.update({"skin_sick": SICK_SKIN, "shawl_sick": (0.50, 0.55, 0.66), "shawl_sick_dk": (0.36, 0.40, 0.52)})
register_palette()


def _recolor(ob, mapping):
    """Swap materials on `ob` by name: {'skin_as': 'skin_sick', ...} (per object; shared meshes are not copied)."""
    for i, m in enumerate(ob.data.materials):
        if m is not None and m.name in mapping:
            ob.data.materials[i] = kit.mat(mapping[m.name])
    return ob


class hero_mode:
    """with hero_mode(True, "stern"): ... draws figures with the hero (close-up) model and that face preset."""

    def __init__(self, hero=True, face="auto"):
        self.hero, self.face = hero, face

    def __enter__(self):
        self.old = (_HERO[0], _FACE[0])
        _HERO[0], _FACE[0] = bool(self.hero), self.face
        return self

    def __exit__(self, *a):
        _HERO[0], _FACE[0] = self.old


def _fig(name, collection, kind, seed, pose, armed, rig, hero=False, face="auto"):
    if hero and pose in ("stand", "stand_as"):
        pose = "stand_relaxed"                                              # soft elbows, weight on one leg, head tilt
    if rig:
        return make_actor(name, collection, kind, seed=seed, armed=armed, pose=pose, hero=hero, face=face)
    with hero_mode(hero, face):
        return kit.make_figure(name, collection, kind, seed=seed, pose=pose, armed=armed)


def make_lachit(name, collection, pose="stand", sick=False, sword=True, seed=1, rig=False, hero=False, face="auto"):
    """Lachit Borphukan (sick=True, pose="recline" = half sitting, propped up and wrapped in the shawl): lean, thin moustache, white jacket and dhoti, red sash, white turban with a red band, the
    gold-handled hengdang in his right hand (sword=False for none). sick=True: lying on a mat, pale, wrapped in a shawl,
    sword beside him (same as make_lachit_sick). rig=True: posable Rig (not with sick). Faces +Y, origin between the feet."""
    if sick:
        return make_lachit_sick(name, collection, seed=seed, sword=sword, pose="recline" if pose == "recline" else "lie",
                                hero=hero, face=("sick" if face == "auto" else face))
    return _fig(name, collection, "lachit", seed, pose, sword, rig, hero, face)


def make_king(name, collection, pose="stand", umbrella=False, armed=True, seed=3, rig=False, hero=False, face="auto"):
    """King Chakradhwaj Singha: white and gold silk robe with a red shoulder cloth, tall white turban with a plume, gold
    necklace. umbrella=True stands a red royal umbrella over him on a pole just behind. Faces +Y."""
    ob = _fig(name, collection, "ahom_king", seed, pose, armed, rig, hero, face)
    if umbrella:
        root = ob.root if rig else ob
        um = make_royal_umbrella(name + "_Umbrella", collection, h=2.75, r=1.0, colour="red")
        um.parent = root
        um.location = (0.0, -0.42, 0.0)
    return ob


def make_ram_singh(name, collection, mounted=True, pose="stand", coat="horse_white", armed=True, seed=5, rig=False, hero=False, face="auto"):
    """Raja Ram Singh: full black beard, saffron jama, jewelled saffron turban with a white plume. mounted=True (default)
    puts him on a white horse (one mesh); mounted=False is the standing figure. Faces +Y."""
    if mounted:
        if rig:
            return make_mounted_rig(name, collection, rider="ram_singh", coat=coat, seed=seed)
        return make_mounted(name, collection, rider="ram_singh", coat=coat, seed=seed, armed=armed, hero=hero, face=face)
    return _fig(name, collection, "ram_singh", seed, pose, armed, rig, hero, face)


def make_uncle(name, collection, pose="stand", armed=False, seed=11, rig=False, hero=False, face="auto"):
    """Lachit's uncle (S18): an older Ahom officer, grey moustache and brows, plain white (cream sash, no red). Faces +Y."""
    if pose == "stand":
        pose = "stand_old"                                                  # slight stoop, head forward
    return _fig(name, collection, "uncle", seed, pose, armed, rig, hero, face)


def make_envoy(name, collection, pose="stand", armed=False, seed=12, rig=False, hero=False, face="auto"):
    """The king's envoy (S20): white jacket with gold sash and turban band, a pale-gold shawl over one shoulder, heavy
    black moustache. Faces +Y."""
    return _fig(name, collection, "envoy", seed, pose, armed, rig, hero, face)


def make_atan(name, collection, pose="stand", seed=1, rig=False, hero=False, face="auto"):
    """Atan Burhagohain: older, grey beard, long white robe with a red-edged vest. Faces +Y."""
    return _fig(name, collection, "atan", seed, pose, False, rig, hero, face)


def make_udayaditya(name, collection, pose="stand", seed=1, rig=False, hero=False, face="auto"):
    """Prince Udayaditya Singha: slim, pale-gold silk robe and shawl, tall white turban. Faces +Y."""
    return _fig(name, collection, "ahom_prince", seed, pose, False, rig, hero, face)


def make_ahom_soldier(name, collection, pose="stand", armed=True, seed=3, rig=False, hero=False, face="auto"):
    """Generic Ahom foot soldier: bare arms, white sleeveless tunic, red sash, red-bordered short dhoti, white headcloth,
    dao (armed=True)."""
    return _fig(name, collection, "ahom", seed, pose, armed, rig, hero, face)


def make_ahom_rower(name, collection, pose="row", seed=5, rig=False, hero=False, face="auto"):
    """Ahom rower: same costume as the soldier, seated at the oar (pose 'row')."""
    return _fig(name, collection, "ahom_rower", seed, pose, False, rig, hero, face)


def make_mughal_soldier(name, collection, pose="stand", armed=True, seed=4, rig=False, hero=False, face="auto"):
    """Mughal musketeer: bright green coat, broad white sash, green turban with a white band, black beard, matchlock."""
    return _fig(name, collection, "mughal", seed, pose, armed, rig, hero, face)


def make_rajput_foot(name, collection, pose="stand", armed=True, seed=6, rig=False, hero=False, face="auto"):
    """Rajput foot soldier (fighting for the Mughals): saffron coat, saffron turban, lance and round shield."""
    return _fig(name, collection, "rajput", seed, pose, armed, rig, hero, face)


def make_rajput_horseman(name, collection, coat="horse_brown", seed=7, armed=True, rig=False, hero=False, face="auto"):
    """Rajput cavalryman: saffron on a brown horse, lance, round shield (one mesh, faces +Y)."""
    if rig:
        return make_mounted_rig(name, collection, rider="rajput", coat=coat, seed=seed)
    return make_mounted(name, collection, rider="rajput", coat=coat, seed=seed, armed=armed, hero=hero, face=face)


def make_mughal_horseman(name, collection, coat="horse_brown", seed=8, armed=True, rig=False, hero=False, face="auto"):
    """Mughal cavalryman: green coat and white-banded turban, green saddle cloth, lance with a green pennon."""
    if rig:
        return make_mounted_rig(name, collection, rider="mughal", coat=coat, seed=seed)
    return make_mounted(name, collection, rider="mughal", coat=coat, seed=seed, armed=armed, hero=hero, face=face)


# ============================================================================ v2: POSABLE RIGS + ACTIONS
# make_actor / make_mounted_rig give a Rig; animate_action(rig, "walk", f0, f1, ...) keys it.
#   rig = sk.make_actor("Soldier", coll, "ahom")            # or any make_*(..., rig=True)
#   root, parts = rig                                      # a Rig still unpacks like the old (root, parts) walker
#   sk.animate_walk_path(rig, [(0, 0), (20, 0), (20, 15)], 1, 240)      # walks along the path, legs in step
#   sk.animate_action(rig, "raise_sword", 100, 160)
# Figure rigs: root empty -> body (torso + head, pivot = hip for leaning) -> armL, armR ; root -> legL, legR.
# Horse rigs: root -> body (horse torso, neck, head, tail, rider as a child mesh) ; root -> FL, FR, HL, HR legs.
class Rig(tuple):
    """(root, parts) with extras: .root, .parts, .kind ('figure' | 'horse'), .rest (rest matrices), .hip."""

    def __new__(cls, root, parts, kind="figure", rest=None, hip=None, pose=None):
        self = super().__new__(cls, (root, parts))
        object.__setattr__(self, "_d", dict(root=root, parts=parts, kind=kind, rest=rest or {}, hip=hip, pose=pose))
        return self

    def __getattr__(self, k):
        d = object.__getattribute__(self, "_d")
        if k in d:
            return d[k]
        if k.startswith("__"):
            raise AttributeError(k)
        return getattr(d["root"], k)        # a Rig stands in for its root (location, rotation_euler, name ...)

    def __setattr__(self, k, v):
        d = object.__getattribute__(self, "_d")
        if k in d:
            d[k] = v
        else:
            setattr(d["root"], k, v)


_POSE_ALIAS = {"stand": "stand_as", "point": "point_as"}


def make_actor(name, collection, kind, seed=0, armed=True, pose="stand", bends=True, hero=False, face="auto"):
    """Posable figure (any AS kind or 'noble'): returns a Rig. `pose` is the REST pose (any kit.POSES name; seated and
    kneeling rests work, the leg shape is fixed by the pose). Parts: body (torso+head, its pivot for leaning is the hip),
    armL, armR (children of body), legL, legR. bends=True (default) also splits each limb at the elbow / knee:
    parts armL_lo, armR_lo (forearms, children of the arms) and legL_lo, legR_lo (shins, children of the legs), driven by the
    pose keys elbL, elbR, kneeL, kneeR in the actions."""
    if pose in ("sit",):
        pose = "row" if kind == "ahom_rower" else ("bench" if kind == "mughal" else "sit_cross")
    pose = _POSE_ALIAS.get(pose, pose)
    if hero and pose == "stand_as":
        pose = "stand_relaxed"
    P = kit.POSES.get(pose) or STAND_AS
    rng = random.Random(seed)
    mbs = {p: MB(bevel=0.0) for p in kit.PIVOTS}
    if bends:
        for p in ("armL_lo", "armR_lo", "legL_lo", "legR_lo"):
            mbs[p] = MB(bevel=0.0)

    def get(p):
        if p in mbs:
            return mbs[p], Matrix.Identity(4)
        return None, P[p]                      # extra pose keys (mode, nod, bendL ...): KeyError when absent
    with hero_mode(hero, face):
        kit._draw_figure(get, kind, rng, "cloth_w", armed=armed)
    if pose == "carry":                                                   # earth basket on the head
        mbs["body"].cone(T(0, 0, 2.0), "bamboo_dk", segments=8, r1=0.24, r2=0.34, depth=0.24)
        mbs["body"].cone(T(0, 0, 2.13), "earth", segments=8, r1=0.3, r2=0.2, depth=0.1)
        mbs["body"].ico(T(0, 0, 2.2) @ S(1, 1, 0.6), "earth", r=0.22, sub=1)
    elif pose == "dig":                                                   # hoe in both hands (drawn in the right arm's frame)
        Ai = P["armR"].inverted()
        mbs["armR"].seg(Ai @ Vector((0, 0.62, 1.08)), Ai @ Vector((0, 1.22, 0.06)), 0.03, 0.03, "post", sides=5)
        mbs["armR"].box(T(Ai @ Vector((0, 1.26, 0.06))) @ (Ai.to_3x3() @ Matrix.Rotation(-0.5, 3, "X")).to_4x4() @ S(0.24, 0.05, 0.2), "iron")
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 0.3
    collection.objects.link(root)
    Pb = P["body"] if isinstance(P.get("body"), Matrix) else Matrix.Identity(4)
    parts, rest = {}, {}
    body = mbs["body"].obj(f"{name}_body", collection, parent=root)
    body.matrix_basis = Pb
    parts["body"], rest["body"] = body, Pb.copy()
    for a in ("armL", "armR"):
        ob = mbs[a].obj(f"{name}_{a}", collection, parent=body)
        local = Pb.inverted() @ (P[a] if isinstance(P.get(a), Matrix) else T(*kit.PIVOTS[a]))
        ob.matrix_basis = local
        parts[a], rest[a] = ob, local.copy()
    for lg in ("legL", "legR"):
        ob = mbs[lg].obj(f"{name}_{lg}", collection, parent=root)
        m = P[lg] if isinstance(P.get(lg), Matrix) else T(*kit.PIVOTS[lg])
        ob.matrix_basis = m
        parts[lg], rest[lg] = ob, m.copy()
    if bends:
        mode = P.get("mode", "stand") if isinstance(P.get("mode", "stand"), str) else "stand"
        for a in ("armL", "armR"):
            ob = mbs[a + "_lo"].obj(f"{name}_{a}_lo", collection, parent=parts[a])
            ob.matrix_basis = T(0, 0.02, -0.28)
            parts[a + "_lo"], rest[a + "_lo"] = ob, ob.matrix_basis.copy()
        for lg, sx in (("legL", 1), ("legR", -1)):
            ob = mbs[lg + "_lo"].obj(f"{name}_{lg}_lo", collection, parent=parts[lg])
            ob.matrix_basis = T(*_leg_joints(mode, sx)[0])
            parts[lg + "_lo"], rest[lg + "_lo"] = ob, ob.matrix_basis.copy()
    for ob in parts.values():
        ob.rotation_mode = "XYZ"
    hip = Pb @ Vector((0, 0, 0.88))
    rig = Rig(root, parts, "figure", rest, hip, pose)
    root["rig_kind"] = "figure"
    return rig


def _eul(v):
    from mathutils import Euler
    return Euler(tuple(v), "XYZ").to_matrix().to_4x4()


def _set_pose(rig, frame, pose, keyit=True):
    """Apply a pose dict {body: {lean, roll, yaw, dx, dy, dz}, armL/armR/legL/legR: (rx, ry, rz)} as offsets from the rest
    pose, and key it at `frame`."""
    parts, rest = rig.parts, rig.rest
    b = pose.get("body") or {}
    lean, roll, yaw = b.get("lean", 0.0), b.get("roll", 0.0), b.get("yaw", 0.0)
    O = _eul((-lean, roll, yaw))
    h = rig.hip
    Mb = T(b.get("dx", 0.0), b.get("dy", 0.0), b.get("dz", 0.0)) @ T(h) @ O @ T(-h) @ rest["body"]
    parts["body"].matrix_basis = Mb
    obs = [parts["body"]]
    for p in ("armL", "armR", "legL", "legR"):
        parts[p].matrix_basis = rest[p] @ _eul(pose.get(p, (0.0, 0.0, 0.0)))
        obs.append(parts[p])
    for p, key in (("armL_lo", "elbL"), ("armR_lo", "elbR"), ("legL_lo", "kneeL"), ("legR_lo", "kneeR")):
        if p in parts:
            parts[p].matrix_basis = rest[p] @ _eul((pose.get(key, 0.0), 0.0, 0.0))
            obs.append(parts[p])
    if keyit:
        for ob in obs:
            ob.keyframe_insert("location", frame=frame)
            ob.keyframe_insert("rotation_euler", frame=frame)


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _s(u):
    return math.sin(2 * PI * u)


def _c(u):
    return math.cos(2 * PI * u)


# --- action library: name -> (period in frames at speed 1, loops?, fn(u, t, dur, amp) -> pose dict, metres per cycle)
# u = cycle phase (0..1); t = frames since the action started; dur = total frames. Offsets are added to the rest pose.
def _a_idle(u, t, dur, a):          # gentle breathing and weight sway
    return {"body": {"lean": 0.016 * _s(u) * a, "dz": 0.008 * _s(u) * a, "roll": 0.018 * _s(u * 0.5 + 0.1) * a, "yaw": 0.03 * _s(u * 0.5) * a},
            "armL": (0.05 * _s(u + 0.2) * a, 0, 0), "armR": (0.04 * _s(u) * a, 0, 0),
            "elbL": 0.05 * _s(u + 0.3) * a, "elbR": 0.04 * _s(u + 0.1) * a, "kneeL": -0.06 * (0.5 + 0.5 * _s(u * 0.5)) * a}


def _a_walk(u, t, dur, a):
    s = _s(u)
    d = {"body": {"lean": 0.04 * a, "dz": 0.03 * a * (-_c(u * 2)) * 0.5, "roll": 0.02 * s * a, "yaw": 0.05 * s * a},
            "legL": (0.5 * s * a, 0, 0), "legR": (-0.5 * s * a, 0, 0),
            "armL": (-0.38 * s * a, 0, 0), "armR": (0.38 * s * a, 0, 0)}
    d.update(elbL=0.25 + 0.5 * max(0.0, -s) * a, elbR=0.25 + 0.5 * max(0.0, s) * a, kneeL=(-0.85 * max(0.0, _c(u)) ** 2 - 0.05) * a, kneeR=(-0.85 * max(0.0, -_c(u)) ** 2 - 0.05) * a)
    return d


def _a_march(u, t, dur, a):
    s = _s(u)
    d = {"body": {"lean": 0.02 * a, "dz": 0.04 * a * (-_c(u * 2)) * 0.5, "yaw": 0.03 * s * a},
            "legL": (0.62 * s * a, 0, 0), "legR": (-0.62 * s * a, 0, 0),
            "armL": (-0.28 * s * a, 0, 0), "armR": (0.12 * s * a, 0, 0)}
    d.update(elbL=0.3 * a + 0.4 * max(0.0, -s) * a, elbR=0.5 * a, kneeL=(-1.0 * max(0.0, _c(u)) ** 2) * a, kneeR=(-1.0 * max(0.0, -_c(u)) ** 2) * a)
    return d


def _a_run(u, t, dur, a):
    s = _s(u)
    d = {"body": {"lean": 0.26 * a, "dz": 0.09 * a * (-_c(u * 2)) * 0.5, "roll": 0.03 * s * a, "yaw": 0.08 * s * a},
            "legL": (0.95 * s * a, 0, 0), "legR": (-0.95 * s * a, 0, 0),
            "armL": (-0.85 * s * a, 0, 0), "armR": (0.85 * s * a, 0, 0)}
    d.update(elbL=(1.0 - 0.4 * s) * a, elbR=(1.0 + 0.4 * s) * a, kneeL=(-1.5 * max(0.0, _c(u)) - 0.15) * a, kneeR=(-1.5 * max(0.0, -_c(u)) - 0.15) * a)
    return d


def _a_carry(u, t, dur, a):        # basket on the head (rest pose "carry"): walk with the arms held up
    s = _s(u)
    d = {"body": {"lean": 0.02 * a, "dz": 0.03 * a * (-_c(u * 2)) * 0.5, "roll": 0.03 * s * a},
            "legL": (0.42 * s * a, 0, 0), "legR": (-0.42 * s * a, 0, 0),
            "armL": (0.0, 0.04 * s * a, 0), "armR": (0.0, 0.04 * s * a, 0)}
    d.update(elbL=0.2 * a, elbR=0.2 * a, kneeL=(-0.7 * max(0.0, _c(u)) ** 2) * a, kneeR=(-0.7 * max(0.0, -_c(u)) ** 2) * a)
    return d


def _a_row(u, t, dur, a):           # seated rower (rest pose "row": arms forward): pull, lean back, return
    s = _s(u)
    d = {"body": {"lean": -0.3 * s * a - 0.04 * a},
            "armL": (-0.5 * s * a, 0, 0), "armR": (-0.5 * s * a, 0, 0)}
    d.update(elbL=(0.25 + 0.9 * max(0.0, s)) * a, elbR=(0.25 + 0.9 * max(0.0, s)) * a)
    return d


def _a_dig(u, t, dur, a):           # worker with a hoe (rest pose "dig"): lift and strike
    s = _s(u)
    k = max(0.0, s)
    d = {"body": {"lean": 0.14 * (k - 0.35) * a},
            "armL": (-0.9 * k * a + 0.2 * a, 0, 0), "armR": (-0.9 * k * a + 0.2 * a, 0, 0)}
    d.update(elbL=(0.3 + 0.7 * k) * a, elbR=(0.3 + 0.7 * k) * a)
    return d


def _a_climb(u, t, dur, a):         # on a ladder: alternate hands and feet
    s = _s(u)
    d = {"body": {"lean": 0.12 * a, "dz": 0.03 * a * _c(u * 2), "roll": 0.03 * s * a},
            "legL": (0.9 * max(0, s) * a, 0, 0), "legR": (0.9 * max(0, -s) * a, 0, 0),
            "armL": (2.45 * a + 0.35 * s * a, 0, 0), "armR": (2.45 * a - 0.35 * s * a, 0, 0)}
    d.update(elbL=(0.8 + 0.4 * s) * a, elbR=(0.8 - 0.4 * s) * a, kneeL=-1.0 * max(0.0, s) * a, kneeR=-1.0 * max(0.0, -s) * a)
    return d


def _a_wipe_brow(u, t, dur, a):     # kneeling attendant (rest "kneel_tend"): right hand dabs the forehead
    s = _s(u)
    d = {"armR": (0.1 * _s(u * 2) * a, 0.0, 0.07 * s * a), "body": {"lean": 0.02 * s * a}}
    d.update(elbR=(0.5 + 0.5 * _s(u * 2)) * a)
    return d


def _a_wave_banner(u, t, dur, a):   # standing with a pole: sway the arm and body
    s = _s(u)
    return {"body": {"roll": 0.05 * s * a, "lean": 0.02 * a},
            "armL": (-0.1 * a, 0, 0.2 * s * a), "armR": (0.18 * s * a, 0.0, 0.2 * s * a)}


def _a_argue(u, t, dur, a):         # an angry, gesturing figure: arms thrown out and back, body turns
    s, s2 = _s(u), _s(u * 1.7 + 0.3)
    d = {"body": {"yaw": 0.22 * s * a, "lean": 0.05 * max(0, s2) * a, "dz": 0.01 * a * s2},
            "armR": (0.9 * max(0, s) * a, -0.2 * a, 0.0), "armL": (0.7 * max(0, s2) * a, 0.3 * max(0, s2) * a, 0.0)}
    d.update(elbL=(0.3 + 0.5 * max(0, s2)) * a, elbR=(0.3 + 0.6 * max(0, s)) * a)
    return d


def _a_plead(u, t, dur, a):         # kneeling, hands raised together, rocking forward and back
    s = _s(u)
    d = {"body": {"lean": 0.06 * s * a},
            "armL": (0.25 * (s + 1) * 0.5 * a, 0, 0), "armR": (0.25 * (s + 1) * 0.5 * a, 0, 0)}
    d.update(elbL=(0.25 + 0.35 * (s + 1) * 0.5) * a, elbR=(0.25 + 0.35 * (s + 1) * 0.5) * a)
    return d


# one-shots: the pose over time, held after the move
def _a_raise_sword(u, t, dur, a):   # right arm (sword) swings up overhead and is held
    k = _smooth(t / 14.0)
    d = {"body": {"lean": -0.06 * k * a, "dz": 0.01 * k * a},
            "armR": (2.65 * k * a + 0.03 * _s(t / 30.0) * k, 0.1 * k * a, 0.0), "armL": (0.4 * k * a, 0.3 * k * a, 0.0)}
    d.update(elbR=0.25 * k * a)
    return d


def _a_bow_head(u, t, dur, a):      # head and shoulders drop clearly, hold, come back up (a = 1.4 for a deep bow)
    k = _smooth(t / 18.0) * _smooth((dur - t) / 18.0)
    return {"body": {"lean": 0.7 * k * a, "dz": -0.07 * k * a}, "armL": (0.25 * k * a, 0, 0), "armR": (0.25 * k * a, 0, 0),
            "elbL": 0.25 * k * a, "elbR": 0.25 * k * a, "kneeL": -0.12 * k * a, "kneeR": -0.12 * k * a}


def _a_point(u, t, dur, a):         # right arm points forward and is held
    k = _smooth(t / 10.0)
    return {"body": {"yaw": 0.05 * k * a}, "armR": (1.45 * k * a, 0.0, 0.1 * k * a)}


def _a_kneel_down(u, t, dur, a):    # (standing rig) sink into a crouch: legs fold forward, body drops
    k = _smooth(t / 18.0)
    return {"body": {"dz": -0.34 * k * a, "lean": 0.1 * k * a}, "legL": (-0.5 * k * a, 0, 0), "legR": (0.6 * k * a, 0, 0)}


ACTIONS = {
    "idle": (96, True, _a_idle, 0.0), "walk": (26, True, _a_walk, 1.5), "march": (22, True, _a_march, 1.5),
    "run": (15, True, _a_run, 3.3), "carry": (28, True, _a_carry, 1.3), "row": (40, True, _a_row, 0.0),
    "dig": (36, True, _a_dig, 0.0), "climb": (30, True, _a_climb, 0.0), "wipe_brow": (46, True, _a_wipe_brow, 0.0),
    "wave_banner": (60, True, _a_wave_banner, 0.0), "argue": (58, True, _a_argue, 0.0), "plead": (64, True, _a_plead, 0.0),
    "raise_sword": (1, False, _a_raise_sword, 0.0), "bow_head": (1, False, _a_bow_head, 0.0),
    "point": (1, False, _a_point, 0.0), "kneel_down": (1, False, _a_kneel_down, 0.0),
}


def _adopt(rig):
    """A plain (root, parts) walker from kit.make_walker: wrap it as a Rig with the standing rest pose."""
    if isinstance(rig, Rig):
        return rig
    root, parts = rig
    rest = {p: parts[p].matrix_basis.copy() for p in parts}
    return Rig(root, parts, "figure", rest, Vector((0, 0, 0.88)), "stand_as")


def animate_action(rig, action, f0, f1, speed=1.0, phase=0.0, amp=1.0, ease=8, keep_end=True):
    """Key `action` on a Rig (see ACTIONS: idle, walk, march, run, carry, row, dig, climb, wipe_brow, wave_banner, argue,
    plead, raise_sword, bow_head, point, kneel_down; horse rigs: gallop, trot, walk, idle) from frame f0 to f1.
    Looping actions repeat; speed multiplies the rate; phase (0..1) offsets the cycle so crowds do not move in step;
    amp scales the motion; ease = frames to blend in and out. One-shot actions hold their end pose (keep_end).
    Root travel is separate (animate_move / animate_walk_path)."""
    if action == "breathe" and hasattr(rig, "type") and not isinstance(rig, Rig):          # a sick-bed mesh from make_lachit_sick
        return animate_breathing(rig, f0, f1, period=84 / max(1e-3, speed), amp=amp, phase=phase)
    if getattr(rig, "kind", "figure") == "horse":
        return _animate_horse(rig, action, f0, f1, speed, phase, amp, ease)
    rig = _adopt(rig)
    period, loops, fn, _ = ACTIONS[action]
    period = period / max(1e-3, speed)
    step = max(2, int(round(period / 4))) if loops else 3
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "BEZIER"
    try:
        frames = list(range(int(f0), int(f1) + 1, step))
        if frames[-1] != int(f1):
            frames.append(int(f1))
        dur = f1 - f0
        for f in frames:
            t = f - f0
            env = 1.0 if not loops else _smooth(t / max(1, ease)) * _smooth((dur - t) / max(1, ease))
            u = (t / period + phase) % 1.0
            _set_pose(rig, f, fn(u, t, dur, amp * env))
        if not loops and not keep_end:                          # return to rest
            _set_pose(rig, f1 + 14, {})
    finally:
        prefs.keyframe_new_interpolation_type = old
    return rig


def animate_move(rig, points, f0, f1, ground=None, turn=8, face=True):
    """Move the rig's root along waypoints [(x, y) or (x, y, z), ...] at constant speed from f0 to f1, heading along each
    leg (turning over `turn` frames at the corners). ground(x, y) -> terrain height (default: the point's z, or 0)."""
    root = rig.root if hasattr(rig, "root") else rig
    pts = [Vector((p[0], p[1], p[2] if len(p) > 2 else 0.0)) for p in points]
    lens = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    total = sum(lens) or 1.0
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        t = float(f0)
        last_h = None
        for i, p in enumerate(pts):
            z = ground(p.x, p.y) if ground else p.z
            root.location = (p.x, p.y, z)
            root.keyframe_insert("location", frame=round(t))
            if i == len(pts) - 1 or not face:
                if i < len(pts) - 1:
                    t += lens[i] / total * (f1 - f0)
                continue
            d = pts[i + 1] - p
            h = math.atan2(d.y, d.x) - PI / 2
            if last_h is not None:
                h = last_h + ((h - last_h + PI) % (2 * PI) - PI)
                root.rotation_euler.z = last_h
                root.keyframe_insert("rotation_euler", frame=round(t))
                lf = lens[i] / total * (f1 - f0)
                root.rotation_euler.z = h
                root.keyframe_insert("rotation_euler", frame=round(t + min(turn, lf * 0.5)))
            else:
                root.rotation_euler.z = h
                root.keyframe_insert("rotation_euler", frame=round(t))
            last_h = h
            t += lens[i] / total * (f1 - f0)
            root.rotation_euler.z = h
            root.keyframe_insert("rotation_euler", frame=round(t))
    finally:
        prefs.keyframe_new_interpolation_type = old
    return rig


def animate_walk_path(rig, points, f0, f1, action="walk", ground=None, stride=None, phase=0.0, amp=1.0, turn=8):
    """Walk (or march / run / carry / gallop, trot) a Rig along `points` from f0 to f1: moves the root AND keys the limb
    action with its cycle rate matched to the ground speed so the feet do not skate."""
    pts = [Vector((p[0], p[1], 0.0)) for p in points]
    total = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
    animate_move(rig, points, f0, f1, ground=ground, turn=turn)
    if getattr(rig, "kind", "figure") == "horse":
        period, mps = {"gallop": (15, 5.5), "trot": (22, 3.0), "walk": (34, 1.6), "idle": (110, 1.0)}[action]
    else:
        period, _, _, mps = ACTIONS[action]
    mps = stride or mps or 1.5
    v = total / max(1.0, (f1 - f0) / kit.FPS)                      # metres per second
    speed = (v / mps) * period / kit.FPS
    animate_action(rig, action, f0, f1, speed=max(0.2, speed), phase=phase, amp=amp)
    return rig


# ---------------------------------------------------------------- horse rig
_HORSE_KNEE = {"FL": (0.0, 0.04, -0.57), "FR": (0.0, 0.04, -0.57), "HL": (0.0, -0.14, -0.53), "HR": (0.0, -0.14, -0.53)}   # knee relative to the leg pivot
_HORSE_PIV = {"FL": (0.19, 0.7, 1.12), "FR": (-0.19, 0.7, 1.12), "HL": (0.2, -0.7, 1.15), "HR": (-0.2, -0.7, 1.15)}


def make_horse_rig(name, collection, coat="horse_brown", seed=0, tack=True, blanket="saffron"):
    """Horse as a Rig: parts body (torso, neck, head, mane, tail, tack), FL / FR (forelegs), HL / HR (hind legs) pivoting at
    the shoulder / hip. Faces +Y, feet on the ground at rest, saddle at z = 1.68. Use animate_action(rig, 'gallop' | 'trot'
    | 'walk' | 'idle')."""
    rng = random.Random(seed)
    mbs = {p: MB(bevel=0.0) for p in ("body", "FL", "FR", "HL", "HR", "FL_lo", "FR_lo", "HL_lo", "HR_lo")}
    mb = mbs["body"]
    c = coat
    mb.ico(T(0, 0.0, 1.28) @ S(0.31, 0.95, 0.40), c, r=1.0, sub=2, jitter=0.03, rng=rng)
    mb.ico(T(0, 0.68, 1.32) @ S(0.29, 0.4, 0.44), c, r=1.0, sub=1)
    mb.ico(T(0, -0.68, 1.32) @ S(0.32, 0.4, 0.43), c, r=1.0, sub=1)
    mb.seg((0, 0.7, 1.35), (0.16, 1.44, 1.97), 0.22, 0.12, c, sides=6)
    mb.seg((0.16, 1.4, 1.99), (0.33, 1.88, 1.6), 0.13, 0.08, c, sides=6)
    mb.box(T(0.34, 1.92, 1.56) @ Rx(-0.7) @ S(0.15, 0.16, 0.14), c)
    for sx in (-1, 1):
        mb.cone(T(0.16 + sx * 0.07, 1.34, 2.13) @ Rx(-0.1), c, segments=4, r1=0.04, r2=0.01, depth=0.14)
        mb.box(T(0.26 + sx * 0.085, 1.58, 1.84) @ S(0.02, 0.03, 0.03), "black")
    for i in range(5):
        t = i / 4
        p = Vector((0.16 * t, 0.74 + 0.62 * t, 1.5 + 0.47 * t))
        mb.box(T(p.x, p.y - 0.06, p.z + 0.05) @ Rx(-0.5) @ S(0.05, 0.12, 0.2), "mane")
    for part, sx, front in (("FL", 1, True), ("FR", -1, True), ("HL", 1, False), ("HR", -1, False)):
        pv = Vector(_HORSE_PIV[part])
        m_ = mbs[part]
        x = sx * (0.19 if front else 0.2)
        if front:
            pts = [Vector((x, 0.7, 1.12)), Vector((x, 0.74, 0.55)), Vector((x, 0.72, 0.09))]
            r = [(0.11, 0.065), (0.06, 0.05)]
            hoof = Vector((x, 0.73, 0.04))
        else:
            pts = [Vector((x, -0.7, 1.15)), Vector((x, -0.84, 0.62)), Vector((x, -0.72, 0.09))]
            r = [(0.16, 0.075), (0.065, 0.05)]
            hoof = Vector((x, -0.72, 0.04))
        m_.seg(pts[0] - pv, pts[1] - pv, r[0][0], r[0][1], c, sides=6)
        lo = mbs[part + "_lo"]                                              # lower leg pivots at the knee / hock
        kn = pts[1]
        lo.seg(Vector((0, 0, 0)), pts[2] - kn, r[1][0], r[1][1], c, sides=6)
        lo.box(T(hoof - kn) @ S(0.11, 0.14, 0.09), "mane")
    mb.seg((0, -1.02, 1.42), (0, -1.28, 0.62), 0.07, 0.12, "mane", sides=5)
    if tack:
        mb.box(T(0, 0.0, 1.66) @ S(0.56, 0.7, 0.04), blanket)
        mb.box(T(0, 0.0, 1.655) @ S(0.58, 0.72, 0.02), "gold")
        mb.box(T(0, -0.12, 1.7) @ S(0.3, 0.38, 0.07), "boot")
        mb.seg((0.3, 1.74, 1.66), (0, 0.5, 1.72), 0.012, 0.012, "boot", sides=3)
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 0.5
    collection.objects.link(root)
    parts, rest = {}, {}
    parts["body"] = mbs["body"].obj(f"{name}_body", collection, parent=root)
    rest["body"] = Matrix.Identity(4)
    for p in ("FL", "FR", "HL", "HR"):
        ob = mbs[p].obj(f"{name}_{p}", collection, parent=root)
        ob.location = _HORSE_PIV[p]
        parts[p] = ob
        rest[p] = ob.matrix_basis.copy()
        lo = mbs[p + "_lo"].obj(f"{name}_{p}_lo", collection, parent=ob)
        lo.location = _HORSE_KNEE[p]
        parts[p + "_lo"] = lo
        rest[p + "_lo"] = lo.matrix_basis.copy()
    for ob in parts.values():
        ob.rotation_mode = "XYZ"
    root["rig_kind"] = "horse"
    return Rig(root, parts, "horse", rest, Vector((0, 0, 1.28)), None)


def make_mounted_rig(name, collection, rider="rajput", coat="horse_brown", seed=0, armed=True, blanket=None):
    """Horse + rider as a Rig for gallop / trot / walk (the rider is one static mesh parented to the horse's body, so it
    bobs with the horse). Same look as make_mounted. Parts: body, FL, FR, HL, HR, rider."""
    rng = random.Random(seed)
    rig = make_horse_rig(name, collection, coat=coat, seed=seed,
                         blanket=blanket or {"ram_singh": "gold", "mughal": "mughal_green"}.get(rider, "saffron"))
    mb = MB(bevel=0.0)
    off = T(0, -0.1, SADDLE_Z + 0.04 - 0.88)
    kit._draw_figure(lambda p: (mb, off @ RIDE[p] if isinstance(RIDE[p], Matrix) else RIDE[p]), rider, rng, armed=armed)
    r = mb.obj(name + "_rider", collection, parent=rig.parts["body"])
    rig.parts["rider"] = r
    return rig


def _animate_horse(rig, action, f0, f1, speed, phase, amp, ease):
    cfg = {"gallop": dict(period=15, leg=0.85, bob=0.09, pitch=0.07, rider=0.04),
           "trot": dict(period=22, leg=0.55, bob=0.04, pitch=0.025, rider=0.02),
           "walk": dict(period=34, leg=0.38, bob=0.02, pitch=0.015, rider=0.01),
           "idle": dict(period=110, leg=0.0, bob=0.004, pitch=0.01, rider=0.0)}[action]
    period = cfg["period"] / max(1e-3, speed)
    parts = rig.parts
    step = max(2, int(round(period / 4)))
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "BEZIER"
    try:
        frames = list(range(int(f0), int(f1) + 1, step))
        if frames[-1] != int(f1):
            frames.append(int(f1))
        dur = f1 - f0
        g = action == "gallop"
        # gallop: fore pair nearly together, hind pair nearly together, half a cycle apart; trot: diagonals
        ph = {"FL": 0.0, "FR": 0.08 if g else 0.5, "HL": 0.5 if g else 0.5, "HR": 0.58 if g else 0.0}
        for f in frames:
            t = f - f0
            env = _smooth(t / max(1, ease)) * _smooth((dur - t) / max(1, ease)) * amp
            u = (t / period + phase) % 1.0
            for p in ("FL", "FR", "HL", "HR"):
                a_ = cfg["leg"] * env * _s(u + ph[p])
                parts[p].rotation_euler = (a_ if p[0] == "F" else -a_ * 0.8, 0, 0)
                parts[p].location = _HORSE_PIV[p]
                parts[p].keyframe_insert("location", frame=f)
                parts[p].keyframe_insert("rotation_euler", frame=f)
                if p + "_lo" in parts:                                       # knee / hock folds as the leg comes forward
                    fold = -cfg["leg"] * 1.3 * env * max(0.0, _c(u + ph[p])) ** 1.5
                    lo = parts[p + "_lo"]
                    lo.rotation_euler = (fold, 0, 0)
                    lo.location = _HORSE_KNEE[p]
                    lo.keyframe_insert("rotation_euler", frame=f)
            b = parts["body"]
            b.location = (0, 0, cfg["bob"] * env * (-_c(u * 2)) * 0.5)
            b.rotation_euler = (-cfg["pitch"] * env * _s(u + 0.25), 0, 0)
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_euler", frame=f)
            if "rider" in parts and cfg["rider"]:
                r = parts["rider"]
                r.location = (0, 0, cfg["rider"] * env * _c(u * 2 + 0.25))
                r.keyframe_insert("location", frame=f)
    finally:
        prefs.keyframe_new_interpolation_type = old
    return rig


def make_walker_as(name, collection, kind, seed=0, armed=True):          # noqa: F811  (v2: returns a Rig)
    """kit.make_walker with the Saraighat kinds and the `armed` switch. Returns a Rig that unpacks as (root, parts) with parts
    body / legL / legR / armL / armR (arms are children of body, so they follow its bob and lean). animate_action works on it."""
    return make_actor(name, collection, kind, seed=seed, armed=armed, pose="stand_as", bends=False)


def animate_boat_rowing(boat, oars, f0, f1, period=40, phase=0.0, rock=0.2):
    """Row a boat made by make_ahom_boat / make_mughal_boat: the oars sweep in time (kit.animate_oars stroke) and each seated
    rower figure rocks forward and back with the stroke. `oars` is the list make_*_boat returns."""
    kit.animate_oars(oars, f0, f1, period=period, phase=int(phase * period))
    for ch in boat.children:
        if "_Man" in ch.name:
            base = ch.rotation_euler.x
            f = f0
            while f <= f1:
                for df, v in ((0.0, rock), (0.5, -rock * 0.6)):
                    ch.rotation_euler.x = base + v
                    ch.keyframe_insert("rotation_euler", index=0, frame=round(f + (df + phase) * period))
                f += period
            ch.rotation_euler.x = base
    return boat


def animate_flag(ob, f0, f1, amp=0.06, period=44, phase=0.0, seed=0):
    """Breeze on a banner / pennant / umbrella pole made by the kit (one mesh): the object sways about its base and its cloth
    'flutters' by a small scale pulse. Keys every quarter period. amp is the sway in radians (0.06 about 3 degrees)."""
    rng = random.Random(seed)
    b = ob.rotation_euler.copy()
    s0 = ob.scale.copy()
    f = f0
    k = 0
    while f <= f1:
        u = (f - f0) / period + phase
        ob.rotation_euler = (b.x + amp * 0.5 * math.sin(2 * PI * u * 1.3 + 1.0), b.y + amp * math.sin(2 * PI * u), b.z)
        ob.scale = (s0.x * (1.0 + 0.04 * math.sin(2 * PI * u * 2.1)), s0.y, s0.z)
        ob.keyframe_insert("rotation_euler", frame=f)
        ob.keyframe_insert("scale", frame=f)
        f += max(2, int(period / 4) + rng.randint(-1, 1))
        k += 1
    ob.rotation_euler, ob.scale = b, s0
    return ob


# ---------------------------------------------------------------- props held by a Rig
def give_prop(rig, prop="banner", hand="armR", colour="flag_red", h=3.2, lit=True):
    """Put something in a rig's hand (it moves with the arm). prop: 'banner' (pole with a plain flag, colour 'flag_red' /
    'flag_green'), 'spear' (pole with a steel head), 'torch' (lit torch), 'scroll' (rolled paper), 'staff'.
    Built at the arm's rest pose, so use it with a rig that stands (or kneels) in its rest pose; the pole stays upright at
    rest and tilts with the arm when the action swings it. Returns the prop object (child of the arm)."""
    rig = _adopt(rig)
    arm = rig.parts[hand]
    W = rig.rest["body"] @ rig.rest[hand]                       # arm rest matrix in root space
    beta = 0.22
    v = Vector((0, math.sin(beta), -math.cos(beta)))
    Hl = Vector((0, 0.02, -0.28)) + v * 0.34                    # hand centre in arm space (matches the figure's hand)
    Hw = W @ Hl                                                 # ... in root space
    Wi = W.inverted()
    mb = MB(bevel=0.0)

    def A(M):                                                   # root-space matrix -> arm space
        return Wi @ M
    up = Vector((0, 0, 1))
    if prop in ("banner", "spear", "staff"):
        base = Hw + Vector((0, 0.0, -0.8))
        top = Hw + Vector((0, 0.0, h - 0.8 if prop == "banner" else (1.4 if prop == "spear" else 0.9)))
        mb.seg(Wi @ base, Wi @ top, 0.03, 0.022, "post", sides=5)
        if prop == "spear":
            mb.cone(A(T(top + Vector((0, 0, 0.12)))), "steel", segments=4, r1=0.05, r2=0.0, depth=0.26)
        elif prop == "banner":
            for sgn in (1, -1):
                pts = [top + Vector((0, 0.0, 0.05)), top + Vector((0, 0.0, -0.85)), top + Vector((1.15 * 1, 0.0, -0.45))]
                pts = [Wi @ p for p in pts]
                mb.face([mb.bm.verts.new(p) for p in (pts if sgn > 0 else pts[::-1])], colour)
            mb.ico(A(T(top + Vector((0, 0, 0.06)))), "gold", r=0.06, sub=1)
    elif prop == "torch":
        base = Hw + Vector((0, 0, -0.35))
        top = Hw + Vector((0, 0, 0.5))
        mb.seg(Wi @ base, Wi @ top, 0.025, 0.03, "post", sides=5)
        mb.cone(A(T(top + Vector((0, 0, 0.05)))), "dark", segments=6, r1=0.05, r2=0.07, depth=0.12)
    elif prop == "scroll":
        mb.cone(A(T(Hw) @ Rx(0.4) @ Ry(PI / 2)), "mughal_white", segments=8, r1=0.04, r2=0.04, depth=0.34)
        mb.cone(A(T(Hw) @ Rx(0.4) @ Ry(PI / 2)), "ahom_red", segments=8, r1=0.045, r2=0.045, depth=0.04)
    ob = mb.obj(f"{rig.root.name}_{prop}", rig.root.users_collection[0], parent=arm)
    if prop == "torch" and lit:
        kit.mat_emit("torch_flame", _NEW_COLOURS["torch_flame"], strength=14.0)
        top = Hw + Vector((0, 0, 0.5))
        fl = MB()
        fl.ico(A(T(top + Vector((0, 0, 0.2))) @ S(0.55, 0.55, 1.0)), "torch_flame", r=0.09, sub=1)
        fl.cone(A(T(top + Vector((0, 0, 0.33)))), "torch_flame", segments=5, r1=0.05, r2=0.0, depth=0.16)
        fo = fl.obj(f"{rig.root.name}_flame", rig.root.users_collection[0], parent=arm)
        fo.visible_shadow = False
    return ob


def clone_rig(rig, name, collection=None):
    """Linked duplicate of a Rig (shares every mesh, props and the rider included, so hundreds cost almost nothing). The copy
    starts at the rest pose with no animation; place it with .root.location / rotation_euler and key it with animate_action.
    Returns a Rig with the same parts, rest matrices and hip."""
    rig = _adopt(rig)
    collection = collection or rig.root.users_collection[0]
    old_name = rig.root.name
    src_to_new = {}

    def dup(src, parent):
        nn = src.name.replace(old_name, name, 1) if old_name in src.name else f"{name}_{src.name}"
        ob = bpy.data.objects.new(nn, src.data)
        ob.rotation_mode = src.rotation_mode
        ob.matrix_basis = src.matrix_basis.copy()
        ob.hide_render = False
        ob.hide_viewport = False
        ob.visible_shadow = src.visible_shadow
        collection.objects.link(ob)
        ob.parent = parent
        src_to_new[src] = ob
        for ch in src.children:
            dup(ch, ob)
        return ob
    root = dup(rig.root, None)
    root.matrix_basis = Matrix.Identity(4)
    parts = {k: src_to_new[v] for k, v in rig.parts.items()}
    for k in ("rig_kind",):
        if k in rig.root:
            root[k] = rig.root[k]
    return Rig(root, parts, rig.kind, {k: m.copy() for k, m in rig.rest.items()}, rig.hip.copy() if rig.hip is not None else None,
               rig.pose)


def _a_offer(u, t, dur, a):         # both arms come forward, palms up (handing over the sword, S11); held
    k = _smooth(t / 16.0)
    return {"body": {"lean": 0.04 * k * a}, "armL": (1.2 * k * a, 0.06 * k * a, 0.0), "armR": (1.2 * k * a, -0.06 * k * a, 0.0)}


def _a_salute(u, t, dur, a):        # right hand to the brow, held
    k = _smooth(t / 12.0)
    return {"body": {"lean": 0.0}, "armR": (2.2 * k * a, -0.25 * k * a, 0.0)}


ACTIONS["offer"] = (1, False, _a_offer, 0.0)
ACTIONS["salute"] = (1, False, _a_salute, 0.0)




# ============================================================================ v2.4: hero sick bed (draped blanket, recline pose, breathing)
def _drape(mb, stations, m_main="shawl_sick", m_edge="shawl_sick_dk", rng=None, n=9, hem=2, shift=Vector((0, 0, 0))):
    """Faceted cloth draped over a body: `stations` = [(centre, normal, half_width, height, base)] along the body; each ring runs across
    the body (t = -1..1) rising to `height` above `base` along the normal and falling to `base` at the edges. The first `hem` rings are
    the folded-over hem (edge colour), the outer quarter of each side is a woven border stripe."""
    rng = rng or random.Random(1)
    rings = []
    for si, (C, N, w, h, base) in enumerate(stations):
        N = Vector(N).normalized()
        X = Vector((1, 0, 0))
        ring = []
        for k in range(n):
            t = -1.0 + 2.0 * k / (n - 1)
            prof = 1.0 - abs(t) ** 2.3
            fold = 0.014 * math.sin(si * 1.3 + t * 5.0) * (0.4 + prof) + rng.uniform(-0.004, 0.004)
            ring.append(Vector(C) + X * (w * t) + N * (base + h * prof + fold) - shift)
        rings.append(ring)
    bm = mb.bm
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    for si in range(len(vr) - 1):
        for k in range(n - 1):
            quad = [vr[si][k], vr[si][k + 1], vr[si + 1][k + 1], vr[si + 1][k]]
            edge = abs(-1.0 + 2.0 * (k + 0.5) / (n - 1)) > 0.62 or si < hem
            mm = m_edge if edge else m_main
            mb.face(quad, mm)
            mb.face([bm.verts.new(v.co) for v in quad[::-1]], mm)
    last = vr[-1]
    for k in range(n - 1):                                               # close the foot end
        tip = Vector(sum((v.co for v in last), Vector())) / n
        tip.z = min(v.co.z for v in last)
        tv = bm.verts.new(tip)
        mb.face([last[k], last[k + 1], tv], m_main)
        mb.face([bm.verts.new(last[k + 1].co), bm.verts.new(last[k].co), bm.verts.new(tv.co)], m_main)


# lying: (y in mat coordinates, top of the body + cloth, half width)
_BED_ST = [(-0.60, 0.43, 0.40), (-0.50, 0.44, 0.42), (-0.36, 0.435, 0.43), (-0.20, 0.46, 0.43), (-0.05, 0.50, 0.43),
           (0.10, 0.47, 0.34), (0.25, 0.375, 0.29), (0.40, 0.35, 0.27), (0.55, 0.32, 0.26), (0.70, 0.335, 0.36), (0.82, 0.23, 0.24)]


def _bed_blanket(m2, rng, y0=-0.60):
    sts = [(Vector((0.0, y, 0.03)), (0, 0, 1), w, H - 0.03, 0.0) for (y, H, w) in _BED_ST if y >= y0 - 1e-6]
    _drape(m2, sts, rng=rng)


def make_lachit_sick_hero(name, collection, **kw):
    """Hero sick Lachit (same as make_lachit_sick(..., hero=True, face='sick'))."""
    return make_lachit_sick(name, collection, hero=True, face=kw.pop("face", "sick"), **kw)


def _a_breathe(u, t, dur, a):       # figure rig lying / sitting still: slow chest rise
    s = _s(u)
    return {"body": {"dz": 0.006 * s * a, "lean": 0.01 * s * a}, "armL": (0.01 * s * a, 0, 0), "armR": (0.01 * s * a, 0, 0)}


ACTIONS["breathe"] = (84, True, _a_breathe, 0.0)


def animate_breathing(ob, f0, f1, period=84, amp=1.0, phase=0.0):
    """Slow breathing for a sick bed made by make_lachit_sick / make_lachit(sick=True): the blanket over his chest rises and falls
    (child '<name>_Shawl'; anything without one is scaled a little instead). Also used by animate_action(ob, 'breathe', f0, f1)."""
    tgt = None
    for ch in getattr(ob, "children", []):
        if ch.name.endswith("_Shawl"):
            tgt = ch
    tgt = tgt or ob
    base = tgt.scale.copy()
    f = f0
    half = max(2, int(period / 2))
    k = 0
    while f <= f1 + half:
        s_ = math.sin(2 * PI * ((f - f0) / period + phase))
        tgt.scale = (base.x * (1 + 0.012 * s_ * amp), base.y * (1 + 0.006 * s_ * amp), base.z * (1 + 0.05 * s_ * amp))
        tgt.keyframe_insert("scale", frame=f)
        f += max(3, int(period / 4))
    tgt.scale = base
    return ob


# ============================================================================ v2.3: gun effects (flash and smoke)
_NEW_COLOURS.update({"muzzle_flash": (1.0, 0.82, 0.35), "smoke_grey": (0.66, 0.65, 0.62), "smoke_dark": (0.36, 0.35, 0.34)})
register_palette()


def _soft(m, alpha):
    """Make a puff material semi-transparent (principled mixed with transparent), once."""
    if m is None or m.get("soft"):
        return m
    m.use_nodes = True
    nt = m.node_tree
    bsdf, out = nt.nodes.get("Principled BSDF"), nt.nodes.get("Material Output")
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    tr, mix = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    m["soft"] = True
    return m


def make_muzzle_flash(name, collection, scale=1.0, seed=0):
    """Emissive gun flash: a squashed bright core with spiky petals along +Y (the barrel direction), origin at the muzzle. Starts
    invisible (scale ~0); animate_muzzle_flash shows it. scale ~ 1 for a musket, 3-4 for a ship cannon."""
    rng = random.Random(seed)
    kit.mat_emit("muzzle_flash", _NEW_COLOURS["muzzle_flash"], strength=40.0)
    mb = MB(bevel=0.0)
    mb.ico(T(0, 0.12 * scale, 0) @ S(0.7, 1.2, 0.7), "muzzle_flash", r=0.18 * scale, sub=1)
    for i in range(7):                                          # petals fanning out of the muzzle
        a = i / 7 * 2 * PI + rng.uniform(-0.2, 0.2)
        d = Vector((math.cos(a) * 0.55, 1.0, math.sin(a) * 0.55)).normalized()
        q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mb.cone(T(d * 0.2 * scale) @ q, "muzzle_flash", segments=4, r1=0.07 * scale, r2=0.0, depth=rng.uniform(0.35, 0.6) * scale)
    ob = mb.obj(name, collection)
    ob.visible_shadow = False
    ob.scale = (0.001, 0.001, 0.001)
    return ob


def animate_muzzle_flash(flash, frames, dur=4, size=1.0):
    """Flash at each frame in `frames` (a frame or a list): it jumps to full size in 1 frame and shrinks away over `dur` frames
    (3-5 looks right at 24 fps). Place / parent the flash at the muzzle first."""
    for f in ([frames] if isinstance(frames, int) else frames):
        for ff, sc in ((f - 1, 0.001), (f, size), (f + max(2, dur // 2), size * 0.55), (f + dur, 0.001)):
            flash.scale = (sc, sc * (1.0 if ff != f else 1.15), sc)
            flash.keyframe_insert("scale", frame=ff)
    return flash


def make_smoke_puff(name, collection, seed=0, dark=False):
    """One soft, semi-transparent smoke puff (a rounded lumpy blob, unit radius, casts no shadow). animate_smoke_burst makes a whole cloud."""
    rng = random.Random(seed)
    m = "smoke_dark" if dark else "smoke_grey"
    mb = MB(bevel=0.0)
    mb.ico(T(0, 0, 0), m, r=1.0, sub=2, jitter=0.12, rng=rng)
    ob = mb.obj(name, collection)
    for pl in ob.data.polygons:
        pl.use_smooth = True
    _soft(ob.data.materials[0], 0.5)
    ob.visible_shadow = False
    return ob


def animate_smoke_burst(collection, origin, direction=(0, 1, 0), f0=1, n=12, size=1.0, life=70, spread=0.5, speed=1.0,
                        drift=(0.0, 0.0, 0.01), dark=False, seed=0):
    """A puff of gun smoke from `origin` along `direction`: n linked puffs burst out fast, balloon, slow down, drift with `drift`
    (metres per frame: wind + rise) and shrink away over `life` frames. size ~ 1 for a musket, 3-5 for a ship cannon. Returns the puffs."""
    rng = random.Random(seed)
    nm = "LibSmokePuff_dark" if dark else "LibSmokePuff"
    src = bpy.data.objects.get(nm)
    if src is None:
        src = make_smoke_puff(nm, collection, seed=3, dark=dark)
        hide_source(src)
    d = Vector(direction).normalized()
    out = []
    for i in range(n):
        ob = instance(src, f"Smoke_{f0}_{i}", collection, (0, 0, -500))
        ob.hide_render = False
        ob.hide_viewport = False
        ob.visible_shadow = False
        ob.rotation_euler = (0, 0, rng.uniform(0, 6.28))
        v = (d + Vector((rng.uniform(-spread, spread), rng.uniform(-spread, spread), rng.uniform(-spread, spread) * 0.6))).normalized()
        sp = rng.uniform(0.4, 1.0) * speed * size
        sz = rng.uniform(0.5, 1.0) * size
        lf = int(life * rng.uniform(0.7, 1.2))
        t0 = f0 + int(rng.uniform(0, 4))
        base = Vector(origin)
        for t, sc in ((0, 0.05), (5, sz * 0.7), (int(lf * 0.4), sz * 1.5), (lf, sz * 0.4), (lf + 1, 0.001)):
            ob.location = base + v * sp * (1 - math.exp(-t / 9.0)) * 4.0 + Vector(drift) * t * (1.0 + 0.5 * size)
            ob.scale = (sc, sc, sc * 0.8)
            ob.keyframe_insert("location", frame=t0 + t)
            ob.keyframe_insert("scale", frame=t0 + t)
        out.append(ob)
    return out


def fire_gun(collection, muzzle, direction=(0, 1, 0), frame=1, size=1.0, smoke=True, seed=0):
    """Flash and smoke in one call: `muzzle` = world position of the muzzle, `direction` = where it points, `frame` = the shot.
    Returns (flash, puffs)."""
    fl = make_muzzle_flash(f"Flash_{frame}", collection, scale=size, seed=seed)
    fl.location = muzzle
    fl.rotation_euler = Vector(direction).normalized().to_track_quat("Y", "Z").to_euler()
    animate_muzzle_flash(fl, frame, dur=4, size=1.0)
    puffs = animate_smoke_burst(collection, muzzle, direction, f0=frame, n=int(8 + 4 * size), size=size, seed=seed) if smoke else []
    return fl, puffs
