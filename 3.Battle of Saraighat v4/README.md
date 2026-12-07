# Battle of Saraighat v4: start here

The whole Saraighat film (S01-S42), rebuilt from scratch on **the pipeline that finished Hydaspes** (2026-11-18).
This folder is self-contained: everything worth keeping from v1, v2 and v3 was copied in on 2026-11-18, so those three folders can be deleted.

**Read, in order:** `PROGRESS.md` (what is done, what is next) > this file > `../CLAUDE.md` > `Saraighat_Shot_List.md` (sets, characters, sensitivities, beat table).
**Learn the pipeline from the finished film:** `../2.Battle of Hydaspes/PROGRESS.md` and its `godot/scripts/film/set_*.gd` are the worked example for every step below.

## What is already done (carried over)
| Item | State | Where |
|---|---|---|
| Research, sources, disputed points | Done | `Sources.md`, `Research.md` |
| Script, approved 2026-10-21, packaging updated 2026-11-16 | Done | `Saraighat_Script.md` (title chosen by the user on 2026-11-16: "Battle of Saraighat (1671): How Lachit Borphukan Trapped the Mughal Fleet in a 1 km River") |
| Narration, Algieba, 42 takes | Done, never re-record without the user | `audio/S01-S42.wav`, `audio/lines.txt` |
| Beat timings for Godot | Done: 12.68 min + 18 s end screen = about 13.0 min (the upper limit) | `godot/beats.json` (`python tools/make_beats.py`) |
| Shot list (42 beats, 17 keyframes + thumbnail, sets) | Done; header updated for Godot | `Saraighat_Shot_List.md` |
| 75-clip still descriptions (one picture per clip) | Done in v1; use as Flow prompts | `Saraighat_Clips.md` |
| Flow characters (9), approved 2026-10-27 | Done; saved in the Flow project as `asset:<name>` | `refs/cast/` |
| Music (6 Kevin MacLeod tracks, CC BY 4.0) and CC0 effects | On disk | `audio/music/`, `audio/sfx/` (credits in each) |

**Flow project:** "Battle of Saraighat", https://flow.google.com/project/7e30e138-eeb5-45f8-b6ca-0b66f13cec3d (open it in the Flow Chrome window before generating).

## Folder
```
3.Battle of Saraighat v4/
  README.md  PROGRESS.md
  Saraighat_Script.md  Saraighat_Shot_List.md  Saraighat_Clips.md  Sources.md  Research.md
  audio/      S01-S42.wav, lines.txt, music/ (6 tracks), sfx/ (CC0)
  godot/      Godot 4.7 project: the Hydaspes kit and player, no Saraighat sets yet
    beats.json  film.tscn  project.godot  override.cfg  textures/parchment.png
    scripts/characters.gd            named characters (Hydaspes ones now; add the Saraighat cast)
    scripts/film/film.gd             player: loads set_<name>.gd per beat, looks, camera, render, anchors
    scripts/film/mb.gd flora.gd kit.gd beasts.gd troops.gd river.gd   kit (flora already has bamboo, areca, banana, huts)
    scripts/film/set_test.gd         asset sheet (--test=kit)
    scripts/tools/anchors.gd         world points for the tactical overlays
  tools/      make_beats.py wav_timing.py render_beat.sh render_queue.sh join_film.sh sound_mix.py export_anchors.sh fetch_sfx.py
  edit/       make_overlays.py make_tactical.py edit_final.py make_package.py make_thumbnail.py make_shorts.py (Hydaspes copies: replace the beat data)
  refs/
    flow/       v4's approved Flow stills (empty: start here)
    flow_v1/    Flow stills S01a-S17b made in v1 + contact sheets (candidates; re-approve before use)
    cast/       9 character portraits + sheet
    competitor/ shot-grammar frames from the top Saraighat video
    map/        real Assam geography (assam_geo.py, make_map_texture.py) and the v1 map texture, borders and red/green washes
    veo_test/   the 3 Veo Lite clips from v1 (S01a, S01b, S02) and their review sheets: motion references
    code_v3/    v3 Godot code (boats.gd, narrows.gd, map_world.gd, film.gd, characters_v3.gd, tools): read for ideas, not loaded
    old_builds/ what earlier attempts looked like: v1 Blender sheets, v2 sheets, v3 S01-S05 clips and stills, the user's hook notes
    history/    v1/v2/v3 trackers and plans (decisions and lessons)
  renders/  final/  review/  blender/   (outputs; renders and frames are git-ignored)
```

## How to build it (the Hydaspes order; get the user's sign-off at each gate)
1. **Flow stills for the whole script first.** Keyframes K01-K17 and T1 from the shot list, plus one still per clip where a beat needs it (`Saraighat_Clips.md` has the prompts). Use the cast assets in every prompt. `refs/flow_v1/` already has S01a-S17b: show them to the user and keep the ones they approve. Save approved stills as `refs/flow/Kxx_name.jpeg`. **Gate: the user approves every still.** Hydaspes lesson: the beats built without an approved still were the weak ones.
2. **Saraighat kit**, built in code like Hydaspes (`kit.gd`, `troops.gd`, `beasts.gd`, `characters.gd`):
   - Boats: Ahom war boat with rowers (long, narrow, low), Mughal war boat (big, high-sided, up to 16 cannon, cabin), the boat bridge. Start from the ideas in `refs/code_v3/boats.gd`.
   - Earth rampart with ditch and bamboo palisade; Garhgaon wooden palace on a plinth; Ahom court hall; Mughal tents, cannon, horse lines.
   - Characters to match `refs/cast/`: Lachit (well, and sick in a shawl), Chakradhwaj, Udayaditya, Atan Burhagohain, Ram Singh (on foot and on a white horse), Munawwar Khan, Ahom soldier and rower, Mughal soldier, Rajput horseman. Horses are in `beasts.gd`.
   - Check with `--test=kit` sheets. **Gate: the user approves the line-up.**
3. **Sets**, one script each in `godot/scripts/film/set_<name>.gd` with `build(f)`, `keys(f)`, `update(f, t)` (copy the shape of a Hydaspes set):
   | Set script | Shot-list set | Beats | Notes |
   |---|---|---|---|
   | `set_narrows.gd` | A, H | S01-S02, S05, S12, S16-S19, S23, S26-S35, S38-S42 (28 beats) | The main diorama: river about 1 km wide between steep hills, Itakhuli hill and fort, ramparts, both fleets. Adapt `river.gd` (Hydaspes river terrain) and the shape in `refs/code_v3/narrows.gd` |
   | `set_map.gd` | B | S03-S04, S06-S07, S09, S15, S37 | Do it the Hydaspes way: a Flow-made relief map of the Brahmaputra valley as the texture (like `world_relief.jpg` / `punjab_relief.jpg`), red and green washes painted to its rivers, dotted routes, tokens. Real coordinates in `refs/map/assam_geo.py` |
   | `set_court.gd` | D | S10-S11, S24-S25 | Pillared hall, throne platform, surroundings seen through the doors |
   | `set_camp.gd` | F | S13-S14, S22, S36 | Mughal camp, day, dusk and night (the raid) |
   | `set_garhgaon.gd` | C | S08 | Palace at the gate, then rain |
   | `set_alaboi.gd` | G | S20-S21 | Open plain, the Rajput cavalry charge (no gore) |
4. **Pilot: S01 and S02** (the hook) rendered at 720p with narration. **Gate: the user approves the look before the rest is built.**
5. **Full build in story order**, 720p clips per beat, joined draft (`bash tools/join_film.sh`), then the user's review rounds. Fix beats against their Flow stills.
6. **Finals**, exactly as Hydaspes did: 1080p per beat (`RES=1920x1080 CLEAN_FRAMES=1 bash tools/render_beat.sh Sxx`), sound mix (`tools/sound_mix.py`, refill its BEDS and SFX tables for Saraighat), tactical overlays (`tools/export_anchors.sh` then `edit/make_tactical.py`), title card, plates and labels (`edit/make_overlays.py`), `edit/edit_final.py` (-14 LUFS), subtitles, chapters, description with music credits (`edit/make_package.py`).
7. **Thumbnails in Flow** (three, one per A/B/C title, battlefield from above, small text, bottom-right corner left for the logo; memory "thumbnails-in-flow") and **Shorts** (`edit/make_shorts.py`).

## Commands (Git Bash, from this folder; wrap every Godot call in `timeout`)
```
G=../_tools/godot/Godot_v4.7.2-stable_win64_console.exe
python tools/make_beats.py                                         # godot/beats.json from the takes + shot list
timeout 180 "$G" --headless --path godot --import                  # after adding scripts or textures
timeout 200 "$G" --path godot --resolution 1280x720 res://film.tscn -- --beat=S01 --stills=0,6,12 --out=DIR   # look test, stills only
timeout 200 "$G" --path godot --resolution 1280x720 res://film.tscn -- --test=kit --stills=0 --out=DIR        # asset sheet
"$G" --path godot --max-fps 24 res://film.tscn -- --beat=S01       # live preview (silent; do not leave running)
bash tools/render_beat.sh S01                                      # renders/S01_720p.mp4 with narration
RES=1920x1080 CLEAN_FRAMES=1 bash tools/render_beat.sh S01         # final
bash tools/render_queue.sh S01 S02 S03                             # several beats
bash tools/join_film.sh                                            # final/Saraighat_draft_720p.mp4
python tools/wav_timing.py S01 S02                                 # pause points inside the takes (where shots cut)
```

## Rules for this film
- **Packaging:** title above (chosen 2026-11-16); thumbnail = the narrows from above with the boat bridge closing on the Mughal fleet; tactical overlays listed in the script header. Pinned comment: "Which battle should we break down next?"
- **Sensitivities** (shot list): Guru Tegh Bahadur never shown as a figure; the uncle scene turns away before any strike; no gore; the princess only as a closed palanquin; no religious buildings as symbols.
- **Colours:** Ahom red and white, Mughal green, Rajput saffron, never mixed. Rich, lively grade; ACES tone mapping, not AgX. Night = deep blue with warm firelight.
- **Timing:** beat = 0.8 s lead + narration + 0.6 s tail, minimum 10 s, 24 fps. Cut shots at the pauses from `tools/wav_timing.py`.
- **No playback** of audio or video by any agent (CLAUDE.md rule 8). Check renders as still frames.
- **Disk:** keep several GB free on C: before rendering (Hydaspes: a full disk gave empty frames and a 0-byte clip). Delete frame folders once a clip is approved.
- **Length:** 13.0 min with the end screen, at the limit. Do not add beats; if a beat must grow, ask the user what to trim.

## Lessons from Hydaspes to apply from the first beat
- Flow still first, then build to match it, for every beat.
- Maps look best as Flow-drawn relief textures with territory washes painted to the river lines and dotted routes between exact places.
- The camera stays above crowds and camps (tilted top-down); it never drops through them to the ground.
- Give the second half as much camera and character movement as the first; Hydaspes's review found it static and pale.
- Rivers need a real channel in the terrain, not water lying under the ground.
- Crowds as loose groups, not grids; elephants walk, riders should not slide.
- Render the big window problem away: `render_beat.sh` already renders in a small always-on-top window so frames do not freeze.

## Not carried over (on purpose)
- v1 and v2 Blender scenes and scripts (`.blend` files, kit, worlds). The pipeline is Godot; v1's and v2's tracked scripts stay in git history (commit 336ba21).
- v1 Blender review videos (hook, court, map, about 190 MB) and all frame folders; their contact sheets are in `refs/old_builds/`.
- v3's `godot/sets/` (the S24 council hall and map exported from v2's Blender files) and the root `../godot/` S24 trial.
