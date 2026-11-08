#!/bin/bash
# Re-render only changed frame ranges of a finished set and re-encode its review video.
#   bash rerender_patch.sh SET "690 778" "983 1230" ...      (SET = narrows|map|court|walls|camp|plain)
# Renders to renders/patch_SET/, copies over renders/frames_v2_SET_720/ (cp overwrites, nothing is deleted), re-encodes.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
S=$1; shift
P="$HERE/renders/patch_$S"; F="$HERE/renders/frames_v2_${S}_720"
mkdir -p "$P"
for r in "$@"; do
  "$BL" -b "$HERE/v2_$S.blend" -P "$HERE/review_cli.py" -- "$(cygpath -w "$P")" --res 1280x720 --samples 24 --range $r
done
cp -f "$P"/f_*.jpg "$F"/
python "$HERE/encode_review.py" "$F" "$HERE/renders/timing_v2_$S.json" "$HERE/renders/v2_${S}_review_720p.mp4"
echo PATCHED $S
