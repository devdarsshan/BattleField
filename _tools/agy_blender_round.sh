#!/bin/bash
# Claude's half of a Gemini round: build a v2 set headless, render its stills, save a report Gemini can read.
#   bash _tools/agy_blender_round.sh SET FRAMES ROUND     e.g.  raid 40,200,330 r1
# Report: _agy/logs/blender_SET_ROUND.txt (build errors or the list of stills written).
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BLD="$ROOT/Battle of Saraighat v2/blender"
SET="$1"; FRAMES="$2"; ROUND="$3"
REP="$ROOT/_agy/logs/blender_${SET}_${ROUND}.txt"
cd "$BLD"
{
  echo "== build: bash bl.sh -b -P v2_${SET}_film.py"
  bash bl.sh -b -P "v2_${SET}_film.py" > "$ROOT/_agy/logs/build_${SET}_${ROUND}.log" 2>&1
  echo "exit $?"
  grep -n -i -B2 -A12 "Traceback\|Error" "$ROOT/_agy/logs/build_${SET}_${ROUND}.log" | head -80
  ls -la "v2_${SET}.blend" "renders/timing_v2_${SET}.json" 2>&1
  if [ -n "$FRAMES" ]; then
    echo "== stills $FRAMES"
    bash bl.sh -b -P "v2_${SET}_film.py" -- stills "$FRAMES" res=960x540 samples=16 > "$ROOT/_agy/logs/stills_${SET}_${ROUND}.log" 2>&1
    echo "exit $?"
    grep -n -i -B2 -A12 "Traceback\|Error" "$ROOT/_agy/logs/stills_${SET}_${ROUND}.log" | head -60
    for f in ${FRAMES//,/ }; do p=$(printf "renders/stills/%s_f%04d.jpg" "$SET" "$f"); [ -f "$p" ] && echo "still: Battle of Saraighat v2/blender/$p" || echo "MISSING: $p"; done
  fi
} > "$REP" 2>&1
cat "$REP"
