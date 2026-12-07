#!/bin/bash
# Look test for one beat: parse-check the set scripts, render stills, join them into one sheet.
#   bash tools/look.sh S01 1,9,17        -> review/look/S01_t*.jpg and review/look/S01_sheet.jpg
# Never plays anything. A parse error is reported at once (a script error would otherwise leave Godot open).
V="$(cd "$(dirname "$0")/.." && pwd)"
G="$V/../_tools/godot/Godot_v4.7.2-stable_win64_console.exe"
BEAT="$1"; ST="${2:-1,8,15}"; OUT="$V/review/look"
mkdir -p "$OUT"
for s in "$V"/godot/scripts/film/set_*.gd "$V"/godot/scripts/film/fx.gd "$V"/godot/scripts/film/soldiers.gd; do
  e=$(timeout 60 "$G" --headless --path "$V/godot" --check-only --script "res://scripts/film/$(basename "$s")" 2>&1 | grep -E "SCRIPT ERROR|Parse Error" | head -3)
  [ -n "$e" ] && { echo "$(basename "$s"): $e"; exit 1; }
done
timeout 150 "$G" --path "$V/godot" res://film.tscn -- --beat="$BEAT" --stills="$ST" --out="$(cygpath -m "$OUT")" 2>&1 | grep -E "ERROR|SCRIPT" | grep -v "BUG\|leaked\|PagedAllocator"
python - "$OUT" "$BEAT" "$ST" <<'PY'
import sys
from PIL import Image
out, beat, st = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
ims = [Image.open(f"{out}/{beat}_t{float(t):05.1f}.jpg") for t in st]
w, h = ims[0].size
s = Image.new("RGB", (w, h * len(ims)))
for i, im in enumerate(ims):
    s.paste(im, (0, h * i))
s.resize((w * 2 // 3, h * len(ims) * 2 // 3)).save(f"{out}/{beat}_sheet.jpg", quality=85)
print("sheet", f"{out}/{beat}_sheet.jpg")
PY
