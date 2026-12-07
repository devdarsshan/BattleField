#!/bin/bash
# Render one Godot set with Movie Maker and lay its narration in (Saraighat v3).
#   bash tools/render_set.sh council S24            -> renders/council_720p.mp4  (frames in renders/frames_council/)
#   RES=1920x1080 bash tools/render_set.sh council S24   (final 1080p; default 1280x720)
# Narration starts 0.8 s into the clip (project timing rule). Frame N of the movie = scene frame N+1; Movie Maker writes one
# extra frame at the end, so the frame count is taken from the set's meta json.
set -e
V="$(cd "$(dirname "$0")/.." && pwd)"
G="$V/../_tools/godot/Godot_v4.7.2-stable_win64_console.exe"
SET="$1"; BEAT="$2"; RES="${RES:-1280x720}"; FROM="${FROM:-}"; TO="${TO:-}"
RANGE=""; [ -n "$FROM" ] && RANGE="--from=$FROM --to=$TO"
[ -z "$SET" ] || [ -z "$BEAT" ] && { echo "usage: render_set.sh SET BEAT  (e.g. council S24)"; exit 1; }
META="$V/godot/sets/$SET/${SET}_meta.json"
if [ -n "$FROM" ]; then N=$((TO-FROM+1)); else N=$(python -c "import json;m=json.load(open(r'$META'));print(m['frame_end']-m['frame_start']+1)"); fi
F="$V/renders/frames_$SET"
mkdir -p "$F"
find "$F" -name "f*.png" -delete
"$G" --path "$V/godot" --resolution "$RES" --write-movie "$(cygpath -m "$F")/f.png" --fixed-fps 24 -- --set="$SET" $RANGE 2>&1 | grep -E "recorded|ERROR|SCRIPT" || true
OUT="$V/renders/${BEAT}_${RES##*x}p.mp4"
ffmpeg -v error -y -framerate 24 -start_number 0 -i "$F/f%08d.png" -i "$V/audio/$BEAT.wav" \
  -filter_complex "[1:a]adelay=800|800,apad[a]" -map 0:v -map "[a]" -frames:v "$N" \
  -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -r 24 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
echo "DONE $OUT ($N frames)"
