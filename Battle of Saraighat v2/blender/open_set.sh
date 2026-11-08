#!/bin/bash
# Open a v2 set in the Blender window, in camera view at frame 1.   bash open_set.sh narrows|map|court|walls|camp|plain
# Space plays (24 fps, may run slower on this PC), left/right arrows step a frame, shift+left jumps to the start.
HERE="$(cd "$(dirname "$0")" && pwd)"
BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
F="$HERE/v2_${1:?set name}.blend"
[ -f "$F" ] || { echo "no $F"; exit 1; }
powershell -NoProfile -Command "Start-Process -FilePath '$BL' -ArgumentList '\"$(cygpath -w "$F")\"','--python','\"$(cygpath -w "$HERE/preview_scene.py")\"'"
