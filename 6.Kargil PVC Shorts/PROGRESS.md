# Kargil PVC Shorts: progress tracker

Series 1 of the Shorts-first plan (`_channel-context/Shorts_First_Plan.md`). Three vertical Shorts on Kargil Param Vir Chakra recipients, built on the Kargil Godot kit (`5.Kargil Tiger Hill/godot/`).

| Step | State |
|---|---|
| Sources | Done 2026-12-07 (`Sources.md`). Read the three citations on gallantryawards.gov.in in a normal browser before upload |
| Scripts | **Approved by the user 2026-12-07** (`PVC_Shorts_Script.md`) |
| Voice | **Recorded 2026-12-07** (Algieba, `audio/P1.wav` 50.3 s, `P2.wav` 47.6 s, `P3.wav` 49.1 s; 4 requests used, because P3's first try timed out). Speech ends at 46.7 / 45.1 / 46.2 s; trim the trailing silence in the edit. Peaks -4.5 dBFS, no pause over 1.2 s. Not played by an agent. **Sped up to 1.2x on 2026-12-07 (the user's choice, pitch kept):** `P1.wav` 41.9 s, `P2.wav` 39.6 s, `P3.wav` 41.0 s; speech ends at about 38.9 / 37.6 / 38.5 s. Untouched takes in `audio/raw/`, setting in `audio/voice.txt` |
| Vertical staging and stills | P3: **stills approved by the user 2026-12-07** (`review/P3_stills/`). Godot project `godot/` (copied from the Kargil kit): `set_delhi.gd` (P3a taxi street), `set_p3.gd` (P3b-e on a reshaped Flat Top at Point 4875); segments in `godot/beats.json`, cut in the pauses of `audio/P3.wav`. Look test: `bash tools/look_v.sh P3c 1,3.4,4.6`. P1, P2: not started |
| Render 1080x1920, edit, Flow 9:16 thumbnails | **P3 done 2026-12-07:** `final/P3_sanjay_kumar_1080x1920.mp4` (44.5 s, -14.0 LUFS, peak -1.3 dBFS; music bed -22 LUFS, Clash Defiant, Kevin MacLeod CC BY 4.0, credit in the description). Render: `bash tools/render_short.sh P3`; edit and mix: `python edit/make_pvc_short.py P3`. Not played by an agent. **Thumbnails made 2026-12-07** (Flow 9:16, two scenes, text and clean, logo over Flow's mark): `final/UPLOAD/2_shorts/P3_thumb_{A,B}_{text,clean}.jpg`, side by side in `review/P3_thumb_compare.jpg`; script `edit/make_vertical_thumb.py`; listed in `final/UPLOAD/Upload_Package.md`. **The user chose A (`P3_thumb_A_text.jpg`, taxi street to Kargil ridge) on 2026-12-07.** Flow's aspect dropdown is left on 9:16 for the P1/P2 thumbnails; set it back to 16:9 before long-video stills |
| Upload (P3, then P1, then P2) | Not started; uploading needs the user's OK |
