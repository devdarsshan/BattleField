"""v2 council film: beat S24 (the king doubts; meet Atan Burhagohain) in the competitor shot grammar.

Builds on the Ahom palace hall from v2_court_world.py / court_world.py.
Narration (S24, 14.61 s):
  "There was no such deal. But the king starts to wonder. Meet Atan Burhagohain, the chief minister.
   He tells the king the letter is a trick, meant to split them apart. The king listens."

Shots (4 short shots cut at the sentence pauses, using Claude's measured geometry):
  1. G  King Chakradhwaj on his raised seat holding the unrolled letter at chest height, frowning down at it (slow push in)
  2. G  Atan Burhagohain steps toward camera into a clear close shot (rot_z = -2.46, 3/4 front, chest-up, lens 50, grey beard)
  3. G  Two-shot: Atan at (-1.0, 8.7) on floor in front of dais (rot_z = -0.39), one hand raised speaking; King leaning forward (cam from -3.6, 8.9, 1.5, lens 32)
  4. G  Head and shoulders on King: lens 75 from (0.25, 9.3, 1.82) aimed at face (0.0, 11.12, 1.82); letter lowering into bottom edge, frown easing; Atan soft in background

Commands:
  bash bl.sh -b -P v2_council_film.py                                 build, save v2_council.blend, write renders/timing_v2_council.json
  bash bl.sh -b -P v2_council_film.py -- stills 60,180,270,360 [res=960x540 samples=16]   stills to renders/stills/council_fNNNN.jpg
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

import bpy                                       # noqa: E402
from mathutils import Vector                     # noqa: E402

import saraighat_kit as sk                       # noqa: E402,F401
import colachel_kit as kit                       # noqa: E402
import colachel_world as cw                      # noqa: E402
import saraighat_look as look                    # noqa: E402
import court_world as cwd                        # noqa: E402
import v2_court_world as w2                      # noqa: E402
import v2_council_world as wcoun                 # noqa: E402

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
BEAT = "S24"
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")
HX = cwd.HX
SENSOR = 36.0


# ------------------------------------------------------------------ audio timing helpers
def wav_seconds(path):
    try:
        with wave.open(path) as w:
            return w.getnframes() / w.getframerate()
    except Exception:
        return 14.61


def pauses(path, min_len=0.25):
    try:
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
    except Exception:
        return []


def get_cut_times(wav_path, total_wav_sec):
    """Find the sentence-break cut points in seconds from beat start (lead included)."""
    p = pauses(wav_path)
    # Measured by Claude for S24:
    # Cut 1: after sentence 2 ("...to wonder.") ~4.35s
    # Cut 2: after sentence 3 ("...chief minister.") ~8.30s
    # Cut 3: after sentence 4 ("...split them apart.") ~13.175s
    t_wav_cuts = [4.35, 8.30, 13.175]

    if p:
        for idx, target in enumerate([4.35, 8.30, 13.175]):
            candidates = [(s + e) / 2 for s, e in p if abs((s + e) / 2 - target) < 0.75]
            if candidates:
                t_wav_cuts[idx] = candidates[0]

    return [LEAD + tc for tc in t_wav_cuts]


def fr(t):
    return 1 + round(t * FPS)


# ------------------------------------------------------------------ animation fcurves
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
    """Create a tracked camera with smoothed linear keys and depth of field."""
    cd = bpy.data.cameras.new(name)
    cd.clip_start, cd.clip_end = 0.12, 3000.0
    cd.sensor_width = SENSOR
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
    if last < f1:
        cam.location, tgt.location, cd.lens = keys[-1][1], keys[-1][2], keys[-1][3]
        for o in (cam, tgt):
            o.keyframe_insert("location", frame=f1)
        cd.keyframe_insert("lens", frame=f1)
    for o in (cam, tgt, cd):
        set_all(o, "LINEAR")
    look.dof(cam, target=tgt, fstop=fstop)
    return cam, tgt


# ------------------------------------------------------------------ camera plans
def camera_specs(T_cuts, end_time):
    """Camera keys and settings for the 4 shots using Claude's measured geometry."""
    Hh = lambda x, y, z: Vector((HX + x, y, z))
    S_ = {}

    dur1 = T_cuts[0]
    dur2 = T_cuts[1] - T_cuts[0]
    dur3 = T_cuts[2] - T_cuts[1]
    dur4 = end_time - T_cuts[2]

    # Shot 1: King on raised seat holding unrolled letter at chest height, frowning down at it. Slow push in.
    S_["S24_G_king_doubts"] = dict(
        keys=[
            (0.0, Hh(0.30, 6.40, 1.35), Hh(0.00, 11.12, 1.55), 32),
            (dur1, Hh(0.15, 7.60, 1.40), Hh(0.00, 11.12, 1.55), 46),
        ],
        fstop=2.4,
    )

    # Shot 2: Atan introduction: camera in front of him, 3/4 front, chest-up, grey beard & calm face (lens 50, target at head height).
    S_["S24_G_atan_intro"] = dict(
        keys=[
            (0.0, Hh(-0.55, 4.30, 1.65), Hh(-1.20, 6.20, 1.65), 50),
            (dur2, Hh(-0.50, 4.50, 1.65), Hh(-1.20, 6.20, 1.65), 50),
        ],
        fstop=2.0,
    )

    # Shot 3: Two-shot from west side: Atan at (-1.0, 8.7), rot_z = -0.39; cam (-3.6, 8.9, 1.5) aimed at (-0.5, 9.7, 1.6), lens 32.
    S_["S24_G_twoshot_trick"] = dict(
        keys=[
            (0.0, Hh(-3.60, 8.90, 1.50), Hh(-0.50, 9.70, 1.60), 32),
            (dur3, Hh(-3.45, 9.15, 1.50), Hh(-0.50, 9.70, 1.60), 32),
        ],
        fstop=3.6,
    )

    # Shot 4: Close on King: lens 75 from (0.25, 9.3, 1.82) aimed at face (0.0, 11.12, 1.82); head & shoulders fill frame.
    S_["S24_G_king_listens"] = dict(
        keys=[
            (0.0, Hh(0.25, 9.30, 1.72), Hh(0.00, 11.12, 1.74), 60),
            (dur4, Hh(0.22, 9.45, 1.72), Hh(0.00, 11.12, 1.74), 60),
        ],
        fstop=2.0,
    )

    return S_


# ------------------------------------------------------------------ main build

FIG_PARTS = ("_body", "_armL", "_armR", "_armL_lo", "_armR_lo", "_legL", "_legR", "_legL_lo", "_legR_lo")


def soften_figures(bevel_width=0.03):
    """Round off the blocky figures (user request 2026-11-07): a small angle-limited bevel on every figure part, then one
    Catmull-Clark level; the bevel's extra edges stop the subdivision from shrinking faces and features. Smooth shading
    with a 60 deg sharp-angle split. Figure parts are the kit's <name>_body / _arm* / _leg* meshes (head is in _body)."""
    roots = {o.name[:-5] for o in bpy.data.objects if o.name.endswith("_body")}
    n = 0
    for o in bpy.data.objects:
        if o.type != "MESH" or not any(o.name == r + s for r in roots for s in FIG_PARTS):
            continue
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(60))
        b = o.modifiers.new("SoftBevel", "BEVEL")
        b.width, b.segments, b.limit_method = bevel_width, 1, "ANGLE"
        b.angle_limit, b.use_clamp_overlap = math.radians(30), True
        sd = o.modifiers.new("SoftSubd", "SUBSURF")
        sd.levels = sd.render_levels = 1
        sd.quality = 3
        n += 1
    print("soften_figures:", n, "parts", flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = [int(v) for v in args[args.index("stills") + 1].split(",")]
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1920x1080").split("x"))
    samples = int(opts.get("samples", 16 if stills else 32))

    wav_path = os.path.join(AUDIO, f"{BEAT}.wav")
    wav_sec = wav_seconds(wav_path)
    total_sec = LEAD + wav_sec + TAIL
    total_frames = max(MIN_CLIP, math.ceil(total_sec * FPS))

    t_cuts = get_cut_times(wav_path, wav_sec)
    f_cuts = [fr(t) for t in t_cuts]
    f_end = total_frames

    shots = [
        dict(name="S24_G_king_doubts", beat=BEAT, first=1, last=f_cuts[0] - 1),
        dict(name="S24_G_atan_intro", beat=BEAT, first=f_cuts[0], last=f_cuts[1] - 1),
        dict(name="S24_G_twoshot_trick", beat=BEAT, first=f_cuts[1], last=f_cuts[2] - 1),
        dict(name="S24_G_king_listens", beat=BEAT, first=f_cuts[2], last=f_end),
    ]

    blend_file = os.path.join(HERE, "v2_council.blend")
    if stills and opts.get("blend") and os.path.exists(blend_file):
        bpy.ops.wm.open_mainfile(filepath=blend_file)
        sc = bpy.context.scene
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.resolution_percentage = 100
        sc.eevee.taa_render_samples = samples
        shot_list = [dict(name=m.name, cam=m.camera, first=m.frame) for m in sorted(sc.timeline_markers, key=lambda m: m.frame)]
        for i, s in enumerate(shot_list):
            s["last"] = shot_list[i + 1]["first"] - 1 if i + 1 < len(shot_list) else f_end
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 92
        for f in stills:
            sc.frame_set(f)
            cur = [s for s in shot_list if s["first"] <= f <= s["last"]]
            if cur:
                sc.camera = cur[0]["cam"]
            sc.render.filepath = os.path.join(OUT, "stills", f"council_f{f:04d}.jpg")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s", flush=True)
        return

    print("BEAT S24: wav", round(wav_sec, 2), "s, total frames:", f_end)
    for s in shots:
        print("SHOT", s["name"], s["first"], s["last"], round((s["last"] - s["first"] + 1) / FPS, 2), "s")

    t0 = time.time()
    kit.reset_scene()
    sk.register_palette()
    sk.register_court_palette()

    sc = cw.setup_render(w, h, samples)
    sc.frame_start, sc.frame_end = 1, f_end
    root = sc.collection
    rig_c = kit.new_collection("Rig", root)

    # Lighting: bright warm daylight interior entering from the west door & windows
    sun = cw.scene_base(rig_c, sun_dir=cwd.HALL_SUN_DIR, sun_energy=7.5, haze_density=0.0)
    sun.data.color = (1.0, 0.92, 0.82)
    haze = bpy.data.objects.get("Haze")
    if haze:
        bpy.data.objects.remove(haze, do_unlink=True)

    wn = sc.world.node_tree
    ramp = next(n for n in wn.nodes if n.bl_idname == "ShaderNodeValToRGB").color_ramp
    ramp.elements[0].color = (*kit.srgb_to_linear((0.97, 0.94, 0.88)), 1)
    ramp.elements[1].color = (*kit.srgb_to_linear(look.SKY_DAY), 1)
    ramp.elements[2].color = (*kit.srgb_to_linear((0.66, 0.80, 0.96)), 1)
    bgn = next(n for n in wn.nodes if n.bl_idname == "ShaderNodeBackground")
    bgn.inputs["Strength"].default_value = 1.30

    # Build the hall and staged characters
    c_hall = kit.new_collection("CourtHall", root)
    hall_root = wcoun.build_hall(c_hall, rig_c, seed=5)

    # Balanced warm daylight interior light for hall lamps and area fills
    for ob in bpy.data.objects:
        if ob.type == "LIGHT":
            if ob.name.startswith("HallFill"):
                ob.data.energy = 160.0
                ob.data.color = (1.0, 0.94, 0.88)
            elif ob.name.startswith("ThroneSpot"):
                ob.data.energy = 420.0
                ob.data.color = (1.0, 0.95, 0.88)
            elif ob.name.startswith("DoorBounce"):
                ob.data.energy = 160.0
                ob.data.color = (1.0, 0.92, 0.82)
            elif ob.name.startswith("FireGlow"):
                ob.data.energy = 50.0
                ob.data.color = (1.0, 0.70, 0.40)

    F_shots = dict(shot1=1, shot2=f_cuts[0], shot3=f_cuts[1], shot4=f_cuts[2], end=f_end)
    people = wcoun.build_council_people(random.Random(7), F_shots, f_end)
    print("BUILD completed in", round(time.time() - t0, 1), "s")

    # Match S10/S11 court grade: clean bright warm daylight with uncrushed floor
    look.apply(sc, "outdoor")  # exposure=0.45, sat=1.15, contrast=2.0
    soften_figures()

    # Build cameras and timeline markers
    specs = camera_specs(t_cuts, total_sec)
    for s in shots:
        sp = specs[s["name"]]
        cam, tgt = make_camera(sc, "Cam_" + s["name"], sp["keys"], s["first"], s["last"], sp["fstop"])
        m = sc.timeline_markers.new(s["name"], frame=s["first"])
        m.camera = cam
        s["cam"] = cam

    sc.camera = shots[0]["cam"]
    bpy.context.view_layer.update()
    os.makedirs(OUT, exist_ok=True)

    # Stills mode
    if stills:
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 92
        for f in stills:
            sc.frame_set(f)
            cur = [s for s in shots if s["first"] <= f <= s["last"]]
            if cur:
                sc.camera = cur[0]["cam"]
            sc.render.filepath = os.path.join(OUT, "stills", f"council_f{f:04d}.jpg")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s", flush=True)
        return

    # Normal build
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=blend_file, compress=True)
    timing_data = {
        "fps": FPS,
        "lead": LEAD,
        "story_seconds": {
            "S24_start": 0.0,
            "S24_cut1": round(t_cuts[0], 2),
            "S24_cut2": round(t_cuts[1], 2),
            "S24_cut3": round(t_cuts[2], 2),
            "S24_end": round(total_sec, 2),
        },
        "shots": [dict(name=s["name"], beat=s["beat"], first=s["first"], last=s["last"]) for s in shots],
        "clips": [dict(clip=BEAT, beat=BEAT, first=1, last=f_end, wav=wav_path, seconds=round(wav_sec, 2), placeholder=False)],
    }
    with open(os.path.join(OUT, "timing_v2_council.json"), "w") as fh:
        json.dump(timing_data, fh, indent=1)

    print("v2 council film built:", f_end, "frames,", len(bpy.data.objects), "objects")


main()
