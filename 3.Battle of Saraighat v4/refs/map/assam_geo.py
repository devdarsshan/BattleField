"""Geography of the Brahmaputra valley for the parchment map (Battle of Saraighat), plain Python.

Shared by make_map_texture.py (painter) and map_world.py (Blender). North is up.

Approximate real positions, (lat, long), good enough for a stylised map. Sources are from memory of
modern maps (Wikipedia / OpenStreetMap place coordinates, rounded to 0.05 degree); nothing here is survey data.

Projection: 1 map unit = 1 km = 1 Blender metre.  x = (lon - LON0) * KM_LON.
The real river climbs about 1.8 degrees of latitude from Dhubri to Sadiya, which makes a steep diagonal on a
16:9 sheet. The Flow-approved stills show a gentle east-west river, so `xy` flattens the climb: every point is moved
south by FLATTEN times the river's own northward drift at that longitude. That keeps all relative positions
(hills north or south of the river, Garhgaon north-east of Jorhat, and so on) and keeps north up.
"""
import math

LON0, LAT0 = 89.90, 25.05
KM_LON = 99.6            # km per degree of longitude at about 26.5 N
KM_LAT = 111.0
FLATTEN = 0.75
R_REF = 26.30

# Paper (km): x0, x1, y0, y1. 16:9. The texture and the sheet plane add TABLE_PAD km all round.
SHEET = (0.0, 520.0, 0.0, 292.5)
TABLE_PAD = 18.0

# ----------------------------------------------------------------- main river
# Brahmaputra (Jamuna below Dhubri), west to east, (lat, lon). Approximate course from modern maps:
# Bahadurabad, Chilmari, Dhubri, Goalpara, Pancharatna, Pandu/Saraighat (Guwahati), Sualkuchi, Tezpur, Numaligarh,
# Neamati (north of Majuli), Dibrugarh, near the Lohit confluence below Sadiya.
RIVER_NODES = [
    (26.02, 89.55), (26.02, 89.98), (26.10, 90.30), (26.17, 90.62),
    (26.20, 90.95), (26.17, 91.30), (26.17, 91.62), (26.19, 91.80), (26.27, 92.05), (26.42, 92.40),
    (26.63, 92.80), (26.70, 93.20), (26.62, 93.70), (26.85, 94.00), (27.08, 94.30), (27.30, 94.60),
    (27.47, 94.92), (27.62, 95.22), (27.75, 95.55), (27.95, 95.95),
]
# river latitude as a function of longitude (monotone in lon; used only by the flattening). lon, lat
_RLAT = [(89.0, 26.02), (89.98, 26.02), (90.62, 26.17), (91.70, 26.18), (92.80, 26.62), (93.70, 26.62),
         (94.30, 27.05), (94.90, 27.48), (95.55, 27.78), (96.3, 27.95)]


def river_lat(lon):
    pts = _RLAT
    if lon <= pts[0][0]:
        return pts[0][1]
    for (a, la), (b, lb) in zip(pts, pts[1:]):
        if lon <= b:
            return la + (lb - la) * (lon - a) / (b - a)
    return pts[-1][1]


def xy(lat, lon):
    """(lat, lon) -> map km (x east, y north) with the river drift flattened."""
    lat2 = lat - FLATTEN * (river_lat(lon) - R_REF)
    return ((lon - LON0) * KM_LON, (lat2 - LAT0) * KM_LAT)


# ----------------------------------------------------------------- sites
SITES = {
    "Dhubri": (26.02, 89.98),          # Guru Tegh Bahadur's camp (Sikh tradition), west end
    "Goalpara": (26.17, 90.62),
    "Saraighat": (26.18, 91.70),       # the narrows: Pandu / Saraighat bridge area
    "Guwahati": (26.17, 91.74),
    "Itakhuli": (26.18, 91.75),        # south bank hill (Lachit's camp)
    "Aswakranta": (26.19, 91.68),      # north bank hill
    "Tezpur": (26.63, 92.80),
    "Jorhat": (26.75, 94.22),
    "Hoolungapara": (26.80, 94.43),    # Lachit's maidam, near Teok, Jorhat district
    "Garhgaon": (26.93, 94.62),        # Ahom capital, a little south-east of Sivasagar
    "Dibrugarh": (27.48, 94.90),
    "Sadiya": (27.83, 95.65),
}


def site(name):
    return xy(*SITES[name])


# Tributaries (painted only), source to mouth. The last point is snapped to the main river by the painter.
TRIBS = [
    ("Manas", [(27.20, 91.05), (26.85, 90.95), (26.55, 90.80), (26.22, 90.62)]),          # Mughal-side frontier river
    ("Barnadi", [(27.00, 91.70), (26.70, 91.60), (26.30, 91.52)]),
    ("Bharali", [(27.15, 92.95), (26.90, 92.85), (26.64, 92.80)]),
    ("Kalang", [(25.90, 92.75), (26.20, 92.70), (26.50, 92.80)]),
    ("Subansiri", [(27.55, 94.15), (27.30, 94.20), (27.12, 94.28)]),
    ("Dhansiri", [(25.85, 93.70), (26.25, 93.75), (26.62, 93.72)]),
    ("Dikhow", [(26.20, 94.85), (26.60, 94.70), (26.93, 94.60), (27.25, 94.58)]),           # runs past Garhgaon
    ("Lohit", [(28.10, 96.10), (27.95, 95.85), (27.80, 95.55)]),
]

# Frontiers for the colour washes (west of it is Mughal green).
MANAS_LON = 90.95          # the long-run frontier river
BHARALI_LON = 92.85        # 1663 treaty: land west of the Bharali (north bank) and Kalang (south) ceded

# ----------------------------------------------------------------- hills
# (name, lat, lon, half-width km along the zone, half-depth km, rotation deg, clusters, note)
HILL_ZONES = [
    # south of the river (clusters are spread out with bare paper between them)
    ("Garo hills",          25.50, 90.45, 40, 25, 0, 2, "south-west"),
    ("Shillong plateau",    25.45, 92.20, 60, 25, 0, 3, "south of Guwahati"),
    ("Karbi hills",         25.85, 93.45, 45, 22, 0, 2, "Karbi Anglong"),
    ("Naga hills",          26.30, 94.80, 45, 22, 0, 2, "south of Jorhat"),
    # north of the river
    ("Bhutan foothills W",  27.30, 90.80, 50, 18, 0, 2, "north bank, west"),
    ("Bhutan foothills",    27.45, 92.40, 60, 18, 0, 3, "north bank, centre"),
    ("Arunachal foothills", 27.75, 94.20, 55, 18, 0, 2, "north bank, east"),
]

# The Guwahati narrows: hills crowd both banks. (name, which bank)
NARROWS_LON = 91.72
NARROW_HILLS = [("Aswakranta", +1), ("Itakhuli / Nilachal", -1)]

# A river road for the palanquin (north bank), offset km from the river centre line
ROAD_OFFSET = 34.0


# ----------------------------------------------------------------- derived polylines
def _catmull(pts, per=8):
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[-1])
    return out


def _build_river():
    nodes = [xy(a, b) for a, b in RIVER_NODES]
    dense = _catmull(nodes, 10)
    # resample at ~3 km
    pts = [dense[0]]
    for p in dense[1:]:
        if math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) >= 3.0:
            pts.append(p)
    return pts


RIVER = _build_river()                    # dense centre line, km
_S = [0.0]
for _a, _b in zip(RIVER, RIVER[1:]):
    _S.append(_S[-1] + math.hypot(_b[0] - _a[0], _b[1] - _a[1]))
RIVER_LEN = _S[-1]


def river_tangent(i):
    a = RIVER[max(i - 1, 0)]
    b = RIVER[min(i + 1, len(RIVER) - 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return dx / L, dy / L


def river_lon_at(i):
    return LON0 + RIVER[i][0] / KM_LON


def river_width(i):
    """Drawn width in km (exaggerated: the real river is 5 to 10 km). Pinches at the Guwahati narrows."""
    lon = river_lon_at(i)
    w = 28.0 + 3.0 * math.sin(RIVER[i][0] / 60.0 + 1.0)
    w -= 14.0 * math.exp(-((lon - NARROWS_LON) / 0.16) ** 2)
    return max(w, 12.0)


def river_nearest(x, y):
    """(distance km, index into RIVER) of the closest centre-line point, and the side (+1 north / -1 south)."""
    best, bi = 1e9, 0
    for i, (px, py) in enumerate(RIVER):
        d = (px - x) ** 2 + (py - y) ** 2
        if d < best:
            best, bi = d, i
    tx, ty = river_tangent(bi)
    side = 1 if (x - RIVER[bi][0]) * (-ty) + (y - RIVER[bi][1]) * tx > 0 else -1
    return math.sqrt(best), bi, side


def river_index_at_x(x):
    """Index of the river point whose x is closest to x."""
    best, bi = 1e9, 0
    for i, (px, _) in enumerate(RIVER):
        d = abs(px - x)
        if d < best:
            best, bi = d, i
    return bi


def offset_pt(i, d):
    """Point at distance d (km, +north side) from river point i."""
    tx, ty = river_tangent(i)
    return (RIVER[i][0] - ty * d, RIVER[i][1] + tx * d)


def path_along(i0, i1, d, step=1):
    """Points along the river from index i0 to i1 at lateral offset d."""
    r = range(i0, i1 + 1, step) if i1 >= i0 else range(i0, i1 - 1, -step)
    return [offset_pt(i, d) for i in r]


def trib_polys():
    out = []
    for name, pts in TRIBS:
        p = [xy(a, b) for a, b in pts]
        d, bi, _ = river_nearest(*p[-1])
        if d < 90:
            p.append(RIVER[bi])
        out.append((name, _catmull(p, 6)))
    return out


def border_poly(lon, wobble=1.0):
    """A frontier line running north-south at `lon` across the whole sheet, with a gentle wobble (km points)."""
    pts = []
    for k in range(0, 41):
        y = SHEET[3] * k / 40
        x = (lon - LON0) * KM_LON + wobble * (15 * math.sin(k * 0.42 + lon) + 8 * math.sin(k * 1.15 + 2.0) + 4 * math.sin(k * 2.9))
        pts.append((x, y))
    return pts


def road_poly():
    """The river road on the north bank, from the Bharali (east of Tezpur) west to Dhubri's side."""
    i0 = river_index_at_x(site("Garhgaon")[0] - 15)
    i1 = river_index_at_x(site("Dhubri")[0] + 30)
    pts = path_along(i0, i1, ROAD_OFFSET, 2)
    return pts


if __name__ == "__main__":
    print("river points", len(RIVER), "length km", round(RIVER_LEN))
    for n in SITES:
        print(n, [round(v) for v in site(n)])
    ys = [p[1] for p in RIVER]
    print("river y range", round(min(ys)), round(max(ys)), "x range", round(RIVER[0][0]), round(RIVER[-1][0]))
