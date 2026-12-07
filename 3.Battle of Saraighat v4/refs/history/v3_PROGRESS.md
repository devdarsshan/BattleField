# Saraighat v3: progress

Plan and rules: `V3_PLAN.md`. Update this file whenever a step starts or finishes (other agents continue from it).

| Phase | What | Status | Files / notes |
|---|---|---|---|
| 0 | Setup: folder, Godot project, tools, references | ✅ 2026-11-08 | Godot 4.7.2 in `../_tools/godot/`; project `godot/` (set player, character kit, line-up, probe); tools `tools/`; S24 council set works (`review/check/`) |
| 1 | Flow reference stills S01-S42 | ⏳ S01-S17 exist (from v1, `refs/flow/`), S18-S42 to make | Flow project link in memory "flow-projects". Needs the user's approval of every still |
| 2 | Character kit + line-up approval | ⏳ started | `godot/scripts/characters.gd`: king, Atan, noble, bearer, Ahom guard. First fix: arms float apart from the torso in the neutral pose (`review/lineup/`) |
| 3 | Motion kit | - | |
| 4 | World kit (Godot terrain/river/sky; Blender props) | - | S24 hall available: `godot/sets/council/` |
| 5 | Pilot S01, S02, S24 | - | Gate: user approves the look |
| 6 | Full build S01-S42, 720p reviews | - | |
| 7 | 1080p finals, sound, upload | - | |

## Assets in this folder
- `Saraighat_Script.md`, `Saraighat_Shot_List.md`, `Sources.md`, `Research.md`: copied from v1 (same text in v1 and v2).
- `audio/S01-S42.wav` + `lines.txt` (all 42 Algieba takes, 12.7 min of beats), `audio/music/` (beds used by v2's mix).
- `refs/cast/` (9 Flow character portraits), `refs/flow/` (Flow stills S01-S17), `refs/competitor/` (shot-grammar frames),
  `refs/look/S24_characters_before_after.jpg` (Blender figures vs Godot characters).
- `godot/sets/council/`: the S24 court exported from v2's Blender file (hall, staging, animation, cameras, metadata).

## Scenes S01-S05 (2026-11-08, built from scratch in Godot, no v2 assets)
- `godot/film.tscn` + `godot/scripts/film/`: `mb.gd` (flat-shaded mesh builder), `flora.gd` (trees, bamboo, areca, banana, huts, shelter),
  `boats.gd` (Ahom war boat + rowers + oars, Mughal ship, crowd figures), `narrows.gd` (set A: terrain, faceted river, vegetation,
  villages, clouds), `map_world.gd` (set B: parchment map, hills, tokens, arrow), `film.gd` (beats S01-S05: cameras, fleets, smoke,
  lighting, dim on "a defeat"). Characters from `characters.gd` (added Lachit, Captain; upper arms moved in).
- Look test: `godot --path godot res://film.tscn -- --beat=S01 --density=0.6 --stills=0,5,12 --out=DIR` (`--cam=x,y,z,tx,ty,tz,fov` to debug).
- Render: `bash tools/render_beat.sh S01` (720p, narration laid in) or `bash tools/render_queue.sh S01 S02 ...`; about 1.5 s a frame.
- Not done yet: S06 onward; map hills are plain icospheres; characters are simple (user asked for little detail).

## Log
- 2026-11-08: setup done by Claude (Opus) at the user's request; S24 Godot trial and character exploration are in `../godot/`.
  Note: v2's `blender/renders/` folder (S01-S21 and S22-S24 review videos, timing files, stills) was emptied into the Recycle Bin
  at 13:10 on 2026-11-08 outside this session; the user has not said whether to restore it.
