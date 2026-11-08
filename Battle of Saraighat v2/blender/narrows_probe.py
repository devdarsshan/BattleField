"""Probe renders for the narrows: cameras matching Flow stills S05a, S05b, S16a (and S17a/S17b), 960x540.

  blender -b --factory-startup -P narrows_probe.py [-- shots=S05a,S05b,S16a samples=16 noforest density=1.0 nosave]

Writes renders/narrows_<shot>.png and narrows.blend. Also usable as a module: CAMERAS holds the camera specs
(location, target, lens, lighting) so the film script can reuse them.
"""
import math
import os
import sys

import bpy

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import narrows_world as nw

cy = nw.river_cy
# name: (camera xyz, target xyz, lens mm, lighting)
CAMERAS = {
    "S05a": ((1450.0, cy(0.0), 700.0), (0.0, cy(0.0), 230.0), 28.0, "day"),
    "S05b": ((1000.0, cy(1000.0) + 120.0, 20.0), (-900.0, cy(-900.0) - 60.0, 160.0), 24.0, "rain"),
    "S16a": ((3200.0, cy(3200.0) - 100.0, 1500.0), (-600.0, cy(-600.0), 120.0), 26.0, "day"),
    "S17a": ((1300.0, cy(0.0), 600.0), (-100.0, cy(-100.0), 200.0), 28.0, "day"),
    "S17b": ((350.0, cy(350.0) + 200.0, 24.0), (-150.0, cy(-150.0) - 300.0, 200.0), 30.0, "day"),
    "PLATEAU_OUT": ((650.0, cy(650.0) + 450.0, 560.0), (40.0, nw.peak_centre("itakhuli")[1], 690.0), 30.0, "day"),
}


def make_camera(name, loc, target, lens):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start, cd.clip_end = 1.0, 150000.0
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    d = bpy.data.objects.new(name + "_T", None)
    sc.collection.objects.link(d)
    d.location = target
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = d, "TRACK_NEGATIVE_Z", "UP_Y"
    return cam


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) if "=" in a else (a, True) for a in args)
    shots = opts.get("shots", "S05a,S05b,S16a").split(",")
    samples = int(opts.get("samples", 16))
    density = float(opts.get("density", 1.0))
    import time
    t0 = time.time()
    info = nw.build("day", density=density, samples=samples, forest="noforest" not in opts,
                    clear_lines=[(CAMERAS[k][0], CAMERAS[k][1]) for k in CAMERAS if k != "PLATEAU_OUT"])
    print("BUILD seconds", round(time.time() - t0, 1), "forest", info.get("forest_counts"), "huts", info["village_huts"])
    sc = bpy.context.scene
    if "nohaze" in opts:
        bpy.data.objects["Haze"].hide_render = True
    sc.render.image_settings.file_format = "PNG"
    out = os.path.join(HERE, "renders")
    os.makedirs(out, exist_ok=True)
    for sh in shots:
        loc, tgt, lens, light = CAMERAS[sh]
        nw.set_lighting(light)
        cam = make_camera(sh, loc, tgt, lens)
        sc.camera = cam
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, f"narrows_{sh}.png")
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        print("RENDER", sh, round(time.time() - t1, 1), "s")
    if "nosave" not in opts:
        nw.set_lighting("day")
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "narrows.blend"), compress=True)


main()
