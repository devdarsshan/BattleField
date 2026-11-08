"""v2 court film: S08 (Garhgaon), S10 and S11 (the Ahom hall) as one timeline in the competitor shot grammar.

Shots (one camera each, switched by timeline markers bound to cameras; cuts at the sentence breaks of each wav):
  S08  H  green Mughal troops massed at the palace gate     "He takes the Ahom forts one by one, then Garhgaon..."
       G  the king under a red umbrella leaves by the forest road      "The king flees into the hills."
       G  rain: tents sag, soldiers huddle                      "Rain, disease and night raids ..."
  S10  G  the king on his raised seat                           "The next king, Chakradhwaj Singha, ..."
       G  nobles kneeling and pleading                          "In sixteen sixty-seven, his nobles beg ..."
       G  the king stands                                       "He decides to fight. For that, he needs a commander."
       G  Lachit steps forward from the side                    "Meet Lachit."
  S11  G  Lachit walks up the hall to the king                  "His father began life as a commoner ..."
       G  Lachit kneels, the king makes him Borphukan           "Now the king makes Lachit the Borphukan, ..."
       G  the king holds out the hengdang                       "Accounts say the king hands him a gold-handled sword"
       G  close on the sword in Lachit's hands                  "the hengdang"

  bash bl.sh -b -P v2_court_film.py                                 build, save v2_court.blend, write renders/timing_v2_court.json
  bash bl.sh -b -P v2_court_film.py -- stills 100,200 [res=960x540 samples=16]   stills to renders/stills/court_fNNNN.jpg
"""
import json
import math
import os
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

import bpy                                       # noqa: E402
from mathutils import Vector                     # noqa: E402

import saraighat_kit as sk                       # noqa: E402,F401
import colachel_kit as kit                       # noqa: E402
import colachel_world as cw                      # noqa: E402
import saraighat_look as look                    # noqa: E402
import garhgaon_world as gw                      # noqa: E402
import court_world as cwd                        # noqa: E402
import v2_court_world as w2                      # noqa: E402

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
BEATS = ["S08", "S10", "S11"]
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")
HX = cwd.HX
SENSOR = 36.0


# ------------------------------------------------------------------ audio timing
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


def sentence_breaks(path, n_breaks, secs):
    p = pauses(path)
    top = sorted(sorted(p, key=lambda q: q[0] - q[1])[:n_breaks])
    if len(top) < n_breaks:
        top = [(secs * (k + 1) / (n_breaks + 1) - 0.2, secs * (k + 1) / (n_breaks + 1) + 0.2) for k in range(n_breaks)]
    return top


def timed_clips():
    out, f0 = [], 1
    for beat in BEATS:
        wav = os.path.join(AUDIO, f"{beat}.wav")
        secs = wav_seconds(wav)
        n = max(MIN_CLIP, math.ceil((LEAD + secs + TAIL) * FPS))
        out.append((beat, f0, f0 + n - 1, wav, secs))
        f0 += n
    return out


def story_times(clips):
    """Global seconds of each sentence start (word starts), found from the pauses of each take."""
    T = {}
    for beat, f0, f1, wav, secs in clips:
        t0 = (f0 - 1) / FPS
        T[beat + "_start"] = t0
        T[beat + "_end"] = f1 / FPS
        nb = {"S08": 2, "S10": 4, "S11": 2}[beat]
        b = [(t0 + LEAD + s, t0 + LEAD + e) for s, e in sentence_breaks(wav, nb, secs)]
        for i, (s, e) in enumerate(b):
            T[f"{beat}_s{i + 2}"] = e                      # start of sentence i+2
            T[f"{beat}_gap{i + 1}"] = (s + e) / 2
    return T


def fr(t):
    return 1 + round(t * FPS)


# ------------------------------------------------------------------ shots
def shot_plan(T):
    """[(name, beat, t_start)] in time order; each shot lasts until the next one (the last until its beat's end)."""
    return [
        ("S08_H_army",      "S08", T["S08_start"]),
        ("S08_G_king",      "S08", T["S08_s2"] - 0.25),
        ("S08_G_rain",      "S08", T["S08_s3"] - 0.3),
        ("S10_G_king",      "S10", T["S10_start"]),
        ("S10_G_nobles",    "S10", T["S10_s2"] - 0.2),
        ("S10_G_rise",      "S10", T["S10_s3"] - 0.2),
        ("S10_G_lachit",    "S10", T["S10_s5"] - 0.85),
        ("S11_G_walk",      "S11", T["S11_start"]),
        ("S11_G_kneel",     "S11", T["S11_s2"] - 0.2),
        ("S11_G_sword",     "S11", T["S11_s3"] - 0.2),
        ("S11_G_close",     "S11", T["S11_s3"] + 2.65),
    ]


def walk_point(path, s):
    """Point at distance s along a polyline and its unit tangent."""
    pts = [Vector((x, y, 0)) for x, y in path]
    for a, b in zip(pts, pts[1:]):
        d = (b - a).length
        if s <= d:
            return a.lerp(b, s / d), (b - a).normalized()
        s -= d
    return pts[-1], (pts[-1] - pts[-2]).normalized()


def camera_specs(T, plan, F):
    """name -> dict(keys=[(dt, pos, target, lens)], fstop, env). dt is seconds from the shot start; hall coordinates are
    local (offset by HX here)."""
    Hh = lambda x, y, z: Vector((HX + x, y, z))
    S_ = {}
    t_party0 = T["S08_s2"] - 0.25
    # S08 G king: side-on tracking from the right of the road, the palace and gate behind
    k0 = []
    for dt in (0.0, 1.6, 3.2):
        s = (dt + 0.35) * 1.55
        p, tg = walk_point(w2_path, s)
        right = Vector((tg.y, -tg.x, 0))
        cam = p + right * 7.8 + tg * 0.6 + Vector((0, 0, 1.4))
        tgt = p + tg * 0.9 + Vector((0, 0, 1.3))
        k0.append((dt, cam, tgt, 29))
    S_["S08_G_king"] = dict(keys=k0, fstop=2.2, env="garh_dry")
    S_["S08_H_army"] = dict(keys=[(0.0, Vector((-14, -62, 44)), Vector((1, -21, 2.0)), 42),
                                  (8.0, Vector((-10, -60, 42)), Vector((2, -20, 2.0)), 42)], fstop=1.0, env="garh_dry")
    S_["S08_G_rain"] = dict(keys=[(0.0, Vector((28.0, -34.5, 1.15)), Vector((35.0, -27.5, 1.35)), 30),
                                  (7.0, Vector((28.8, -33.5, 1.15)), Vector((35.5, -27.5, 1.35)), 30)], fstop=2.2, env="garh_rain")
    S_["S10_G_king"] = dict(keys=[(0.0, Hh(0.5, 6.6, 1.3), Hh(0.05, 11.1, 1.8), 46),
                                  (7.6, Hh(0.3, 7.4, 1.35), Hh(0.05, 11.1, 1.85), 46)], fstop=2.2, env="hall")
    S_["S10_G_nobles"] = dict(keys=[(0.0, Hh(-2.4, 8.7, 1.4), Hh(0.2, 5.4, 1.0), 30),
                                    (4.6, Hh(-2.0, 8.3, 1.35), Hh(0.3, 5.4, 1.0), 30)], fstop=2.2, env="hall")
    S_["S10_G_rise"] = dict(keys=[(0.0, Hh(-2.7, 7.2, 1.5), Hh(0.2, 10.2, 1.7), 30),
                                  (3.9, Hh(-2.4, 7.6, 1.5), Hh(0.2, 10.2, 1.72), 30)], fstop=2.2, env="hall")
    S_["S10_G_lachit"] = dict(keys=[(0.0, Hh(1.3, 5.2, 1.4), Hh(-4.2, 7.3, 1.4), 40),
                                    (3.0, Hh(1.3, 5.2, 1.4), Hh(-1.4, 6.4, 1.4), 40)], fstop=2.2, env="hall")
    S_["S11_G_walk"] = dict(keys=[(0.0, Hh(0.8, -7.2, 1.3), Hh(0.0, 8.5, 1.4), 32),
                                  (7.5, Hh(0.8, 1.6, 1.3), Hh(0.0, 8.5, 1.4), 32)], fstop=2.2, env="hall")
    S_["S11_G_kneel"] = dict(keys=[(0.0, Hh(3.8, 6.5, 1.15), Hh(0.0, 6.9, 1.3), 28),
                                   (6.2, Hh(3.3, 6.6, 1.15), Hh(0.0, 6.9, 1.3), 28)], fstop=2.2, env="hall")
    S_["S11_G_sword"] = dict(keys=[(0.0, Hh(-2.6, 5.3, 1.25), Hh(0.0, 7.0, 1.15), 30),
                                   (2.8, Hh(-2.3, 5.5, 1.25), Hh(0.0, 7.0, 1.15), 30)], fstop=2.2, env="hall")
    S_["S11_G_close"] = dict(keys=[(0.0, Hh(-1.8, 5.1, 1.1), Hh(0.0, 6.6, 1.0), 34),
                                   (2.6, Hh(-1.5, 5.3, 1.08), Hh(0.0, 6.6, 0.98), 34)], fstop=2.2, env="hall")
    return S_


# ------------------------------------------------------------------ animation helpers
def _fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


def set_all(idb, kind):
    for fc in _fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = kind


def make_camera(sc, name, keys, f0, f1, fstop):
    cd = bpy.data.cameras.new(name)
    cd.clip_start, cd.clip_end = 0.12, 3000.0
    cd.sensor_width = SENSOR                           # a big sensor: the same field of view, a much shallower depth of field
    keys = [(dt, p, l, ln * SENSOR / 36.0) for dt, p, l, ln in keys]
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_T", None)
    tgt.empty_display_size = 0.2
    sc.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    for dt, pos, look_at, lens in keys:
        f = min(f0 + round(dt * FPS), f1)
        cam.location, tgt.location, cd.lens = pos, look_at, lens
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
        cd.keyframe_insert("lens", frame=f)
    last = f0 + round(keys[-1][0] * FPS)
    if last < f1:                                     # hold the last key to the cut with a gentle continued drift
        cam.location, tgt.location, cd.lens = keys[-1][1], keys[-1][2], keys[-1][3]
        for o in (cam, tgt):
            o.keyframe_insert("location", frame=f1)
        cd.keyframe_insert("lens", frame=f1)
    for o in (cam, tgt, cd):
        set_all(o, "LINEAR")
    set_dof(cam, tgt, fstop)
    return cam, tgt


def set_dof(cam, target, fstop):
    look.dof(cam, target=target, fstop=fstop)


# ------------------------------------------------------------------ environments (keyed at the cuts, constant)
ENVS = {
    "garh_dry":  dict(sun_dir=(0.55, 0.62, -0.50), energy=6.5, colour=(1.0, 0.82, 0.60), storm=0.0, bg=1.0,
                      mode="outdoor", rain=0.0, cloud=(0.96, 0.96, 0.98), wet=0.0, angle=6.0),
    "garh_rain": dict(sun_dir=(0.45, 0.55, -0.70), energy=2.6, colour=(0.92, 0.95, 1.0), storm=0.72, bg=1.25,
                      mode="rain", rain=0.42, cloud=(0.58, 0.62, 0.68), wet=1.0, angle=14.0),
    "hall":      dict(sun_dir=cwd.HALL_SUN_DIR, energy=cwd.HALL_SUN_ENERGY, colour=(1.0, 0.89, 0.72), storm=0.0, bg=1.15,
                      mode="interior", rain=0.0, cloud=(0.96, 0.96, 0.98), wet=0.0, angle=6.0),
}
WET_GROUND = dict(gw.WET_GROUND)
WET_GROUND.update({"yard": (0.52, 0.38, 0.23), "yard_dk": (0.46, 0.32, 0.20), "yard_lt": (0.58, 0.43, 0.27),
                   "yard_edge": (0.38, 0.34, 0.20)})


def _lerp3(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def key_env(frame, env, sun, sc, hs, bc, storm, bg, rain_mat, cloud_mat, puddles, dry_ground):
    E = ENVS[env]
    sun.rotation_euler = Vector(E["sun_dir"]).normalized().to_track_quat("-Z", "Y").to_euler()
    sun.keyframe_insert("rotation_euler", frame=frame)
    sun.data.energy = E["energy"]
    sun.data.keyframe_insert("energy", frame=frame)
    sun.data.color = E["colour"]
    sun.data.keyframe_insert("color", frame=frame)
    sun.data.angle = math.radians(E["angle"])
    sun.data.keyframe_insert("angle", frame=frame)
    storm.inputs["Factor"].default_value = E["storm"]
    storm.inputs["Factor"].keyframe_insert("default_value", frame=frame)
    bg.inputs["Strength"].default_value = E["bg"]
    bg.inputs["Strength"].keyframe_insert("default_value", frame=frame)
    L = look.LOOKS[E["mode"]]
    sc.view_settings.exposure = L["exposure"]
    sc.view_settings.keyframe_insert("exposure", frame=frame)
    hs.inputs["Saturation"].default_value = L["sat"]
    hs.inputs["Saturation"].keyframe_insert("default_value", frame=frame)
    bc.inputs["Contrast"].default_value = L["contrast"]
    bc.inputs["Contrast"].keyframe_insert("default_value", frame=frame)
    rb = rain_mat.node_tree.nodes["Principled BSDF"]
    rb.inputs["Alpha"].default_value = E["rain"]
    rb.inputs["Alpha"].keyframe_insert("default_value", frame=frame)
    cb = cloud_mat.node_tree.nodes["Principled BSDF"]
    for sock in ("Base Color", "Emission Color"):
        cb.inputs[sock].default_value = (*kit.srgb_to_linear(E["cloud"]), 1)
        cb.inputs[sock].keyframe_insert("default_value", frame=frame)
    for name, dry in dry_ground.items():
        m = bpy.data.materials.get(name)
        if not m:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        col = _lerp3(dry, WET_GROUND[name], E["wet"])
        b.inputs["Base Color"].default_value = (*kit.srgb_to_linear(col), 1)
        b.inputs["Base Color"].keyframe_insert("default_value", frame=frame)
    for p in puddles:
        p.hide_render = E["wet"] < 0.5
        p.keyframe_insert("hide_render", frame=frame)


# ------------------------------------------------------------------ main
w2_path = [(26.0, -8.5), (33, -3), (38, 8), (46, 20), (58, 31), (74, 40), (94, 50), (118, 66)]


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = [int(v) for v in args[args.index("stills") + 1].split(",")]
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1920x1080").split("x"))
    samples = int(opts.get("samples", 16 if stills else 32))

    clips = timed_clips()
    end = clips[-1][2]
    T = story_times(clips)
    plan = shot_plan(T)
    if stills and opts.get("blend") and os.path.exists(os.path.join(HERE, "v2_court.blend")):
        bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "v2_court.blend"))
        sc = bpy.context.scene
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.resolution_percentage = 100
        sc.eevee.taa_render_samples = samples
        shots = [dict(name=m.name, cam=m.camera, first=m.frame) for m in sorted(sc.timeline_markers, key=lambda m: m.frame)]
        for i, s in enumerate(shots):
            s["last"] = shots[i + 1]["first"] - 1 if i + 1 < len(shots) else end
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 92
        for f in stills:
            sc.frame_set(f)
            cur = [s for s in shots if s["first"] <= f <= s["last"]]
            if cur:
                sc.camera = cur[0]["cam"]
            sc.render.filepath = os.path.join(OUT, "stills", f"court_f{f:04d}.jpg")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s")
        return
    print("CLIPS", [(c[0], c[1], c[2], round(c[4], 2)) for c in clips])
    print("STORY", {k: round(v, 2) for k, v in T.items()})
    # shot frame ranges
    shots = []
    for i, (name, beat, t) in enumerate(plan):
        f0 = fr(t)
        f1 = (fr(plan[i + 1][2]) - 1) if i + 1 < len(plan) else end
        shots.append(dict(name=name, beat=beat, first=f0, last=f1))
    for s in shots:
        print("SHOT", s["name"], s["first"], s["last"], round((s["last"] - s["first"] + 1) / FPS, 2), "s")

    t0 = time.time()
    kit.reset_scene()
    sk.register_palette()
    sk.register_court_palette()
    sc = cw.setup_render(w, h, samples)
    sc.frame_start, sc.frame_end = 1, end
    root = sc.collection
    rig_c = kit.new_collection("Rig", root)
    sun = cw.scene_base(rig_c, sun_dir=(0.55, 0.62, -0.5), sun_energy=6.5, haze_density=0.0)
    haze = bpy.data.objects.get("Haze")
    if haze:
        bpy.data.objects.remove(haze, do_unlink=True)
    wn = sc.world.node_tree
    ramp = next(n for n in wn.nodes if n.bl_idname == "ShaderNodeValToRGB").color_ramp
    ramp.elements[0].color = (*kit.srgb_to_linear((0.97, 0.94, 0.88)), 1)
    ramp.elements[1].color = (*kit.srgb_to_linear(look.SKY_DAY), 1)
    ramp.elements[2].color = (*kit.srgb_to_linear((0.66, 0.80, 0.96)), 1)
    storm = wn.nodes["StormMix"]
    bgn = next(n for n in wn.nodes if n.bl_idname == "ShaderNodeBackground")

    byname = {s["name"]: s for s in shots}
    F = dict(h_end=byname["S08_G_king"]["first"], party0=byname["S08_G_king"]["first"] - 8, end=end)
    info_g = w2.build_garhgaon(kit.new_collection("Garhgaon", root), rig_c, F, end)
    s10 = [s for s in shots if s["beat"] == "S10"]
    s11 = [s for s in shots if s["beat"] == "S11"]
    clip = {c[0]: c for c in clips}
    Fh = dict(nobles=byname["S10_G_nobles"]["first"], rise=byname["S10_G_rise"]["first"] + round(0.2 * FPS),
              lachit_go=byname["S10_G_lachit"]["first"] + 6,
              s10_end=clip["S10"][2], s11_start=clip["S11"][1],
              kneel=byname["S11_G_kneel"]["first"],
              hand0=byname["S11_G_sword"]["first"] + 18, hand1=byname["S11_G_sword"]["first"] + 60, end=end)
    info_h = w2.build_hall(kit.new_collection("CourtHall", root), rig_c, Fh, end)
    for ob in bpy.data.objects:                       # natural, not neon: calmer warm interior light
        if ob.type == "LIGHT" and ob.name.startswith(("HallFill", "ThroneSpot", "DoorBounce")):
            ob.data.color = (1.0, 0.86, 0.66) if ob.name.startswith("HallFill") else (1.0, 0.90, 0.76)
        if ob.type == "LIGHT" and ob.name.startswith("FireGlow"):
            ob.data.color = (1.0, 0.68, 0.38)
    print("BUILD seconds", round(time.time() - t0, 1), "soldiers", info_g["n_soldiers"])

    # the weather and light, keyed constant at each shot's first frame
    look.apply(sc, "outdoor")
    ng = sc.compositing_node_group
    hs = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeHueSat")
    bc = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeBrightContrast")
    rain_mat = bpy.data.materials["rain_v2"]
    cloud_mat = kit.mat("cloud")
    cb = cloud_mat.node_tree.nodes["Principled BSDF"]
    cb.inputs["Emission Strength"].default_value = 0.8
    dry_ground = {k: kit.PALETTE[k] for k in WET_GROUND if k in kit.PALETTE}
    specs = camera_specs(T, plan, F)
    for s in shots:
        key_env(s["first"], specs[s["name"]]["env"], sun, sc, hs, bc, storm, bgn, rain_mat, cloud_mat, info_g["puddles"],
                dry_ground)
    for idb in (sun, sun.data, storm.id_data, sc, ng, rain_mat.node_tree, cloud_mat.node_tree,
                *[bpy.data.materials[k].node_tree for k in dry_ground if k in bpy.data.materials], *info_g["puddles"]):
        try:
            set_all(idb, "CONSTANT")
        except Exception:                                                      # noqa: BLE001
            pass

    # cameras and markers
    for s in shots:
        sp = specs[s["name"]]
        cam, tgt = make_camera(sc, "Cam_" + s["name"], sp["keys"], s["first"], s["last"], sp["fstop"])
        m = sc.timeline_markers.new(s["name"], frame=s["first"])
        m.camera = cam
        s["cam"] = cam
    sc.camera = shots[0]["cam"]
    for beat, f0, f1, wav, secs in clips:
        pass
    bpy.context.view_layer.update()
    os.makedirs(OUT, exist_ok=True)

    def render_stills(frames):
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 92
        for f in frames:
            sc.frame_set(f)
            cur = [s for s in shots if s["first"] <= f <= s["last"]]
            if cur:
                sc.camera = cur[0]["cam"]
            sc.render.filepath = os.path.join(OUT, "stills", f"court_f{f:04d}.jpg")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s")

    if stills:
        render_stills(stills)
        return
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "v2_court.blend"), compress=True)
    with open(os.path.join(OUT, "timing_v2_court.json"), "w") as fh:
        json.dump({"fps": FPS, "lead": LEAD,
                   "story_seconds": {k: round(v, 2) for k, v in T.items()},
                   "shots": [dict(name=s["name"], beat=s["beat"], first=s["first"], last=s["last"]) for s in shots],
                   "clips": [dict(clip=b, beat=b, first=f0, last=f1, wav=wv, seconds=round(sv, 2), placeholder=False)
                             for b, f0, f1, wv, sv in clips]}, fh, indent=1)
    print("v2 court film built:", end, "frames", len(bpy.data.objects), "objects")


main()
