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
# Movie Maker records at the project's viewport size (project.godot fixes it at 1280x720 and ignores --resolution),
# so set the size for this run in godot/override.cfg, and put it back to 720p afterwards for the live preview
W="${RES%x*}"; H="${RES#*x}"
# render at WxH, but in a small always-on-top window: a window bigger than the screen (or covered) stops redrawing and
# Movie Maker then saves the same picture again (that froze S24/S25 at 1080p)
printf '[display]
window/size/viewport_width=%s
window/size/viewport_height=%s
window/size/window_width_override=%s
window/size/window_height_override=%s
window/stretch/mode="viewport"
window/size/always_on_top=true
' "$W" "$H" "$((W / 2))" "$((H / 2))" > "$V/godot/override.cfg"
trap 'printf "[display]
window/size/viewport_width=1280
window/size/viewport_height=720
" > "$V/godot/override.cfg"' EXIT
timeout 3000 "$G" --path "$V/godot" --fixed-fps 24 res://film.tscn -- --beat="$BEAT" --frames="$(cygpath -m "$F")" 2>&1 | grep -E "ERROR|SCRIPT" || true
N=$(ls "$F"/f*.png | wc -l)
OUT="$V/renders/${BEAT}_${RES##*x}p.mp4"
ffmpeg -v error -y -framerate 24 -start_number 0 -i "$F/f%08d.png" -i "$V/audio/$BEAT.wav" \
  -filter_complex "[1:a]adelay=800|800,apad[a]" -map 0:v -map "[a]" \
  -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -r 24 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
echo "DONE $OUT ($N frames)"
# CLEAN_FRAMES=1: once the clip is encoded, clear this beat's PNG frames to save disk (the clip is all we keep)
if [ "${CLEAN_FRAMES:-0}" = 1 ] && [ -s "$OUT" ]; then
  find "$F" -name "f*.png" -delete
  echo "frames cleared for $BEAT"
fi
