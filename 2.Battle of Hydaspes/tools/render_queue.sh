#!/bin/bash
# Render the given beats one after another (720p review), after any render already running has finished.
#   bash tools/render_queue.sh S01 S03 S04 S05
cd "$(dirname "$0")/.."
for b in "$@"; do
  bash tools/render_beat.sh "$b" > "renders/log_$b.txt" 2>&1
done
echo ALLDONE > renders/queue_done.txt
