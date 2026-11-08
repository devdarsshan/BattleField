import sys, os, runpy
sys.argv = ["x", "--", "stills", "30"]
g = runpy.run_path("v2_narrows_film.py", run_name="__main__")
import bpy
r = bpy.data.objects["ShelterRoot"]
for ch in r.children_recursive:
    if ch.type == "MESH":
        print("OBJ", ch.name, [round(c, 2) for c in ch.matrix_world.translation], [round(d, 2) for d in ch.dimensions], [m.name for m in ch.data.materials][:4])
