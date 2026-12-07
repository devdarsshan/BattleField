#!/bin/bash
# Render the vertical Short segments (godot/shorts.json, from tools/make_shorts_beats.py) at 1080x1920 and join each
# Short: final/Kargil_Short1.mp4 = V1a+V1b+V1c, and so on. Clean picture and narration only: the hook text, captions
# and end card go on in the edit. Never plays anything.
#   bash tools/make_shorts.sh            (all three)
#   bash tools/make_shorts.sh 2          (one Short)
set -e
V="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$V/final"
for n in ${1:-1 2 3}; do
  L="$V/renders/short${n}_list.txt"
  : > "$L"
  for s in a b c; do
    seg="V${n}${s}"
    [ -s "$V/renders/${seg}_1920p.mp4" ] || RES=1080x1920 CLEAN_FRAMES=1 bash "$V/tools/render_beat.sh" "$seg"
    echo "file '${seg}_1920p.mp4'" >> "$L"
  done
  (cd "$V/renders" && ffmpeg -v error -y -f concat -safe 0 -i "short${n}_list.txt" -c:v copy -c:a aac -b:a 192k -ar 48000 \
    -movflags +faststart "$V/final/Kargil_Short${n}_1080x1920.mp4")
  echo "DONE final/Kargil_Short${n}_1080x1920.mp4"
done
