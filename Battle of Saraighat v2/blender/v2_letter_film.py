"""Saraighat v2: beat S23 film script - the arrow letter in the Ahom camp (night).

Narration:
  "According to the Assamese accounts, an arrow lands in the Ahom camp with a letter for Lachit.
   It thanks him for taking one hundred thousand rupees to give up Guwahati."

Shots (cut at the sentence break):
  1. G, night (sentence 1): small Ahom camp under the hill: thatched huts, campfire, two Ahom guards
     by the fire. An arrow streaks in from the dark and thuds into a wooden post by the fire; a small
     rolled letter (plain cream paper, blank, tied with red thread) is tied to the shaft. Camera follows
     the arrow in.
  2. G, night (sentence 2): close: a guard pulls the arrow from the post and unrolls the letter (blank
     paper, no writing), firelight on his face, the other guard leans in. Push in slowly. Last 2 s:
     the guard looks up the hill toward Lachit's shelter, a lamp glowing there.

Headless usage:
  bash bl.sh -b -P v2_letter_film.py                                 build + save v2_letter.blend + timing JSON
  bash bl.sh -b -P v2_letter_film.py -- stills 110,240 [res=960x540 samples=16]   preview stills -> renders/stills/letter_fNNNN.jpg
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

import bpy                                                      # noqa: E402
from mathutils import Matrix, Vector                            # noqa: E402

import v2_letter_world as LW                                    # noqa: E402
import v2_narrows_world as W                                    # noqa: E402
import saraighat_kit as sk                                      # noqa: E402
import saraighat_look as look                                   # noqa: E402
import colachel_kit as kit                                      # noqa: E402
from colachel_kit import T, S, Rx, Ry, Rz                       # noqa: E402

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")


# ================================================================== Audio Timing
def wav_seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def pauses(path, min_len=0.20):
    """Detect internal speech pauses in the narration wav."""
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


def timed_clip():
    wav = os.path.join(AUDIO, "S23.wav")
    if os.path.exists(wav):
        secs = wav_seconds(wav)
        p = pauses(wav, min_len=0.20)
    else:
        secs = 12.3                                             # from task specification
        p = [(6.0, 6.5)]
    n = max(MIN_CLIP, math.ceil((LEAD + secs + TAIL) * FPS))
    return dict(beat="S23", f0=1, f1=n, wav=wav, secs=secs, pauses=p, n=n)


def sentence_cut(clip):
    """Find the sentence break between sentence 1 and sentence 2 in S23."""
    p = clip["pauses"]
    secs = clip["secs"]
    # Look for the internal pause between 4.0s and 8.0s (sentence break)
    mid_pauses = [q for q in p if 3.5 <= q[0] <= 8.5]
    if mid_pauses:
        best = max(mid_pauses, key=lambda q: q[1] - q[0])
        return LEAD + (best[0] + best[1]) / 2
    # Fallback to 54% of narration duration
    return LEAD + secs * 0.54


# ================================================================== Camera Helpers
def make_cam(sc, coll, name, keys, lens=32.0, fstop=2.8, focus_dist=None, focus_obj=None):
    """Shot camera following a tracked target empty with depth of field."""
    cd = bpy.data.cameras.new(name)
    cd.clip_start, cd.clip_end = 0.1, 4000.0
    cd.sensor_width = 36.0
    cam = bpy.data.objects.new(name, cd)
    coll.objects.link(cam)

    tgt = bpy.data.objects.new(name + "_T", None)
    tgt.empty_display_size = 0.25
    coll.objects.link(tgt)

    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"

    for k in keys:
        f, pos, at = k[0], k[1], k[2]
        cam.location = pos
        tgt.location = at
        cd.lens = k[3] if len(k) > 3 and k[3] else lens
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
        cd.keyframe_insert("lens", frame=f)

    # Clean, physical depth of field with explicit fstop and focus distance
    cd.dof.use_dof = True
    dist = focus_dist if focus_dist is not None else (Vector(keys[0][1]) - Vector(keys[0][2])).length
    cd.dof.focus_distance = dist
    cd.dof.aperture_fstop = fstop
    if focus_obj is not None:
        cd.dof.focus_object = focus_obj
    return cam, tgt


def set_linear(ob):
    if ob.animation_data and ob.animation_data.action:
        ad = ob.animation_data
        try:
            fcs = ad.action.fcurves
        except AttributeError:
            fcs = [fc for layer in ad.action.layers for st in layer.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


# ================================================================== helpers
def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def fcurves_of(ob_or_data):
    ad = ob_or_data.animation_data
    if not ad or not ad.action:
        return []
    try:
        return list(ad.action.fcurves)
    except AttributeError:
        return [fc for layer in ad.action.layers for st in layer.strips for cb in st.channelbags for fc in cb.fcurves]


def key_matrix(ob, M, f, prev=None):
    """Set a world matrix on a parentless object and key it (location, rotation, scale)."""
    loc, rot, scl = M.decompose()
    ob.rotation_mode = "XYZ"
    ob.location = loc
    ob.rotation_euler = rot.to_euler("XYZ", prev) if prev is not None else rot.to_euler("XYZ")
    ob.scale = scl
    ob.keyframe_insert("location", frame=f)
    ob.keyframe_insert("rotation_euler", frame=f)
    ob.keyframe_insert("scale", frame=f)
    return ob.rotation_euler.copy()


def key_flicker(light_obj, flame_obj, f0, f1, base_fn, seed=42):
    """Warm flicker; base_fn(frame) gives the base light energy (lower in close shots so faces do not blow out)."""
    rng = random.Random(seed)
    base_flame = flame_obj.scale.copy()
    for f in list(range(f0, f1 + 1, 3)) + [f1]:
        jit = rng.uniform(0.86, 1.16)
        light_obj.data.energy = base_fn(f) * jit
        light_obj.data.keyframe_insert("energy", frame=f)
        flame_obj.scale = (base_flame.x * rng.uniform(0.92, 1.08), base_flame.y * rng.uniform(0.92, 1.08), base_flame.z * jit)
        flame_obj.keyframe_insert("scale", frame=f)
    set_linear(light_obj.data)


# ---------------------------------------------------------------- arm solver (hand targets in the figure's own space)
def hand_offsets(rig):
    """Hand centre in the forearm part's space, from the lowest vertices of the forearm mesh."""
    out = {}
    for side in ("armL", "armR"):
        lo = rig.parts[side + "_lo"]
        zs = [v.co.z for v in lo.data.vertices]
        z0 = min(zs)
        pts = [v.co for v in lo.data.vertices if v.co.z < z0 + 0.07]
        c = sum((Vector(p) for p in pts), Vector()) / len(pts)
        out[side] = Vector((c.x, c.y, z0 + 0.03))
    return out


def hand_local(rig, side, HO):
    lo = rig.parts[side + "_lo"]
    p = lo.matrix_world @ HO[side]
    return rig.root.matrix_world.inverted() @ p


def solve_arm(rig, side, target, HO, init=(1.0, 0.0, 1.0)):
    """Find (rx, ry, elbow) so the hand lands on `target` (figure space); coarse-to-fine pattern search."""
    e = "elbL" if side == "armL" else "elbR"
    x = list(init)

    def cost(v):
        sk._set_pose(rig, 1, {side: (v[0], v[1], 0.0), e: v[2]}, keyit=False)
        bpy.context.view_layer.update()
        return (hand_local(rig, side, HO) - Vector(target)).length

    c = cost(x)
    for step in (0.5, 0.25, 0.12, 0.06, 0.03, 0.015, 0.007):
        for _ in range(14):
            moved = False
            for i in range(3):
                for sg in (1, -1):
                    y = list(x)
                    y[i] += sg * step
                    cy_ = cost(y)
                    if cy_ < c - 1e-5:
                        x, c, moved = y, cy_, True
            if not moved:
                break
    sk._set_pose(rig, 1, {}, keyit=False)
    return tuple(x), c


def pose_of(armL=None, armR=None, lean=0.0, yaw=0.0, roll=0.0):
    d = {"body": {"lean": lean, "yaw": yaw, "roll": roll}}
    if armL is not None:
        d["armL"] = (armL[0], armL[1], 0.0)
        d["elbL"] = armL[2]
    if armR is not None:
        d["armR"] = (armR[0], armR[1], 0.0)
        d["elbR"] = armR[2]
    return d


def lerp_pose(a, b, u):
    out = {"body": {}}
    for k in ("lean", "yaw", "roll"):
        va = a["body"].get(k, 0.0)
        vb = b["body"].get(k, 0.0)
        out["body"][k] = va + (vb - va) * u
    for k in ("armL", "armR"):
        va = a.get(k, (0.0, 0.0, 0.0))
        vb = b.get(k, (0.0, 0.0, 0.0))
        out[k] = tuple(va[i] + (vb[i] - va[i]) * u for i in range(3))
    for k in ("elbL", "elbR"):
        va, vb = a.get(k, 0.0), b.get(k, 0.0)
        out[k] = va + (vb - va) * u
    return out


def key_timeline(rig, tl, f_a, f_b, step=3, breath=1.0, phase=0.0):
    """tl = [(frame, pose_dict)] sorted; key smooth blends between them every `step` frames, plus breathing sway."""
    for f in list(range(f_a, f_b + 1, step)) + [f_b]:
        if f > f_b:
            continue
        if f <= tl[0][0]:
            pose = tl[0][1]
        elif f >= tl[-1][0]:
            pose = tl[-1][1]
        else:
            pose = tl[-1][1]
            for i in range(len(tl) - 1):
                if tl[i][0] <= f <= tl[i + 1][0]:
                    pose = lerp_pose(tl[i][1], tl[i + 1][1], smooth((f - tl[i][0]) / max(1, tl[i + 1][0] - tl[i][0])))
                    break
        pose = {**pose, "body": dict(pose["body"])}
        s_ = math.sin(f / 15.0 + phase)
        pose["body"]["lean"] = pose["body"].get("lean", 0.0) + 0.015 * s_ * breath
        pose["body"]["roll"] = pose["body"].get("roll", 0.0) + 0.012 * math.sin(f / 31.0 + phase) * breath
        pose["body"]["dz"] = 0.006 * s_ * breath
        sk._set_pose(rig, f, pose, keyit=True)


# ================================================================== arrow flight (shot 1)
def arrow_direction():
    return Vector((-0.35, -0.90, -0.25)).normalized()       # from the river side (north east) down into the post


def animate_arrow_flight(arrow, trail, O_final, d, f_start, f_hit, f1):
    path = 24.0
    O_start = O_final - d * path
    R = d.to_track_quat("Y", "Z").to_euler()
    arrow.rotation_mode = "XYZ"
    arrow.scale = (0.001, 0.001, 0.001)
    arrow.location = O_start
    arrow.rotation_euler = R
    arrow.keyframe_insert("location", frame=1)
    arrow.keyframe_insert("rotation_euler", frame=1)
    arrow.keyframe_insert("scale", frame=1)
    arrow.keyframe_insert("scale", frame=max(1, f_start - 1))
    arrow.scale = (1, 1, 1)
    for f in range(f_start, f_hit + 1):
        u = (f - f_start) / max(1, f_hit - f_start)
        arrow.location = O_start.lerp(O_final, u)
        arrow.keyframe_insert("location", frame=f)
        arrow.rotation_euler = R
        arrow.keyframe_insert("rotation_euler", frame=f)
        arrow.keyframe_insert("scale", frame=f)
    for k in range(1, 17):                                 # the quiver in the post
        f = f_hit + k
        if f > f1:
            break
        w = 0.07 * math.sin(k * 1.9) * math.exp(-k * 0.25)
        arrow.rotation_euler = (R.x + w * 0.6, R.y, R.z + w)
        arrow.keyframe_insert("rotation_euler", frame=f)
    trail.scale = (0.001, 0.001, 0.001)
    trail.keyframe_insert("scale", frame=1)
    trail.keyframe_insert("scale", frame=max(1, f_start - 1))
    trail.scale = (1, 1, 1)
    trail.keyframe_insert("scale", frame=f_start)
    trail.keyframe_insert("scale", frame=f_hit)
    trail.scale = (0.001, 0.001, 0.001)
    trail.keyframe_insert("scale", frame=f_hit + 1)
    return O_start


# ================================================================== cameras
def build_cameras(sc, coll, f0, f_cut, f_cut2, f1, anchors):
    px, py, pz = anchors["post"]
    f_arrow_start, f_hit = anchors["arrow_frames"]
    shots = []
    foc1 = bpy.data.objects.new("S23_focus1", None)
    coll.objects.link(foc1)
    foc1.location = (px, py, pz + 1.3)

    # ---- shot 1: wide from the east (hill on the left, the river and sky on the right), push in as the arrow lands
    g = anchors["camp"][2]
    O_s, O_f, dd, KK = anchors["O_start"], anchors["O_final"], anchors["d"], anchors["K"]
    k1 = [
        (f0, (-37.0, -152.0, g + 1.4), (-46.8, -157.2, g + 2.3), 24.0),
        (f_arrow_start - 14, (-36.0, -151.5, g + 1.4), (-46.0, -156.8, g + 2.3), 24.0),
    ]
    for f in range(f_arrow_start, f_hit + 1):          # the camera rides with the arrow
        u = (f - f_arrow_start) / max(1, f_hit - f_arrow_start)
        centre = O_s.lerp(O_f, u) + dd * (0.6 * KK)
        k1.append((f, (-36.0 + (-37.0 + 36.0) * u, -151.5 + (-151.6 + 151.5) * u, g + 1.4), tuple(centre), 18.0 + 9.0 * u))
    k1 += [
        (f_hit + 8, (-36.8, -151.5, g + 1.25), (-43.4, -154.3, g + 1.35), 27.0),
        (f_hit + 20, (-38.6, -151.9, g + 1.1), (-43.4, -154.2, g + 1.4), 30.0),
        (f_cut - 1, (-39.4, -152.2, g + 1.0), (-43.4, -154.2, g + 1.35), 32.0),
    ]
    cam1, tgt1 = make_cam(sc, coll, "S23_cam1", k1, lens=24.0, fstop=9.0, focus_obj=foc1)
    set_linear(cam1)
    set_linear(tgt1)
    sc.timeline_markers.new("S23_G_arrow_lands", frame=f0).camera = cam1
    shots.append(("S23_G_arrow_lands", f0, f_cut - 1, cam1, tgt1))

    # ---- shot 2: close on the guard unrolling the letter, the other guard leaning in
    g1 = anchors["g1_s2"]
    gg = g1[2]
    k2 = [
        (f_cut, (g1[0] + 0.45, g1[1] + 3.35, gg + 1.55), (g1[0] - 0.35, g1[1] - 0.05, gg + 1.45), 38.0),
        (f_cut + 30, (g1[0] + 0.25, g1[1] + 3.15, gg + 1.50), (g1[0] - 0.10, g1[1], gg + 1.38), 40.0),
        (f_cut2 - 1, (g1[0] + 0.10, g1[1] + 2.65, gg + 1.40), (g1[0] - 0.05, g1[1], gg + 1.32), 44.0),
    ]
    foc2 = bpy.data.objects.new("S23_focus2", None)
    coll.objects.link(foc2)
    foc2.parent = anchors["g1_body"]
    foc2.location = (0, 0.25, 1.4)
    cam2, tgt2 = make_cam(sc, coll, "S23_cam2", k2, lens=36.0, fstop=4.0, focus_obj=foc2)
    set_linear(cam2)
    set_linear(tgt2)
    sc.timeline_markers.new("S23_G_letter_unroll", frame=f_cut).camera = cam2
    shots.append(("S23_G_letter_unroll", f_cut, f_cut2 - 1, cam2, tgt2))

    # ---- shot 3: from behind the guards, up the hill to Lachit's lamp
    k3 = [
        (f_cut2, (-41.2, -150.6, gg + 0.95), (-63.8, -225.7, gg + 36.0), 20.0),
        (f1, (-41.6, -151.0, gg + 1.05), (-66.0, -229.0, gg + 38.5), 20.0),
    ]
    cam3, tgt3 = make_cam(sc, coll, "S23_cam3", k3, lens=20.0, fstop=8.0, focus_dist=60.0)
    set_linear(cam3)
    set_linear(tgt3)
    sc.timeline_markers.new("S23_G_hilltop_lamp", frame=f_cut2).camera = cam3
    shots.append(("S23_G_hilltop_lamp", f_cut2, f1, cam3, tgt3))
    return shots


# ================================================================== main
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = [int(x) for x in args[args.index("stills") + 1].split(",")]
    w, h = (int(x) for x in opts.get("res", "960x540" if stills else "1280x720").split("x"))
    samples = int(opts.get("samples", 16 if stills else 24))

    clip = timed_clip()
    f0, f1 = clip["f0"], clip["f1"]
    cut_sec = sentence_cut(clip)
    f_cut = f0 + round(cut_sec * FPS)
    f_cut2 = f1 - 40
    f_arrow_start = f_cut - 62
    f_hit = f_arrow_start + 20
    print(f"S23 TIMING: f_cut={f_cut}, f_cut2={f_cut2}, f1={f1}, secs={round(clip['secs'], 2)}, arrow {f_arrow_start}-{f_hit}")

    t0 = time.time()
    LW.register_palette()
    info = LW.build_letter_world(f1, res=(w, h), samples=samples, seed=9)
    cx, cy, cz = info["camp_origin"]
    cp = info["camp_props"]
    post_pos = cp["post_pos"]
    sc = bpy.context.scene
    c_guards = kit.new_collection("Guards")
    c_cam = kit.new_collection("Cameras")

    # ---- fire light: strong for the wide shots, gentle when a face is close to it
    def fire_base(f):
        return 95.0 if f_cut <= f < f_cut2 else 470.0
    key_flicker(cp["fire_light"], cp["flame"], f0, f1, fire_base)

    # ---- the arrow's flight and where it lodges
    d = arrow_direction()
    hit = Vector((post_pos[0], post_pos[1], post_pos[2] + 1.28))
    K = LW.ARROW_K
    O_final = hit - d * (1.0 * K)
    arrow, trail = cp["arrow1"], cp["trail1"]
    O_start = animate_arrow_flight(arrow, trail, O_final, d, f_arrow_start, f_hit, f1)
    R_lodged = d.to_track_quat("Y", "Z")

    # ---- guards (hero tier, the same two men in all three shots)
    g1 = sk.make_ahom_soldier("Guard1", c_guards, pose="stand", armed=False, seed=1, rig=True, hero=True, face="stern")
    g2 = sk.make_ahom_soldier("Guard2", c_guards, pose="stand", armed=True, seed=2, rig=True, hero=True, face="calm")
    bpy.context.view_layer.update()
    HO = hand_offsets(g1)

    hold_l = Vector((0.17, 0.32, 1.36))                 # armL hand holding the arrow
    dir_l = Vector((0.55, 0.60, -0.35)).normalized()   # arrow tip direction in the figure's space
    roll_l = hold_l + dir_l * (0.145 * K)
    S = {}
    S["reach"] = solve_arm(g1, "armL", (0.44, 0.30, 1.38), HO, (1.2, 0.0, 0.3))
    S["hold"] = solve_arm(g1, "armL", hold_l, HO, (1.2, 0.0, 1.2))
    S["R_roll"] = solve_arm(g1, "armR", roll_l + Vector((-0.04, -0.02, 0.0)), HO, (1.2, 0.0, 1.2))
    S["L_low"] = solve_arm(g1, "armL", (0.26, 0.30, 0.88), HO, (0.6, 0.0, 0.8))
    S["R_open"] = solve_arm(g1, "armR", (-0.18, 0.44, 1.28), HO, (1.2, 0.0, 1.0))
    S["L_open"] = solve_arm(g1, "armL", (0.18, 0.44, 1.28), HO, (1.2, 0.0, 1.0))
    S["R_low"] = solve_arm(g1, "armR", (-0.18, 0.38, 0.98), HO, (0.8, 0.0, 1.0))
    S["L_low2"] = solve_arm(g1, "armL", (0.18, 0.38, 0.98), HO, (0.8, 0.0, 1.0))
    S["R_rest"] = solve_arm(g1, "armR", (-0.30, 0.10, 0.95), HO, (0.2, 0.0, 0.6))
    print("ARM SOLVES (params | residual m)", {k: (tuple(round(v, 2) for v in x[0]), round(x[1], 3)) for k, x in S.items()})
    S = {k: v[0] for k, v in S.items()}

    def gz(x, y):
        return W.height(x, y)
    A1 = (cx - 0.55, cy + 1.45)
    B1 = (cx - 0.35, cy - 1.85)
    A2 = (post_pos[0] + 0.45, post_pos[1] - 0.05)
    B2 = (post_pos[0] + 1.10, post_pos[1] - 0.30)

    def key_root(rig, f, xy, rz):
        rig.root.location = (xy[0], xy[1], gz(*xy))
        rig.root.rotation_euler = (0, 0, rz)
        rig.root.keyframe_insert("location", frame=f)
        rig.root.keyframe_insert("rotation_euler", frame=f)

    key_root(g1, f0, A1, math.pi)
    key_root(g1, f_hit - 1, A1, math.pi)
    key_root(g1, f_hit + 10, A1, math.pi * 1.5 + 0.2)
    key_root(g1, f_cut - 1, A1, math.pi * 1.5 + 0.2)
    key_root(g2, f0, B1, 0.0)
    key_root(g2, f_hit, B1, 0.0)
    key_root(g2, f_hit + 12, B1, -1.25)
    key_root(g2, f_cut - 1, B1, -1.25)
    # shot 2: G1 faces the post (west), turns to the camera while he reads
    key_root(g1, f_cut, A2, 1.50)
    key_root(g1, f_cut + 6, A2, 1.50)
    key_root(g1, f_cut + 26, A2, 0.30)
    key_root(g1, f_cut2 - 1, A2, 0.30)
    key_root(g2, f_cut, B2, 1.25)
    key_root(g2, f_cut + 30, B2, 0.85)
    key_root(g2, f_cut2 - 1, B2, 0.85)
    # shot 3: both look up the hill (south = rot_z pi)
    key_root(g1, f_cut2, A2, 0.30)
    key_root(g1, f_cut2 + 12, A2, math.pi - 0.35)
    key_root(g1, f1, A2, math.pi - 0.35)
    key_root(g2, f_cut2, B2, 0.85)
    key_root(g2, f_cut2 + 14, B2, math.pi - 0.1)
    key_root(g2, f1, B2, math.pi - 0.1)
    for rig in (g1, g2):
        for fc in fcs_root(rig):
            for kp in fc.keyframe_points:
                if fc.data_path == "location" or kp.co.x in (f_cut - 1, f_cut2 - 1):
                    kp.interpolation = "CONSTANT"

    P = pose_of
    t = lambda n: f_cut + n
    tl1 = [(f0, P()), (f_hit - 1, P()), (f_hit + 8, P(armL=(0.35, -0.2, 0.5), armR=(0.30, 0.2, 0.5), lean=-0.10)),
           (f_cut - 1, P(armL=(0.20, 0.0, 0.3), armR=(0.2, 0.0, 0.3), lean=-0.04))]
    key_timeline(g1, tl1, f0, f_cut - 1, breath=1.0)
    tl2 = [
        (t(0), P(armL=S["reach"], lean=0.05)),
        (t(8), P(armL=S["reach"], lean=0.08)),
        (t(22), P(armL=S["hold"], armR=S["R_rest"], lean=0.0)),
        (t(32), P(armL=S["hold"], armR=S["R_roll"], lean=-0.02)),
        (t(46), P(armL=S["L_low"], armR=S["R_open"], lean=-0.02)),
        (t(70), P(armL=S["L_open"], armR=S["R_open"], lean=-0.03)),
        (f_cut2 - 1, P(armL=S["L_open"], armR=S["R_open"], lean=-0.03)),
    ]
    key_timeline(g1, tl2, f_cut, f_cut2 - 1, breath=0.8, phase=1.0)
    tl3 = [
        (f_cut2, P(armL=S["L_open"], armR=S["R_open"], lean=-0.03)),
        (f_cut2 + 14, P(armL=S["L_low2"], armR=S["R_low"], lean=-0.16)),
        (f1, P(armL=S["L_low2"], armR=S["R_low"], lean=-0.16)),
    ]
    key_timeline(g1, tl3, f_cut2, f1, breath=0.8, phase=1.0)

    tg1 = [(f0, P()), (f_hit, P()), (f_hit + 10, P(armL=(0.25, -0.1, 0.4), armR=(0.25, 0.1, 0.4), lean=-0.08)), (f_cut - 1, P(lean=-0.02))]
    key_timeline(g2, tg1, f0, f_cut - 1, breath=1.0, phase=2.0)
    tg2 = [(f_cut, P(lean=-0.02)), (t(30), P(lean=0.26, armL=(0.3, 0.1, 0.5))), (f_cut2 - 1, P(lean=0.30, armL=(0.3, 0.1, 0.5)))]
    key_timeline(g2, tg2, f_cut, f_cut2 - 1, breath=0.8, phase=2.0)
    tg3 = [(f_cut2, P(lean=0.30, armL=(0.3, 0.1, 0.5))), (f_cut2 + 20, P(lean=-0.10)), (f1, P(lean=-0.10))]
    key_timeline(g2, tg3, f_cut2, f1, breath=0.8, phase=2.0)

    # ---- the letter: sheet (rolled with a bend modifier) + thread; baked each frame
    sheet, ring = cp["unrolled_letter"], cp["thread"]
    bpy.context.view_layer.update()
    ev = sheet.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    xs = [v.co.x for v in ev.vertices]
    ys = [v.co.y for v in ev.vertices]
    cc = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0.0))
    print("ROLL centre (sheet-local)", tuple(round(c, 3) for c in cc), "extent", round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3))
    md = sheet.modifiers["Roll"]
    T_DETACH = 32
    T_UNROLL0, T_UNROLL1 = 40, 78
    for f, ang in ((f0, 360.0), (t(T_UNROLL0), 360.0), (t(T_UNROLL1), 0.0), (f1, 0.0)):
        md.angle = math.radians(ang)
        md.keyframe_insert("angle", frame=f)
    ROLL_ON_ARROW = Matrix.Translation((0, 0.65 * K, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Translation(-cc)

    def held_matrix(root_M):
        q = dir_l.to_track_quat("Y", "Z").to_matrix().to_4x4()
        return root_M @ (Matrix.Translation(hold_l - dir_l * (0.55 * K)) @ q)

    L_NORM = Vector((0, 1, 0.42)).normalized()          # sheet normal in figure space: toward the viewer, tilted up
    X_ = Vector((1, 0, 0))
    Z_ = X_.cross(L_NORM).normalized()
    SHEET_L = Matrix((X_, L_NORM, Z_)).transposed().to_4x4()

    # bake without the heavy world objects in the viewport depsgraph
    hidden = []
    for key in ("terr", "water", "flora"):
        cobj = info["coll"].get(key)
        if cobj is not None:
            cobj.hide_viewport = True
            hidden.append(cobj)
    prev = {"a": None, "s": None, "r": None}
    O_lodged_M = Matrix.Translation(O_final) @ R_lodged.to_matrix().to_4x4()
    f_grab = t(8)
    f_drop = t(36)
    ground = {}
    tb = time.time()
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        rootM = g1.root.matrix_world.copy()
        HR_w = rootM @ hand_local(g1, "armR", HO)
        if f >= f_grab:
            wgt = smooth((f - f_grab) / 10.0)
            Mh = held_matrix(rootM)
            if f < f_drop:
                Mf = Mh
            else:
                if "p" not in ground:
                    p = Mh.translation
                    ground["p"] = Vector((p.x - 0.1, p.y + 0.05, gz(p.x, p.y) + 0.03))
                    ground["q"] = Mh.to_quaternion()
                    ground["m"] = Mh.translation.copy()
                u = smooth((f - f_drop) / 10.0)
                lie = Vector((math.cos(0.9), math.sin(0.9), 0.0)).to_track_quat("Y", "Z")
                Mf = Matrix.Translation(ground["m"].lerp(ground["p"], u)) @ ground["q"].slerp(lie, u).to_matrix().to_4x4()
            loc = O_lodged_M.translation.lerp(Mf.translation, wgt)
            qq = O_lodged_M.to_quaternion().slerp(Mf.to_quaternion(), wgt)
            arrow_world = Matrix.Translation(loc) @ qq.to_matrix().to_4x4()
            prev["a"] = key_matrix(arrow, arrow_world, f, prev["a"])
        else:
            arrow_world = arrow.matrix_world.copy()
        Ma = arrow_world @ ROLL_ON_ARROW
        if f < t(T_DETACH):
            Msh = Ma
        else:
            Mhand = Matrix.Translation(HR_w) @ rootM.to_3x3().to_4x4() @ SHEET_L
            u = smooth((f - t(T_DETACH)) / 8.0)
            Msh = Matrix.Translation(Ma.translation.lerp(Mhand.translation, u)) @ Ma.to_quaternion().slerp(Mhand.to_quaternion(), u).to_matrix().to_4x4()
        prev["s"] = key_matrix(sheet, Msh, f, prev["s"])
        Mr = Msh @ Matrix.Translation(cc)
        if f >= t(T_DETACH) + 4:
            u = (f - t(T_DETACH) - 4) / 10.0
            if u > 1.0:
                Mr = Matrix.Diagonal((0.001, 0.001, 0.001, 1.0))
            else:
                Mr = Matrix.Translation((0, 0, -0.55 * u * u)) @ Mr @ Matrix.Diagonal((max(0.001, 1 - smooth(u)),) * 3 + (1.0,))
        prev["r"] = key_matrix(ring, Mr, f, prev["r"])
    print(f"baked {f1} frames in {round(time.time() - tb, 1)}s")
    for cobj in hidden:
        cobj.hide_viewport = False
    for ob in (sheet, ring, arrow):
        set_linear(ob)

    # warm fill on the faces in shot 2 only (the fire sits to one side of them)
    fd = bpy.data.lights.new("S23_FaceFill", "POINT")
    fd.energy = 55.0
    fd.color = (1.0, 0.60, 0.28)
    fd.shadow_soft_size = 0.5
    ff = bpy.data.objects.new("S23_FaceFill", fd)
    c_cam.objects.link(ff)
    ff.location = (A2[0] + 0.7, A2[1] + 1.9, cz + 2.0)
    ff.hide_render = True
    ff.keyframe_insert("hide_render", frame=f0)
    ff.hide_render = False
    ff.keyframe_insert("hide_render", frame=f_cut)
    ff.hide_render = True
    ff.keyframe_insert("hide_render", frame=f_cut2)
    for fc in fcurves_of(ff):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"

    anchors = dict(camp=(cx, cy, cz), post=post_pos, arrow_frames=(f_arrow_start, f_hit), O_start=O_start, O_final=O_final, d=d, K=K,
                   g1_s2=(A2[0], A2[1], gz(*A2)), g1_body=g1.parts["body"])
    shots = build_cameras(sc, c_cam, f0, f_cut, f_cut2, f1, anchors)
    sc.camera = shots[0][3]
    look.apply(sc, "night")
    print(f"SET & SCENE built in {round(time.time() - t0, 1)}s. Objects: {len(bpy.data.objects)}")
    bpy.context.view_layer.update()
    os.makedirs(OUT, exist_ok=True)

    if stills:
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        for f in stills:
            sc.frame_set(f)
            active_cam = shots[0][3]
            for m in sorted(sc.timeline_markers, key=lambda m: m.frame):
                if m.frame <= f and m.camera:
                    active_cam = m.camera
            sc.camera = active_cam
            sc.render.filepath = os.path.join(OUT, "stills", f"letter_f{f:04d}.jpg")
            t_still = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"RENDERED still frame {f} ({sc.camera.name}) in {round(time.time() - t_still, 1)}s -> {sc.render.filepath}")
        return

    sc.frame_set(1)
    blend_path = os.path.join(HERE, "v2_letter.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    timing_path = os.path.join(OUT, "timing_v2_letter.json")
    with open(timing_path, "w") as fh:
        json.dump({
            "fps": FPS, "lead": LEAD,
            "story_seconds": {"S23_start": 0.0, "S23_cut": round(cut_sec, 2),
                              "S23_cut2": round((f_cut2 - f0) / FPS, 2), "S23_end": round(LEAD + clip["secs"] + TAIL, 2)},
            "shots": [{"name": n, "beat": "S23", "first": a, "last": b} for n, a, b, _, _ in shots],
            "clips": [{"clip": clip["beat"], "beat": clip["beat"], "first": clip["f0"], "last": clip["f1"],
                       "wav": clip["wav"], "seconds": round(clip["secs"], 2), "placeholder": False}],
        }, fh, indent=1)
    print(f"Saved .blend to {blend_path}")
    print(f"Saved timing JSON to {timing_path}")
    print(f"v2 letter built successfully: {f1} frames total.")


def fcs_root(rig):
    return fcurves_of(rig.root)


if __name__ == "__main__":
    main()
