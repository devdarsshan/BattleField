# Battle of Saraighat (1671): production tracker

**Read this first if you are an AI agent picking up this work**, then `../CLAUDE.md` and `../_channel-context/*.md`. Update this file after every step.

Video 2 in `../_channel-context/Video_Roadmap.md`.

**Flow project:** "Battle of Saraighat", https://flow.google.com/project/7e30e138-eeb5-45f8-b6ca-0b66f13cec3d (open this in the Flow Chrome window before generating). Characters live there as `asset:<name>`.

## Status (2026-10-21)
| Step | State | File |
|---|---|---|
| Research and sources, with disputed-points table | Done | `Sources.md` |
| Competitor breakdown (top 3 videos, comments, hooks, titles) | Done | `Research.md` |
| Script, with anti-slop passes and a fact check | **Done, approved by the user (2026-10-21)** | `Saraighat_Script.md` |
| Beat lines for the voice | Done (42 beats) | `audio/lines.txt` |
| Shot list (characters, 17 keyframes + thumbnail, sets, new kit parts, 42 beat rows) | **Done** (estimated 12:33) | `Saraighat_Shot_List.md` |
| Clips: 42 beats split into 75 clips (2026-10-27) | **Done** | `Saraighat_Clips.md` |
| Narration (Algieba, two keys = 20 a day) | **S01-S21 recorded 2026-10-27**; S22-S42 next (quota) | `audio/Sxx.wav` |
| Flow characters (9) | **Approved 2026-10-27** | `frames/cast/`, sheet `frames/cast/_cast_sheet.jpg` |
| Flow reference still for every clip (75 + thumbnail) | **22 of 75 done** (S01a-S10a, S14a-S16a; first batch approved). Missing: S10b-S13b, S16b-S42, T1 | `frames/Sxxx.jpeg` |
| Blender kit | **Built 2026-10-27** (2 passes): Ahom/Mughal boats, boat bridge, rampart (+gap, workers), hill fort, thatched shelter, all figures incl. sick Lachit, Munawwar, horses. Figures still blockier than Flow cast | `blender/saraighat_kit.py`, `kit_lineup.py` |
| Blender valley map (set B) | **Built** (2 passes): real geography, red/green washes per clip, tokens. Polish left: torn edge, hill green too bright | `blender/assam_geo.py`, `make_map_texture.py`, `map_world.py`, `map_probe.py` |
| Blender narrows (set A) | **Built** (3 passes): 700 m neck between 700 m domes, ~21k trees, villages, day/rain, markers MK_shelter/MK_fort on Itakhuli. Left: S05a camera too high, downstream horizon reads as sea in rain | `blender/assam_flora.py`, `narrows_world.py`, `narrows_probe.py` (narrows.blend 141 MB, git-ignored) |
| Blender hook S01-S02 (narrows, one continuous move) | **Stills approved by Opus after 4 passes; 720p review rendered 2026-10-28. User (2026-10-28): the hook needs more polish; they will give notes after the weekly reset. Wait for them** (`blender/render_hook_review.sh` -> `renders/hook_S01-S02_review_720p.mp4`). Frames 1-460 S01, 461-718 S02. Map: 1-153 Lachit under the shelter; 154-232 push out over the mat; 232-343 soldiers on the rim, Ahom boats turning; 343-460 rise onto the Mughal fleet; 461-718 descend to the moored Ahom boats, Mughals at right. hook_world patches the set at build time (cliff notch on the Itakhuli rim, keep-outs, rocks/huts/clouds hidden, warm 20-23 deg sun); shelter spot is `hook_world.shelter_origin()` | `blender/hook_world.py`, `hook_film.py`, `hook.blend` (git-ignored), `renders/timing_hook.json` |
| Blender figures (kit) | **Reworked 2026-10-28**: smooth low-poly people (rounded heads, tapered limbs, brown skin, thin moustache), new poses kneel_tend, sit_bowl, sit_cross, row, bench, point_as; `make_clay_pot`; fine woven mat. Still stiffer than the Flow cast | `blender/saraighat_kit.py`, `kit_lineup.py` figs_* shots, `renders/cmp_figures_v3.jpg` |
| Blender map beats S03, S04, S06, S07, S09, S15 | **Stills approved by Opus after 3 passes; 720p review rendered 2026-10-28 (`renders/map_review_720p.mp4`, 2:12, sheet `renders/map_review_sheet.jpg`), awaiting the user's review** (`render_review.sh map_film.blend renders/timing_map.json map`). Frames: S03 1-552, S04 553-980, S06 981-1623, S07 1624-2134, S09 2135-2661, S15 2662-3169. Hills rebuilt smaller and more numerous in `map_world.py`. S07 border kept at the Manas line on purpose (Guwahati was Ahom in 1662). S06b has no Flow still: built from the shot list, re-check when a still exists | `blender/map_film.py`, `map_film.blend`, `renders/timing_map.json` |
| Blender narrows beats S05, S12, S16, S17 | **Built, 2 passes (2026-10-28); NOT render-ready.** Frames: S05 1-520, S12 521-940, S16 941-1395, S17 1396-1882. Sheets `renders/cmp_narrows_film_v7_1.jpg`, `_2.jpg`. **Next pass (paused for the weekly limit):** (1) hide the grey boulder blobs and low cotton clouds in every view, as `hook_world` does; (2) S12 night is near-black: lift the moonlight and sky to a deep blue like the Flow still, use an oblique diorama view with the river at left, the moon in frame and a warmer dawn; S12b must end on the river at dawn, not dark forest; (3) S16a second still skims the canopy (raise it); S16b: show the long rampart from a 3/4 high view, with an earth texture and more spread-out workers, not a smooth orange ramp; (4) S17b: frame the whole hero Mughal boat with its gun row, the Ahom boats nearer and bigger, add gun smoke and wakes; (5) S05a: pale blotches on the water | `blender/narrows_film.py`, `narrows_beats.py`, `narrows_film.blend` (git-ignored), `renders/timing_narrows.json` |
| Blender Garhgaon (set C, S08) and Ahom court (set D, S10-S11) | **Stills approved by Opus after 3 passes (2026-10-28); 720p review rendered 2026-10-28 (`renders/court_review_720p.mp4`, 56 s, sheet `renders/court_review_sheet.jpg`), awaiting the user's review. S08 rain half renders very dark; lift it in the next pass**. Frames: S08 1-426, S10 427-885, S11 886-1348 (one timeline, hall at x=4000). Known gaps: S10a king small, S10b crowded, S11a rows sparse, faces blocky, Garhgaon greener than Flow | `blender/court_film.py`, `garhgaon_world.py`, `court_world.py`, `court_film.blend`, `renders/timing_court.json`, `renders/cmp_court_film_v5.jpg` |
| Review renders | `blender/render_review.sh BLEND TIMING_JSON NAME` renders 1280x720/24 samples **JPEG** frames (`review_cli.py`, resumable) to `renders/frames_NAME_720/` and encodes `renders/NAME_review_720p.mp4` with narration (`encode_review.py`). **Drive C: filled up on 2026-10-28** (PNG review frames are ~1.4 MB each): review frames are JPEG now, and frame folders can be deleted once their mp4 exists. Check free space (`df -h /c`) before long renders; finals at 1080p need several GB | |
| Render, edit, upload | Not started | |

## Script numbers
- 42 beats, about 1,450 words. Estimated 12.3 minutes of narration plus the 18 s end screen, about 12.5 minutes (limit 10 to 13).
- The hook is S01-S02: the sick commander, his fleet running, and the open question. The title card comes after S02.
- The end-screen line (S43) points to Hydaspes. Record it only once that video is published; until then, use a silent fade.

## Before locking the script
- Read S. K. Bhuyan, *Lachit Barphukan and His Times* (1947) for the exact wording of Lachit's line (S31) and Ram Singh's praise (S36).
- Read J. N. Sarkar 1992, pp. 211-230, for the army list (S04, S15).
- Confirm the NDA gold medal with an Army or NDA source (S39).

## Order of work for this video (set by the user, 2026-10-27)
1. Split the script into clips (`Saraighat_Clips.md`). 2. Record all narration. 3. Make a Flow reference still for **every clip** and get **all** of them approved.
4. **Only then** start Blender. Strictly no Blender files before the images are final.
   - **Change (user, 2026-10-27 evening):** start Blender now for the clips whose stills exist (S01a-S17b set so far); finish the remaining Flow stills later. Blender work is split between Sonnet agents with Opus orchestrating.

## Next step
Finish the clip stills in story order in the Flow project "Battle of Saraighat" (output `~/flow-mcp-out/Battle_of_Saraighat/`, copied to `frames/` as `Sxxx.png`), send them for approval, and record S22-S42:
`python _tools/record_batch.py --battle "Battle of Saraighat" S22 S23 ... S42` (uses every key in `~/.flow-mcp/`). Read the shot list's "Sensitivities" first: Guru Tegh Bahadur is never shown as a figure.

## Trial: Veo instead of Blender (2026-10-28)
The user asked to test AI video in place of Blender. S01a, S01b and S02 were made with **Veo 3.1 Lite** in Flow (10 credits each, 30 in total, within the free 50 a day), from the approved stills:
S01a = first frame S01a still, last frame S01b still; S01b = first S01b, last S02; S02 = first S02. Files: `clips/S01a_veoLite.mp4`, `S01b_veoLite.mp4`, `S02_veoLite.mp4` (1080p upscale, 24 fps, 8 s, with a Veo audio track to drop). Review sheets (no playback needed): `clips/_review/veoLite_test_sheet.jpg`, `joins.jpg`, `wm_check.png`.
- Look matches the stills well; the first/last-frame joins are near seamless (S01b to S02 exact).
- **Visible "Veo" watermark** bottom right (Pro plan). A centred 1.08x crop removes it.
- **The Gemini sparkle watermark is baked into every approved still** and Veo animates it (it warps in S02). Clean it off the stills before animating; the crop cannot reach it.
- S02: cannon smoke grows huge and the Ahom boats drift out of frame by the end; reroll or use the first 5 s.
- Clips are fixed at 8 s, but S01a+S01b+S02 need about 29 s: slow to about 0.85x or add Extend clips.
- Flow downloads failed with "finished tile is no longer in the grid"; `flow_download` with the auto titles fetched them free. Never regenerate after that error.
Awaiting the user's verdict: Veo for the whole film, or stay with Blender.

## Hook S01-S02: user's polish notes (2026-10-28) — DO NOT START until the user says "start"
Screenshots: `review_notes/hook_v1/1.webp` ... `6.webp` (from `blender/renders/hook_S01-S02_review_720p.mp4`).
1. **River flickers.** In images 1 and 2 the river looks different from frame to frame, and in the video it blinks (colour/brightness jumps).
2. **Floating crop.** Image 3: a patch of crop/plants looks like it is floating in the middle of the river.
3. **Same river patches.** Image 4: the same floating patches on the river.
4. **Soldiers in the air.** Image 5: the soldiers on the rim look like they are standing in the air, not on the ground.
5. **Camera not smooth.**
   - From the soldiers to the Mughal boats it jerks.
   - From the boats down to the foot of the hill it stops in the middle of the hill for about a second, then goes down.
   - From there to the moored boats it is not smooth either.
   - The whole move must be one smooth, continuous glide with no stops.
6. **Last shot river.** Image 6: the river does not look good in the final shot (flat, plain pale green water).

Likely causes, for whoever fixes it (to check, not confirmed):
- 1: animated water or swell material, or the haze/screen-space reflections in EEVEE.
- 2 and 3: the sandbar or grass patches (`nw.BARS`, river grass) sitting on the water.
- 4: the rim soldiers placed at a height that doesn't match the patched (notched) terrain.
- 5: Bezier camera keys easing to a stop at each key. Fix with one spline path, or linear/auto handles at even speed.
- 6: the water material and lighting at low angle.

## New kit this video needs (details in the shot list)
River narrows between hills, earthen ramparts, Ahom war boats (small, fast), Mughal war boats (big, with cannon), the boat bridge, Rajput cavalry, Ahom soldiers, the hill camp at Itakhuli, and a map of the Brahmaputra valley.

## Flow MCP lesson (2026-10-27)
Only one flow-mcp process owns Chrome and port 8787; others are clients. If the owner's Claude session closes, the owner dies, its queue is lost
and every client answers "fetch failed". Use Flow from one session at a time, keep the Flow Chrome window un-minimized (minimized = "tile menu did
not open" on every download), and attach at most 2 reference images per still.

## Colour grade (user, 2026-10-27)
Renders must be rich and lively, never dull or faded, and keep one grade through the film. Every scene calls
`blender/saraighat_look.py` last: `look.apply(scene, "outdoor" | "rain" | "map" | "interior" | "night")`. Already wired into
`narrows_world.py`, `map_world.py` and `kit_lineup.py`. Map red wash is crimson-coral (222, 58, 72) so it never reads as saffron.
Before/after: `blender/renders/cmp_grade_all.jpg`, `cmp_grade_v5_map.jpg`.
