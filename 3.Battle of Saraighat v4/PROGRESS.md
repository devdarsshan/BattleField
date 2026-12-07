# Battle of Saraighat (1671), v4: production tracker

**Read this first if you are an AI agent picking up this work**, then `README.md`, `../CLAUDE.md` and `../_channel-context/*.md`. Update this file after every step (Gemini/Antigravity agents continue from it).

v4 started 2026-11-18, after Hydaspes was finished: the user asked for a rebuild from scratch on the Hydaspes pipeline (Godot 4, Flow stills first). v1, v2 and v3 will be deleted by the user; everything needed from them is in this folder (`README.md`, "Folder").

## Status (2026-11-18)
| Step | State | File |
|---|---|---|
| Research, sources, disputed points | Done | `Sources.md`, `Research.md` |
| Script (approved 2026-10-21; packaging 2026-11-16; title chosen 2026-11-16) | Done | `Saraighat_Script.md` |
| Voice, Algieba | **Done, 42/42** | `audio/S01-S42.wav`, `audio/lines.txt` |
| Beat timings | Done: 12.68 min of beats + 18 s end screen | `godot/beats.json` (`tools/make_beats.py`) |
| Shot list | Done (header updated for Godot) | `Saraighat_Shot_List.md`, `Saraighat_Clips.md` |
| Flow characters (9) | Approved 2026-10-27 | `refs/cast/`, Flow project assets |
| Setup: folder, Godot project (Hydaspes kit + player), tools, edit scripts, references | **Done 2026-11-18.** Project imports cleanly; the `--test=kit` sheet renders | `godot/`, `tools/`, `edit/`, `refs/` |
| 1. Flow reference stills (K01-K17, T1, per-clip where needed) | **Next.** 32 candidates from v1 in `refs/flow_v1/` (S01a-S17b) to show the user first | `refs/flow/` |
| 2. Saraighat kit + character line-up | - | `godot/scripts/` |
| 3. Sets: narrows, map, court, camp, garhgaon, alaboi | - | `godot/scripts/film/set_*.gd` |
| 4. Pilot S01-S02 at 720p | - | Gate: the user approves the look |
| 5. Full build, 720p draft, review rounds | - | `renders/`, `final/` |
| 6. 1080p finals, sound mix, tactical overlays, edit | - | |
| 7. Package, thumbnails (Flow, A/B/C), Shorts, upload | - | |

## Next step
1. Open the Saraighat Flow project in the Flow Chrome window (link in `README.md`; memory "flow-projects").
2. Show the user the v1 stills (`refs/flow_v1/_batch*_sheet.jpg`) and ask which to keep.
3. Make the missing keyframe stills (shot list K01-K17, T1), about five at a time, with the cast assets. Get each approved.

## Notes
- `tools/sound_mix.py` and the `edit/` scripts are Hydaspes copies: their beat tables still hold Hydaspes data. Replace entries as Saraighat beats are built.
- `godot/scripts/characters.gd` still holds the Hydaspes characters; add the Saraighat cast next to them (or replace them) when building the kit.
- `godot/scripts/film/kit.gd` has a simple `boat` (Hydaspes river crossing); the Saraighat war boats are new.

## Log
- 2026-11-18: v4 set up by Claude (Opus 5.5) at the user's request. Copied from v3: script, shot list, sources, research, all 42 takes, music, cast, Flow stills, competitor frames, v3 Godot code (reference), v3 S01-S05 clips. From v1: the 75-clip list, Assam map data and textures, Veo test clips, Blender review sheets, the user's hook notes. From v2: review sheets, plan and kit notes. From Hydaspes: the Godot kit, player, tools, edit scripts, three more music tracks and the CC0 effects. Also made Hydaspes's `tools/sound_mix.py` read all its music from its own `audio/music/` (it used to read three tracks from v3).
