"""Build preview_S22-S24.blend: a Video Editing timeline with the S22-S24 review videos in story order.
Sound strips are muted and the playhead sits at frame 1 (nothing plays until the user presses Play; project rule 8).
A beat whose review video is not rendered yet keeps an empty gap of its length.
    blender -b --factory-startup -P make_preview_blend.py
"""
import json
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "renders")
BEATS = [("S22", "raid"), ("S23", "letter"), ("S24", "council")]

# start from Blender's Video Editing template (preview + sequencer laid out, framed by Blender itself)
bpy.ops.wm.read_homefile(app_template="Video_Editing", use_empty=False)
sc = bpy.context.scene
sc.name = "Preview_S22-S24"
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.fps = 24
ed = sc.sequence_editor_create()
strips = ed.strips if hasattr(ed, "strips") else ed.sequences

start, missing = 1, []
for beat, name in BEATS:
    n = json.load(open(os.path.join(R, f"timing_v2_{name}.json")))["clips"][0]["last"]
    mp4 = os.path.join(R, f"v2_{name}_review_720p.mp4")
    if os.path.exists(mp4):
        mv = strips.new_movie(f"{beat}_{name}", mp4, channel=2, frame_start=start)
        snd = strips.new_sound(f"{beat}_{name}_sound", mp4, channel=1, frame_start=start)
        snd.mute = True                       # unmute in the timeline (eye/speaker icon) when you want sound
        n = mv.frame_final_duration
    else:
        missing.append(beat)
    start += n
sc.frame_start, sc.frame_end = 1, start - 1
sc.frame_current = 1
sc.use_audio = False                          # scene audio off as well; turn on in Properties > Scene > Audio
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "preview_S22-S24_video.blend"))
print("PREVIEW frames 1-%d, missing: %s" % (start - 1, missing or "none"))
