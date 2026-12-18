#!/bin/bash
# Vertical look test (1080x1920) for one P segment: parse-check, stills, a contact sheet. Never plays anything.
#   bash tools/look_v.sh P3c 0.5,3,5.5      -> review/look/P3c_t*.jpg and P3c_sheet.jpg
V="$(cd "$(dirname "$0")/.." && pwd)"
G="$V/../_tools/godot/Godot_v4.7.2-stable_win64_console.exe"
SEG="$1"; ST="${2:-0.5,3,6}"; OUT="$V/review/look"
mkdir -p "$OUT"
for s in set_p3.gd set_delhi.gd set_tiger.gd; do
  e=$(timeout 60 "$G" --headless --path "$V/godot" --check-only --script "res://scripts/film/$s" 2>&1 | grep -E "SCRIPT ERROR|Parse Error" | head -3)
  [ -n "$e" ] && { echo "$s: $e"; exit 1; }
done
printf '[display]\nwindow/size/viewport_width=1080\nwindow/size/viewport_height=1920\nwindow/size/window_width_override=540\nwindow/size/window_height_override=960\nwindow/stretch/mode="viewport"\n' > "$V/godot/override.cfg"
timeout 240 "$G" --path "$V/godot" res://film.tscn -- --beat="$SEG" --stills="$ST" --out="$(cygpath -m "$OUT")" 2>&1 | grep -E "ERROR|SCRIPT" | grep -v "BUG\|leaked\|PagedAllocator"
printf '[display]\nwindow/size/viewport_width=1080\nwindow/size/viewport_height=1920\nwindow/size/window_width_override=540\nwindow/size/window_height_override=960\nwindow/stretch/mode="viewport"\n' > "$V/godot/override.cfg"
python - "$OUT" "$SEG" "$ST" <<'PY'
import sys
from PIL import Image
out, seg, st = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
ims = [Image.open(f"{out}/{seg}_t{float(t):05.1f}.jpg") for t in st]
w, h = ims[0].size
s = Image.new("RGB", (w * len(ims) + 20 * (len(ims) - 1), h), (20, 20, 20))
for i, im in enumerate(ims):
    s.paste(im, ((w + 20) * i, 0))
s.resize((s.width // 3, h // 3)).save(f"{out}/{seg}_sheet.jpg", quality=85)
print("sheet", f"{out}/{seg}_sheet.jpg", w, h)
PY
