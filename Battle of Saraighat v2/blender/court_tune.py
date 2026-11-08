"""Light tuning on the saved probe blend: scale hall light energies, render frames.
blender -b renders/court_probe.blend -P court_tune.py -- K frame1,frame2 [res=960x540 samples=16]"""
import sys, os, bpy
a = sys.argv[sys.argv.index("--") + 1:]
k = float(a[0]); frames = [int(v) for v in a[1].split(",")]
opts = dict(x.split("=", 1) for x in a[2:])
sc = bpy.context.scene
w, h = (int(v) for v in opts.get("res", "960x540").split("x"))
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.eevee.taa_render_samples = int(opts.get("samples", 16))
sun_k = float(opts.get("sun", k))
for spec in [v for v in opts.get("mat", "").split(",") if v]:
    pre, f = spec.split(":")
    for m in bpy.data.materials:
        if m.name.startswith(pre) and m.node_tree:
            b = m.node_tree.nodes.get("Principled BSDF")
            if b:
                c = list(b.inputs["Base Color"].default_value)
                b.inputs["Base Color"].default_value = (c[0] * float(f), c[1] * float(f), c[2] * float(f), 1.0)
for ob in bpy.data.objects:
    if ob.type == "LIGHT" and ob.name != "Sun":
        ob.data.energy *= k
sun = bpy.data.objects["Sun"]
act = sun.data.animation_data.action if sun.data.animation_data else None
if act is not None:
    try:
        curves = list(act.fcurves)
    except AttributeError:
        curves = [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in curves:
        if fc.data_path == "energy":
            for kp in fc.keyframe_points:
                kp.co[1] *= sun_k
                kp.handle_left[1] *= sun_k
                kp.handle_right[1] *= sun_k
here = os.path.dirname(os.path.abspath(bpy.data.filepath))
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(here, f"tune_f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
