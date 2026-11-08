"""S08 (Garhgaon) and S10-S11 (the Ahom court hall) of the Battle of Saraighat as one timeline, saved as court_film.blend.

S08  "He takes the Ahom forts one by one, then Garhgaon, the Ahom capital. The king flees into the hills. Rain, disease and
      night raids wear the invaders down, but the Ahoms are beaten."
      Garhgaon (set C): high view of the palace on its plinth, the gate and the town; on "The king flees" the small royal
      party walks away up the forest road and the camera swings to it; then the light goes grey and the rain sweeps in
      (one continuous move, dry -> rain), tents are pitched, soldiers huddle, puddles spread.
S10  "The next king, Chakradhwaj Singha, stops paying and rebuilds his army. In sixteen sixty-seven, his nobles beg him to
      keep the peace. He decides to fight. For that, he needs a commander. Meet Lachit."
      The court hall (set D): the king on his throne, nobles kneeling and pleading, forest and sky through the openings;
      on "He decides to fight" the king rises, on "Meet Lachit" Lachit steps in from the side.
S11  "His father began life as a commoner and rose to one of the highest posts in the kingdom. Now the king makes Lachit
      the Borphukan, commander of the whole western frontier. Accounts say the king hands him a gold-handled sword, the
      hengdang."
      Lachit stands healthy among the watching nobles; on "Now the king makes Lachit the Borphukan" he steps up to the dais
      and kneels, the king comes down; on "hands him a gold-handled sword" the king holds out the hengdang and Lachit
      takes it. S08 is a cut from the map; S10 -> S11 is one continuous move in the hall (a cut from S08).

Headless:
  blender -b --factory-startup -P court_film.py                                     build + save court_film.blend + renders/timing_court.json
  blender -b --factory-startup -P court_film.py -- stills 100,200 [res=960x540 samples=16] [sets=both|garh|hall]   stills only
Beat timings come from audio/S08.wav, S10.wav, S11.wav; every visual event is keyed to the pauses found in them.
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
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat\blender"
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

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
BEATS = ["S08", "S10", "S11"]
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")


# ------------------------------------------------------------------ audio timing
def wav_seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def pauses(path, min_len=0.25):
    """Internal silences of a narration take: [(start, end)] in seconds from the start of the wav."""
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
    """The n longest internal pauses in time order = the sentence breaks (fallback: even split)."""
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
    """Global seconds (from frame 1) of the story beats found from the pauses in each take."""
    T = {}
    for beat, f0, f1, wav, secs in clips:
        t0 = (f0 - 1) / FPS
        T[beat + "_start"] = t0
        T[beat + "_end"] = f1 / FPS
        b = sentence_breaks(wav, {"S08": 2, "S10": 4, "S11": 2}[beat], secs)
        b = [(t0 + LEAD + s, t0 + LEAD + e) for s, e in b]
        if beat == "S08":
            T["s08_s2"], T["s08_s2_end"] = b[0][1], b[1][0]            # "The king flees ..." starts / ends
            T["s08_s3"] = b[1][1]                                      # "Rain, disease ..." starts
            T["s08_split"] = (b[1][0] + b[1][1]) / 2
        elif beat == "S10":
            T["s10_s2"] = b[0][1]                                      # "In sixteen sixty-seven, ..."
            T["s10_s3"], T["s10_split"] = b[1][1], (b[1][0] + b[1][1]) / 2   # "He decides to fight."
            T["s10_s4"] = b[2][1]                                      # "For that, he needs a commander."
            T["s10_s5"] = b[3][1]                                      # "Meet Lachit."
        else:
            T["s11_s2"], T["s11_split"] = b[0][1], (b[0][0] + b[0][1]) / 2   # "Now the king makes Lachit ..."
            T["s11_s3"] = b[1][1]                                      # "Accounts say the king hands him ..."
            T["s11_hand"] = b[1][1] + 1.65                             # "... hands him a gold-handled sword"
            T["s11_hengdang"] = b[1][1] + 3.7                          # "the hengdang"
    return T


def fr(t):
    return 1 + round(t * FPS)


# ------------------------------------------------------------------ camera
def camera_keys(T):
    """[(global seconds, camera position, look-at point, lens mm)] for the whole timeline (hall coordinates are offset by
    cwd.HX)."""
    s8 = T["S08_start"]
    s10, s11 = T["S10_start"], T["S11_start"]
    H = lambda x, y, z: Vector((cwd.HX + x, y, z))
    keys = [
        # S08: the high view of Garhgaon; drift in toward the gate and swing to the hill road with the royal party
        (s8 + 0.0,  Vector((-19, -34, 10.5)), Vector((6, 6, 8.2)), 24),
        (s8 + 4.4,  Vector((-18.5, -33.5, 10.4)), Vector((7, 5.5, 8.0)), 24),
        (s8 + 7.7,  Vector((-18, -33, 10.3)), Vector((8.5, 5, 7.8)), 24),
        (T["s08_s2_end"], Vector((-17.5, -32.5, 10.2)), Vector((9.5, 4.5, 7.6)), 24),
        (T["S08_end"] - 0.05, Vector((-17, -32, 10.1)), Vector((10, 4.5, 7.5)), 24),
        # S10: the hall, seen from the east aisle: a 3/4 view of the king with the pleading nobles, then across to the
        # standing king and Lachit striding in from the right, then back down the hall for S11
        (s10 + 0.0,  H(5.4, -1.2, 1.6), H(0.3, 10.0, 1.5), 40),
        (s10 + 5.0,  H(5.4, -1.0, 1.6), H(0.3, 10.0, 1.5), 40),
        (T["s10_s2"], H(5.4, -0.8, 1.6), H(0.3, 10.0, 1.5), 40),
        (T["s10_s3"] - 0.3, H(5.4, -0.8, 1.62), H(0.3, 10.1, 1.6), 40),
        (T["s10_s3"] + 1.6, H(1.5, -1.8, 1.65), H(3.0, 7.0, 1.65), 30),
        (T["s10_s5"] + 1.0, H(1.5, -1.8, 1.65), H(3.0, 6.8, 1.65), 30),
        (T["S10_end"] - 0.05, H(0.3, -5.0, 1.55), H(0.0, 5.2, 1.6), 24),
        # S11: the long-hall view with Lachit in the aisle, then a slow move round to the kneeling pair seen from the east
        (s11 + 0.0,  H(0.3, -5.0, 1.55), H(0.0, 5.2, 1.6), 24),
        (T["s11_s2"], H(1.0, -3.4, 1.6), H(0.2, 3.0, 1.55), 24),
        (T["s11_s2"] + 1.4, H(1.3, -1.4, 1.6), H(0.2, 4.0, 1.5), 26),
        (T["s11_s2"] + 3.8, H(1.8, 3.0, 1.55), H(0.1, 5.6, 1.3), 26),
        (T["s11_s3"] - 1.0, H(2.4, 4.6, 1.5), H(0.0, 6.5, 1.25), 26),
        (T["S11_end"] - 0.05, H(3.2, 6.6, 1.45), H(0.0, 6.65, 1.15), 28),
    ]
    return keys


def _fcurves(ob_or_data):
    ad = ob_or_data.animation_data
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


def set_interp(ob_or_data, frames, kind="CONSTANT"):
    for fc in _fcurves(ob_or_data):
        for kp in fc.keyframe_points:
            if round(kp.co[0]) in frames:
                kp.interpolation = kind


def make_camera(sc, keys, end, cut_frame):
    cd = bpy.data.cameras.new("CourtCam")
    cd.clip_start, cd.clip_end = 0.15, 3000.0
    cam = bpy.data.objects.new("CourtCam", cd)
    sc.collection.objects.link(cam)
    tgt = bpy.data.objects.new("CourtCamTarget", None)
    sc.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    frames = []
    for t, pos, look_at, lens in keys:
        f = min(fr(t), end)
        cam.location, tgt.location, cd.lens = pos, look_at, lens
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
        cd.keyframe_insert("lens", frame=f)
        frames.append(f)
    # hold the last S08 key until the cut, then jump: constant interpolation on the key before the cut
    before = max(f for f in frames if f < cut_frame)
    for o in (cam, tgt, cd):
        set_interp(o, {before})
    return cam, tgt


# ------------------------------------------------------------------ lighting and grade
def setup_sky_and_sun(rig_c):
    """The film's sky + sun (colachel_world.scene_base) with the clear Saraighat sky ramp; no haze volume at this scale."""
    sun = cw.scene_base(rig_c, sun_dir=(0.55, 0.62, -0.5), sun_energy=7.0, haze_density=0.0)
    haze = bpy.data.objects.get("Haze")
    if haze:
        bpy.data.objects.remove(haze, do_unlink=True)
    w = bpy.context.scene.world.node_tree
    ramp = next(n for n in w.nodes if n.bl_idname == "ShaderNodeValToRGB").color_ramp
    ramp.elements[0].color = (*kit.srgb_to_linear((0.97, 0.94, 0.88)), 1)
    ramp.elements[1].color = (*kit.srgb_to_linear(look.SKY_DAY), 1)
    ramp.elements[2].color = (*kit.srgb_to_linear((0.66, 0.80, 0.96)), 1)
    sun.data.angle = math.radians(6.0)
    sun.data.color = (1.0, 0.80, 0.55)
    return sun


def key_cut_lighting(sun, cut_frame, hall_dir, hall_energy=7.5, hall_colour=(1.0, 0.80, 0.55), prev="rain"):
    """At the cut to the hall: sun direction / energy, sky strength and the interior grade jump (constant keys)."""
    d0 = sun.rotation_euler.copy()
    for f in (cut_frame - 1,):
        sun.keyframe_insert("rotation_euler", frame=f)
    sun.rotation_euler = Vector(hall_dir).normalized().to_track_quat("-Z", "Y").to_euler()
    sun.keyframe_insert("rotation_euler", frame=cut_frame)
    sun.data.energy = hall_energy
    sun.data.keyframe_insert("energy", frame=cut_frame)
    sun.data.color = hall_colour
    sun.data.keyframe_insert("color", frame=cut_frame)
    storm = bpy.context.scene.world.node_tree.nodes["StormMix"]
    storm.inputs["Factor"].default_value = 0.0
    storm.inputs["Factor"].keyframe_insert("default_value", frame=cut_frame)
    bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.bl_idname == "ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.15
    bg.inputs["Strength"].keyframe_insert("default_value", frame=cut_frame)
    # the colour grade: the interior values of saraighat_look, from the cut on
    sc = bpy.context.scene
    L = look.LOOKS["interior"]
    sc.view_settings.exposure = look.LOOKS[prev]["exposure"]
    sc.view_settings.keyframe_insert("exposure", frame=cut_frame - 1)
    sc.view_settings.exposure = L["exposure"]
    sc.view_settings.keyframe_insert("exposure", frame=cut_frame)
    ng = sc.compositing_node_group
    hs = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeHueSat")
    bc = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeBrightContrast")
    for node, name, a, b in ((hs, "Saturation", look.LOOKS[prev]["sat"], L["sat"]),
                             (bc, "Contrast", look.LOOKS[prev]["contrast"], L["contrast"])):
        sock = node.inputs[name]
        sock.default_value = a
        sock.keyframe_insert("default_value", frame=cut_frame - 1)
        sock.default_value = b
        sock.keyframe_insert("default_value", frame=cut_frame)
    for o in (sun, sun.data, storm.id_data, sc, ng):
        try:
            set_interp(o, {cut_frame - 1, cut_frame})
        except Exception:                                                       # noqa: BLE001
            pass


def key_rain_grade(F):
    """During the dry -> rain change nudge the compositor saturation / exposure from the 'outdoor' to the 'rain' values."""
    sc = bpy.context.scene
    ng = sc.compositing_node_group
    hs = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeHueSat")
    a, b = look.LOOKS["outdoor"], look.LOOKS["rain"]
    sock = hs.inputs["Saturation"]
    for f, v in ((F["light0"], a["sat"]), (F["light1"], b["sat"])):
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
    for f, v in ((F["light0"], a["exposure"]), (F["light1"], b["exposure"])):
        sc.view_settings.exposure = v
        sc.view_settings.keyframe_insert("exposure", frame=f)


# ------------------------------------------------------------------ main
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = [int(v) for v in args[args.index("stills") + 1].split(",")]
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1920x1080").split("x"))
    samples = int(opts.get("samples", 16 if stills else 32))
    sets = opts.get("sets", "both")

    clips = timed_clips()
    end = clips[-1][2]
    T = story_times(clips)
    cut = clips[1][1]
    print("CLIPS", [(c[0], c[1], c[2], round(c[4], 2)) for c in clips])
    print("STORY", {k: round(v, 2) for k, v in T.items()})

    t0 = time.time()
    kit.reset_scene()
    sk.register_palette()
    sk.register_court_palette()
    sc = cw.setup_render(w, h, samples)
    sc.frame_start, sc.frame_end = 1, end
    root = sc.collection
    rig_c = kit.new_collection("Rig", root)
    sun = setup_sky_and_sun(rig_c)

    keys = camera_keys(T)
    gw.CAMERA_PATH[:] = [(p.x, p.y, p.z) for t, p, l, n in keys if t < T["S08_end"]]
    F = dict(walk0=fr(T["s08_s2"] - 0.7), light0=fr(T["s08_s2"] + 0.2), rain_on=fr(T["s08_s2_end"]),
             light1=fr(T["s08_s3"] + 2.8), tents0=fr(T["s08_s3"] + 0.2), tents1=fr(T["s08_s3"] + 2.6))
    F["end"] = clips[0][2]
    info_g = info_h = None
    if sets in ("both", "garh"):
        info_g = gw.build(kit.new_collection("Garhgaon", root), F, clips[0][2])
        gw.animate_walkers(info_g, F, clips[0][2])
        gw.key_lighting(F, info_g)
        key_rain_grade_needed = True
    if sets in ("both", "hall"):
        Fh = dict(rise=fr(T["s10_s3"]), lachit_go=fr(T["s10_s5"] - 0.4), king_down=fr(T["s11_s2"] + 0.5),
                  lachit_walk2=fr(T["s11_s2"] + 0.2), hand0=fr(T["s11_s3"] + 0.9), hand1=fr(T["s11_s3"] + 2.0),
                  hand_end=fr(T["S11_end"] - 0.5), start=cut, end=end, s10_end=clips[1][2],
                  s11_start=clips[2][1])
        info_h = cwd.build(kit.new_collection("CourtHall", root), Fh, rig_c)
    print("BUILD seconds", round(time.time() - t0, 1))

    look.apply(sc, "outdoor")
    if sets in ("both", "garh"):
        key_rain_grade(F)
    if sets in ("both", "hall"):
        key_cut_lighting(sun, cut, cwd.HALL_SUN_DIR, hall_energy=cwd.HALL_SUN_ENERGY, hall_colour=cwd.HALL_SUN_COLOUR,
                         prev="rain" if sets == "both" else "outdoor")

    cam, tgt = make_camera(sc, keys, end, cut)
    sc.camera = cam
    for beat, f0, f1, wav, secs in clips:
        sc.timeline_markers.new(beat, frame=f0)
    sc.timeline_markers.new("S08b", frame=fr(T["s08_split"]))
    sc.timeline_markers.new("S10b", frame=fr(T["s10_split"]))
    sc.timeline_markers.new("S11b", frame=fr(T["s11_split"]))
    bpy.context.view_layer.update()
    os.makedirs(OUT, exist_ok=True)

    if opts.get("savefull"):
        sc.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "court_film.blend"), compress=True, copy=True)
        halves0 = {"S08": T["s08_split"], "S10": T["s10_split"], "S11": T["s11_split"]}
        with open(os.path.join(OUT, "timing_court.json"), "w") as fh:
            json.dump({"fps": FPS, "lead": LEAD,
                       "story_seconds": {k: round(v, 2) for k, v in T.items()},
                       "clips": [dict(clip=b, beat=b, first=f0, last=f1, wav=wv, seconds=round(sv, 2), placeholder=False,
                                      split_frame=fr(halves0[b]))
                                 for b, f0, f1, wv, sv in clips]}, fh, indent=1)
    if opts.get("save"):
        sc.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "renders", "court_probe.blend"), compress=False, copy=True)
    if stills:
        sc.render.image_settings.file_format = "PNG"
        for f in stills:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, f"cf_f{f:04d}.png")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s")
        return

    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "court_film.blend"), compress=True)
    halves = {"S08": T["s08_split"], "S10": T["s10_split"], "S11": T["s11_split"]}
    with open(os.path.join(OUT, "timing_court.json"), "w") as fh:
        json.dump({"fps": FPS, "lead": LEAD,
                   "story_seconds": {k: round(v, 2) for k, v in T.items()},
                   "clips": [dict(clip=b, beat=b, first=f0, last=f1, wav=wv, seconds=round(s, 2), placeholder=False,
                                  split_frame=fr(halves[b]))
                             for b, f0, f1, wv, s in clips]}, fh, indent=1)
    print("court film built:", end, "frames", len(bpy.data.objects), "objects")


main()
