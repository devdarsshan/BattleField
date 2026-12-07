"""Export one v2 Blender set to Godot: <out>/<set>.glb (meshes with modifiers applied, baked animation, cameras, lights)
plus <out>/<set>_meta.json (fps, frame range, camera cuts, per-frame DOF focus distance, sky/sun/grade values that glTF
cannot carry). Trial for S24 (2026-11-08).

    blender -b "Battle of Saraighat v2/blender/v2_council.blend" -P godot/export_set_gltf.py -- council godot/s24
"""
import json
import math
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
SET, OUT = argv[0], os.path.abspath(argv[1])
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene

# 1) drop what glTF/Godot cannot use: the volume haze box (Godot gets its own fog)
for o in list(bpy.data.objects):
    mats = [s.material for s in getattr(o, "material_slots", []) if s.material and s.material.use_nodes]
    if any(n.bl_idname == "ShaderNodeVolumePrincipled" for m in mats for n in m.node_tree.nodes):
        bpy.data.objects.remove(o, do_unlink=True)

# 2) metadata: cuts, cameras, per-frame focus distance, look values
cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
focus = {c.name: [] for c in cams}
lens = {c.name: [] for c in cams}                    # glTF has no lens animation: per-frame focal length
hidden = {o.name: [] for o in bpy.data.objects}     # glTF has no visibility animation: frames each object is render-hidden
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    for c in cams:
        d = c.data.dof
        if d.focus_object:
            dist = (d.focus_object.matrix_world.translation - c.matrix_world.translation).length
        else:
            dist = d.focus_distance
        focus[c.name].append(round(dist, 3))
        lens[c.name].append(round(c.data.lens, 3))
    for o in bpy.data.objects:
        if o.hide_render:
            hidden[o.name].append(f)


def ramp_colors():
    w = sc.world
    if not w or not w.use_nodes:
        return None
    r = next((n for n in w.node_tree.nodes if n.bl_idname == "ShaderNodeValToRGB"), None)
    return [[round(v, 4) for v in e.color[:3]] for e in r.color_ramp.elements] if r else None


sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
comp = {}
if sc.compositing_node_group:
    for n in sc.compositing_node_group.nodes:
        if n.bl_idname == "CompositorNodeHueSat":
            comp["saturation"] = round(n.inputs["Saturation"].default_value, 3)
        if n.bl_idname == "CompositorNodeBrightContrast":
            comp["bright"] = round(n.inputs["Bright"].default_value, 3)
            comp["contrast"] = round(n.inputs["Contrast"].default_value, 3)
meta = {
    "set": SET, "fps": sc.render.fps, "frame_start": sc.frame_start, "frame_end": sc.frame_end,
    "resolution": [sc.render.resolution_x, sc.render.resolution_y],
    "cuts": [{"frame": m.frame, "camera": m.camera.name} for m in sorted(sc.timeline_markers, key=lambda m: m.frame)],
    "cameras": {c.name: {"lens": c.data.lens, "sensor_width": c.data.sensor_width, "fstop": c.data.dof.aperture_fstop,
                         "use_dof": c.data.dof.use_dof, "focus": focus[c.name],
                         "lens_per_frame": lens[c.name], "sensor_fit": c.data.sensor_fit} for c in cams},
    # objects whose render visibility changes during the shot: {name: [hidden frames]} (always-hidden ones are not exported)
    "visibility": {n: fr for n, fr in hidden.items() if fr and len(fr) < sc.frame_end - sc.frame_start + 1},
    "sky_ramp": ramp_colors(),
    "sun": None if not sun else {"energy": sun.data.energy, "color": list(sun.data.color),
                                 "angle_deg": math.degrees(sun.data.angle)},
    "view": {"transform": sc.view_settings.view_transform, "look": sc.view_settings.look,
             "exposure": sc.view_settings.exposure},
    "compositor": comp,
    # glTF has no area lights: Godot rebuilds these as soft omni lights
    "area_lights": [{"name": o.name, "pos": [round(v, 3) for v in o.matrix_world.translation],
                     "energy": o.data.energy, "color": list(o.data.color), "size": o.data.size}
                    for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "AREA"],
}
json.dump(meta, open(os.path.join(OUT, f"{SET}_meta.json"), "w"), indent=1)

# objects hidden from render in EVERY frame (library meshes for linked copies) are not part of the picture: drop them
n_all = sc.frame_end - sc.frame_start + 1
for name, fr in hidden.items():
    if len(fr) == n_all and name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)

# 3) glTF: modifiers applied (keeps the soft bevel + subdivision), all animation baked into one clip
sc.frame_set(sc.frame_start)
bpy.ops.export_scene.gltf(
    filepath=os.path.join(OUT, f"{SET}.glb"), export_format="GLB",
    export_apply=True, export_cameras=True, export_lights=True, export_yup=True,
    export_animations=True, export_animation_mode="SCENE", export_anim_scene_split_object=False, export_force_sampling=True,
    export_bake_animation=True, export_frame_range=True, export_optimize_animation_size=True,
    export_materials="EXPORT", export_image_format="AUTO",
)
print("EXPORTED", os.path.join(OUT, f"{SET}.glb"), "objects", len(bpy.data.objects))
