#!/bin/bash
# Render one PVC Short's picture segments vertical (1080x1920) and lay its one voice take over the joined picture.
#   bash tools/render_short.sh P3      -> renders/P3a_1920p.mp4 ... and renders/P3_clean_1080x1920.mp4
# Segments come from godot/beats.json (keys starting with the Short's name); the take audio/<Short>.wav starts at 0.2 s.
# Clean picture and narration only: hook text, captions, name plate, end card and music go on in the edit.
# Never plays anything. Resumable: a segment whose mp4 exists is skipped.
set -e
V="$(cd "$(dirname "$0")/.." && pwd)"
G="$V/../_tools/godot/Godot_v4.7.2-stable_win64_console.exe"
S="$1"; mkdir -p "$V/renders"
SEGS=$(python -c "import json;print(' '.join(k for k in json.load(open(r'$(cygpath -w "$V/godot/beats.json")')) if k.startswith('$S')))")
printf '[display]\nwindow/size/viewport_width=1080\nwindow/size/viewport_height=1920\nwindow/size/window_width_override=540\nwindow/size/window_height_override=960\nwindow/stretch/mode="viewport"\nwindow/size/always_on_top=true\n' > "$V/godot/override.cfg"
L="$V/renders/${S}_list.txt"; : > "$L"
for seg in $SEGS; do
  OUT="$V/renders/${seg}_1920p.mp4"
  if [ ! -s "$OUT" ]; then
    F="$V/renders/frames_$seg"; mkdir -p "$F"; find "$F" -name "f*.png" -delete
    timeout 3000 "$G" --path "$V/godot" --fixed-fps 24 res://film.tscn -- --beat="$seg" --frames="$(cygpath -m "$F")" 2>&1 | grep -E "SCRIPT ERROR" || true
    ffmpeg -v error -y -framerate 24 -start_number 0 -i "$F/f%08d.png" -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -r 24 "$OUT"
    find "$F" -name "f*.png" -delete
    echo "segment $seg: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s"
  fi
  echo "file '${seg}_1920p.mp4'" >> "$L"
done
(cd "$V/renders" && ffmpeg -v error -y -f concat -safe 0 -i "${S}_list.txt" -c copy "${S}_picture.mp4")
ffmpeg -v error -y -i "$V/renders/${S}_picture.mp4" -i "$V/audio/$S.wav" -filter_complex "[1:a]adelay=200|200,apad[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$V/renders/${S}_clean_1080x1920.mp4"
echo "DONE renders/${S}_clean_1080x1920.mp4 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V/renders/${S}_clean_1080x1920.mp4") s"
