# Instructions for AI agents (Gemini, Claude, any other)

This folder is a YouTube channel on battle history. Before doing anything, read in this order:

1. Your task file, if you were given one (Gemini jobs: `_agy/tasks/*.md`). It overrides the general steps below.
2. `CURRENT_PROJECT.md`: which battle is being worked on now and where its tracker (`PROGRESS.md`) lives.
3. `CLAUDE.md`: channel rules and the Blender pipeline (they apply to every agent, not just Claude).
4. For Blender work on the current film: `Battle of Saraighat v2/V2_PLAN.md` and `Battle of Saraighat v2/blender/KIT_V2.md`.
   General build rules: `_channel-context/Blender_Build_Rules.md`.

**Most important (from the user):** keep every scene in the same structure by REUSING the shared kit and the existing
sets (never rebuild a figure, boat, hut, hill or a recurring place differently); make scenes as detailed as their references.

## Gemini (Antigravity CLI) jobs
Claude drives Gemini through `_tools/agy_run.sh`. Those runs are locked to this folder (`_tools/agy_scope.py`): Gemini can
read and write files here and nothing else, and cannot run terminal commands (a command ends the turn). Gemini writes the
scripts and reviews still images; Claude runs Blender (`_tools/agy_blender_round.sh`) and sends back logs and stills.
Logs and replies: `_agy/logs/`.
