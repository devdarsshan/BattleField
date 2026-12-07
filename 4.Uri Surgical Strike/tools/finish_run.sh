#!/bin/bash
# Unattended finish (2026-11-20, the user away): after the running re-render (S01-S42 batch + S14 + partial join) ends,
#   1. render the 21 new beats (S16, S17, S19-S31, S34, S37-S40, S43) at 720p, frames cleaned
#   2. join all 43 beats -> final/Uri_full_draft_720p.mp4
#   3. git: new branch "uri"; commit ONLY that film (via Git LFS: it is over GitHub's 100 MB limit) and .gitattributes;
#      push to origin (if the push fails, the commit stays local)
#   4. three vertical Shorts (1080x1920, picture centred on a blurred copy of itself) from the finished beats, without
#      the unrecorded opening lines N1-N3 and without captions (edit-stage work): final/shorts/
# Never plays anything. Log: final/RUN_LOG.txt
cd "$(dirname "$0")/.."
LOG=final/RUN_LOG.txt
mkdir -p final/shorts
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" | tee -a "$LOG"; }
WAIT="$1"
if [ -n "$WAIT" ]; then
  for i in $(seq 1 720); do grep -q "JOINED" "$WAIT" 2>/dev/null && break; sleep 10; done
fi
log "start: rendering the new beats"
for b in S16 S17 S19 S20 S21 S22 S23 S24 S25 S26 S27 S28 S29 S30 S31 S34 S37 S38 S39 S40 S43; do
  CLEAN_FRAMES=1 bash tools/render_beat.sh $b 2>&1 | grep -E "DONE|ERROR|SCRIPT" | sed 's/.*renders\///' | while read -r l; do log "$b: $l"; done
done
log "joining all beats"
bash tools/join_film.sh 2>&1 | tail -3 | while read -r l; do log "join: $l"; done
FILM="final/Uri_full_draft_720p.mp4"
mv -f final/Uri_draft_720p.mp4 "$FILM" && log "film: $FILM ($(du -h "$FILM" | cut -f1))"
rm -f final/Uri_draft_partial_22beats_720p.mp4

# ---------------------------------------------------------------- git: branch uri, the film only, via LFS
cd ..
git lfs install --local >/dev/null 2>&1
git switch -c uri 2>&1 | while read -r l; do log "git: $l"; done
git lfs track "4.Uri Surgical Strike/final/*.mp4" 2>&1 | while read -r l; do log "git: $l"; done
git add .gitattributes
git add -f "4.Uri Surgical Strike/$FILM"
git commit -m "Uri Surgical Strike: full 720p draft film (43 beats, Godot), tracked with Git LFS

Only the joined film and the LFS rule are committed; renders, frames and other working changes stay out.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" 2>&1 | tail -2 | while read -r l; do log "git: $l"; done
if timeout 1800 git push -u origin uri 2>&1 | tail -3 | while read -r l; do log "push: $l"; done; then :; fi
git ls-remote --heads origin uri | grep -q uri && log "push: branch uri is on origin" || log "push: FAILED or not confirmed; the commit is kept locally on branch uri"
cd "4.Uri Surgical Strike"

# ---------------------------------------------------------------- Shorts
short() {
  local name="$1"; shift
  : > final/shorts/concat_$name.txt
  for b in "$@"; do echo "file '$(cygpath -m "$PWD/renders/${b}_720p.mp4")'" >> final/shorts/concat_$name.txt; done
  ffmpeg -v error -y -f concat -safe 0 -i final/shorts/concat_$name.txt \
    -filter_complex "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.08[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2-120,setsar=1[v]" \
    -map "[v]" -map 0:a -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 24 -c:a aac -b:a 192k -ar 48000 \
    -af "loudnorm=I=-14:TP=-1.5:LRA=11" -movflags +faststart "final/shorts/Uri_Short_$name.mp4"
  rm -f final/shorts/concat_$name.txt
  log "short $name: $(ffprobe -v error -show_entries format=duration -of csv=p=0 final/shorts/Uri_Short_$name.mp4) s"
}
short 1_leopard S20 S21
short 2_the_way_back S26 S28 S29
short 3_the_numbers S35 S36
log "done"
