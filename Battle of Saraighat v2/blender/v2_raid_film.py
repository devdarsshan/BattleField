"""Saraighat v2, set 'raid': Beat S22 (night raids on the Mughal camp) as one timeline,
saved as v2_raid.blend, with renders/timing_v2_raid.json.

Narration (S22, 14.7 s):
  "After Alaboi, the Ahoms go back to night attacks. Small parties strike the Mughal camps in the dark and
   vanish into the hills. So Ram Singh tries another weapon: doubt."

Shots:
  1. H, night (sentence 1, frames 1..122): Mughal camp from above at night: green tents in rows,
     campfires glowing warm orange (85 W) with pools of light on the ground, sentries, dark forest hills.
     Bright blue night sky and cool blue moonlight (energy 1.6 W), slow drift.
  2. G, night (sentence 2, frames 123..254): camp perimeter edge: camera 2.3 m up, 10 m away, lens 32 mm.
     - Frame 175: burning tent at x = -73.0 in right half (flames sitting on roof and side, 550 W fire light).
       Raiders in left half running away from the fire toward camera-left, lit warmly on near side.
     - Frame 223: raiders mid-sprint past tents (x ~ -81.0); the burning tent at x = -73.0 remains
       in frame in the right half, casting warm orange light across their backs and white cotton clothing.
  3. G, night (sentence 3, frames 255..387): Ram Singh alone in his tent, 3/4 front view at eye height (1.63 m),
     rot_z = 2.75, lens 55 mm, head and shoulders framing. 120 W lamp at (2999.70, 3.20, 1.15) and 25 W soft
     warm area light near camera illuminating his face, black beard and jewelled turban. Non-emissive door flaps
     with 95 W warm orange glow from burning camp outside against deep blue night.
     Interior grade: exposure 0.35, contrast 4.0 keyed at cut2.

Headless:
  bash bl.sh -b -P v2_raid_film.py
  bash bl.sh -b -P v2_raid_film.py -- stills 175,223 [res=960x540] [samples=16]
"""
import json
import math
import os
import random
import sys
import time

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy                                       # noqa: E402
from mathutils import Vector                     # noqa: E402

import saraighat_kit as sk                       # noqa: E402
import colachel_kit as kit                       # noqa: E402
import colachel_world as cw                      # noqa: E402
import saraighat_look as look                    # noqa: E402
import v2_camp_world as wc                       # noqa: E402
import v2_raid_world as rw                       # noqa: E402

FPS = wc.FPS
BEAT = "S22"


def key_grade(sc, cut):
    """Switch the colour grade to gentler interior grade at frame `cut` (exposure 0.35, contrast 4.0)."""
    sc.view_settings.keyframe_insert("exposure", frame=cut - 1)
    sc.view_settings.exposure = 0.35
    sc.view_settings.keyframe_insert("exposure", frame=cut)

    ng = sc.compositing_node_group
    hs = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeHueSat")
    bc = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeBrightContrast")

    look._socket(hs, "Saturation").keyframe_insert("default_value", frame=cut - 1)
    look._socket(hs, "Saturation").default_value = 1.12
    look._socket(hs, "Saturation").keyframe_insert("default_value", frame=cut)

    look._socket(bc, "Contrast").keyframe_insert("default_value", frame=cut - 1)
    look._socket(bc, "Contrast").default_value = 4.0
    look._socket(bc, "Contrast").keyframe_insert("default_value", frame=cut)

    wc.set_interp(sc, "CONSTANT")
    wc.set_interp(ng, "CONSTANT")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = [int(v) for v in args[args.index("stills") + 1].split(",")]
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1920x1080").split("x"))
    samples = int(opts.get("samples", 16 if stills else 32))

    # Audio timing for take S22.wav (387 frames, 0.8 s lead, 14.69 s audio)
    clips = wc.timed_clips([BEAT])
    end = clips[-1][2]
    (beat_id, a22, z22, wav22, s22) = clips[0]

    # Exact sentence boundaries from narration:
    # Sentence 1 ('...night attacks.') ends ~frame 122 -> Shot 1 (H camp): 1..122
    # Sentence 2 ('...vanish into the hills.') ends ~frame 254 -> Shot 2 (G raid): 123..254
    # Sentence 3 ('...another weapon: doubt.') -> Shot 3 (G Ram Singh tent): 255..387
    cut1 = 123                                 # Shot 1 (H camp) -> Shot 2 (G camp edge raid)
    cut2 = 255                                 # Shot 2 (G camp edge) -> Shot 3 (G Ram Singh tent)

    print(f"S22 Clip: {beat_id} frames {a22}..{z22} ({round(s22, 2)} s audio)")
    print(f"Cuts: Cut1={cut1} (H 1..{cut1-1} -> G raid {cut1}..{cut2-1}), Cut2={cut2} (G tent {cut2}..{z22})")

    t0 = time.time()
    kit.reset_scene()
    rw.register_night_colours()
    sc = cw.setup_render(w, h, samples)
    sc.frame_start, sc.frame_end = 1, end
    root = sc.collection

    # Rig & Night Lighting: approved S12 night recipe
    rig_c = kit.new_collection("Rig", root)
    moon, fill, haze = rw.setup_night_sky_and_moon(rig_c)

    # Collections for the three sets
    camp_coll = kit.new_collection("CampNight", root)
    edge_coll = kit.new_collection("CampEdgeRaid", root)
    tent_coll = kit.new_collection("TentNight", root)

    F = dict(start=1, end=z22)
    camp = rw.build_night_camp(camp_coll, F)
    edge = rw.build_camp_edge_raid(edge_coll, F)
    tent = rw.build_night_tent(tent_coll, F)
    gz = camp["gz"]
    print("BUILD completed in", round(time.time() - t0, 1), "s")

    # ================================================================ ANIMATION & ACTION
    rng = random.Random(42)

    # ---------------- 1. Shot 1 (Camp from above): campfire flame flicker (85 W base)
    for lo in camp["camp_lights"]:
        for f in range(1, cut1 + 8, 4):
            lo.data.energy = 260.0 * rng.uniform(0.88, 1.12)
            lo.data.keyframe_insert("energy", frame=f)
        wc.set_interp(lo.data, "LINEAR")
    for tl in camp["camp_tongues"]:
        for t in tl:
            ph = rng.uniform(0, 6)
            for f in range(1, cut1 + 8, 3):
                u = 1 + 0.14 * math.sin(f * 0.9 + ph) + rng.uniform(-0.06, 0.06)
                t.scale = (1.0 + 0.05 * math.sin(f * 0.7 + ph), 1.0, u)
                t.keyframe_insert("scale", frame=f)
            wc.set_interp(t, "LINEAR")

    # ---------------- 2. Shot 2 (camp-edge raid, frames cut1..cut2-1)
    # Raiders come out of the grove at the left, sprint to the tent, the lead sets it alight, they U-turn and run back.
    raiders = edge["raiders"]
    V = 8.0                                           # sprint speed, m/s
    VB = 6.0                                          # trot back
    X_TENT = -77.5                                    # where each man turns
    ys_in = [33.2, 34.0, 32.6, 33.6, 32.9, 33.9]
    ys_back = [31.0, 30.2, 31.6, 30.6, 31.3, 30.0]
    t_ignite = None
    for i, r in enumerate(raiders):
        xo = -1.5 * i
        x0 = -85.5 + xo
        tB = cut1 + (X_TENT - x0) / V * FPS          # reaches the turn
        wp = [
            (cut1, x0, ys_in[i], -math.pi / 2),
            (tB, X_TENT, ys_in[i], -math.pi / 2),
            (tB + 6, X_TENT + 1.1, (ys_in[i] + ys_back[i]) / 2, -math.pi),
            (tB + 12, X_TENT - 0.2, ys_back[i], -3 * math.pi / 2),
            (tB + 12 + (97.0 + X_TENT - 0.2) / VB * FPS, -97.0, ys_back[i] + 1.5, -3 * math.pi / 2),
        ]
        if i == 0:
            t_ignite = tB
        for (frm, px, py, rz) in wp:
            r.root.location = (px, py, gz(px, py))
            r.root.rotation_euler.z = rz
            r.root.keyframe_insert("location", frame=int(frm))
            r.root.keyframe_insert("rotation_euler", frame=int(frm))
        wc.set_interp(r.root, "LINEAR")
        sk.animate_action(r, "run", cut1, cut2 + 4, speed=1.7, phase=0.17 * i, amp=1.2)
        body = r.parts.get("body")
        if body:
            base_b = body.rotation_euler.copy()
            body.rotation_euler[0] = base_b[0] + 0.28
            body.keyframe_insert("rotation_euler", frame=cut1)
            body.keyframe_insert("rotation_euler", frame=cut2)
    print("ignite frame", t_ignite)

    # Fire: each tongue grows in (staggered), then flickers; the light follows the same ramp
    f_on = int(t_ignite)
    fire_light = edge["fire_light"]
    for (t, dly) in edge["tongues"]:
        t0 = f_on + dly * 34
        ph = rng.uniform(0, 6)
        t.scale = (0, 0, 0)
        t.keyframe_insert("scale", frame=cut1)
        t.keyframe_insert("scale", frame=int(t0))
        for f in range(int(t0) + 4, cut2 + 8, 3):
            g = min(1.0, (f - t0) / 26.0)
            g = g * g * (3 - 2 * g)
            u = g * (1 + 0.16 * math.sin(f * 0.9 + ph) + rng.uniform(-0.07, 0.07))
            t.scale = (g * (1 + 0.06 * math.sin(f * 0.7 + ph)), g, u)
            t.keyframe_insert("scale", frame=f)
        wc.set_interp(t, "LINEAR")
    fire_light.data.energy = 0.0
    fire_light.data.keyframe_insert("energy", frame=cut1)
    fire_light.data.keyframe_insert("energy", frame=f_on)
    for f in range(f_on + 4, cut2 + 8, 4):
        g = min(1.0, (f - f_on) / 30.0)
        fire_light.data.energy = 1800.0 * g * rng.uniform(0.9, 1.1)
        fire_light.data.keyframe_insert("energy", frame=f)
    wc.set_interp(fire_light.data, "LINEAR")

    # Warm spill light rides with the group, between the men and the fire
    spill = edge["spill"]
    for f, px in [(cut1, -88.0), (f_on, -78.0), (f_on + 12, -78.0), (f_on + 40, -86.0), (cut2 + 4, -95.0)]:
        spill.location = (px + 2.0, 29.5, gz(px, 31) + 2.5)
        spill.keyframe_insert("location", frame=f)
    spill.data.energy = 0.0
    spill.data.keyframe_insert("energy", frame=cut1)
    spill.data.keyframe_insert("energy", frame=f_on)
    spill.data.energy = 260.0
    spill.data.keyframe_insert("energy", frame=f_on + 20)
    wc.set_interp(spill, "LINEAR")
    wc.set_interp(spill.data, "LINEAR")

    # Smoke: dark, rising and drifting; sparks leap up
    edge_x, edge_y, edge_z = edge["edge_pos"]
    smoke_src = edge["smoke_puffs"]
    for idx, f_smoke in enumerate(range(f_on + 6, cut2 + 20, 7)):
        p0 = (edge_x + rng.uniform(-1.6, 1.0), edge_y + rng.uniform(-1.8, 1.8), edge_z + 3.6)
        pf = kit.instance(smoke_src[idx % len(smoke_src)], f"TentSmoke_{idx}", edge_coll, p0)
        wc.key_puff(pf, f_smoke, p0, vel=(0.5, 0.25, 2.0), s0=0.5, s1=1.6, life=110)
    spark_src = edge["spark_src"]
    for idx in range(26):
        fb = f_on + 8 + idx * 4
        p0 = (edge_x + rng.uniform(-1.4, 0.8), edge_y + rng.uniform(-1.6, 1.6), edge_z + rng.uniform(3.0, 4.2))
        sp = kit.instance(spark_src, f"Spark_{idx}", edge_coll, p0)
        wc.key_puff(sp, fb, p0, vel=(rng.uniform(0.2, 1.2), rng.uniform(-0.8, 0.8), rng.uniform(2.5, 4.5)), s0=1.0, s1=1.3, life=40)


    # ---------------- 3. Shot 3 (Ram Singh in his tent - ACCEPTED in R5, preserved):
    # Head and shoulders 3/4 front portrait at eye height (1.63 m), lens 55 mm.
    # Ram Singh at rot_z = 2.75.
    ram_hero = tent["ram"]
    sk.animate_action(ram_hero, "idle", cut2, z22 + 8, speed=0.55, amp=0.65)

    base_rot_z = 2.75
    ram_hero.root.rotation_euler.z = base_rot_z
    ram_hero.root.keyframe_insert("rotation_euler", frame=cut2)
    for f in range(cut2 + 6, z22 + 8, 12):
        ram_hero.root.rotation_euler.z = base_rot_z + rng.uniform(-0.010, 0.010)
        ram_hero.root.keyframe_insert("rotation_euler", frame=f)
    wc.set_interp(ram_hero.root, "LINEAR")

    # 120 W lamp flicker at (2999.70, 3.20, 1.15)
    lamp_l = tent["lamp"]
    for f in range(cut2, z22 + 6, 4):
        lamp_l.data.energy = 120.0 * rng.uniform(0.95, 1.05)
        lamp_l.data.keyframe_insert("energy", frame=f)
    wc.set_interp(lamp_l.data, "LINEAR")

    # 25 W soft warm camera fill area light near camera
    cam_fill = tent["cam_fill"]
    for f in range(cut2, z22 + 6, 4):
        cam_fill.data.energy = 25.0 * rng.uniform(0.96, 1.04)
        cam_fill.data.keyframe_insert("energy", frame=f)
    wc.set_interp(cam_fill.data, "LINEAR")

    # 95 W warm orange doorway glow from burning camp outside
    door_glow = tent["door_glow"]
    for f in range(cut2, z22 + 6, 4):
        door_glow.data.energy = 95.0 * rng.uniform(0.92, 1.08)
        door_glow.data.keyframe_insert("energy", frame=f)
    wc.set_interp(door_glow.data, "LINEAR")

    # ================================================================ CAMERAS
    # Shot 1 (H, night, frames 1..cut1-1):
    # Camp from above: green tents, orange campfires, sentries, dark forest hills. Slow drift.
    camH, _ = wc.make_cam(sc, "CamS22_H", [
        (1, Vector((-26.0, -32.0, 27.0)), Vector((2.0, 42.0, 1.8)), 36, Vector((0.0, 38.0, 1.0))),
        (cut1 - 1, Vector((-16.0, -22.0, 24.5)), Vector((3.0, 46.0, 2.0)), 36, Vector((0.0, 40.0, 1.0)))
    ], fstop=1.1)

    # Shot 2 (G, night, frames cut1..cut2-1): low, wide, slight drift: grove at the left, burning tent at the right.
    camG1, _ = wc.make_cam(sc, "CamS22_G1", [
        (cut1, Vector((-82.0, 21.5, gz(-82.0, 21.5) + 1.7)), Vector((-81.0, 36.0, gz(-81.0, 36.0) + 2.0)), 24,
         Vector((-84.0, 33.0, gz(-84.0, 33.0) + 1.0))),
        (180, Vector((-82.0, 21.0, gz(-82.0, 21.0) + 1.8)), Vector((-81.0, 36.0, gz(-80.0, 36.0) + 2.3)), 24,
         Vector((-79.0, 33.0, gz(-79.0, 33.0) + 1.0))),
        (cut2 - 1, Vector((-83.5, 20.5, gz(-83.5, 20.5) + 1.8)), Vector((-82.5, 36.0, gz(-80.5, 36.0) + 2.8)), 24,
         Vector((-78.0, 36.0, gz(-78.0, 36.0) + 1.0))),
    ], fstop=3.5)

    # Shot 3 (G, night, frames cut2..z22):
    # Ram Singh inside his tent: head and shoulders 3/4 front portrait at eye height (1.63 m).
    # Lens 55 mm. Measured position: (2999.51, 2.47, 1.63) looking at face (3000.0, 3.8, 1.63).
    TX = rw.TX
    ram_face = Vector(tent["ram_face"])
    camG2, _ = wc.make_cam(sc, "CamS22_G2", [
        (cut2, Vector((2999.51, 2.47, 1.63)), ram_face, 55, ram_face),
        (z22, Vector((2999.58, 2.75, 1.63)), ram_face, 55, ram_face)
    ], fstop=2.2)

    # Cuts bound to cameras via timeline markers
    wc.add_cut(sc, "S22_H", 1, camH)
    wc.add_cut(sc, "S22_G1", cut1, camG1)
    wc.add_cut(sc, "S22_G2", cut2, camG2)
    sc.camera = camH

    # ================================================================ LOOK & GRADE
    # Apply official S12 night grade LAST, then key gentler grade at cut2 for interior tent
    look.apply(sc, "night")
    key_grade(sc, cut2)
    bpy.context.view_layer.update()

    # Timing metadata
    os.makedirs(wc.OUT, exist_ok=True)
    timing = {
        "fps": FPS,
        "lead": wc.LEAD,
        "shots": [
            dict(name="S22_H", first=1, last=cut1 - 1),
            dict(name="S22_G1", first=cut1, last=cut2 - 1),
            dict(name="S22_G2", first=cut2, last=z22),
        ],
        "clips": [
            dict(
                clip=BEAT,
                beat=BEAT,
                first=1,
                last=z22,
                wav=wav22,
                seconds=round(s22, 2),
                placeholder=False,
                split_frame=cut1,
            )
        ],
    }

    # Stills mode (Claude invokes: bash bl.sh -b -P v2_raid_film.py -- stills 175,223 res=960x540 samples=16)
    if stills:
        outd = os.path.join(wc.OUT, "stills")
        os.makedirs(outd, exist_ok=True)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 90
        for f in stills:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(outd, f"raid_f{f:04d}.jpg")
            t_still = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t_still, 1), "s", flush=True)
        return

    # Main build: save blend file and write timing json
    sc.frame_set(1)
    blend_path = os.path.join(HERE, "v2_raid.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    timing_path = os.path.join(wc.OUT, "timing_v2_raid.json")
    with open(timing_path, "w") as fh:
        json.dump(timing, fh, indent=1)
    print(f"raid film built successfully: {end} frames, {len(bpy.data.objects)} objects")
    print(f"Saved: {blend_path}")
    print(f"Timing JSON: {timing_path}")


if __name__ == "__main__":
    main()
