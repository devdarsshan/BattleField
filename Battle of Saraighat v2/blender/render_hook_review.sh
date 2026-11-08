#!/bin/bash
# Review render of the S01-S02 hook: 1280x720, 24 samples, resumable PNG frames, then mp4 with narration 0.8 s into each clip.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
CLI="$HERE/../../Battle of Colachel/blender/render_cli.py"
FR="$HERE/renders/frames_hook_720"
"$BL" -b "$HERE/hook.blend" --python-expr "import bpy; bpy.context.scene.eevee.taa_render_samples = 24" \
  -P "$CLI" -- frames "$(cygpath -w "$FR")" --res 1280x720
find "$FR" -name "*.png" -size -2k -delete
ffmpeg -v error -y -framerate 24 -i "$FR/f_%04d.png" \
  -i "$HERE/../audio/S01.wav" -i "$HERE/../audio/S02.wav" \
  -filter_complex "[1:a]adelay=800|800[a0];[2:a]adelay=19967|19967[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]" \
  -map 0:v -map "[aout]" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart \
  "$HERE/renders/hook_S01-S02_review_720p.mp4"
echo DONE
