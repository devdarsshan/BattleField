# Saraighat v2: progress (S01-S21, picture only)

Plan and rules: `V2_PLAN.md`. Started 2026-10-28. Built by Sonnet 5.5 agents, reviewed by Opus.
The user allowed going past the 70% weekly limit for this job, first to 92%, then (17:55 IST) up to 100% to make it fast (2026-10-28). At 82% (17:10 IST) the map, court, walls and camp agents were paused, so the work finishes in story order; they resume after the weekly reset at 18:30 IST. No video renders until the user says so.

| Set | Beats | Owner | Status | Files / notes |
|---|---|---|---|---|
| Kit (characters, actions, crowds, depth of field) | all | kit agent | ⏳ v2.3 fix pass (v2.2 live) | `blender/saraighat_kit.py`, `saraighat_look.py`, `crowd.py`, `kit_lineup.py`; API in `blender/KIT_V2.md`; sheets `renders/compare/kit_lineup_*.jpg`. Opus review: factions and named characters read clearly. To fix: crowd blocks look like rigid grids (loosen ranks, vary spacing and facing), dust is a row of separate balls (make it a soft continuous cloud), straight arms and legs (add elbow and knee bends to walk, row, gallop and plead), uncle and Udayaditya too alike |
| River narrows | S01, S02, S05, S17 | narrows agent | ✅ stills accepted by Opus after 3 passes (`renders/compare/narrows_all_v3.jpg`) | `blender/v2_narrows_world.py`, `v2_narrows_film.py`, `v2_narrows.blend` (12.5 MB), `renders/timing_v2_narrows.json`. Frames: S01 1-460, S02 461-718, S05 719-1238, S17 1239-1725; sheets `renders/compare/narrows_*.jpg`. Pass 1 (Opus review): structure and factions fine; palette neon (lime hills, cyan river), flat noon light, canal-like banks, S01 framing, empty S05 shots, weak depth of field, ball smoke. Pass 2 fixed these (sheet `renders/compare/narrows_all_v2.jpg`, accepted by Opus apart from the S17 cannon smoke, S17 steersman crop, S01 Lachit not sick enough and small boats in S01 G river: pass 3). Pass 3 done. Left for later: the cannon puffs are still small faceted blobs, Lachit's shawl reads as a blue cape, muzzle flashes not seen in a still yet |
| Itakhuli fort and earth walls | S12, S16, S18, S19 | walls agent | ⏳ pass 2 (15 shots built, frames S12 1-420, S16 421-875, S18 876-1230, S19 1231-1658; fixing orange earth, flat S18, tiny S16 workers) | `blender/v2_walls_world.py`, `v2_walls_film.py` |
| Garhgaon and the Ahom court | S08, S10, S11 | court agent | ⏳ resumed 17:55 IST with kit v2.2 | `blender/v2_court_world.py`, `v2_court_film.py` |
| Ram Singh's camp and Alaboi | S13, S14, S20, S21 | camp agent | ⏳ resumed 17:55 IST with kit v2.2 | `blender/v2_camp_*.py`, `v2_plain_*.py` |
| Valley map | S03, S04, S06, S07, S09, S15 | map agent | ✅ pass 2 reviewed by Opus (`renders/compare/map_all_v2.jpg`, 22 shots, 1280x720 stills). Left: peach red wash in S06_c/d and S09, S03_b sick Lachit waits for the hero figure, S15_c cavalry/foot overlap | `blender/v2_map_film.py` |
| 720p review render (Narrows) | S01, S02, S05, S17 | narrows | ✅ done | 1,725 frames rendered & encoded -> `renders/narrows_review_720p.mp4` (71.9s) |

## 2026-11-03 fix round (after the user's full-size review of S01/S02)
Findings: close-up figures crude (boxy, balloon shoulders, bar brows); Lachit sat upright though the line says "lies sick" and a flat blue shawl slab looked like a hat brim; a stranger stood in S01 G2 (should be Lachit's own point of view); the tilt-shift blurred screen bands, not distance.
Actions: kit agent builds a hero close-up tier (`hero=True`, v2.4: proportions, acting faces, lying Lachit with a blanket-style shawl). Narrows agent: S01 G1 at mat height, S01 G2 as Lachit's POV with no figure, depth-based blur. All other set agents resumed with: full-size review of every close shot against its narration line, depth blur only, hero figures when published.
Live preview: `blender/open_set.sh narrows|map|court|walls|camp|plain` opens the set in the Blender window (camera view, frame 1). Draft video: `bash bl.sh -b v2_SET.blend -P preview_cli.py -- OUT_DIR --step 2` (about 1.5 s a frame at 854x480 while agents are rendering; about 2 h for all of S01-S21).

## 2026-11-03: everything stopped by the user
All six agents and their Blender jobs were stopped at the user's request. State when stopped: kit v2.4a published (`hero=True` live; v2.4b with the Ram Singh coat colour, envoy sash, hand and torso fixes, lying Lachit with a blanket shawl, desk_bow, bigger bow_head and horse neck was in progress, a partial patch may be unsaved); narrows pass 3 plus the S01 POV and depth-blur fix in progress; court, walls (S18 hero rebuild) and camp (hero close shots) in progress; map pass 2 done. Resume with SendMessage to the same agents.

## 2026-11-03 sequence (user: build one by one in scene order, stop building at 85% weekly, let renders finish)
- Kit v2.4b published (hero close-up figures; lying sick Lachit with blanket shawl; standing heroes still stiff).
- Narrows: finished (`renders/compare/narrows_all_v4.jpg`); 720p review render started 20:10 IST -> `blender/renders/v2_narrows_review_720p.mp4` (log `renders/render_v2_narrows.log`, about 2.5 s a frame, about 70 min).
- Map: agent running (final polish). Then court, walls, camp and plain, one at a time. A guard stops all agents at 85% weekly, never the renders.
- Map: finished (`renders/compare/map_all_v3.jpg`; lying hero Lachit in S03_b, coral wash on the paper only). Queued behind the narrows render by `blender/render_queue.sh` (add a line `BLEND TIMING NAME` to `blender/renders/render_queue.txt` for each finished set; log `renders/render_queue.log`).
- Walls: finished (`renders/compare/walls_all_v3.jpg`; S18 reframed as a two-shot with both faces, swing-away to a clean wall). Queued after the map render.
- Camp (S13-S14) and plain (S20-S21): finished with hero figures (`renders/compare/camp_plain_all_v2.jpg`); queued after walls. Weak: S13 close (shield and horse hide Ram), S21 bowed Lachit stands in an empty field and reads as bending over, camp hills busy with facets.
- Court (S08, S10, S11): finished (`renders/compare/court_all_v2.jpg`), built after kit v2.4b; queued in story order (narrows, map, court, walls, camp, plain). Hengdang is a stand-in prop; hands and torsos still stiff.

## 2026-11-04
- All six 720p review videos rendered and joined in story order: `blender/renders/Saraighat_v2_S01-S21_720p.mp4` (6:45, narration only).
- Sound: `blender/make_sound_mix.py` mixes Lyria beds (war drums / calm) ducked under the narration plus Freesound CC0 effects (waves, ship creak, rain and thunder, fire, cannon volley in S17, drums, musket and crowd in S21) onto the joined video -> `Saraighat_v2_S01-S21_720p_sound.mp4` (-16 LUFS). Not listened to by Claude; the user judges by ear. Edit BEDS and SFX in the script to change it.
- Weekly usage 89% at 2026-11-04 14:00 IST (reset 18:30 IST). Fix pass for the weak spots (stiff standing figures, hengdang prop, S13 close, S21 bowed Lachit, S18 review, busy camp/plain hills) is scheduled to start after the reset.

## 2026-11-07: S22-S24 built by Gemini (Antigravity CLI), reviewed by Claude
- New sets (one beat each), written by Gemini agents through `_tools/agy_run.sh` (locked to the BattleField folder, no terminal);
  Claude ran every build and still (`_tools/agy_blender_round.sh`) and reviewed. Briefs: `_agy/tasks/`, logs and reviews: `_agy/logs/`.
  - S22 night raid: `blender/v2_raid_world.py`, `v2_raid_film.py`, `v2_raid.blend`, frames 1-387 (H camp 1-122, G raiders 123-254, G Ram Singh in his tent 255-387).
  - S23 arrow letter: `blender/v2_letter_world.py`, `v2_letter_film.py`, `v2_letter.blend`, frames 1-329 (G arrow into the post 1-191, G guard with the blank letter 192-329).
  - S24 council: `blender/v2_council_world.py`, `v2_council_film.py`, `v2_council.blend`, frames 1-385 (king doubts / meet Atan / two-shot / king listens).
- Claude fixes inside Gemini's files: S22 fire was parented with a doubled offset (flames 85 m away); S23 `animate_action(seed=)` crash,
  face fill light, shot 2 reframed, letter turned to face the camera; S23's hilltop reveal shot dropped (hillside read black at night).
- Weak spots left: S22 flames a bit salmon-pink and the smoke is faceted; S23 huts are the kit's gable huts (plaster walls, windows),
  night there is warmer than S12; S24 opening shot does not show the letter in the king's hands.
- 720p review renders started 19:00 IST (`render_review.sh`), joined by `blender/join_s22_s24.py` ->
  `blender/renders/Saraighat_v2_S22-S24_720p.mp4`. Old S01-S21 per-set frames, patches and set videos deleted to free 2.1 GB
  (kept: `Saraighat_v2_S01-S21_720p.mp4` and `_sound.mp4`).
- 2026-11-07 evening: S22-S24 rebuilt by three Sonnet agents (brief `_agy/tasks/sonnet_S22-S24_brief.md`), same files and frame
  ranges, reviewed by Opus and re-rendered at 720p; joined again into `Saraighat_v2_S22-S24_720p.mp4`.
  S22: real growing tent fire, raiders lit orange, bigger camp fires (weak: faceted smoke, dark grove, green-lit tent roof).
  S23: blue night with stars, hill and river; arrow flight across the sky; blank letter unrolled face-on; hilltop lamp shot back
  (weak: oversized white fletching flashes at the pull ~f200, guard 2 stiff, lamp only a glow dot).
  S24: king holds the letter, noble line, umbrella bearer, Atan steps out of the line (weak: fixed face, uniform nobles).
