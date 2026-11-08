#!/bin/bash
# Run one Gemini (Antigravity CLI) job, locked to the BattleField folder.
#   bash _tools/agy_run.sh NAME "prompt"                 # new conversation
#   bash _tools/agy_run.sh NAME @path/to/task.md         # prompt from a file
#   CONV=<conversation id> bash _tools/agy_run.sh NAME "next instruction"   # continue that conversation
# Writes _agy/logs/NAME.jsonl (every step), _agy/logs/NAME.md (Gemini's final reply), _agy/logs/NAME.conv (conversation id).
#
# Lock (see _tools/agy_scope.py): no auto-approve flag, so headless agy refuses anything not explicitly allowed. Gemini can
# read and write files inside BattleField and nothing else, and cannot run terminal commands: it writes the Blender
# scripts and reviews still images; Claude runs Blender (bl.sh) and feeds the results back.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
AGY="$HOME/.gemini/bin/agy.exe"
NAME="$1"; PROMPT="$2"
if [ -z "$NAME" ] || [ -z "$PROMPT" ]; then echo "usage: agy_run.sh NAME \"prompt\"|@file"; exit 1; fi
shift 2
[[ "$PROMPT" == @* ]] && PROMPT="$(cat "${PROMPT#@}")"
cd "$ROOT"
python "$ROOT/_tools/agy_scope.py"
mkdir -p "$ROOT/_agy/logs"
LOG="$ROOT/_agy/logs/$NAME.jsonl"
EXTRA=()
[ -n "$CONV" ] && EXTRA=(--conversation "$CONV")
"$AGY" --project BattleField --mode accept-edits "${EXTRA[@]}" --output-format stream-json "$@" -p "$PROMPT" > "$LOG" 2>&1 || true
python - "$LOG" "$ROOT/_agy/logs/$NAME" <<'PY'
import json, sys
reply, conv, denied = "", "", []
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    try:
        ev = json.loads(line)
    except ValueError:
        if line.startswith("jetski:"):
            denied.append(line.strip())
        continue
    if ev.get("event") == "init":
        conv = ev.get("conversation_id", conv)
    if ev.get("event") == "result":
        reply = ev["result"].get("response", "")
        conv = ev["result"].get("conversation_id", conv)
open(sys.argv[2] + ".md", "w", encoding="utf-8").write(reply)
open(sys.argv[2] + ".conv", "w").write(conv)
print("conversation:", conv)
print(reply if reply else "(no reply) " + " ".join(denied))
PY
