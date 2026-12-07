# Instructions for AI agents (Gemini, Claude, any other)

This folder is a YouTube channel on battle history. Before doing anything, read in this order:

1. Your task file, if you were given one (Gemini jobs: `_agy/tasks/*.md`). It overrides the general steps below.
2. `CURRENT_PROJECT.md`: which battle is being worked on now and where its tracker (`PROGRESS.md`) lives.
3. `CLAUDE.md`: channel rules and the Blender pipeline (they apply to every agent, not just Claude).
4. For the current film (Saraighat v4, Godot-first): `3.Battle of Saraighat v4/README.md` and its `PROGRESS.md`.
   The finished example of the same pipeline: `2.Battle of Hydaspes/PROGRESS.md`. Old Blender rules (props only): `_channel-context/Blender_Build_Rules.md`.
5. Before choosing a topic, title, thumbnail or opening: `_channel-context/Competitor_Analysis.md` and `_channel-context/Video_Roadmap.md`
   (battles are picked by demand; every video is packaged as a 3D battle analysis).

**Most important (from the user):** keep every scene in the same structure by REUSING the shared kit and the existing
sets (never rebuild a figure, boat, hut, hill or a recurring place differently); make scenes as detailed as their references.

## Gemini (Antigravity CLI) jobs
Claude drives Gemini through `_tools/agy_run.sh`. Those runs are locked to this folder (`_tools/agy_scope.py`): Gemini can
read and write files here and nothing else, and cannot run terminal commands (a command ends the turn). Gemini writes the
scripts and reviews still images; Claude runs Blender (`_tools/agy_blender_round.sh`) and sends back logs and stills.
Logs and replies: `_agy/logs/`.
