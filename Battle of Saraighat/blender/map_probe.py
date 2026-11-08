"""Probe stills of the valley map, one per clip look (matches the Flow stills in ../frames).

  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --factory-startup -P map_probe.py [-- S03a S07a ...]

Renders 960x540 EEVEE stills to renders/map_<clip>.png and saves map.blend (left in the last variant).
Each `variant_*` function shows how the overlays are switched for that clip: groups (tokens and props) on or off,
the four washes (red_east, red_ceded, green_ceded, green_west) plus the dashed border at an alpha each, the hill
tint, and the camera. map_compare.py (system Python) joins each render with its Flow still.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy

import map_world as mw
import assam_geo as geo

OUT = os.path.join(HERE, "renders")
os.makedirs(OUT, exist_ok=True)
SHEET_CX, SHEET_CY = (mw.SX0 + mw.SX1) / 2, (mw.SY0 + mw.SY1) / 2


def reset(W):
    """Everything off: groups hidden, washes clear, hills green, whole-sheet camera, normal sun."""
    for g in W["groups"]:
        mw.show(W, g, False)
    mw.all_washes(W)
    mw.tint_hills(W, lambda x, y: 0.0)
    mw.cam_set(SHEET_CX, SHEET_CY, mw.sheet_width())
    mw.set_sun(55.0, 5.8, (1.0, 0.92, 0.80), -45.0, ambient=0.24)


def free_spot(W, x, y, r, step=4.0, limit=70.0):
    """Nearest spot to (x, y) that is clear of hills and river, searched in a spiral."""
    k = 0
    while True:
        a, rr = k * 2.4, step * math.sqrt(k)
        cx, cy = x + math.cos(a) * rr, y + math.sin(a) * rr
        if not mw._blocked(W, cx, cy, r):
            return cx, cy
        k += 1
        if rr > limit:
            return x, y


def build_all_groups(W):
    """Create every token and prop group once; the variants only switch them on and off."""
    gx = geo.river_index_at_x
    SW = mw.SX1 - mw.SX0
    # --- commander (Lachit): south bank at the narrows, Itakhuli, with the first boats (S03b)
    ix, iy = geo.site("Itakhuli")
    mw.add_commander_on_hill(W, (ix + 14, iy - 22), bank=-1, scale=2.0)
    mw.add_boats(W, "boats_s03b", gx(34), gx(78), 2, "g", per_row=2, row_gap=13.0)
    # --- S04a/S04b: the great green host in the west, a column going east, the palace
    ARC = ["horse", "foot", "horse", "archer", "foot"]
    nb = mw.fill_region(W, "host_nw", (14, 160, 150, 280), 40, ARC, 3, 4, (6.4, 5.8), 0, "g", seed=3, sep=1.02)
    sb = mw.fill_region(W, "host_sw", (14, 165, 8, 118), 40, ARC, 3, 4, (6.4, 5.8), 0, "g", seed=4, sep=1.02)
    print("host blocks", nb, sb)
    mw.add_column(W, "column_n", "foot", gx(215), gx(455), 32.0, 5.2, files=3, file_gap=7.0, seed=2, scale=1.6)
    mw.add_boats(W, "boats_west", gx(14), gx(60), 2, "g", per_row=2, row_gap=12.0)
    mw.add_palace(W)
    # red area round the narrows (S04b): a small camp with a stake rampart on the north bank
    nx, ny = geo.site("Aswakranta")
    rx, ry = free_spot(W, nx - 6, ny + 70, 22)
    mw.add_formation(W, "red_camp", "foot", (rx + 22, ry), 3, 6, (8.0, 7.2), 0, "r", seed=7)
    mw.add_formation(W, "red_camp", "archer", (rx - 28, ry + 8), 3, 5, (8.0, 7.2), 0, "r", seed=8)
    mw.add_rampart(W, "red_camp", [(rx - 46, ry - 16), (rx - 36, ry + 18), (rx - 10, ry + 26), (rx + 24, ry + 26), (rx + 50, ry + 14)], "r")
    # --- S07b: green column of troop rows and a fleet of boat tokens
    mw.add_column(W, "column_rows", "foot", gx(215), gx(455), 33.0, 4.6, files=3, file_gap=7.0, seed=5, scale=1.5)
    mw.add_boats(W, "fleet", gx(40), gx(480), 11, "g")
    # --- S09a: the river road and the palanquin
    mw.add_road(W)
    (px_, py_), ang, _ = mw.river_pt_at_x(300, geo.ROAD_OFFSET)
    mw.add_palanquin(W, (px_, py_), heading=180.0, group="palanquin")
    # --- S09b: hostages, elephants, carts going west on the south bank (same big size as the elephants)
    ptsx = [(478, "h"), (440, "e"), (384, "e"), (328, "e"), (278, "c"), (234, "c"), (212, "h")]
    hos, eles, carts = [], [], []
    for x, k in ptsx:
        pt, ang, _ = mw.river_pt_at_x(x, -36.0)
        {"h": hos, "e": eles, "c": carts}[k].append(pt)
    mw.add_hostages(W, "hostages", hos + [(hos[0][0] + 12, hos[0][1] + 4), (hos[1][0] - 12, hos[1][1] - 4)], 180.0)
    mw.add_elephants(W, "elephants", eles, 180.0)
    mw.add_carts(W, "carts", carts, 180.0)
    # --- S15a/S15b
    mw.add_camp(W)
    kinds = ["foot", "horse", "archer", "foot", "cannon", "horse", "foot", "archer"]
    for side, g, seed in ((+1, "army_n", 11), (-1, "army_s", 12)):
        mw.new_group(W, g)
        for k in range(15):
            x = 60 + k * 30
            pt, ang, i = mw.river_pt_at_x(x, side * 33.0)
            if mw._blocked(W, pt[0], pt[1], 10):
                pt, ang, i = mw.river_pt_at_x(x, side * 52.0)
                if mw._blocked(W, pt[0], pt[1], 10):
                    continue
            kind = kinds[(k + (3 if side < 0 else 0)) % len(kinds)]
            gap = (7.0, 6.4) if kind != "cannon" else (14.0, 16.0)
            rows, cols = (4, 5) if kind != "cannon" else (2, 2)
            mw.add_formation(W, g, kind, pt, rows, cols, gap, ang, "g", seed=seed * 50 + k)
    mw.add_boats(W, "fleet2", gx(40), gx(490), 12, "g")
    # --- S37a: the burial mound; S06b: the chronicle book on the paper's south-east edge
    mw.add_maidam(W)
    mw.add_book(W, at=(0.82 * SW, 40.0))


# ------------------------------------------------------------------ variants
def v_S03a(W):                               # clean valley map, all land neutral
    pass


def v_S06a(W):                               # the whole valley from above, all land neutral (same look as S03a)
    pass


def v_S03b(W):                               # closer on the narrows: red commander on the hills, green boats downstream
    mw.show(W, "commander")
    mw.show(W, "boats_s03b")
    mw.cam_set(200, 140, 300)


def v_S04a(W):                               # green horsemen gather in the west (a third of the host); a column heads east
    mw.show(W, "host_nw")
    mw.show(W, "host_sw")
    mw.show_blocks(W, "host_nw", 0.3)
    mw.show_blocks(W, "host_sw", 0.4)
    mw.show(W, "boats_west")
    mw.show(W, "column_n")
    mw.show(W, "palace")
    mw.show(W, "commander")


def v_S04b(W):                               # the green mass dwarfs the small red area at the narrows
    mw.show(W, "host_nw")
    mw.show(W, "host_sw")
    mw.show_blocks(W, "host_nw", 1.0)
    mw.show_blocks(W, "host_sw", 1.0)
    mw.show(W, "boats_west")
    mw.show(W, "column_n")
    mw.show(W, "palace")
    mw.show(W, "commander")
    mw.show(W, "red_camp")


def v_S07a(W):                               # west green, valley red, dashed border; east hills red
    mw.all_washes(W, red_east=0.85, red_ceded=0.0, green_ceded=0.85, green_west=0.85, border=0.9)
    mw.tint_hills(W, lambda x, y: 1.0 if x > 335.0 else 0.0)


def v_S07b(W):                               # green column of troop rows and boats from the west
    mw.show(W, "column_rows")
    mw.show(W, "fleet")
    mw.tint_hills(W, lambda x, y: 1.0 if x > 335.0 else 0.0)


def v_S09a(W):
    mw.show(W, "road")
    mw.show(W, "palanquin")
    mw.cam_set(300, 150, 300)


def v_S09b(W):                               # hostages, elephants and carts go west; Guwahati goes from red to green
    mw.show(W, "hostages")
    mw.show(W, "elephants")
    mw.show(W, "carts")
    mw.all_washes(W, red_east=0.55, red_ceded=0.0, green_ceded=0.55, green_west=0.55)


def v_S15a(W):
    mw.show(W, "camp")
    mw.cam_set(95, 135, 260)


def v_S15b(W):
    mw.show(W, "army_n")
    mw.show(W, "army_s")
    mw.show(W, "fleet2")


def v_S37a(W):
    mw.show(W, "maidam")
    mw.set_sun(20.0, 4.2, (1.0, 0.72, 0.48), -30.0, ambient=0.12)
    mw.cam_set(451, 124, 130)


def v_S37b(W):
    mw.all_washes(W, red_east=0.85, red_ceded=0.5, green_ceded=0.45, green_west=0.85)
    mw.show(W, "maidam")


def v_S06b(W):                               # whole valley red, palace and a closed chronicle book
    mw.all_washes(W, red_east=0.85, red_ceded=0.85, green_ceded=0.0, green_west=0.0)
    mw.show(W, "palace")
    mw.show(W, "book")


ORDER = ["S03a", "S06a", "S03b", "S04a", "S04b", "S07a", "S07b", "S09a", "S09b", "S15a", "S15b", "S37a", "S37b", "S06b"]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want = argv or ORDER
    W = mw.build_map()
    build_all_groups(W)
    for name in ORDER:
        if name not in want:
            continue
        reset(W)
        globals()["v_" + name](W)
        bpy.context.scene.render.filepath = os.path.join(OUT, f"map_{name}.png")
        bpy.ops.render.render(write_still=True)
    mw.save()


main()
