"""Startup helper for preview_S22-S24_video.blend: once the window is up, frame the strip timeline and the preview
(the equivalent of pressing Home over each), go to frame 1 and stay paused. Nothing plays.
    blender preview_S22-S24_video.blend --python preview_frame_views.py
"""
import bpy


def _frame():
    win = bpy.context.window_manager.windows[0]
    scr = win.screen
    for area in scr.areas:
        if area.type != "SEQUENCE_EDITOR":
            continue
        sp = area.spaces.active
        reg = next((r for r in area.regions if r.type == "WINDOW"), None)
        if reg is None:
            continue
        with bpy.context.temp_override(window=win, area=area, region=reg):
            try:
                if sp.view_type == "PREVIEW":
                    bpy.ops.sequencer.view_all_preview()
                else:
                    bpy.ops.sequencer.view_all()
            except Exception as e:                       # keep going; the user can still press Home
                print("preview framing:", e)
        area.tag_redraw()
    bpy.context.scene.frame_set(1)
    return None


def _stop_playback():
    """Project rule 8: never autoplay. Cancel playback if anything started it."""
    win = bpy.context.window_manager.windows[0]
    if win.screen.is_animation_playing:
        with bpy.context.temp_override(window=win):
            bpy.ops.screen.animation_cancel(restore_frame=False)
    return None


bpy.app.timers.register(_frame, first_interval=1.5)
for t in (0.5, 2.0, 4.0):
    bpy.app.timers.register(_stop_playback, first_interval=t)
