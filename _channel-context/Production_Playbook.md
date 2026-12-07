# Production playbook (all videos)

What the first video (Battle of Colachel: 69 beats, 18 minutes, published October 2026) taught us. Follow this for every new battle.
Style rules stay in `Style_Guide.md`, `Visual_Style.md` and `Blender_Build_Rules.md`; this file adds the pipeline, the numbers and the mistakes
that cost time. If the user says something different, the user wins; write the decision into the battle's `PROGRESS.md`.

## 0. Hook and length (learned from the first video's results, 2026-10-21)
Colachel after 2 days: 23 views, 0.1 hours of total watch time (about 15 seconds per view), no click-through rate shown yet. The channel is new, but
the watch time says viewers left almost at once: the opening (a slow beach and a title card, then a scene-setting line) did not hook. Rules from now on:
- **Script length is strictly 10 to 13 minutes.** Colachel ran 18 minutes; that is too long for a zero-subscriber channel. Cut, do not pad.
  - **Time it with the real pace, not 150 words a minute.** Colachel (2,271 words, 68 beats) came out at 18 minutes: Algieba reads about 132 words a minute, and each beat lasts its narration plus about 1.8 s, with a 10 s minimum. Model: `sum(max(10, words/2.2 + 1.8))` over the beats, plus the 18 s end screen.
  - In practice: **about 1,400 to 1,500 words in about 40 to 45 beats of 22+ words** gives about 12.5 minutes. Short punchy beats get stretched to 10 s each, so merge them (this matters most in the hook).
- **The first 15 seconds must hook.** Open on the most surprising moment or a question, in plain words, with the strongest image on screen at second 0
  (the cannon shot, the burning wall, the captain's choice), not a title card or a wide establishing shot. Then go back and tell the story in order.
- Put the title card and name plates AFTER the hook (about 10-20 s in), or keep the title card under 2 seconds.
- Write the title and thumbnail text first, then make sure the first 15 seconds delivers exactly what they promise.
- Check the numbers 2 days after upload: impressions, click-through rate, average view duration; if average view duration is under 30 s, rewrite the opening and re-upload or replace the first minute.
- Make a **Short (vertical, 30-50 s) from each strongest beat** for discovery, each with its own hook line and a link to the full video. **Shorts are re-rendered vertical, never cut from the 16:9 clips** (rule below, 2026-11-24).

**Update 2026-11-16 (4 weeks of data and the competitor analysis, `Competitor_Analysis.md`):** Colachel ended at 67 views from only 286 impressions
(4.9% click-through, average view 3:25). Retention fell from about 90% to about 25% in the first 45 seconds and then stayed flat to the end. So the
script body holds viewers; the topic, the packaging and the first 45 seconds do not. Added rules:
- **Topic first.** Pick a battle with proven demand (`Video_Roadmap.md`). No hook rescues a battle nobody searches for.
- **Sell it as a 3D battle analysis:** keyword-first title, tactical thumbnail, labels and arrows on screen (sections 6 and 7).
- **State the odds and the question inside the first 30 seconds**, over a shot of the fight itself. Judge the opening by the retention graph at 0:30 and 1:00, not by average view duration.
- Shorts are optional: the competitor's growth is all long-form.

## 0a. Shorts: re-render vertical, staged from the Short's own script (decided by the user, 2026-11-24)
The 16:9 beat clips are **not** reused for Shorts: no crop, no letterbox, no picture centred on a blurred copy of itself (the Colachel, Hydaspes and
first Uri Shorts did that; it is retired). Every Short is rendered again in Godot at **1080x1920** with its own vertical staging, worked out from
that Short's script in `Shorts_Plan.md`:
1. **Write the Short's script first** (opener line N + the beats it uses, trimmed where the plan says). Each segment of the script gets a row in a
   **vertical staging table** in `Shorts_Plan.md`: what is spoken, what must be in the frame, the vertical camera, and what changes from the long video.
2. **Decide the changes per segment, from what the words need:**
   - **Camera:** new keys, never the 16:9 ones. Frame the subject in the middle third, closer than the long shot; turn horizontal moves into vertical
     ones (tilt, rise, climb) and wide pans into a slow push. Tall subjects (cliffs, ropes, peaks, a column climbing) suit vertical: use the height.
   - **Staging:** move figures, props and effects into the narrow frame; a 16:9 shot that spreads action left to right is restaged so it stacks top
     to bottom, or split into two shots. Characters keep their looks and kit.
   - **Maps:** keep north up and India's side as in the long video, but zoom to the one area the line talks about and stack the labels; never
     shrink the whole 16:9 map into the frame.
   - **The opener (N line):** its own picture, chosen for the first-frame hook (motion at second 0).
   - **Timing:** each segment lasts its own narration (N wav, or the beat wav as trimmed) plus about 1 s; no 10 s minimum.
3. **Safe zones:** keep the action out of the top 15% (hook text for the first 3 s) and the bottom 25% (captions and the YouTube buttons);
   the right edge has YouTube's buttons too, so keep faces and key action left of about 85% of the width.
4. **Overlays are redesigned for vertical** (larger text, stacked labels, cards one per screen), with burned-in captions and the end card.
5. **Build:** a Short beat is the long beat's set with vertical camera keys (`RES=1080x1920`; the camera keeps height, so set the vertical FOV and keys for the tall frame);
   check stills first (`--stills`), as for any beat. The sound is the same narration takes and mix.
6. Same review rule as the long video: stills of every Short segment go to the user before the vertical clips are rendered.

## 1. The order of work (and who approves what)
1. Research, `Sources.md`, then the script (anti-slop passes), then the shot list. Script is 10+ minutes; scripts are cut into beats `S01..Snn`.
2. **Plan the whole batch before building** (sets reused vs new, new kit parts, camera idea per beat). Build shared kit parts first, once.
3. Flow reference stills per clip (free) -> **user approves** -> Blender build against the approved still, side by side.
4. Voice: record in beat order, in batches (section 3). The real narration length drives every clip length.
5. Rebuild scenes with the final voice, render per batch (section 4), review, merge, edit (section 6), upload (section 7).
6. Update the battle's `PROGRESS.md` after every beat (other agents continue from it).

**Quality bar (the user flagged this repeatedly):** "no weak stops." Do not hand over a set until the weak spots are fixed: empty ground,
flat colours, frozen figures, tile or horizon edges, a camera that shows unbuilt ground. Check each beat on real frames before saying done.

## 2. Blender: rules learned on top of `Blender_Build_Rules.md`
- **One world.** Reuse the kit (`colachel_kit.py` equivalent), the shared lighting (`scene_base`), the sea, the palette and the figures. Add new parts to the kit; never copy into a scene file.
- **The camera may only look at built ground.** Before animating, probe-render a few stills (960x540, 12 samples) from the keyframe positions and from the
  END of every move. S67's rise out over the sea showed a hard sea-tile edge, a flat green plane and bare pyramids because the camera turned toward
  unbuilt land; the fix was to turn it inland over the monument where the village was built. Rule: end moves over built areas, never along an unbuilt coast.
- **Surroundings are mandatory.** Every set needs its horizon: far sea plane below the tile, far land strips and hills, a sky gradient. No visible tile edges,
  no flat "slab" ground. Interiors and dioramas still need things outside the window or at the table's edge (`surround.py`, `scene_envs.py`).
- **Light:** emissive objects (sun discs, glowing sky parts) must have `visible_shadow = False`, or they cast dark maroon shadows. Use the bounded haze box,
  never a world volume (EEVEE turns black). Keep sunset colours consistent with the neighbouring day clips (check S68 vs S67 style).
- **Clear trees and props along the camera path**, and check that nothing fills the lens.
- **Resolution matters:** judge detail at 1080p, not 720p. Small crowds (troop blocks on maps) and distant ships look weak at 1080p; make them bigger or closer.
- **Maps:** top-down, north up; labels are added in the edit, not in 3D (needs the final frames to place them).
- **Endings:** a closing scene should reuse an existing built area, not a new one-off set (the sunset-stumps ending was rejected).
- **Render each beat as its own job** (own frames folder, own mp4) so a rework redoes only that beat. Keep the old take until the new one is approved.
- Scenes are rebuilt headless with `blender -b -P <scene>_film.py`; clip frame ranges follow the narration, so rebuild after any re-record.

## 3. Voice (Gemini TTS, voice Algieba)
- Free tier: **10 requests per day per Google project** (HTTP 429 `GenerateRequestsPerDay...`). The quota is a rolling window, not a midnight reset.
- `_tools/tts.py` reads several keys (`~/.flow-mcp/`); each extra key from a *different project* adds 10 a day. Never paste keys into chat.
- `python _tools/record_batch.py S08 S09 ...` records lines from `audio/lines.txt` (`Sxx|text`). Do not spend requests on tests.
- A 69-beat film needs about 7 days on one key, 4 with two. Start recording early, in story order, and rebuild scenes only after the take exists.
- Keep old takes in `audio/<voice>/`; a removed line goes to `audio/archive_removed/` (we cut the Plassey call-to-action and kept S69 silent).

## 4. Rendering (numbers from this film)
- Finals: **1080p, 24 samples, 24 fps**. Colab 720p / 16 samples is for previews only.
- RTX 4050 laptop: about 1-2 s/frame at 1080p (benchmark first with `render_local.py --bench 48`; Windows must be set to use the NVIDIA GPU for `blender.exe`).
  Intel iGPU PC: about 1.6-2.7 s/frame on simple scenes, much slower on dense ones. One render at a time per GPU.
- Per-batch package: `colab/build_rtx_package.py LO HI` -> folder + zip (blends, wavs, `manifest.json`, `render_cli.py`, `render_local.py`). Do not commit zips (GitHub 100 MB limit).
  Resumable: frames over 2 KB are skipped on restart. **Never rebuild a package folder that already holds finished renders** (the builder deletes the folder).
- **Video format: H.264 (libx264), CRF 18, yuv420p, AAC, 1080p 24 fps. Never `mpeg4`.** The Colab engine once fell back to `mpeg4` (S08-S18 came out soft) and no longer may.
  After any batch run `ffprobe` on the clips: it must say `h264,1920,1080,24/1`.
- Colab: use `colab/colab_render_final.ipynb`; check the log shows `codec: libx264`; copy results to Drive as they finish.
- Delete frame folders once the mp4 is encoded and approved; they are gigabytes. Keep timing JSONs.

## 5. Merging and checking
- `colab/merge_nested.py FOLDER OUT.mp4 [--max-beat N]` joins clips found in sub-folders in beat order and converts any non-H.264 clip first.
- It needs all beats; it ignores `*_bench.mp4`. Probe durations against `renders/timing_*.json` (they must agree within 0.1 s).
- Watch the joined film once: picture, voice level, joins, labels. Known soft spots go on a list and are fixed per beat.

## 6. Edit (automated, `edit/` of the battle)
- 3D clips contain **no text**. `make_overlays.py` makes the title card (5 s), name plates (first time a person is named) and place/date labels (one list at the top;
  times follow the real clip lengths); `make_srt.py` makes subtitles from the narration; `edit_final.py` assembles with fades and **-14 LUFS** loudness (16 Mbps H.264).
- Check plates on real frames: not over faces. Map labels need the final map frames to place them.
- Chapters: `chapter_times.py <title-card seconds>`; **the first chapter must be 0:00**, at least 3 chapters, each at least 10 s.
- **Tactical overlays are part of the edit:** army labels, movement arrows and short callouts on every map and formation shot. They are what makes the video an "analysis".
- **Add a quiet music bed and sound effects** (cannon, hooves, crowd), licensed only (YouTube Audio Library), kept well under the voice. The competitor uses both and viewers praise them.
- **Music keeps playing, softly, under the narration** (decided by the user, 2026-11-26, from the Kargil mix). Use mild ducking only, so the music dips a few dB under the voice and never goes silent. In `edit/sound_mix.py` that means `DUCK = "sidechaincompress=threshold=0.06:ratio=2.5:attack=80:release=900:makeup=1"` and the background (music plus effects) at `BG_TARGET = -22` LUFS against the -14 LUFS voice. Never use the old hard duck (background at -27 LUFS). This applies to every long video and every Short. Copy the mixer from Kargil (`5.Kargil Tiger Hill/edit/sound_mix.py`).
- A next-battle call-to-action stays out until that video exists.

## 7. Upload (first-video lessons)
- Phone-verify the channel first (needed for videos over 15 minutes and custom thumbnails; can take a day).
- Order: upload file -> title/description (paste file `YOUTUBE_PASTE.md`) -> thumbnail -> playlist -> not made for kids -> altered/synthetic content (AI voice: disclose)
  -> tags -> subtitles **Upload file > With timing** (`.srt`) -> end screen over the last 18 s -> Private check on phone -> Public or Schedule -> pinned comment (after public).
- **Thumbnail: a tactical view, not a poster.** The battlefield from above, both armies in clear colours and labelled, one or two arrows, the battle name and year in large text.
  Make 3 variations from text-free stills (`edit/make_thumbnails.py`); YouTube "Test & compare" can A/B them.
  - **A/B/C must be three different pictures** (different scene, base still, time of day), not one image with three headlines; otherwise the test only measures the text (user, 2026-11-26). Kargil: day plan view (T1), night cliff (K14), summit bunkers (K02).
  - **Logo over Flow's sparkle mark:** the mark is NOT at a fixed spot. After the 1376x768 -> 1280x720 fit it sat at about (1194, 628) on plain stills and about (1164, 600) on stills made with a reference image. Use `5.Kargil Tiger Hill/edit/make_thumbnail.py` (the current version): it finds the star in each image (known spots first, then a search of the corner), paints it out, and centres the 120 px logo on it. Check a zoomed crop of the corner of every thumbnail before delivering.
- **Pinned comment:** ask which battle to break down next.
- Title: `Battle of X (year): How <number contrast or twist>`, optionally `| 3D Battle Analysis`; under 100 characters, no emojis. Never claim "first Asian victory over a European power" style overclaims; say disputed points in the narration.

## 8. Files and housekeeping
- Git keeps scripts, docs, small reference images and timing JSONs. Videos, frames, zips and big renders are ignored. Do not leave Blender `.blend1` backups or test renders.
- After publishing, archive heavy files into one folder outside the repo and copy it to Drive: final clips (not intermediates), narration wavs, `.blend` files.
  Delete: joined intermediates, package folders and zips, preview renders, `.blend1`, frame folders, old voice samples.
- Size budget per video after cleanup: about 1 GB (clips 0.8 GB + wavs 0.2 GB + blends 0.2 GB).
- Keep `PROGRESS.md` current; write decisions (cuts, replaced beats) into it with the date.

## 9. Starting the next battle
1. Copy the pipeline scripts, do not edit them in place: `colab/render_local.py`, `colab/build_rtx_package.py`, `colab/merge_nested.py`, `colab/chapter_times.py`,
   `edit/` (overlays, srt, final), `edit/make_thumbnails.py`, `_tools/tts.py`, `_tools/record_batch.py`. Replace "Colachel" names and the beat/TIMING maps.
2. Start the shared kit from the Colachel kit (figures, palms, boats, ships, tents, stockade, canopy, sea, sun) so the new video looks like the same channel.
3. Reuse this playbook's order: research -> script -> shot list -> Flow refs -> Blender -> voice -> render -> edit -> upload.
