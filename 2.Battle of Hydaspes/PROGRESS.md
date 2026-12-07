# Battle of the Hydaspes (326 BC): production tracker

**Read this first if you are an AI agent picking up this work**, then `../CLAUDE.md` and `../_channel-context/*.md`. Update this file after every step.

Video 2 in `../_channel-context/Video_Roadmap.md` (re-scored 2026-11-16). **In production since 2026-11-16** (the user moved here from Saraighat).
Pipeline: **Godot 4** (first set up for Saraighat v3; the Saraighat v4 rebuild now starts from this film's kit). The shot list still says "Blender build" in places; read that as "Godot build".

## Status (2026-11-18)
| Step | State | File |
|---|---|---|
| Research, sources, disputed-points table | Done | `Sources.md` |
| Competitor breakdown | Done | `Research.md` |
| Script (approved by the user 2026-10-21) | Done | `Hydaspes_Script.md` |
| Voice, Algieba | **Done, 41/41** | `audio/S01-S41.wav`, `audio/lines.txt` |
| Shot list | Done | `Hydaspes_Shot_List.md` |
| Packaging to the new rules | Done 2026-11-16; title needs the user's pick | script header |
| Flow reference stills | 5 of 26 made (K01, K02, K03, K14, T1). **The user said on 2026-11-17 that they never dropped Flow references; the beats built without them are the weak ones. Every reworked beat gets Flow stills first, approved, then built to match.** Review notes (2026-11-17) on the first draft: S05 map should look like a real-world map with a dotted route between exact places; S06 Taxila pale and unfinished; S07/S08 should be a close-up section of that same map, with movement; S11 camera must stay above the grain camp (tilted top-down), not pass through it or drop to the ground; S17/S18 chariot scenes need more detail; second half lacks camera and character movement and colours are pale | `refs/flow/` |
| **First-pass build, all 41 beats** | **Built in Godot 2026-11-17.** Every beat is staged, lit and has a camera; none has been reviewed by the user yet | `godot/` |
| 720p renders with narration | **Done 2026-11-17: 41/41 clips, joined draft is 12 min 19 s (251 MB).** Not yet watched by the user. Frame folders were deleted to free disk space (only `renders/frames_S37` remains); a beat's frames come back when it is re-rendered. Keep several GB free on C: before rendering: a full disk leaves empty frames and a 0-byte clip | `renders/Sxx_720p.mp4`, `final/Hydaspes_draft_720p.mp4` (`bash tools/join_film.sh`) |
| Review round 1 fixes (2026-11-17) | **In progress.** Flow stills approved for S05, S06, S07/S08, S11, S17 (`refs/flow/K04-K13`) and rebuilt to match: S05 world map is now the Flow relief texture (`godot/textures/world_relief.jpg`, lon/lat fit in `set_map.gd`) with an animated dotted route through Pella, Egypt, Babylon, Persepolis, Bactra, Taxila; S07/S08/S32/S39/S40 use `punjab_relief.jpg` (a detailed Flow redraw of that section of the world map) with territory washes painted to its river lines (`wash_*.png`; `g(u, v)` takes texture fractions in Punjab mode); S06 Taxila in brick and timber with banners; S11 grain stacks, carts and porters under a high tilted camera; S17/S18 30 chariots, flying mud, clearing-storm light. **Film-wide colour fix: tone mapper AgX to ACES** (AgX was fading every beat), exposure pulled down in `look()`. Then S18 and S22-S25 rebuilt to K13b/K16/K17/K18 (arrows and javelins in flight, front ranks thrown back, elephants reach the phalanx, son falls from his chariot, cavalry ring closes on Porus, S24 swings to the river for the camp's crossing). **The battlefield set now has a real river channel** (`river_k()` in `set_field.gd`, x -750 to -420); before, the water sat under the ground. User approved S05-S08, S11, S17 and the stills for S18/S22-S25 (2026-11-17). Map beats S32/S36/S39/S40 rendered on the new textures (washes lighter, routes dotted) and S37 rebuilt to Flow still K24 (framed map with the whole campaign drawn, brass candles, red book's cover opens on "legends", camera pulls back then pushes to the books): `review/round1/map_beats_720p.mp4`. Flow stills for S26-S29 made (K18b, K18c, K19, K19b), awaiting approval. Still to do: build S26-S29, second-half movement. Live preview without rendering: `godot --path godot --max-fps 24 res://film.tscn -- --beat=Sxx` (silent). 720p clips were all deleted on 2026-11-17 to free space; a full 720p re-render of all 41 was started the same evening | `refs/flow/`, `godot/` |
| 1080p finals | **Done 2026-11-18 02:23: all 41 beats at 1920x1080, every one checked for size, length and frozen stretches (none).** Joined: `final/Hydaspes_1080p.mp4` (12:17, picture and narration only). How: `RES=1920x1080 CLEAN_FRAMES=1 bash tools/render_beat.sh Sxx` (size via `godot/override.cfg`; frames saved by `film.gd --frames=DIR` after drawing) | `renders/Sxx_1080p.mp4`, `final/Hydaspes_1080p.mp4` |
| Sound mix | Done for all 41 beats (`tools/sound_mix.py --all --res=1080`): beds per section, effects in narration pauses, battle layers scaled so the background sits ~12 dB under the voice | `final/Hydaspes_<res>p_mix.mp4` |
| Edit | `edit/make_overlays.py` (title card after S02, name/source plates, place labels, odds callouts), `edit/edit_final.py` (overlays, fades, -14 LUFS, 16 Mbps). **Tracking tactical overlays done 2026-11-18** on S05, S07, S08, S11-S13, S20-S22, S24, S32, S34, S39, S40: `bash tools/export_anchors.sh` (headless Godot, `film.gd --anchors=FILE` + `godot/scripts/tools/anchors.gd`: world points per beat projected at 1920x1080 every frame) then `python edit/make_tactical.py Sxx --res=1080` -> `renders/Sxx_1080p_tac.mp4`; `sound_mix.py` uses a `_tac` clip when one exists. Labels hide near the frame edge; arrows draw only while their start is in the picture; a label name with numbered candidates (S20 `eles0..29`, `foot0..10`) picks the best one in frame. Check stills: `review/tac/` | `edit/`, `final/Hydaspes_1080p_FINAL.mp4` |
| Upload | Not started | |

## Godot project (`godot/`)
- `beats.json`: frames, narration length, set and film start time for every beat (made from the wav files).
- `scripts/film/film.gd`: the player. Loads the beat's set script, holds the looks (`look("rain" | "day" | "break" | "dust" | "evening" | "dusk" | "night" | "map" | "candle")`), the camera and helpers (`hero`, `rider`, `astride`, `fire`, `torch`, `add_rain`).
- One script per set, each with `build(f)`, `keys(f)`, `update(f, t)`:
  | Script | Set | Beats |
  |---|---|---|
  | `set_river.gd` | A, the flooded Hydaspes at the camps | S01-S04, S09-S13, S41 |
  | `set_map.gd` | B, the two parchment maps (Greece to India; Punjab's five rivers) | S05, S07, S08, S32, S36, S39, S40 |
  | `set_taxila.gd` | C, the gate of Taxila | S06 |
  | `set_crossing.gd` | E and H, the crossing place and Bucephala | S14-S16, S31 |
  | `set_field.gd` | F and G, the battlefield and the meeting | S17-S30, S38 |
  | `set_beas.gd` | I, the camp on the Beas and the twelve altars | S33-S35 |
  | `set_table.gd` | J, the map table by candle-light | S37 |
  | `set_test.gd` | asset sheet (`--test=kit`) | |
- Kit: `beasts.gd` (elephant with idle, walk, rear, trunk-up; horse), `troops.gd` (foot, riders on elephants, tents, standards, fire), `kit.gd` (cavalry, chariot, levelled-pike soldier, hero gear, cart, altar, boat, wall, gate, dust), `river.gd` (river terrain, water, vegetation, rain), `characters.gd` (Porus, Alexander, Taxiles, Coenus, Meroes, Attalus, Porus's son), `mb.gd`, `flora.gd`.
- Look test: `timeout 200 godot --path godot --resolution 1280x720 res://film.tscn -- --beat=S22 --stills=0,6,12 --out=DIR`. Clip: `bash tools/render_beat.sh S22`. Queue: `bash tools/render_queue.sh S17 S18 ...`. Always wrap Godot in `timeout`.

## Known soft spots in the first pass (fix before finals)
- **It is a first pass.** Each beat was checked on one or two still frames only; motion has not been watched by anyone.
- Maps: the gold and blue washes are pale against the parchment; coastlines and rivers are hand-entered approximations.
- Crowds move as rigid blocks (no walking legs); cavalry and chariots slide. Elephants do walk.
- S22-S24: the elephants thin out as they spread; the phalanx only shifts back, it does not break.
- S18: horsemen tip over to show the losses; S24 has no falling figures. No gore anywhere, by rule.
- S29: the shot list wants a rise into the Punjab map; the build rises into the evening sky instead (a cut to S30 follows).
- S31: Bucephalus lies on his side as a rotated standing model.
- S34: the two speakers are small in frame for the first seconds.
- Taxila's ground is pale; the horse model is plain; smoke columns are stacked blobs.

## Sound (2026-11-16)
- `python tools/sound_mix.py S01 S02 --check` joins rendered beats and adds music and effects: `renders/S01-S02_720p_sound.mp4` (34.5 s, -16 LUFS, narration about 12 dB above the background). Never played by an agent; the user reviews it.
- Hook mix: Kevin MacLeod "Oppressive Gloom" (CC BY 4.0, **credit him in the video description**) ducked under the voice; CC0 rain and thunder, river water, low war drums at the open and under "So, who really won?", a touch of fire as the camera turns to the camp.
- **The user found mix v1 "not good" (2026-11-16).** Measured Battle Analysis by level only (an agent cannot hear): YouTube lists Kevin MacLeod tracks on their Longewala video ("Hitman", "Heroic Age", "Eternal Hope"), the same free CC BY library as ours. Their Panipat video keeps the voice almost dry (bed about 27 dB under the speech peaks); Longewala is bass-heavy and the music rises to voice level in every pause. Neither has a constant hiss.
- **Mix v2:** `renders/S01-S02_720p_sound_v2.mp4`. "Clash Defiant" (driving orchestral) ducked hard under the voice and rising in the pauses; rain kept only as a soft low-passed texture; river, drum and fire layers removed. Floor under speech about -40 dB against v1's -36. Waiting for the user's ear. `--tag=NAME` names the output.
- **Mix v3 (current):** `renders/S01-S02_720p_sound_v3.mp4`. Music "Heroic Age" (one of the competitor's three tracks), elephant calls in the narration pauses (S01 at 5.15 s, S02 at 4.9 s), a far horse whinny as the camera turns to the camp (S01 at 11.2 s), soft rain. Downloaded with the user's OK on 2026-11-16: `audio/music/` (Heroic Age, Hitman, Eternal Hope; `credits.txt`) and `audio/sfx/` (Freesound CC0 via `tools/fetch_sfx.py`; `credits.txt`). Waiting for the user's ear on v1, v2, v3.
- Old note, now solved: nothing licensed is on disk. Freesound CC0 is the place to look (needs the user's OK to download).
- Add each new beat to `BEDS` and `SFX` in `tools/sound_mix.py` as it is built.

## Decisions (2026-11-16)
- **Colours must be rich, not dull** (the user, on the first grey rain frames). Rain scenes use a deep blue storm sky, a warm low sun, green plain, dark mud, a brown river and saffron and gold cloths; saturation 1.4. Do not grade rain as flat grey.
- Porus is drawn 1.45 times life size so he reads from a distance.
- The river is about 210 m wide in the set so the camp fires read from the far bank.
- End-screen line: the next video is now Khanwa, not Sivaganga. Write the line with the Khanwa script.

## Next step
1. The user watches `final/Hydaspes_1080p_FINAL.mp4` (sound, plates, tactical labels) and marks anything to change.
2. **Packaging done (2026-11-18), see `Upload_Package.md`:**
   - **Subtitles:** `final/Hydaspes_EN.srt`, timed to the voice's real pauses.
   - **Chapters:** `edit/chapters.txt`.
   - **Description:** includes the full music (six Kevin MacLeod tracks, CC BY 4.0) and Freesound CC0 credits.
   - **Titles:** three to choose from.
   - **Tags, settings and pinned comment:** written.
   - **Thumbnails (A/B/C test), approved by the user 2026-11-18:** made in Flow on the battlefield base Hydaspes-scene-23, one per title the user chose: A "LOST THE BATTLE / KEPT HIS KINGDOM" (scene-32-v2), B "ALEXANDER vs PORUS 326 BC" (scene-33-v1), C "WHAT HAPPENED NEXT?" (scene-35-v2); few words, small headlines (user: titles were too big), bottom-right corner left empty and covered by the channel logo where Flow puts its mark. `final/thumbnail_A/B/C.jpg` + `thumbnail_clean.jpg`; `edit/make_thumbnail.py`.
   - **Rebuild:** `python edit/make_package.py`.
3. **Shorts made (2026-11-18), see `Shorts_Plan.md`.** Four files in `final/shorts/`: question, elephants, Beas, storm, each 36-50 s. Upload order, titles and descriptions are in the plan. Built with `edit/make_shorts.py`. Not played.
4. The user reviews the thumbnails and Shorts, picks a title, then uploads the long video, followed by one Short every 48 h.

## Script numbers
- 41 beats, about 1,450 words. The hook is S01-S02; the title card comes after S02.
- The answer (S38-S40) has two parts: Alexander won the battle; Porus kept and grew his kingdom, and the army refused at the Beas. Keep this framing; do not say Porus forced the retreat.
- If any Arrian or Curtius section numbers go on screen, check them against the Loeb editions (see `Sources.md`, "Before publishing").

## Accuracy notes (from the shot list)
No towers on the elephants, long Indian bows, long Macedonian pikes, no stirrups, no gore.
