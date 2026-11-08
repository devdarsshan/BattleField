"""Startup script for opening a v2 set in the Blender window: camera view, material preview, frame 1.
Played with the space bar; the scenes have no sound. Used by open_set.sh.
"""
import bpy


def setup():
    sc = bpy.context.scene
    sc.frame_set(sc.frame_start)
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type != "VIEW_3D":
                continue
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"
                    sp.region_3d.view_perspective = "CAMERA"
                    sp.overlay.show_overlays = False
                    sp.show_gizmo = False
    return None


bpy.app.timers.register(setup, first_interval=1.0)
