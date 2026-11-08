#!/bin/bash
# One 720p review render at a time, in the order sets are added to renders/render_queue.txt.
# Each line: BLEND TIMING_JSON NAME   (like render_review.sh). Lines already rendered are marked in renders/render_queue.done.
# Start once; it waits for any running render_review.sh to finish first, and keeps polling for new lines.
HERE="$(cd "$(dirname "$0")" && pwd)"
Q="$HERE/renders/render_queue.txt"; D="$HERE/renders/render_queue.done"
touch "$Q" "$D"
# wait for the first (already running) narrows render to finish
until grep -q DONE "$HERE/renders/render_v2_narrows.log" 2>/dev/null; do sleep 30; done
while :; do
  line=$(grep -v -x -F -f "$D" "$Q" | head -1)
  if [ -z "$line" ]; then sleep 30; continue; fi
  set -- $line
  echo "$(date +%H:%M) start $3" >> "$HERE/renders/render_queue.log"
  bash "$HERE/render_review.sh" "$1" "$2" "$3" > "$HERE/renders/render_$3.log" 2>&1
  echo "$(date +%H:%M) end $3 (exit $?)" >> "$HERE/renders/render_queue.log"
  echo "$line" >> "$D"
done
