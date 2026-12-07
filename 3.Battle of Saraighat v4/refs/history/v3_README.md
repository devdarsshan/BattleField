# Battle of Saraighat v3: start here (handoff)

The full Saraighat film (S01-S42, about 12.7 min), rebuilt with Godot 4 for characters, staging and rendering, Blender only for
complex props, and Flow reference stills as the target for every scene.

**A new session should read, in order:**
1. `PROGRESS.md`: what is done, what is next.
2. `V3_PLAN.md`: tool roles, order of work, rules, where Gemini helps, how to run everything.
3. `../CLAUDE.md` (channel rules) and `Saraighat_Shot_List.md` (characters, sets, sensitivities, beat by beat).

**Next step:** phase 1 (Flow stills S18-S42) and phase 2 (character kit) can run side by side: stills need the Flow Chrome
window and the user's approval; the character work is Godot-only.

## Folder
```
Battle of Saraighat v3/
  README.md  V3_PLAN.md  PROGRESS.md
  Saraighat_Script.md  Saraighat_Shot_List.md  Sources.md  Research.md
  audio/        S01-S42.wav, lines.txt, music/
  refs/         cast/ (character portraits)  flow/ (reference stills)  competitor/  look/
  godot/        Godot 4.7 project
    project.godot  main.tscn (set player)  lineup.tscn (character sheets)
    scripts/      set_player.gd  characters.gd  lineup.gd  probe.gd
    sets/<set>/   <set>.glb + <set>_meta.json  (council = S24 court)
  blender/      Blender prop files (.blend) go here
  tools/        render_set.sh  wav_timing.py  export_set_gltf.py
  review/       stills and sheets for the user
  renders/      frames and videos (git-ignored)
```
Godot itself: `../_tools/godot/Godot_v4.7.2-stable_win64.exe` (editor) and `..._console.exe` (command line).
