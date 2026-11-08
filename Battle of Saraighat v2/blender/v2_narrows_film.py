"""v2 river narrows: beats S01, S02, S05, S17 as one timeline of CUTS (one camera per shot, markers bound to cameras).

Headless:
  bash bl.sh -b -P v2_narrows_film.py                                  build, save v2_narrows.blend + renders/timing_v2_narrows.json
  bash bl.sh -b -P v2_narrows_film.py -- stills 30,200 [res=960x540 samples=16]    preview stills -> renders/stills/narrows_fNNNN.jpg

Beat = 0.8 s lead + narration + 0.6 s tail (10 s minimum), 24 fps.  Shot cuts sit on the sentence breaks of each wav
(RMS silences, as in hook_film.py).
"""
import json
import math
import os
import random
import sys
import time
import wave

import numpy as np

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy                                                    # noqa: E402
from mathutils import Vector                                  # noqa: E402

import v2_narrows_world as W                                  # noqa: E402
import saraighat_kit as sk                                    # noqa: E402
import saraighat_look as look                                 # noqa: E402
import colachel_kit as kit                                    # noqa: E402

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
BEATS = ["S01", "S02", "S05", "S17"]
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")
TAU = math.tau
KB = W.KB
river_cy, river_w = W.river_cy, W.river_w


# ================================================================== audio timing
def wav_seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def pauses(path, min_len=0.25):
    with wave.open(path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    hop = int(sr * 0.01)
    m = (len(x) // hop) * hop
    rms = np.sqrt((x[:m].reshape(-1, hop) ** 2).mean(1))
    sil = rms < 0.03 * rms.max()
    out, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            if (j - i) * 0.01 >= min_len and i > 0 and j < len(sil):
                out.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return out


def timed_clips():
    out, f0 = [], 1
    for beat in BEATS:
        wav = os.path.join(AUDIO, f"{beat}.wav")
        secs = wav_seconds(wav)
        n = max(MIN_CLIP, math.ceil((LEAD + secs + TAIL) * FPS))
        out.append(dict(beat=beat, f0=f0, f1=f0 + n - 1, wav=wav, secs=secs, n=n))
        f0 += n
    return out


def sentence_cuts(clip, k):
    """The k longest internal pauses (mid-points, seconds from the beat start, lead included) = sentence breaks."""
    p = pauses(clip["wav"], 0.4)
    best = sorted(sorted(p, key=lambda q: q[0] - q[1])[:k])
    return [LEAD + (a + b) / 2 for a, b in best]


def derive_times(clips):
    """Shot cut times (seconds from each beat's start) and a few story times."""
    C = {c["beat"]: c for c in clips}
    T = {}
    s1 = sentence_cuts(C["S01"], 2)
    if len(s1) < 2:
        s1 = [LEAD + C["S01"]["secs"] * 0.37, LEAD + C["S01"]["secs"] * 0.72]
    T["S01"] = s1                                          # cut to G2, cut to H
    s2 = sentence_cuts(C["S02"], 1)
    T["S02"] = s2 if s2 else [LEAD + C["S02"]["secs"] * 0.4]
    p5 = pauses(C["S05"]["wav"], 0.4)
    big = sorted(sorted(p5, key=lambda q: q[0] - q[1])[:4])
    if len(big) >= 4:                                      # sentence breaks: after s1, s2, s3
        T["S05"] = [LEAD + (big[0][0] + big[0][1]) / 2, LEAD + (big[1][0] + big[1][1]) / 2]
        T["S05_defeat"] = LEAD + big[3][1] - 0.4
    else:
        T["S05"] = [LEAD + 7.4, LEAD + 12.5]
        T["S05_defeat"] = LEAD + 17.5
    T["S05"] = [T["S05"][0], max(T["S05"][0] + 4.0, T["S05"][1])]
    p17 = pauses(C["S17"]["wav"], 0.4)
    big = sorted(sorted(p17, key=lambda q: q[0] - q[1])[:4])
    if len(big) >= 3:
        T["S17"] = [LEAD + (big[1][0] + big[1][1]) / 2 - 0.4, LEAD + 11.3, LEAD + 15.4]
    else:
        T["S17"] = [8.0, 11.6, 16.2]
    return T


# ================================================================== small animation helpers
def keyed(ob, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert("location", frame=frame)
    if rot is not None:
        ob.rotation_euler = rot
        ob.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        ob.scale = scale
        ob.keyframe_insert("scale", frame=frame)


def row_oars(oars, start, end, period=40, rng=None, swing=0.45, lift=0.16, calm=1.0, boat=None, rock=0.0):
    rng = rng or random.Random(1)
    ph = rng.randint(0, period - 1)
    if boat is not None and rock > 0:
        for ch in boat.children:
            if "_Man" in ch.name:
                base = ch.rotation_euler.x
                f = start - ph
                while f <= end + period:
                    for df, vv in ((0.0, rock), (0.5, -rock * 0.6)):
                        ff = round(f + df * period)
                        if start - 1 <= ff <= end + 1:
                            ch.rotation_euler.x = base + vv
                            ch.keyframe_insert("rotation_euler", index=0, frame=ff)
                    f += period
                ch.rotation_euler.x = base
    pattern = ((0.0, lift, swing), (0.45, lift, -swing * 0.9), (0.6, -lift * 0.9, -swing * 0.9), (0.95, -lift * 0.9, swing * 0.95))
    for ob, sx in oars:
        b = ob.rotation_euler.copy()
        f = start - ph
        while f <= end + period:
            for df, dl, sw in pattern:
                ff = round(f + df * period)
                if ff < start - 1 or ff > end + 1:
                    continue
                ob.rotation_euler = (b.x, b.y + dl * calm, b.z + sx * sw * calm)
                ob.keyframe_insert("rotation_euler", frame=ff)
            f += period
        ob.rotation_euler = b


def clone_tree(src, tag, coll):
    amap = {}

    def rec(ob, parent):
        n = bpy.data.objects.new(f"{tag}_{ob.name}", ob.data)
        n.location = ob.location.copy()
        n.rotation_euler = ob.rotation_euler.copy()
        n.scale = ob.scale.copy()
        coll.objects.link(n)
        n.parent = parent
        if parent is not None:
            n.matrix_parent_inverse = ob.matrix_parent_inverse.copy()
        amap[ob] = n
        for ch in ob.children:
            rec(ch, n)
        return n
    return rec(src, None), amap


def hide_tree(root):
    for ob in [root] + list(root.children_recursive):
        ob.hide_render = True
        ob.hide_viewport = True
    root.location = (0, 0, -500)


PARK = (9000.0, 0.0, -400.0)


# ================================================================== the boat pool
class Boat:
    def __init__(self, root, oars, kind, name):
        self.root, self.oars, self.kind, self.name = root, oars, kind, name
        self.path = {}                 # beat -> callable(t seconds in beat) -> (x, y, heading)   (absent = parked)
        self.period = {}               # beat -> (period, swing, lift)
        self.ph = random.Random(hash(name) & 0xffff).uniform(0, 6)

    def pos(self, beat, t):
        return self.path[beat](t)


WAKE = []


def build_pool(coll, c_lib, rng, n_ahom=18, n_mughal=24):
    WAKE[:] = [make_wake(c_lib)]
    a_src = [sk.make_ahom_boat(f"AhomSrc{i}", c_lib, length=9.0, seed=i) for i in (1, 2, 3)]
    m_src = [sk.make_mughal_boat(f"MughalSrc{i}", c_lib, length=32.0, guns=16, seed=i) for i in (1, 2, 3)]
    for b, _ in a_src + m_src:
        hide_tree(b)
    row_src = [kit.make_figure(f"LibRower{i}", c_lib, "ahom", seed=40 + i, pose="row", armed=False) for i in range(3)]
    for r_ in row_src:
        kit.hide_source(r_)
    ahom, mughal = [], []
    for i in range(n_ahom):
        s_boat, s_oars = a_src[i % 3]
        root, amap = clone_tree(s_boat, f"Ah{i}", coll)
        root.scale = (W.KA, W.KA, W.KA)
        root.location = PARK
        for k_, ch in enumerate(root.children):
            if "_Man" in ch.name:
                ch.data = row_src[k_ % 3].data                        # white-turbaned Ahom rowers (faces read, white cotton)
        ahom.append(Boat(root, [(amap[o], sx) for o, sx in s_oars], "ahom", f"Ah{i}"))
        wk = bpy.data.objects.new(f"Ah{i}_Wake", WAKE[0].data)
        wk.location = (0, 0, 0)
        coll.objects.link(wk)
        wk.parent = root
        ahom[-1].wake = wk
    for i in range(n_mughal):
        s_boat, s_oars = m_src[i % 3]
        root, amap = clone_tree(s_boat, f"Mu{i}", coll)
        root.scale = (KB, KB, KB)
        root.location = PARK
        mughal.append(Boat(root, [(amap[o], sx) for o, sx in s_oars], "mughal", f"Mu{i}"))
    return ahom, mughal


def make_wake(coll):
    """A white V of foam trailing a rowing Ahom boat (kit metres, bow +Y at the origin of the hull): flat, alpha-blended."""
    m = bpy.data.materials.get("wake_white")
    if m is None:
        m = bpy.data.materials.new("wake_white")
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*kit.srgb_to_linear((0.95, 0.96, 0.95)), 1)
        b.inputs["Roughness"].default_value = 1.0
        b.inputs["Alpha"].default_value = 0.28
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    mb = kit.MB()
    bm = mb.bm
    for sx in (-1, 1):
        pts = [(sx * 0.5, 4.2), (sx * 0.9, 4.0), (sx * 3.2, -8.0), (sx * 2.5, -8.0)]
        vs = [bm.verts.new((px, py, 0.06)) for px, py in pts]
        mb.face(vs if sx > 0 else vs[::-1], "wake_white")
    for k in range(3):                                           # a few foam flecks astern
        mb.face([bm.verts.new((px, py, 0.07)) for px, py in ((-0.9, -3.0 - 2.5 * k), (0.9, -3.0 - 2.5 * k), (0.6, -4.2 - 2.5 * k), (-0.6, -4.2 - 2.5 * k))], "wake_white")
    ob = mb.obj("LibWake", coll)
    ob.visible_shadow = False
    kit.hide_source(ob)
    return ob


def key_boat(b, beat, f0, f1, rng, bob=0.35, roll=0.025, step=8):
    """Keys the boat along its path for this beat (or parks it)."""
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    try:
        fn = b.path.get(beat)
        if fn is None:
            keyed(b.root, f0, loc=PARK, rot=(0, 0, 0))
            keyed(b.root, f1, loc=PARK, rot=(0, 0, 0))
            return
        frames = list(range(f0, f1 + 1, step))
        if frames[-1] != f1:
            frames.append(f1)
        for f in frames:
            t = (f - f0) / FPS
            x, y, h = fn(t)
            tt = f / FPS
            zz = bob * math.sin(tt * 1.3 + b.ph) * 0.5
            pitch = roll * 0.6 * math.sin(tt * 0.9 + b.ph + 1.0)
            rl = roll * math.sin(tt * 1.1 + b.ph)
            keyed(b.root, f, loc=(x, y, zz), rot=(pitch, rl, h - math.pi / 2))
        wk = getattr(b, "wake", None)
        if wk is not None:
            sc_ = {"S01": 1.0, "S02": 0.0, "S05": 0.6, "S17": 1.0}.get(beat, 1.0)
            wk.scale = (sc_, sc_, sc_)
            wk.keyframe_insert("scale", frame=f0)
            wk.keyframe_insert("scale", frame=f1)
        if beat in b.period:
            per, swing, lift = b.period[beat]
            row_oars(b.oars, f0, f1, period=per, rng=random.Random(rng.randint(0, 10 ** 6)), swing=swing, lift=lift,
                     boat=b.root if b.kind == "ahom" else None, rock=0.16)
    finally:
        prefs.keyframe_new_interpolation_type = old


def linear_path(x0, y0, speed, heading=0.0):
    """Straight line path at constant speed (heading rad, 0 = east)."""
    def fn(t):
        return (x0 + speed * math.cos(heading) * t, y0 + speed * math.sin(heading) * t, heading)
    return fn


def river_path(x0, lane, speed, jit=0.0):
    """Follow the river centreline at `lane` m from it, heading along the river."""
    def fn(t):
        x = x0 + speed * t
        cy = river_cy(x)
        slope = (river_cy(x + 20) - river_cy(x - 20)) / 40.0
        return (x, cy + lane, math.atan(slope) + jit)
    return fn


def turn_path(xc, yc, tc, speed=9.0, om=0.5, t_end=30.0, side=1):
    """Boat that U-turns from heading west (pi) to east (0) through north, mid-turn (heading pi/2) at tc."""
    dt = 1.0 / FPS * 4

    def heading(t):
        return max(0.0, min(math.pi, math.pi / 2 - om * (t - tc)))
    pts = {tc: (xc, yc)}
    x, y, t = xc, yc, tc
    while t < t_end:
        h = heading(t)
        x += speed * math.cos(h) * dt
        y += speed * math.sin(h) * dt
        t += dt
        pts[round(t, 4)] = (x, y)
    x, y, t = xc, yc, tc
    while t > -dt:
        h = heading(t)
        x -= speed * math.cos(h) * dt
        y -= speed * math.sin(h) * dt
        t -= dt
        pts[round(t, 4)] = (x, y)
    ks = sorted(pts)

    def fn(t):
        t = max(ks[0], min(ks[-1], t))
        lo = 0
        hi = len(ks) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if ks[mid] <= t:
                lo = mid
            else:
                hi = mid
        u = (t - ks[lo]) / max(1e-6, ks[hi] - ks[lo])
        a, b = pts[ks[lo]], pts[ks[hi]]
        return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, heading(t))
    return fn


# ================================================================== layouts per beat
def layout(ahom, mughal, T, rng, clips):
    """Assigns every boat a path per beat.  t = seconds from the beat's start."""
    C = {c["beat"]: c for c in clips}
    lanes = [-72.0, 0.0, 72.0]

    # ---- S01: Ahom flotilla turning under the hill and rowing away east; Mughal fleet far west, coming
    t2, t3 = T["S01"]
    for i, b in enumerate(ahom[:10]):
        u = i / 9.0
        xc = -15.0 + 110.0 * u + rng.uniform(-8, 8)
        yc = river_cy(xc) - river_w(xc) + 22.0 + 66.0 * ((i * 7) % 10) / 10.0 + rng.uniform(-4, 4)
        tc = t2 + 0.9 + 0.5 * i
        b.path["S01"] = turn_path(xc, yc, tc, speed=8.0, om=0.55, t_end=C["S01"]["secs"] + 3)
        b.period["S01"] = (rng.randint(30, 36), 0.45, 0.16)
    k = 0
    for c in range(9):
        for l in range(3):
            if k >= 24:
                break
            if c == 0 and l != 1:
                continue                                       # leading column: one boat only
            x0 = -280.0 - 135.0 * c - 55.0 * (l % 2) + rng.uniform(-25, 25)
            m = mughal[k]
            m.path["S01"] = river_path(x0, lanes[l] + rng.uniform(-8, 8), 8.0, rng.uniform(-0.06, 0.06))
            m.period["S01"] = (rng.randint(54, 66), 0.22, 0.07)
            k += 1
    # ---- S02: seven Ahom boats at the south bank, a bigger fleet filling the river
    plan = [(-110.0, 0), (-86.0, 1), (-62.0, 0), (-38.0, 1), (-14.0, 0), (10.0, 1), (34.0, 0)]
    for i, (x, rank) in enumerate(plan):
        b = ahom[i]
        y = river_cy(x) - river_w(x) + 15.0 + rank * 13.0
        hd = math.radians(78.0 + 8.0 * math.sin(i * 1.9))
        b.path["S02"] = linear_path(x, y, 0.35, hd)
        b.period["S02"] = (rng.randint(70, 90), 0.18, 0.05)
    k = 0
    for c in range(8):
        for l in range(3):
            if k >= 24:
                break
            x0 = -260.0 - 125.0 * c - 50.0 * (l % 2) + rng.uniform(-22, 22)
            m = mughal[k]
            m.path["S02"] = river_path(x0, lanes[l] + rng.uniform(-8, 8), 6.0, rng.uniform(-0.06, 0.06))
            m.period["S02"] = (rng.randint(54, 66), 0.22, 0.07)
            k += 1
    # ---- S05: a quiet river with life: Ahom patrol boats along both banks, two mid-river
    for i in range(3):
        b = ahom[i]
        x0 = 400.0 - 75.0 * i
        b.path["S05"] = linear_path(x0, river_cy(x0) - river_w(x0) + 34.0 + 12.0 * i, 5.5, math.pi + 0.03)
        b.period["S05"] = (40, 0.3, 0.1)
    for i in range(3):
        b = ahom[3 + i]
        x0 = -140.0 + 85.0 * i
        b.path["S05"] = linear_path(x0, river_cy(x0) + river_w(x0) - 36.0 - 12.0 * i, 5.0, -0.03)
        b.period["S05"] = (40, 0.3, 0.1)
    for i in range(5):
        b = ahom[6 + i]
        x0 = 360.0 - 95.0 * i
        b.path["S05"] = linear_path(x0, river_cy(x0) + 36.0 - 30.0 * (i % 3), 5.0, math.pi + 0.02)
        b.period["S05"] = (40, 0.3, 0.1)
    # ---- S17: Mughals up the south half, small fast Ahom boats on the north half
    sp_m, sp_a = 7.0, 13.0
    for c in range(3):
        for l in range(2):
            m = mughal[c * 2 + l]
            x0 = 90.0 - 150.0 * c - 50.0 * l + rng.uniform(-10, 10)
            m.path["S17"] = river_path(x0, (-70.0 if l == 0 else -2.0) + rng.uniform(-6, 6), sp_m, rng.uniform(-0.03, 0.03))
            m.period["S17"] = (rng.randint(54, 62), 0.22, 0.07)
    for c in range(3):                                          # a second rank far behind
        m = mughal[6 + c]
        x0 = -520.0 - 130.0 * c
        m.path["S17"] = river_path(x0, -50.0 + 50.0 * (c % 2), sp_m)
        m.period["S17"] = (60, 0.22, 0.07)
    for i, b in enumerate(ahom[:14]):
        x0 = 60.0 - 36.0 * (i // 2) + rng.uniform(-6, 6)
        lane = 62.0 + 26.0 * (i % 2) + rng.uniform(-5, 5)
        b.path["S17"] = river_path(x0, lane, sp_a, rng.uniform(-0.04, 0.04))
        b.period["S17"] = (rng.randint(24, 28), 0.5, 0.18)


# ================================================================== the shelter on Itakhuli
def build_shelter(coll, rng, end):
    root = bpy.data.objects.new("ShelterRoot", None)
    root.empty_display_size = 1.0
    coll.objects.link(root)
    root.matrix_world = W.shelter_root_matrix()

    def child(ob, loc, rot=0.0):
        ob.parent = root
        ob.location = loc
        ob.rotation_euler = (0, 0, rot)
        return ob
    shelter = child(sk.make_thatch_shelter("Shelter", coll, w=5.6, d=4.6, h=2.7, mat_floor=False, pot=False), (0, 0, 0))
    for nm, rgb in (("soil", (0.62, 0.48, 0.30)), ("thatch_gold", (0.78, 0.62, 0.32)), ("thatch_gold2", (0.66, 0.52, 0.28))):
        m = bpy.data.materials.get(nm)
        if m:
            bs = m.node_tree.nodes.get("Principled BSDF")
            bs.inputs["Base Color"].default_value = (*kit.srgb_to_linear(rgb), 1)
    # Lachit lies on his back on the mat (kit v1 lying version), pale, shawl over him, sword beside him
    lachit = child(sk.make_lachit_sick("LachitSick", coll, pose="lie", hero=True, face="sick"), (0.1, 0.1, 0.12), -math.pi / 2)
    try:
        sk.animate_breathing(lachit, 1, end)
    except Exception as e_:
        print("breathing skipped", e_)
    r1 = sk.make_actor("Attendant1", coll, "ahom", seed=7, armed=False, pose="kneel_tend", hero=True, face="calm")
    att1 = child(r1.root, (-1.03, 0.80, 0.12), math.pi)
    sk.animate_action(r1, "wipe_brow", 1, end)
    r2 = sk.make_actor("Attendant2", coll, "ahom", seed=8, armed=False, pose="sit_bowl", hero=True, face="calm")
    att2 = child(r2.root, (-0.05, 1.3, 0.12), math.pi)
    sk.animate_action(r2, "idle", 1, end, amp=0.6)
    pot = child(sk.make_clay_pot("ClayPot", coll, scale=1.0), (0.75, 1.55, 0.12))
    # two bamboo rail posts at the hill edge in front of the shelter (they frame Lachit's point of view)
    pm = kit.MB()
    for sx in (-1, 1):
        pm.seg((0, 0, -2.2), (0, 0, 2.3), 0.15, 0.13, "bamboo", sides=6)
        for z in (-1.2, 0.0, 1.2, 2.2):
            pm.cone(kit.T(0, 0, z), "bamboo_dk", segments=6, r1=0.19, r2=0.19, depth=0.07)
        child(pm.obj(f"RailPost{sx}", coll), (sx * 1.2, 4.2, 0.0))
        pm = kit.MB()
    return root, dict(shelter=shelter, lachit=lachit, att1=att1, att2=att2, pot=pot)


def lip_plants(coll, lib, rng, p0, dirq):
    """Banana, bush and rock clutter at the lip, off the sight line, as foreground for the G2 over-the-shoulder shot."""
    right = Vector((dirq.y, -dirq.x, 0))
    n = 0
    for dist, side, kind in ((4.4, -2.9, "bush"), (3.6, -4.2, "bush"), (5.6, 4.2, "bush"), (4.0, 3.4, "bush")):
        pos = p0 + dirq * dist + right * side
        z = W.height(pos.x, pos.y)
        src = lib.banana if kind == "banana" else lib.bush
        sc = 0.5 if kind == "banana" else 0.2
        kit.instance(src[n % len(src)], f"LipPlant{n}", coll, (pos.x, pos.y, z - 0.1), rot_z=rng.uniform(0, TAU), scale=sc)
        n += 1


def shelter_garden(coll, lib, rng):
    """A few bamboo clumps, areca and banana round the back and flanks of the shelter; the river side stays open."""
    n = 0
    spots = [(-5.5, -3.0, "bamboo"), (-6.5, 1.5, "bamboo"), (-3.5, -5.5, "bamboo"), (5.5, -3.5, "bamboo"),
             (6.8, 1.0, "areca"), (-7.5, 4.0, "banana"), (4.0, -6.2, "banana"), (7.5, -1.5, "banana"),
             (0.5, -6.8, "areca"), (-1.8, -7.2, "banana")]
    for x, y, kind in spots:
        w = W.L(x * 1.0, y * 1.0, 0.0)
        z = W.height(w.x, w.y)
        src = {"bamboo": lib.bamboo, "areca": lib.areca, "banana": lib.banana}[kind]
        sc = {"bamboo": 0.30, "areca": 0.32, "banana": 0.55}[kind]
        kit.instance(src[n % len(src)], f"Garden{n}", coll, (w.x, w.y, z - 0.2), rot_z=rng.uniform(0, TAU), scale=sc)
        n += 1


# ================================================================== smoke
def make_banner(name, coll, w=6.5, h=4.0, pole=14.0, seed=1):
    mb = kit.MB()
    mb.seg((0, 0, 0), (0, 0, pole), 0.14, 0.1, "hull_mu_dk", sides=5)
    mb.ico(kit.T(0, 0, pole + 0.15), "gold", r=0.2, sub=1)
    sk._flag(mb, (0.0, 0.0, pole - 0.1), w, h, "flag_green", style="rect", rng=random.Random(seed), wave=0.1)
    mb.box(kit.T(w * 0.5, 0.0, pole - h * 0.5 - 0.1) @ kit.S(w * 0.5, 0.06, 0.25), "gold")
    return mb.obj(name, coll)


def add_banners(mughal, coll):
    b1 = make_banner("LibBannerA", coll)
    kit.hide_source(b1)
    for i, m in enumerate(mughal):
        for k, (loc, rz) in enumerate((((0.0, -14.8, 4.4), 0.0), ((0.0, 3.5, 3.4), -math.pi / 2))):
            ob = bpy.data.objects.new(f"{m.name}_Banner{k}", b1.data)
            ob.location = loc
            ob.rotation_euler = (0, 0, rz)
            ob.scale = (1.0, 1.0, 1.0) if k == 0 else (0.85, 0.85, 0.85)
            coll.objects.link(ob)
            ob.parent = m.root


def smoke_sources(coll):
    """Soft, irregular, semi-transparent smoke puffs: clusters of flattened faceted blobs in a warm grey, alpha-blended."""
    m = bpy.data.materials.get("smoke_soft")
    if m is None:
        m = bpy.data.materials.new("smoke_soft")
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*kit.srgb_to_linear((0.86, 0.83, 0.78)), 1)
        b.inputs["Roughness"].default_value = 1.0
        b.inputs["Alpha"].default_value = 0.36
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
        m.use_backface_culling = True
    src = []
    for i in range(5):
        rng = random.Random(30 + i)
        mb = kit.MB()
        for k in range(rng.randint(4, 6)):
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.8))) * 0.55
            r = rng.uniform(0.45, 0.8)
            mb.ico(kit.T(d) @ kit.S(rng.uniform(0.85, 1.25), rng.uniform(0.85, 1.25), rng.uniform(0.65, 1.0)) @ kit.Rz(rng.uniform(0, 3)),
                   "smoke_soft", r=r, sub=1, jitter=0.22, rng=rng)
        ob = mb.obj(f"LibPuff{i}", coll)
        for pg in ob.data.polygons:
            pg.use_smooth = True
        ob.visible_shadow = False
        kit.hide_source(ob)
        src.append(ob)
    fm = kit.mat_emit("flash_orange", (1.0, 0.55, 0.12), 14.0)
    mb = kit.MB()
    mb.ico(kit.S(0.9, 1.7, 0.9), "flash_orange", r=0.55, sub=1, jitter=0.2, rng=random.Random(9))
    fo = mb.obj("LibFlash", coll)
    fo.visible_shadow = False
    kit.hide_source(fo)
    FLASH[:] = [fo]
    return src


def cooking_smoke(coll, puffs, rng, counter, centres, end):
    """Slow columns of cooking smoke over each hamlet, for the whole timeline."""
    for cx, cy in centres:
        gz = W.height(cx, cy)
        f = rng.randint(1, 40)
        while f < end - 20:
            ob = kit.instance(puffs[counter[0] % len(puffs)], f"Cook{counter[0]}", coll, (0, 0, 0), scale=0.0)
            ob.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
            p0 = (cx + rng.uniform(-6, 6), cy + rng.uniform(-6, 6), gz + 6.0)
            f1 = min(end, f + 210)
            kit.animate_puff(ob, f, f1, p0, (1.8 + rng.uniform(-0.4, 0.4), rng.uniform(-0.6, 0.6), 3.2), s0=1.2, s1=6.5, grow=70.0,
                             drag=0.08, step=8, fade=(f + 120, f1))
            vanish(ob, f1 + 1)
            counter[0] += 1
            f += 46


def vanish(ob, frame):
    ob.scale = (0, 0, 0)
    ob.keyframe_insert("scale", frame=frame)


FLASH = []


def volley(coll, puffs, rng, counter, boat, beat, f0, f1, t_fire, ports=8, big=1.0, stagger=3, side=None):
    """A ripple of cannon fire along one boat's gun row: at each port a short orange muzzle flash (2-3 frames) and a
    separate soft puff that starts small, grows and drifts back and outward over about 1.5 s."""
    x, y, h = boat.pos(beat, t_fire)
    ch, sh = math.cos(h), math.sin(h)
    base = f0 + int(round(t_fire * FPS))
    sides = (side,) if side else (1, -1)
    zp = 2.35 * KB
    for s in sides:
        for p in range(ports):
            ly = (-3.84 + 16.0 * p / max(1, ports - 1)) * KB
            lx = s * 6.2 * KB
            wx = x + ch * ly + sh * lx                                 # local +X is (sin h, -cos h): the boat's right-hand side
            wy = y + sh * ly - ch * lx
            born = base + p * stagger + rng.randint(0, 1)
            if born >= f1 - 6:
                continue
            nx, ny = sh * s, -ch * s                                   # outward normal
            fl = kit.instance(FLASH[0], f"Flash{counter[0]}", coll, (wx + nx * 0.6, wy + ny * 0.6, zp), scale=0.0)
            fl.rotation_euler = (0, 0, math.atan2(ny, nx) - math.pi / 2)
            for fr, sc in ((born - 1, 0.0), (born, 1.0), (born + 1, 1.5), (born + 3, 0.0)):
                fl.scale = (sc, sc, sc)
                fl.keyframe_insert("scale", frame=fr)
            vanish(fl, born + 4)
            ob = kit.instance(puffs[counter[0] % len(puffs)], f"Smoke{counter[0]}", coll, (0, 0, 0), scale=0.0)
            ob.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
            p0 = (wx + nx * 1.4, wy + ny * 1.4, zp + 0.3)
            vel = (nx * rng.uniform(2.0, 3.0), ny * rng.uniform(2.0, 3.0), rng.uniform(0.5, 1.0))
            end_f = min(f1, born + 70)
            kit.animate_puff(ob, born + 1, end_f, p0, vel, s0=0.5 * big, s1=rng.uniform(3.4, 4.4) * big, grow=14.0, drag=0.7,
                             step=4, fade=(born + 30, born + 66))
            vanish(ob, end_f + 1)
            counter[0] += 1


def bow_smoke(coll, puffs, rng, counter, boat, beat, f0, f1, t_fire, big=1.0):
    """A cluster of puffs ahead of the bow (leading boats firing forward)."""
    x, y, h = boat.pos(beat, t_fire)
    ch, sh = math.cos(h), math.sin(h)
    born = f0 + int(round(t_fire * FPS))
    if born >= f1 - 4:
        return
    for j in range(3):
        ob = kit.instance(puffs[counter[0] % len(puffs)], f"Smoke{counter[0]}", coll, (0, 0, 0), scale=0.0)
        ob.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
        d = 18.0 * KB * 0.9 + 3.0 * j
        p0 = (x + ch * d + rng.uniform(-4, 4), y + sh * d + rng.uniform(-4, 4), 3.4 * KB + rng.uniform(0, 2.0))
        kit.animate_puff(ob, born + j * 3, min(f1, born + 150), p0, (3.5 + rng.uniform(-1, 1), rng.uniform(-1, 1), 1.0),
                         s0=1.6 * big, s1=rng.uniform(6.0, 9.5) * big, grow=16.0, drag=0.5, step=6,
                         fade=(born + 70, born + 140))
        vanish(ob, min(f1, born + 150) + 1)
        counter[0] += 1


# ================================================================== lighting
LATE = dict(fill=0.9, az=262.0, el=17.0, color=(1.0, 0.66, 0.34), energy=11.0, mix=0.0, bg=0.7)
DAY = dict(fill=1.5, az=210.0, el=40.0, color=(1.0, 0.94, 0.84), energy=7.5, mix=0.0, bg=0.95)
DIM = dict(az=222.0, el=34.0, color=(0.78, 0.82, 0.92), energy=1.6, mix=0.9, bg=0.7, fill=0.8)


def apply_light(sun, st, frame):
    az, el = math.radians(st["az"]), math.radians(st["el"])
    to_sun = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_mode = "XYZ"
    sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
    sun.data.color, sun.data.energy = st["color"], st["energy"]
    sun.keyframe_insert("rotation_euler", frame=frame)
    sun.data.keyframe_insert("color", frame=frame)
    sun.data.keyframe_insert("energy", frame=frame)
    fl_ = bpy.data.lights.get("FillSun")
    if fl_ is not None:
        fl_.energy = st["fill"]
        fl_.keyframe_insert("energy", frame=frame)
    w = bpy.context.scene.world.node_tree
    mix = w.nodes["StormMix"]
    fac = mix.inputs["Factor"]
    fac.default_value = st["mix"]
    fac.keyframe_insert("default_value", frame=frame)
    bg = next(n for n in w.nodes if n.bl_idname == "ShaderNodeBackground")
    bg.inputs["Strength"].default_value = st["bg"]
    bg.inputs["Strength"].keyframe_insert("default_value", frame=frame)


def key_lighting(sun, clips, T):
    C = {c["beat"]: c for c in clips}
    apply_light(sun, LATE, 1)
    apply_light(sun, LATE, C["S02"]["f1"])
    apply_light(sun, DAY, C["S05"]["f0"])
    d0 = C["S05"]["f0"] + int(T["S05_defeat"] * FPS)
    apply_light(sun, DAY, d0)
    apply_light(sun, DIM, C["S05"]["f1"] - 6)
    apply_light(sun, DIM, C["S05"]["f1"])
    apply_light(sun, DAY, C["S17"]["f0"])
    apply_light(sun, DAY, C["S17"]["f1"])


# ================================================================== cameras
class Shots:
    def __init__(self, sc, coll):
        self.sc, self.coll, self.n = sc, coll, 0
        self.list = []

    def add(self, name, f0, f1, keys, fstop=2.8, sensor=36.0, focus=None, blur=None):
        """keys: [(seconds from shot start, position, look-at point, lens mm)]."""
        cd = bpy.data.cameras.new(name)
        cd.clip_start, cd.clip_end = 0.3, 30000.0
        cd.sensor_width = sensor
        cam = bpy.data.objects.new(name, cd)
        self.coll.objects.link(cam)
        tgt = bpy.data.objects.new(name + "_Target", None)
        tgt.empty_display_size = 0.5
        self.coll.objects.link(tgt)
        c = cam.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
        for t, pos, lkat, lens in keys:
            f = f0 + int(round(t * FPS))
            f = max(f0, min(f1, f))
            cam.location, tgt.location, cd.lens = pos, lkat, lens
            cam.keyframe_insert("location", frame=f)
            tgt.keyframe_insert("location", frame=f)
            cd.keyframe_insert("lens", frame=f)
        t, pos, lk, lens = keys[0]
        cam.location, tgt.location, cd.lens = pos, lk, lens
        bpy.context.view_layer.update()
        if focus:
            look.dof(cam, distance=focus, fstop=fstop)
        else:
            look.dof(cam, target=tgt, fstop=fstop, blur=blur)
        mk = self.sc.timeline_markers.new(name, frame=f0)
        mk.camera = cam
        self.list.append((name, f0, f1, cam, (keys[0][2] - keys[0][1]).length))
        return cam


def v(x, y, z):
    return Vector((x, y, z))


def cam_for(beat, shots, C, T, ahom, mughal, ahom_by, W_):
    pass


info_soldier = {}


def build_cameras(sc, coll, clips, T, ahom, mughal):
    C = {c["beat"]: c for c in clips}
    sh = Shots(sc, coll)
    Lw = W.L

    def span(beat, a, b):
        c = C[beat]
        fa = c["f0"] + int(round(a * FPS))
        fb = c["f0"] + int(round(b * FPS)) - 1 if b is not None else c["f1"]
        return fa, fb
    dur = {b: (C[b]["f1"] - C[b]["f0"] + 1) / FPS for b in C}

    # ------------------------------------------------------------ S01
    def gz(x, y, dz):
        return v(x, y, W.height(x, y) + dz)
    cyr = river_cy
    FL = v(40, cyr(40) - river_w(40) + 55, 0)                    # where the turning flotilla is in S01 G2
    a, b = T["S01"]
    f0, f1 = span("S01", 0, a)
    sh.add("S01_G_Lachit", f0, f1, [(0.0, Lw(1.7, -2.3, 1.0), Lw(-0.3, 0.2, 0.3), 32),
                                    (a, Lw(0.5, -1.8, 0.85), Lw(-0.55, 0.15, 0.3), 32)], fstop=2.2)
    f0, f1 = span("S01", a, b)
    # Lachit's point of view: from the shelter's front edge, out and down over the hill lip to the turning boats
    n_ = 6
    keys = []
    for k in range(n_ + 1):
        u = k / n_
        sway = 0.10 * math.sin(u * 9.0)
        keys.append(((b - a) * u, Lw(0.0 + sway, 1.9 + 0.9 * u, 0.58 + 0.04 * math.sin(u * 14.0)),
                     FL + v(18 * u, 4 * u, 0.0), 28))
    sh.add("S01_G_River", f0, f1, keys, fstop=8.0, focus=60.0)
    f0, f1 = span("S01", b, None)
    sh.add("S01_H_Fleets", f0, f1, [(0.0, v(235, -55, 40), v(60, -50, 5), 30),
                                    (dur["S01"] - b, v(225, 0, 54), v(-120, -20, 6), 30)], fstop=0.6, blur=0.011)
    # ------------------------------------------------------------ S02
    a, = T["S02"]
    f0, f1 = span("S02", 0, a)
    sy = cyr(-50) - river_w(-50)
    sh.add("S02_G_Bank", f0, f1, [(0.0, gz(-84, sy - 6, 1.7), v(-46, sy + 22, 2.4), 22),
                                  (a, gz(-66, sy - 4, 1.6), v(-38, sy + 24, 2.6), 22)], fstop=1.8)
    f0, f1 = span("S02", a, None)
    sh.add("S02_H_Fleet", f0, f1, [(0.0, v(30, sy + 14, 34), v(-170, cyr(-170) + 10, 6), 30),
                                   (dur["S02"] - a, v(190, sy + 60, 78), v(-380, cyr(-380) - 5, 6), 32)], fstop=0.6, blur=0.011)
    # ------------------------------------------------------------ S05
    a, b = T["S05"]
    f0, f1 = span("S05", 0, a)
    sh.add("S05_H_Narrows", f0, f1, [(0.0, v(520, 20, 96), v(-100, cyr(-100), 14), 34),
                                     (a, v(420, 0, 74), v(-160, cyr(-160), 12), 34)], fstop=0.6, blur=0.011)
    f0, f1 = span("S05", a, b)
    sh.add("S05_G_Fly", f0, f1, [(0.0, v(540, cyr(540) - river_w(540) + 42, 6.0), v(-300, cyr(-300) - river_w(-300) + 70, 26), 22),
                                 (b - a, v(70, cyr(70) - river_w(70) + 38, 6.5), v(-700, cyr(-700) - river_w(-700) + 90, 30), 22)], fstop=2.8)
    f0, f1 = span("S05", b, None)
    fxy = W.fort_centre()
    sh.add("S05_H_Wide", f0, f1, [(0.0, v(-330, 190, 118), v(fxy[0] + 10, fxy[1] + 20, W.plateau_z() - 6), 32),
                                  (dur["S05"] - b, v(-250, 200, 135), v(fxy[0] + 20, fxy[1] + 40, W.plateau_z() - 12), 30)],
           fstop=0.6, blur=0.011)
    # ------------------------------------------------------------ S17
    a, b, c_ = T["S17"]
    f0, f1 = span("S17", 0, a)
    sh.add("S17_H_Enter", f0, f1, [(0.0, v(260, 70, 100), v(-190, cyr(-190) - 20, 0), 34),
                                   (a, v(250, 100, 85), v(-150, cyr(-150) - 20, 0), 32)], fstop=0.6, blur=0.011)
    f0, f1 = span("S17", a, b)
    sh.add("S17_H_Width", f0, f1, [(0.0, v(40, -176, 64), v(20, 30, 6), 30),
                                   (b - a, v(150, -180, 72), v(130, 30, 6), 30)], fstop=0.6, blur=0.011)
    f0, f1 = span("S17", b, c_)
    mb_ = mughal[0]
    t_a, t_b = b, c_

    def mp(t, dx=0.0, dy=0.0, z=0.0):
        x, y, h = mb_.pos("S17", t)
        return v(x + dx, y + dy, z)
    sh.add("S17_G_Mughal", f0, f1, [(0.0, mp(t_a, 2, 47, 4.6), mp(t_a, 0, 0, 5.4), 21),
                                    (t_b - t_a, mp(t_b, 6, 44, 5.2), mp(t_b, 0, 0, 5.4), 23)], fstop=2.4)
    f0, f1 = span("S17", c_, None)
    ab = ahom[3]

    def ap(t, dx=0.0, dy=0.0, z=0.0):
        x, y, h = ab.pos("S17", t)
        return v(x + dx, y + dy, z)
    sh.add("S17_G_Ahom", f0, f1, [(0.0, ap(c_, -18, -8, 2.6), ap(c_, 5, 1, 3.0), 24),
                                  (dur["S17"] - c_, ap(dur["S17"], -16, -7, 2.4), ap(dur["S17"], 5, 1, 3.0), 24)], fstop=2.2)
    return sh, span, dur


# ================================================================== tilt-shift (compositor)
def tilt_shift(sc, shots, w, h, amount=0.42):
    """Depth-driven toy-diorama blur on the H shots: pixels far from the subject distance (near ground, far hills, sky) are
    mixed toward a blurred copy of the picture; the subject distance stays sharp. Keyed per shot (focus distance and amount)
    through two Value nodes; the G shots use the real lens depth of field and get no extra blur."""
    ng = sc.compositing_node_group
    sc.view_layers[0].use_pass_z = True
    bc = ng.nodes["Brightness/Contrast"]
    out = ng.nodes["Group Output"]
    rl = ng.nodes["Render Layers"]
    zsock = rl.outputs.get("Depth") or rl.outputs.get("Z")
    for l in list(ng.links):
        if l.to_node == out:
            ng.links.remove(l)
    blur_i = ng.nodes.new("CompositorNodeBlur")
    blur_i.inputs["Type"].default_value = "Gaussian"
    k = max(4.0, 0.007 * w)
    blur_i.inputs["Size"].default_value = (k, k)
    ng.links.new(bc.outputs[0], blur_i.inputs["Image"])
    focus = ng.nodes.new("ShaderNodeValue")
    focus.name = "Focus"
    amt = ng.nodes.new("ShaderNodeValue")
    amt.name = "Amt"
    sub = ng.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    ng.links.new(zsock, sub.inputs[0])
    ng.links.new(focus.outputs[0], sub.inputs[1])
    ab = ng.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    ng.links.new(sub.outputs[0], ab.inputs[0])
    rng_ = ng.nodes.new("ShaderNodeMath")
    rng_.operation = "MULTIPLY"
    ng.links.new(focus.outputs[0], rng_.inputs[0])
    rng_.inputs[1].default_value = 1.6
    dv = ng.nodes.new("ShaderNodeMath")
    dv.operation = "DIVIDE"
    ng.links.new(ab.outputs[0], dv.inputs[0])
    ng.links.new(rng_.outputs[0], dv.inputs[1])
    mul = ng.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.use_clamp = True
    ng.links.new(dv.outputs[0], mul.inputs[0])
    ng.links.new(amt.outputs[0], mul.inputs[1])
    mix = ng.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    ng.links.new(mul.outputs[0], mix.inputs[0])
    ng.links.new(bc.outputs[0], mix.inputs[6])
    ng.links.new(blur_i.outputs[0], mix.inputs[7])
    ng.links.new(mix.outputs[2], out.inputs[0])
    for name, f0, f1, _cam, dist in shots:
        isH = "_H_" in name
        focus.outputs[0].default_value = max(1.0, dist * 0.85)
        focus.outputs[0].keyframe_insert("default_value", frame=f0)
        amt.outputs[0].default_value = amount if isH else 0.0
        amt.outputs[0].keyframe_insert("default_value", frame=f0)
    ad = ng.animation_data
    if ad and ad.action:
        try:
            fcs = ad.action.fcurves
        except AttributeError:
            fcs = [fc for layer in ad.action.layers for st in layer.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


# ================================================================== main
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = [int(x) for x in args[args.index("stills") + 1].split(",")]
    w, h = (int(x) for x in opts.get("res", "960x540" if stills else "1280x720").split("x"))
    samples = int(opts.get("samples", 16 if stills else 24))

    clips = timed_clips()
    end = clips[-1]["f1"]
    T = derive_times(clips)
    print("CLIPS", [(c["beat"], c["f0"], c["f1"], round(c["secs"], 2)) for c in clips])
    print("CUTS", {k: [round(x, 2) for x in v] if isinstance(v, list) else round(v, 2) for k, v in T.items()})
    t0 = time.time()
    info = W.build_set(end, res=(w, h), samples=samples)
    rng = info["rng"]
    coll = info["coll"]
    c_boats = kit.new_collection("Boats")
    c_fx = kit.new_collection("FX")
    c_cam = kit.new_collection("Cameras")
    c_shelter = kit.new_collection("Shelter")
    print("SET built", round(time.time() - t0, 1), "s; trees", info["n_trees"], "clumps", len(info["clumps"]))
    build_shelter(c_shelter, rng, end)
    shelter_garden(c_shelter, info["lib"], rng)
    ahom, mughal = build_pool(c_boats, coll["lib"], rng)
    layout(ahom, mughal, T, rng, clips)
    fish = []
    for i, (fx, side, off) in enumerate(((250.0, 1, 26.0), (-60.0, -1, 24.0), (520.0, -1, 30.0), (-330.0, 1, 30.0), (60.0, 1, 38.0))):
        fb = kit.make_boat(f"Fish{i}", c_boats, length=4.4, width=1.5, seed=i)
        fb.scale = (3.4, 3.4, 3.4)
        bt = Boat(fb, [], "fish", f"Fish{i}")
        yy = river_cy(fx) + side * (river_w(fx) - off)
        bt.path["S05"] = linear_path(fx, yy, 0.6, 0.3 * side + (math.pi if i % 2 else 0.0))
        fish.append(bt)
    add_banners(mughal, coll["lib"])
    for cl in clips:
        for b in ahom + mughal + fish:
            key_boat(b, cl["beat"], cl["f0"], cl["f1"], rng, bob=0.3 if b.kind != "mughal" else 0.25)
    fx_, fy_ = W.fort_centre()
    fort = sk.make_hill_fort("Fort", c_shelter, w=16.0, d=12.0, flag="red", plateau=False)
    fort.location = (fx_, fy_, W.plateau_z() - 0.2)
    fort.rotation_euler = (0, 0, math.radians(152.0))
    fort.scale = (2.3, 2.3, 2.3)
    puffs = smoke_sources(coll["lib"])
    counter = [0]
    C = {c["beat"]: c for c in clips}
    # cannon smoke: the leaders fire as the fleet comes (S01 C, S02 B, S17 Mughal close-up)
    cl = C["S01"]
    for k, b in enumerate(mughal[:8]):
        if "S01" in b.path:
            for tf in (T["S01"][1] + 0.5 + 0.5 * k, T["S01"][1] + 2.4 + 0.4 * k, T["S01"][1] + 4.0 + 0.3 * k):
                if tf < cl["secs"] + 0.7:
                    bow_smoke(c_fx, puffs, rng, counter, b, "S01", cl["f0"], cl["f1"], tf)
    cl = C["S02"]
    for k, b in enumerate(mughal[:10]):
        for tf in (T["S02"][0] + 0.6 + 0.5 * k, T["S02"][0] + 3.0 + 0.4 * k):
            if tf < (cl["f1"] - cl["f0"]) / FPS - 0.5 and k % 2 == 1:
                bow_smoke(c_fx, puffs, rng, counter, b, "S02", cl["f0"], cl["f1"], tf)
    cl = C["S17"]
    for k in range(0, 6):
        for tf in (T["S17"][1] + 0.5 + 1.1 * k, T["S17"][1] + 5.0 + 0.7 * k):
            volley(c_fx, puffs, rng, counter, mughal[k % 6], "S17", cl["f0"], cl["f1"], tf, ports=8, big=0.5, stagger=2,
                   side=-1)
    cooking_smoke(c_fx, puffs, rng, counter, info["hamlets"], end)
    key_lighting(info["sun"], clips, T)
    sc = bpy.context.scene
    shots, span, dur = build_cameras(sc, c_cam, clips, T, ahom, mughal)
    sc.camera = shots.list[0][3]
    look.apply(sc, "outdoor")
    tilt_shift(sc, shots.list, w, h)
    print("BUILD seconds", round(time.time() - t0, 1), "objects", len(bpy.data.objects))
    bpy.context.view_layer.update()
    os.makedirs(OUT, exist_ok=True)

    if stills:
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        for f in stills:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, "stills", f"narrows_f{f:04d}")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, sc.camera.name, round(time.time() - t1, 1), "s")
            cm = sc.camera
            print("  CAM", [round(c, 1) for c in cm.matrix_world.translation], "->", [round(c, 1) for c in cm.constraints[0].target.matrix_world.translation],
                  "ground", round(W.height(cm.matrix_world.translation.x, cm.matrix_world.translation.y), 1))
        return

    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "v2_narrows.blend"), compress=True)
    with open(os.path.join(OUT, "timing_v2_narrows.json"), "w") as fh:
        json.dump({"fps": FPS, "lead": LEAD,
                   "shots": [dict(name=n, first=a, last=b) for n, a, b, _, _d in shots.list],
                   "clips": [dict(clip=c["beat"], beat=c["beat"], first=c["f0"], last=c["f1"], wav=c["wav"],
                                  seconds=round(c["secs"], 2), placeholder=False) for c in clips]}, fh, indent=1)
    print("v2 narrows built:", end, "frames")


main()
