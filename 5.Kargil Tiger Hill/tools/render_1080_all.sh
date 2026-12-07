#!/bin/bash
# Kargil finals (2026-11-26, from Uri): every beat at 1920x1080 and every vertical Short segment at 1080x1920, frames cleared after
# each clip; then the final film (title card + overlays + -14 LUFS) and the three vertical Shorts.
#   bash tools/render_1080_all.sh        log: final/RENDER_1080_LOG.txt   (resumable: skips clips that already exist)
# Never plays anything.
cd "$(dirname "$0")/.."
LOG="$PWD/final/RENDER_1080_LOG.txt"
mkdir -p final
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" | tee -a "$LOG"; }
# a clip counts only if it has every frame the beat needs; a short one (render stopped part-way) is set aside as _PARTIAL
check() {
  local clip="$1" want="$2" n
  [ -s "$clip" ] || return 1
  n=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$clip" | tr -dc '0-9')
  if [ "$n" != "$want" ]; then mv -f "$clip" "${clip%.mp4}_PARTIAL.mp4"; log "$(basename "$clip"): $n of $want frames, set aside as _PARTIAL"; return 1; fi
  return 0
}
want() { python -c "import json,sys; f='godot/shorts.json' if sys.argv[1].startswith('V') else 'godot/beats.json'; print(json.load(open(f))[sys.argv[1]]['frames'])" "$1" | tr -dc '0-9'; }
log "start"
for i in $(seq -w 1 43); do
  b="S$i"
  check "renders/${b}_1080p.mp4" "$(want $b)" && { log "$b: already rendered"; continue; }
  RES=1920x1080 CLEAN_FRAMES=1 bash tools/render_beat.sh $b 2>&1 | grep -E "DONE|ERROR|SCRIPT" | sed 's/.*renders\///' | while read -r l; do log "$b: $l"; done
  check "renders/${b}_1080p.mp4" "$(want $b)" || log "$b: NOT complete, rerun the script to redo it"
done
for v in V1a V1b V1c V2a V2b V2c V3a V3b V3c; do
  check "renders/${v}_1920p.mp4" "$(want $v)" && { log "$v: already rendered"; continue; }
  RES=1080x1920 CLEAN_FRAMES=1 bash tools/render_beat.sh $v 2>&1 | grep -E "DONE|ERROR|SCRIPT" | sed 's/.*renders\///' | while read -r l; do log "$v: $l"; done
  check "renders/${v}_1920p.mp4" "$(want $v)" || log "$v: NOT complete, rerun the script to redo it"
done
log "final film (1080p)"
python edit/edit_final.py 2>&1 | tail -2 | while read -r l; do log "film: $l"; done
log "vertical Shorts"
python edit/make_vertical_shorts.py 2>&1 | tail -4 | while read -r l; do log "shorts: $l"; done
log "done"
