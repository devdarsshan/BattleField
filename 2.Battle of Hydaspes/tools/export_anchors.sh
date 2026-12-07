#!/bin/bash
# Screen anchors for the tactical overlays: bash tools/export_anchors.sh [BEATS...]  (default: every beat make_tactical draws)
# Headless, nothing drawn, scenes unchanged; writes edit/anchors/Sxx.json at 1920x1080.
V="$(cd "$(dirname "$0")/.." && pwd)"
G="$V/../_tools/godot/Godot_v4.7.2-stable_win64.exe"
BEATS="${*:-S05 S07 S08 S20 S21 S22 S24 S32 S39 S40}"
mkdir -p "$V/edit/anchors"
for b in $BEATS; do
  timeout 300 "$G" --headless --path "$V/godot" res://film.tscn -- --beat="$b" --anchors="$(cygpath -m "$V/edit/anchors/$b.json")" 2>&1 | grep -E "ANCHORS|ERROR|SCRIPT"
done
