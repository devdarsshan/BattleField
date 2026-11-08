#!/bin/bash
# Review render of one set: render_review.sh BLEND TIMING_JSON NAME  ->  renders/frames_NAME_720/ and renders/NAME_review_720p.mp4
# 1280x720, 24 samples, resumable JPEG frames (delete renders/frames_NAME_720 when timing or picture changes).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
FR="$HERE/renders/frames_$3_720"
"$BL" -b "$HERE/$1" -P "$HERE/review_cli.py" -- "$(cygpath -w "$FR")" --res 1280x720 --samples 24
find "$FR" -name "*.jpg" -size -2k -delete
python "$HERE/encode_review.py" "$FR" "$HERE/$2" "$HERE/renders/$3_review_720p.mp4"
echo DONE
