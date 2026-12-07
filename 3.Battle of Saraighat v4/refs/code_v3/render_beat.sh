#!/bin/bash
# Render one Godot-native beat (res://film.tscn) with Movie Maker and lay its narration in.
#   bash tools/render_beat.sh S01            -> renders/S01_720p.mp4  (frames in renders/frames_S01/)
#   RES=1920x1080 bash tools/render_beat.sh S01   (final)
# Narration starts 0.8 s into the clip (project timing rule). Never plays anything: it only writes files.
set -e
V="$(cd "$(dirname "$0")/.." && pwd)"
G="$V/../_tools/godot/Godot_v4.7.2-stable_win64_console.exe"
BEAT="$1"; RES="${RES:-1280x720}"
[ -z "$BEAT" ] && { echo "usage: render_beat.sh S01"; exit 1; }
F="$V/renders/frames_$BEAT"
mkdir -p "$F"
find "$F" -name "f*.png" -delete
"$G" --path "$V/godot" --resolution "$RES" --write-movie "$(cygpath -m "$F")/f.png" --fixed-fps 24 res://film.tscn -- --beat="$BEAT" 2>&1 | grep -E "ERROR|SCRIPT" || true
N=$(ls "$F"/f*.png | wc -l)
OUT="$V/renders/${BEAT}_${RES##*x}p.mp4"
ffmpeg -v error -y -framerate 24 -start_number 0 -i "$F/f%08d.png" -i "$V/audio/$BEAT.wav" \
  -filter_complex "[1:a]adelay=800|800,apad[a]" -map 0:v -map "[a]" \
  -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -r 24 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
echo "DONE $OUT ($N frames)"
