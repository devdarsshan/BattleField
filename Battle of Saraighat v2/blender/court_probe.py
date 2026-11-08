"""Quick camera probe: open a saved court_film.blend, set camera + frame, render a still.
blender -b court_film.blend -P court_probe.py -- frame px,py,pz tx,ty,tz lens out.png [res=960x540 samples=16]"""
import sys, bpy
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
frame = int(a[0]); pos = [float(v) for v in a[1].split(",")]; tgt = [float(v) for v in a[2].split(",")]
lens = float(a[3]); out = a[4]
opts = dict(x.split("=", 1) for x in a[5:])
sc = bpy.context.scene
w, h = (int(v) for v in opts.get("res", "960x540").split("x"))
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.eevee.taa_render_samples = int(opts.get("samples", 16))
sc.frame_set(frame)
cam = sc.camera
for fc in list(cam.animation_data.action.fcurves) if hasattr(cam.animation_data.action, "fcurves") else []:
    pass
cam.animation_data_clear()
cam.constraints.clear()
cam.location = pos
cam.data.animation_data_clear()
cam.data.lens = lens
d = Vector(tgt) - Vector(pos)
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
