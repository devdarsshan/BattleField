"""Saraighat v2, set 'camp': S13 (Raja Ram Singh rides into the Mughal camp) and S14 (his tent at dusk) as one timeline,
saved as v2_camp.blend, with renders/timing_v2_camp.json.

S13  "Meet Raja Ram Singh, prince of Amber, ... He is a Hindu, and one of the emperor's senior generals. And he is in
      trouble."
      G  tracking beside Ram Singh on his white horse (sentence 1)      -> cut at the sentence-1 pause
      H  the camp from above: tent rows, horse lines, Rajput horsemen (sentence 2)
      G  close on Ram Singh's face, he has reined in ("And he is in trouble")
S14  "In sixteen sixty-six, he was in charge of a famous prisoner in Agra: Shivaji ... Many historians think this posting,
      to the rain and fevers of Assam, is his punishment."
      G  his tent at dusk, Ram Singh alone at a low desk, head down (sentences 1-2, slow push)
      G  close on him over the lamp (sentence 3)
      G  past his shoulder to the tent door: rain, forest, mist on the hills (sentence 4)

Headless:
  bash bl.sh -b -P v2_camp_film.py                                  build + save v2_camp.blend + renders/timing_v2_camp.json
  bash bl.sh -b -P v2_camp_film.py -- stills 100,300,500 [res=960x540] [samples=16]   preview stills (renders/stills/camp_fNNNN.jpg)
"""
import json
import math
import os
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

import saraighat_kit as sk                       # noqa: E402,F401  (puts the Colachel kit on sys.path)
import colachel_kit as kit                       # noqa: E402
import colachel_world as cw                      # noqa: E402
import saraighat_look as look                    # noqa: E402
import v2_camp_world as wc                       # noqa: E402

FPS = wc.FPS
BEATS = ["S13", "S14"]


DUSK = dict(look="AgX - Punchy", exposure=0.55, sat=1.12, contrast=3.0, bright=0.0)      # S14 grade: dusk, not crushed
LOOKS = dict(look.LOOKS, dusk=DUSK, duskrain=dict(DUSK, exposure=0.6, sat=1.05))


def key_grade(sc, cut, a, b):
    """Switch the colour grade from look mode a to mode b at frame `cut` (constant keys)."""
    A, B = LOOKS[a], LOOKS[b]
    sc.view_settings.exposure = A["exposure"]
    sc.view_settings.keyframe_insert("exposure", frame=cut - 1)
    sc.view_settings.exposure = B["exposure"]
    sc.view_settings.keyframe_insert("exposure", frame=cut)
    ng = sc.compositing_node_group
    hs = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeHueSat")
    bc = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeBrightContrast")
    for node, name, va, vb in ((hs, "Saturation", A["sat"], B["sat"]), (bc, "Contrast", A["contrast"], B["contrast"])):
        sock = node.inputs[name]
        sock.default_value = va
        sock.keyframe_insert("default_value", frame=cut - 1)
        sock.default_value = vb
        sock.keyframe_insert("default_value", frame=cut)
    for o in (sc.view_settings.id_data if False else sc, ng):
        wc.set_interp(o, "CONSTANT")


def key_dusk(sun, sc, cut_frame, rain_frame, end):
    """At the cut to the tent: low dim blue sun, dusk sky (purple blue), then grey-blue rain sky on the last shot."""
    w = sc.world.node_tree
    storm = w.nodes["StormMix"]
    bgn = next(n for n in w.nodes if n.bl_idname == "ShaderNodeBackground")
    B = next(s for s in storm.inputs if s.identifier == "B_Color")
    sun.keyframe_insert("rotation_euler", frame=cut_frame - 1)
    sun.data.keyframe_insert("energy", frame=cut_frame - 1)
    sun.data.keyframe_insert("color", frame=cut_frame - 1)
    storm.inputs["Factor"].default_value = 0.0
    storm.inputs["Factor"].keyframe_insert("default_value", frame=cut_frame - 1)
    bgn.inputs["Strength"].keyframe_insert("default_value", frame=cut_frame - 1)
    sun.rotation_euler = Vector((-0.3, 0.9, -0.28)).normalized().to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = 3.0
    sun.data.color = (0.55, 0.62, 1.0)
    sun.keyframe_insert("rotation_euler", frame=cut_frame)
    sun.data.keyframe_insert("energy", frame=cut_frame)
    sun.data.keyframe_insert("color", frame=cut_frame)
    storm.inputs["Factor"].default_value = 1.0
    storm.inputs["Factor"].keyframe_insert("default_value", frame=cut_frame)
    B.default_value = (*kit.srgb_to_linear((0.50, 0.52, 0.86)), 1)
    B.keyframe_insert("default_value", frame=cut_frame)
    bgn.inputs["Strength"].default_value = 1.6
    bgn.inputs["Strength"].keyframe_insert("default_value", frame=cut_frame)
    # last shot: the rain, a colder grey-blue sky
    B.default_value = (*kit.srgb_to_linear((0.50, 0.52, 0.86)), 1)
    B.keyframe_insert("default_value", frame=rain_frame - 1)
    B.default_value = (*kit.srgb_to_linear((0.58, 0.66, 0.80)), 1)
    B.keyframe_insert("default_value", frame=rain_frame)
    bgn.inputs["Strength"].default_value = 1.6
    bgn.inputs["Strength"].keyframe_insert("default_value", frame=rain_frame - 1)
    bgn.inputs["Strength"].default_value = 1.7
    bgn.inputs["Strength"].keyframe_insert("default_value", frame=rain_frame)
    for o in (sun, sun.data, w):
        wc.set_interp(o, "CONSTANT")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = [int(v) for v in args[args.index("stills") + 1].split(",")]
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1920x1080").split("x"))
    samples = int(opts.get("samples", 16 if stills else 32))

    clips = wc.timed_clips(BEATS)
    end = clips[-1][2]
    (b13, a13, z13, wav13, s13), (b14, a14, z14, wav14, s14) = clips
    G = lambda start_frame, t: (start_frame - 1) / FPS + wc.LEAD + t           # global seconds of audio time t

    # sentence breaks (mid of the long pauses)
    p13 = wc.longest_pauses(wav13, 2)
    p14 = wc.longest_pauses(wav14, 3)
    mid = lambda p: (p[0] + p[1]) / 2
    cutA = wc.fr(G(a13, mid(p13[0])))                 # G tracking -> H camp
    cutB = wc.fr(G(a13, mid(p13[1])))                 # H camp -> G close ("And he is in trouble")
    cut14 = a14
    c14b = wc.fr(G(a14, mid(p14[0])))                 # tent wide -> close  (after "Shivaji escaped"? sentence 2 ends)
    c14c = wc.fr(G(a14, mid(p14[2])))                 # close -> door/rain  (after "lowered his rank.")
    print("CLIPS", [(c[0], c[1], c[2], round(c[4], 2)) for c in clips])
    print("CUTS", dict(cutA=cutA, cutB=cutB, c14b=c14b, c14c=c14c))

    t0 = time.time()
    kit.reset_scene()
    wc.register_colours()
    sc = cw.setup_render(w, h, samples)
    sc.frame_start, sc.frame_end = 1, end
    root = sc.collection
    rig_c = kit.new_collection("Rig", root)
    sun = wc.setup_sky_and_sun(rig_c)

    F = dict(start=1, end=z13, ride0=1, ride1=cutB)
    camp = wc.build_camp(kit.new_collection("Camp", root), F)
    F14 = dict(start=a14, end=z14)
    tent = wc.build_tent(kit.new_collection("Tent", root), F14)
    print("BUILD seconds", round(time.time() - t0, 1))

    # ---------------------------------------------------------------- Ram Singh after he reins in: the horse stands, breathing
    sk.animate_action(camp["ram"], "idle", cutB, z13 + 8)

    # hero Ram Singh on his halted white horse for the close shot (a static hero mesh; the walking rig is hidden from cutB)
    import math as _m
    pe = camp["ram_path"]
    hd = _m.atan2(pe[-1][1] - pe[-2][1], pe[-1][0] - pe[-2][0]) - _m.pi / 2
    hr = sk.make_ram_singh("RamSinghHero", kit.new_collection("RamHero", root), mounted=True, coat="horse_white", hero=True,
                           face="calm")
    hr.location = (pe[-1][0], pe[-1][1], camp["gz"](pe[-1][0], pe[-1][1]))
    hr.rotation_euler[2] = hd
    for f in range(cutB, z13 + 8, 8):
        hr.location.z = camp["gz"](pe[-1][0], pe[-1][1]) + 0.012 * (1 + _m.sin(f * 0.5))
        hr.keyframe_insert("location", index=2, frame=f)
    for c, hid in ((hr, True),):
        c.hide_render = True
        c.keyframe_insert("hide_render", frame=1)
        c.hide_render = False
        c.keyframe_insert("hide_render", frame=cutB)
        wc.set_interp(c, "CONSTANT")
    for c in [camp["ram"].root] + list(camp["ram"].root.children_recursive):
        c.hide_render = False
        c.keyframe_insert("hide_render", frame=cutB - 1)
        c.hide_render = True
        c.keyframe_insert("hide_render", frame=cutB)
        wc.set_interp(c, "CONSTANT")

    for o in [o for o in bpy.data.objects if o.name.startswith("Escort")]:        # the escorts leave the frame for the close shot
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=cutB - 1)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=cutB)
        wc.set_interp(o, "CONSTANT")

    # ---------------------------------------------------------------- cameras: S13
    pts = [Vector((p[0], p[1], 0.0)) for p in camp["ram_path"]]
    total = wc.path_len(pts)

    def ram_at(f):
        u = min(1.0, max(0.0, (f - F["ride0"]) / (F["ride1"] - F["ride0"])))
        p, d = wc.path_point(pts, u * total)
        return Vector((p.x, p.y, camp["gz"](p.x, p.y))), d

    def tracking_keys():
        keys = []
        n = 6
        for i in range(n + 1):
            f = int(round(1 + (cutA - 1) * i / n))
            p, d = ram_at(f)
            side = Vector((d.y, -d.x, 0.0))                            # to his right (the camera side)
            off = side * (6.6 - 0.8 * i / n) + d * (4.4 - 1.6 * i / n) + Vector((0, 0, 1.8 - 0.1 * i / n))
            tgt = p + Vector((0, 0, 2.3)) + d * 0.3
            keys.append((f, p + off, tgt, 30, p + Vector((0, 0, 2.6))))
        return keys
    camG1, _ = wc.make_cam(sc, "CamS13_G1", tracking_keys(), fstop=2.4)
    pA, dA = ram_at(cutA)
    pB, dB = ram_at(cutB)
    camH, _ = wc.make_cam(sc, "CamS13_H", [
        (cutA, Vector((-30.0, -34.0, 22.0)), Vector((2.0, 22.0, 0.5)), 32, Vector((0.0, 14.0, 0.0))),
        (cutB - 1, Vector((-22.0, -36.0, 23.0)), Vector((3.0, 22.0, 0.5)), 32, Vector((0.0, 14.0, 0.0)))], fstop=1.0)
    c_end = Vector((pB.x, pB.y, 0.0))
    dB = Vector((math.cos(hd), math.sin(hd), 0.0)) if False else Vector((-math.sin(hd), math.cos(hd), 0.0))   # his facing
    sB = Vector((dB.y, -dB.x, 0.0))                                                                          # to his right
    hp = pB + Vector((0, 0, 2.6))
    camG2, _ = wc.make_cam(sc, "CamS13_G2", [
        (cutB, pB - sB * 3.2 + dB * 2.8 + Vector((0, 0, 1.4)), hp + dB * 0.3, 40, hp),
        (z13, pB - sB * 2.7 + dB * 2.4 + Vector((0, 0, 1.5)), hp + dB * 0.3, 40, hp)], fstop=2.4)

    # ---------------------------------------------------------------- cameras: S14
    TX = wc.TX
    DY = 3.4
    TL = wc.TL
    ramp = Vector((TX - 1.1, DY, 1.0))
    camT1, _ = wc.make_cam(sc, "CamS14_A", [
        (a14, Vector((TX - 2.5, 0.5, 1.3)), Vector((TX + 0.4, DY + 1.4, 1.0)), 26, ramp + Vector((0, 0, 0.1))),
        (c14b - 1, Vector((TX - 2.0, 1.0, 1.25)), Vector((TX + 0.4, DY + 1.4, 1.0)), 26, ramp + Vector((0, 0, 0.1)))], fstop=2.4)
    camT2, _ = wc.make_cam(sc, "CamS14_B", [
        (c14b, Vector((TX - 2.1, DY - 2.5, 1.25)), Vector((TX - 0.7, DY, 0.95)), 40, ramp + Vector((0.5, 0, 0.0))),
        (c14c - 1, Vector((TX - 1.75, DY - 2.1, 1.22)), Vector((TX - 0.7, DY, 0.97)), 40, ramp + Vector((0.5, 0, 0.0)))], fstop=2.4)
    door = Vector((TX + 0.6, TL + 2.0, 1.4))
    camT3, _ = wc.make_cam(sc, "CamS14_C", [
        (c14c, Vector((TX - 2.2, DY - 1.4, 1.2)), Vector((TX + 0.6, TL + 2.0, 1.55)), 24, door + Vector((0, 8, 0))),
        (z14, Vector((TX - 1.9, DY - 0.8, 1.2)), Vector((TX + 0.6, TL + 2.0, 1.6)), 24, door + Vector((0, 8, 0)))], fstop=2.6)

    # cuts: one camera per shot, switched by timeline markers bound to the cameras
    wc.add_cut(sc, "S13_G1", 1, camG1)
    wc.add_cut(sc, "S13_H", cutA, camH)
    wc.add_cut(sc, "S13_G2", cutB, camG2)
    wc.add_cut(sc, "S14_A", a14, camT1)
    wc.add_cut(sc, "S14_B", c14b, camT2)
    wc.add_cut(sc, "S14_C", c14c, camT3)
    sc.camera = camG1

    # ---------------------------------------------------------------- Ram Singh at the desk: breathing sway; lamp flicker; rain
    import random
    rng = random.Random(3)
    base = tent["ram"].rotation_euler.copy()
    for f in range(a14, z14 + 12, 10):
        tent["ram"].rotation_euler = (base.x + rng.uniform(-0.012, 0.012), base.y + rng.uniform(-0.01, 0.01),
                                      base.z + rng.uniform(-0.025, 0.025))
        tent["ram"].keyframe_insert("rotation_euler", frame=f)
    lamp = tent["lamp"]
    for f in range(a14, z14 + 6, 4):
        lamp.data.energy = 380.0 * rng.uniform(0.86, 1.12)
        lamp.data.keyframe_insert("energy", frame=f)
    rain = tent["rain"]
    rain.hide_render = True
    rain.keyframe_insert("hide_render", frame=c14c - 1)
    rain.hide_render = False
    rain.keyframe_insert("hide_render", frame=c14c)
    wc.set_interp(rain, "CONSTANT")
    rain.keyframe_insert("hide_viewport", frame=c14c)
    wc.key_rain(rain, c14c, z14, period=6.0, frames_per_period=6)
    mist = tent["mist"]
    mist.hide_render = True
    mist.keyframe_insert("hide_render", frame=c14c - 1)
    mist.hide_render = False
    mist.keyframe_insert("hide_render", frame=c14c)
    wc.set_interp(mist, "CONSTANT")

    # ---------------------------------------------------------------- light and grade
    look.apply(sc, "outdoor")
    key_dusk(sun, sc, a14, c14c, end)
    key_grade(sc, a14, "outdoor", "dusk")
    key_grade(sc, c14c, "dusk", "duskrain")
    bpy.context.view_layer.update()

    os.makedirs(wc.OUT, exist_ok=True)
    timing = {"fps": FPS, "lead": wc.LEAD,
              "shots": [dict(name="S13_G1", first=1, last=cutA - 1), dict(name="S13_H", first=cutA, last=cutB - 1),
                        dict(name="S13_G2", first=cutB, last=z13), dict(name="S14_A", first=a14, last=c14b - 1),
                        dict(name="S14_B", first=c14b, last=c14c - 1), dict(name="S14_C", first=c14c, last=z14)],
              "clips": [dict(clip=b, beat=b, first=f0, last=f1, wav=wv, seconds=round(s, 2), placeholder=False,
                             split_frame=sp)
                        for (b, f0, f1, wv, s), sp in zip(clips, (cutA, c14b))]}
    if stills:
        outd = os.path.join(wc.OUT, "stills")
        os.makedirs(outd, exist_ok=True)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 90
        for f in stills:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(outd, f"camp_f{f:04d}.jpg")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s", flush=True)
        return
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "v2_camp.blend"), compress=True)
    with open(os.path.join(wc.OUT, "timing_v2_camp.json"), "w") as fh:
        json.dump(timing, fh, indent=1)
    print("camp film built:", end, "frames,", len(bpy.data.objects), "objects")


main()
