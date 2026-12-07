#!/bin/bash
# Join the rendered beats S01..S42 (720p, narration laid in) into one draft film. Never plays anything.
#   bash tools/join_film.sh            -> final/Saraighat_draft_720p.mp4
#   P=1080 bash tools/join_film.sh     -> final/Saraighat_1080p.mp4 (from renders/Sxx_1080p.mp4)
cd "$(dirname "$0")/.."
mkdir -p final
P="${P:-720}"
OUTF=final/Saraighat_draft_720p.mp4
[ "$P" != 720 ] && OUTF="final/Saraighat_${P}p.mp4"
: > renders/concat.txt
missing=""
for i in $(seq -w 1 41); do
  f="renders/S${i}_${P}p.mp4"
  if [ -f "$f" ]; then echo "file '$(cygpath -m "$PWD/$f")'" >> renders/concat.txt; else missing="$missing S$i"; fi
done
[ -n "$missing" ] && echo "MISSING:$missing"
ffmpeg -v error -y -f concat -safe 0 -i renders/concat.txt -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 24 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUTF"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUTF"
echo "DONE $OUTF"
