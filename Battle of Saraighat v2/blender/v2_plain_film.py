"""Saraighat v2, set 'plain': S20 and S21 (the Alaboi plain) as one timeline, saved as v2_plain.blend with
renders/timing_v2_plain.json.

S20  "August, sixteen sixty-nine. A plain called Alaboi, near Guwahati. The king orders an attack in open country. Lachit
      argues against it. The king overrules him."
      H  the long Ahom line in white and red under the king's red banner, hills behind (sentences 1-2)
      H  from behind the line, north across the open plain: the Rajput cavalry waits, far off ("orders an attack")
      G  in front of the line: Lachit argues with the king's envoy, then turns away and walks off
S21  "It is the fight Lachit feared most. Rajput cavalry rides down the Ahom foot soldiers. By one account, ten thousand
      Ahoms die. The king blames Lachit. Remember Alaboi. Lachit never forgets it."
      H  the saffron charge thunders down on the line, dust (sentence 1)
      G  low and close: horsemen gallop through (sentence 2)
      G  fallen red banners in the dust (sentence 3)
      G  Lachit, head bowed (sentences 4-6, in two shots)

Headless:
  bash bl.sh -b -P v2_plain_film.py                                  build + save v2_plain.blend + renders/timing_v2_plain.json
  bash bl.sh -b -P v2_plain_film.py -- stills 100,300 [res=960x540] [samples=16]    preview stills (renders/stills/plain_fNNNN.jpg)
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

import saraighat_kit as sk                       # noqa: E402
import colachel_kit as kit                       # noqa: E402
import colachel_world as cw                      # noqa: E402
import saraighat_look as look                    # noqa: E402
import v2_camp_world as wc                       # noqa: E402
import v2_plain_world as pw                      # noqa: E402

FPS = wc.FPS
BEATS = ["S20", "S21"]


def key_hidden(root, frames_hidden):
    """frames_hidden = [(frame, hidden)] constant visibility keys on the rig and all its parts."""
    for c in [root] + list(root.children_recursive):
        for f, hid in frames_hidden:
            c.hide_render = hid
            c.keyframe_insert("hide_render", frame=f)
        pw.set_const(c)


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
    (b20, a20, z20, wav20, s20), (b21, a21, z21, wav21, s21) = clips
    G = lambda start_frame, t: (start_frame - 1) / FPS + wc.LEAD + t
    mid = lambda p: (p[0] + p[1]) / 2
    p20 = wc.longest_pauses(wav20, 4)
    p21 = wc.longest_pauses(wav21, 5)
    cut20a = wc.fr(G(a20, mid(p20[1])))               # H1 -> H2 (after "near Guwahati.")
    cut20b = wc.fr(G(a20, mid(p20[2])))               # H2 -> G  (after "...open country.")
    t_turn = wc.fr(G(a20, p20[3][1] + 0.1))           # "The king overrules him." Lachit turns away
    cut21a = wc.fr(G(a21, mid(p21[0])))               # H charge -> G gallop through
    cut21b = wc.fr(G(a21, mid(p21[1])))               # -> G fallen banners
    cut21c = wc.fr(G(a21, mid(p21[2])))               # -> Lachit
    cut21d = wc.fr(G(a21, mid(p21[3])))               # -> Lachit closer
    print("CLIPS", [(c[0], c[1], c[2], round(c[4], 2)) for c in clips])
    print("CUTS", dict(cut20a=cut20a, cut20b=cut20b, t_turn=t_turn, cut21a=cut21a, cut21b=cut21b, cut21c=cut21c,
                       cut21d=cut21d))

    t0 = time.time()
    kit.reset_scene()
    wc.register_colours()
    sc = cw.setup_render(w, h, samples)
    sc.frame_start, sc.frame_end = 1, end
    root = sc.collection
    rig_c = kit.new_collection("Rig", root)
    wc.setup_sky_and_sun(rig_c, sun_dir=(0.45, -0.7, -0.55))
    F = dict(s20=(a20, z20), s21=(a21, z21))
    info = pw.build_plain(kit.new_collection("Plain", root), F)
    gz = pw.plain_ground
    print("BUILD seconds", round(time.time() - t0, 1), "dust puffs", info["dust"])

    # ---------------------------------------------------------------- Lachit and the envoy
    L1, E1 = info["L1"], info["E1"]
    sk.animate_action(L1, "argue", a20 + 1, t_turn, speed=1.0, phase=0.1)
    sk.animate_action(E1, "argue", a20 + 1, t_turn, speed=0.9, phase=0.55)
    sk.animate_action(E1, "idle", t_turn, z20)
    # he turns away (through the front, toward the camera side) and walks off west
    L = L1.root
    lx, ly = info["L1_pos"].x, info["L1_pos"].y
    for f, (x, a) in ((a20, (lx, -math.pi / 2)), (t_turn, (lx, -math.pi / 2)), (t_turn + 16, (lx - 0.2, math.pi / 2 + 0.2)),
                      (z20, (lx - 8.0, math.pi / 2 + 0.2))):
        L.location = (x, ly, gz(x, ly))
        L.rotation_euler[2] = a
        L.keyframe_insert("location", frame=f)
        L.keyframe_insert("rotation_euler", frame=f)
    wc.set_interp(L, "LINEAR")
    sk.animate_action(L1, "walk", t_turn + 16, z20, speed=0.9)
    # S21: Lachit alone, head bowed (a second rig, shown only in S21)
    L2 = sk.make_lachit("Lachit21", kit.new_collection("Lachit21", root), rig=True, hero=True, face="neutral")
    L2.root.location = (-2.5, -8.5, gz(-2.5, -8.5))
    L2.root.rotation_euler[2] = 0.0
    sk.animate_action(L2, "idle", a21, z21)
    sk.animate_action(L2, "bow_head", cut21c - 6, z21 + 30, amp=0.35)
    for o in [L1.root, E1.root] + [e.root for e in info["escorts"]]:
        key_hidden(o, [(a20, False), (a21 - 1, False), (a21, True)])
    key_hidden(L2.root, [(a20, True), (a21 - 1, True), (a21, False)])

    # ---------------------------------------------------------------- cameras
    cH1, _ = wc.make_cam(sc, "CamS20_H1", [
        (a20, Vector((-48.0, 34.0, 22.0)), Vector((-4.0, -3.0, 1.0)), 28, Vector((-4.0, -3.0, 0.0))),
        (cut20a - 1, Vector((-40.0, 36.0, 20.0)), Vector((0.0, -3.0, 1.0)), 28, Vector((0.0, -3.0, 0.0)))], fstop=1.0)
    cH2, _ = wc.make_cam(sc, "CamS20_H2", [
        (cut20a, Vector((-14.0, -22.0, 10.0)), Vector((6.0, 62.0, 0.0)), 33, Vector((4.0, 30.0, 0.0))),
        (cut20b - 1, Vector((-7.0, -20.0, 10.5)), Vector((6.0, 62.0, 0.0)), 33, Vector((4.0, 30.0, 0.0)))], fstop=1.4)
    cG, _ = wc.make_cam(sc, "CamS20_G", [
        (cut20b, Vector((19.2, 15.0, 1.45)), Vector((20.2, 9.0, 1.7)), 34, Vector((20.2, 9.0, 1.6))),
        (t_turn, Vector((18.0, 14.6, 1.5)), Vector((20.0, 9.0, 1.7)), 34, Vector((20.2, 9.0, 1.6))),
        (z20, Vector((14.5, 14.2, 1.55)), Vector((15.5, 9.0, 1.7)), 34, Vector((15.5, 9.0, 1.6)))], fstop=2.6)
    gx = pw.CAM_GAP_X
    cH3, _ = wc.make_cam(sc, "CamS21_H", [
        (a21, Vector((-16.0, -44.0, 28.0)), Vector((2.0, 28.0, 1.0)), 30, Vector((2.0, 22.0, 0.0))),
        (cut21a - 1, Vector((-10.0, -38.0, 25.0)), Vector((4.0, 24.0, 1.0)), 30, Vector((4.0, 14.0, 0.0)))], fstop=1.2)
    cG2, _ = wc.make_cam(sc, "CamS21_G1", [
        (cut21a, Vector((gx, -14.0, 1.7)), Vector((gx - 1.0, 14.0, 1.9)), 24, Vector((gx, 5.0, 1.4))),
        (cut21b - 1, Vector((gx + 0.4, -14.4, 1.75)), Vector((gx, 10.0, 1.6)), 24, Vector((gx, 3.0, 1.2)))], fstop=2.2)
    cG3, _ = wc.make_cam(sc, "CamS21_G2", [
        (cut21b, Vector((-9.0, -15.5, 0.7)), Vector((-1.0, -7.0, 0.35)), 28, Vector((-1.0, -7.0, 0.3))),
        (cut21c - 1, Vector((-7.0, -14.5, 0.8)), Vector((0.0, -7.0, 0.35)), 28, Vector((-0.5, -7.0, 0.3)))], fstop=2.2)
    cG4, _ = wc.make_cam(sc, "CamS21_G3", [
        (cut21c, Vector((2.6, -3.2, 0.95)), Vector((-2.5, -8.5, 1.45)), 32, Vector((-2.5, -8.5, 1.5))),
        (cut21d - 1, Vector((2.0, -3.8, 0.95)), Vector((-2.5, -8.5, 1.45)), 32, Vector((-2.5, -8.5, 1.5)))], fstop=2.4)
    cG5, _ = wc.make_cam(sc, "CamS21_G4", [
        (cut21d, Vector((0.6, -5.2, 0.9)), Vector((-2.5, -8.5, 1.5)), 38, Vector((-2.5, -8.5, 1.55))),
        (z21, Vector((-0.4, -5.8, 0.9)), Vector((-2.5, -8.5, 1.55)), 38, Vector((-2.5, -8.5, 1.55)))], fstop=2.4)
    shots = [("S20_H1", a20, cH1), ("S20_H2", cut20a, cH2), ("S20_G", cut20b, cG), ("S21_H", a21, cH3),
             ("S21_G1", cut21a, cG2), ("S21_G2", cut21b, cG3), ("S21_G3", cut21c, cG4), ("S21_G4", cut21d, cG5)]
    for name, f, cam in shots:
        wc.add_cut(sc, name, f, cam)
    sc.camera = cH1

    look.apply(sc, "outdoor")
    bpy.context.view_layer.update()
    os.makedirs(wc.OUT, exist_ok=True)
    firsts = [s[1] for s in shots]
    timing = {"fps": FPS, "lead": wc.LEAD,
              "shots": [dict(name=n, first=f, last=(firsts[i + 1] - 1 if i + 1 < len(firsts) else end))
                        for i, (n, f, c) in enumerate(shots)],
              "clips": [dict(clip=b, beat=b, first=f0, last=f1, wav=wv, seconds=round(s, 2), placeholder=False,
                             split_frame=sp) for (b, f0, f1, wv, s), sp in zip(clips, (cut20a, cut21a))]}
    if stills:
        outd = os.path.join(wc.OUT, "stills")
        os.makedirs(outd, exist_ok=True)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 90
        for f in stills:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(outd, f"plain_f{f:04d}.jpg")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s", flush=True)
        return
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "v2_plain.blend"), compress=True)
    with open(os.path.join(wc.OUT, "timing_v2_plain.json"), "w") as fh:
        json.dump(timing, fh, indent=1)
    print("plain film built:", end, "frames,", len(bpy.data.objects), "objects")


main()
