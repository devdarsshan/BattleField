# Saraighat v3: the plan (read this first, every agent)

v3 rebuilds the **whole film, S01-S42 (12.7 min)**, with each tool doing what it is best at (decided by the user, 2026-11-08):
**Godot 4 renders, Godot builds the characters, motion and staging; Blender only models complex props; Flow (Gemini's image
model) makes the reference stills.** v1 (`../Battle of Saraighat/`) and v2 (`../Battle of Saraighat v2/`) stay untouched.

Why the switch (from the S24 trial in `../godot/`): Godot rendered S24 in about 2 minutes against about 30 in Blender EEVEE on this
PC (Intel Arc integrated graphics), it previews in real time, and Godot-built characters already beat the Blender kit figures in
close-ups (`refs/look/S24_characters_before_after.jpg`). Trade-offs: no modelling tools in Godot, and its haze, soft shadows and
transparency are a notch below Blender. For our low-poly diorama look that matters little.

## 1. Tool roles
| Job | Tool | Notes |
|---|---|---|
| Reference stills, one or two per beat | **Flow** (Gemini/Imagen image model, through the Flow MCP, free) | The single most useful thing Gemini does here. Everything is built to match an approved still |
| Characters (all factions, named heroes, horses) | **Godot**, `godot/scripts/characters.gd` | Code-built from smooth primitives and lofted limbs; one spec per character |
| Motion (walk, run, row, gesture, fight, gallop) and crowds | **Godot** | Procedural animation on the character joints; MultiMesh/instancing for armies |
| Terrain, river, hills, sky, haze, parchment map | **Godot** | Procedural meshes and shaders |
| Complex props (war boats, palace hall, fort, cannon, huts, tents) | **Blender** (modelling only) | Model, then export with `tools/export_set_gltf.py` or a plain glTF export into `godot/sets/` or `godot/props/` |
| Staging: cameras, cuts, timing | **Godot** | Cut on the narration pauses from `tools/wav_timing.py` |
| Render | **Godot Movie Maker** + ffmpeg | `tools/render_set.sh` (720p review, `RES=1920x1080` for finals) |
| Narration | Already recorded: `audio/S01-S42.wav` (Algieba) | Never re-record without the user; never play audio |
| Second-opinion reviews | **Gemini** via the Antigravity CLI (optional) | See section 4 |

## 2. Order of work (phases; do them in order, get the user's sign-off at each gate)
0. **Setup** (done 2026-11-08): this folder, the Godot project, tools, references, the S24 council set as a working example.
1. **Reference stills for the whole script** (project rule: Flow first, Blender/Godot after; memory "clip-by-clip-flow-first").
   `refs/flow/` already has S01-S17 (a/b) from v1. Make S18-S42 in the same Flow project (link in memory "flow-projects";
   characters are saved there as `asset:<name>`; queue about 5 at a time). **Gate: the user approves every still.**
2. **Character kit.** Start from `characters.gd` (king, Atan, nobles, bearer, Ahom guard). Fix first: upper arms float apart
   from the torso in the neutral pose (see `review/lineup/lineup_front.jpg`); then add expressions (brows, mouth), bending
   elbows/knees, cloth folds. Add Lachit (healthy, and sick in a blanket shawl), Udayaditya, Ram Singh (on foot and on a white
   horse), Munawwar Khan, Mughal soldier, Rajput horseman, Ahom rower, horses. Match `refs/cast/*.jpeg`.
   Review with the line-up (`lineup.tscn`, section 5). **Gate: the user approves the line-up sheets.**
3. **Motion kit**: walk, run, row in time, gesture/plead, kneel, sword raise, gallop, fall (no gore); crowd blocks that are
   loose, not grids. Short test clips per motion.
4. **World kit**: Godot terrain/river/hills/vegetation/sky for the narrows (set A), map (B), plain (G); Blender-modelled props
   (Ahom and Mughal war boats, boat bridge, fort and earth walls, Garhgaon palace, Mughal tents and cannon). Reuse the S24 hall
   (`godot/sets/council/council.glb`) for set D.
5. **Pilot: three beats** (suggest S01, S02 = the hook, and S24), staged, rendered at 720p with narration.
   **Gate: the user approves the pilot look before the rest is built.**
6. **Full build in story order**, set by set (sets list in `Saraighat_Shot_List.md`), 720p review per set, joined in order.
7. **Finals**: 1080p render, sound bed and effects (v2's `make_sound_mix.py` approach, music in `audio/music/`), upload package.

## 3. Rules carried over (they still apply)
- Faction colours never mixed: Ahom white + red, Mughal green, Rajput saffron. Named characters have one silhouette everywhere.
- Rich, lively colour, one grade for the whole film (memory "rich-colour-grade"): Godot AgX tone mapping + saturation; no
  faded looks. Night scenes are a bright blue night with warm firelight (the S12 night recipe in `../_agy/tasks/night_recipe.md`).
- No text in the picture (titles and labels go in the edit). Keep the top 15% of frames calm.
- Sensitivities in `Saraighat_Shot_List.md` (no figure of Guru Tegh Bahadur, the uncle scene turns away, no gore, the princess
  only as a closed palanquin).
- Timing: beat = 0.8 s lead + narration + 0.6 s tail, minimum 10 s, 24 fps; cut shots at the sentence pauses.
- Never play audio or video without the user's permission (CLAUDE.md rule 8). Check renders as still frames.
- Usage: start nothing new at 65% of the weekly limit, never cross 70% (memory "usage-limit-checkpoint").
- Measure, don't guess: when something is mis-framed or mis-placed, probe the scene (`scripts/probe.gd`) and fix with numbers.
  Known Godot facts from the trial: glTF lights arrive in physical units (convert back, see `set_player.gd`); glTF has no lens
  animation, area lights or visibility keys (the exporter writes them to `<set>_meta.json`); figures face -Z, +Y up.

## 4. Gemini: where it helps and where it does not
Tried on 2026-11-07 (S22-S24 through the Antigravity CLI, locked to this folder): Gemini Flash writing whole Blender scenes from
text briefs was slow (10-15 min a round) and weak at 3D placement (figures facing away, cameras inside walls, black night
scenes); it only improved once Claude measured the scene and gave exact numbers. So:
- **Yes: reference images.** Flow stills (Gemini's image model) are the target every scene is built to. This is where it is best.
- **Yes: image-vs-image review.** Give it the approved still and the render and ask for a list of differences (composition,
  colours, missing elements). Cheap second opinion on the Antigravity quota. Run through `../_tools/agy_run.sh` (locked to the
  BattleField folder, no terminal).
- **Maybe: small, fully specified pieces** (one prop or one character spec matching a given reference image, with numbers),
  always reviewed by Claude. Not whole scenes, not staging.
- **No: free composition of scenes or camera work.**

## 5. How to run things (from this folder, Git Bash)
```
G=../_tools/godot/Godot_v4.7.2-stable_win64_console.exe
"$G" --headless --path godot --import                                  # after adding or changing any glb
"$G" --path godot --resolution 1600x900 res://lineup.tscn -- --out="$(cygpath -m "$PWD/review/lineup")"   # character sheets
"$G" --path godot --resolution 1280x720 -- --set=council --frames=100,190 --out="$(cygpath -m "$PWD/review/check")"   # set stills
bash tools/render_set.sh council S24                                   # full set + narration -> renders/council_720p.mp4
"$G" --headless --path godot -s res://scripts/probe.gd -- council Atan  # measure nodes in a set
python tools/wav_timing.py S01 S02                                      # beat lengths and pause points
"$G" -e --path godot                                                    # open the Godot editor (live preview)
```
Blender (props only): `"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"`; export a scene to Godot with
`blender -b <file>.blend -P tools/export_set_gltf.py -- <set> godot/sets/<set>`.
