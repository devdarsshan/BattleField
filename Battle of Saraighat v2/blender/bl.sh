#!/bin/bash
# Headless Blender for every v2 agent, with at most MAXJOBS (default 4) Blender processes at once across all agents:
# the PC has one integrated GPU and RAM shared with the user's apps. Waits for a free slot, then runs Blender.
#   bash bl.sh -b -P v2_narrows_film.py -- stills 1,200 res=960x540 samples=16
HERE="$(cd "$(dirname "$0")" && pwd)"
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
MAXJOBS=${MAXJOBS:-4}
LK="$HERE/.locks"
mkdir -p "$LK"
cd "$HERE"
while :; do
  for i in $(seq 1 "$MAXJOBS"); do
    d="$LK/slot$i"
    if mkdir "$d" 2>/dev/null; then
      echo $$ > "$d/pid"
      trap 'rm -rf "$d"' EXIT
      "$BL" --factory-startup "$@"
      exit $?
    fi
    p=$(cat "$d/pid" 2>/dev/null)
    if [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then rm -rf "$d"; fi
  done
  sleep 5
done
