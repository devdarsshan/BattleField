"""Finish one Flow thumbnail: fit to 1280x720, find Flow's sparkle mark, paint it out and put the channel logo on it.
Uses the same mark finder as 5.Kargil Tiger Hill/edit/make_thumbnail.py (2026-12-07, for repackaging old videos).

  python _tools/thumb_logo.py IN.png OUT.jpg [--copy-to DIR]
"""
import importlib.util
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "5.Kargil Tiger Hill", "edit", "make_thumbnail.py")
spec = importlib.util.spec_from_file_location("make_thumbnail", SRC)
mt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mt)

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    mt.logo(mt.fit(src)).save(out, quality=93)
    print("->", out)
    if "--copy-to" in sys.argv:
        d = sys.argv[sys.argv.index("--copy-to") + 1]
        os.makedirs(d, exist_ok=True)
        shutil.copy2(src, os.path.join(d, os.path.basename(src)))
