"""The parchment-map beats of the Battle of Saraighat as one timeline, saved as map_film.blend.

Beats (each its own clip, 24 fps, 0.8 s lead + narration + 0.6 s tail, minimum 10 s), placed back to back. Between
beats the film cuts to other sets, so every beat starts from its own state (washes, tokens, camera):

  S03  a "The Brahmaputra river, at Guwahati ... March, sixteen seventy-one."  b "The sick man is Lachit ... Mughals."
  S04  a "Mughal records list eighteen thousand horsemen ... took its capital." b "By every count ... happen again."
  S06  a "Assam, sixteen sixty-two. Picture a map ... long green valley."       b "For more than four hundred years ..."
  S07  a "To the west ... Ahom land is red."                                    b "In sixteen sixty-two ... huge army."
  S09  a "The treaty is harsh. The king's daughter goes ... harem"              b "Four nobles ... Guwahati becomes Mughal land."
  S15  a "Travelling with his army is Guru Tegh Bahadur ... make peace."        b "Besides the horsemen ... war boats."

Sentence times come from the pauses in audio/Sxx.wav (the N-1 longest silences split N sentences; a phrase inside a
sentence is placed by its character position), so every visual event re-times itself when a take is re-recorded.

Headless:
  blender -b --factory-startup -P map_film.py                                   build, save map_film.blend, write renders/timing_map.json
  blender -b --factory-startup -P map_film.py -- stills 120,400,... [res=960x540 samples=16]   stills only, nothing saved
  blender -b --factory-startup -P map_film.py -- stills review                  the two review stills per clip
"""
import json
import math
import os
import random
import re
import sys
import time
import wave
from bisect import bisect_right

import numpy as np

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy                                       # noqa: E402
from mathutils import Vector                     # noqa: E402

import map_world as mw                           # noqa: E402
import assam_geo as geo                          # noqa: E402
import colachel_kit as kit                       # noqa: E402

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
BEATS = ["S03", "S04", "S06", "S07", "S09", "S15"]
SPLIT = {"S03": 2, "S04": 2, "S06": 3, "S07": 2, "S09": 2, "S15": 2}      # sentences in the "a" half
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")
SW = mw.SX1 - mw.SX0
SH = mw.SY1 - mw.SY0
FULL = mw.sheet_width()                          # the whole paper with a thin margin


# ------------------------------------------------------------------ audio timing
def read_wav(path):
    with wave.open(path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    return x, sr


def wav_seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def analyse(path, min_len=0.25):
    """(pauses [(start, end)], speech_start, speech_end) in seconds from the start of the take."""
    x, sr = read_wav(path)
    hop = int(sr * 0.01)
    m = (len(x) // hop) * hop
    rms = np.sqrt((x[:m].reshape(-1, hop) ** 2).mean(1))
    sil = rms < 0.03 * rms.max()
    loud = np.nonzero(~sil)[0]
    t0, t1 = loud[0] * 0.01, (loud[-1] + 1) * 0.01
    out, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            if (j - i) * 0.01 >= min_len and i > 0 and j < len(sil):
                out.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return out, t0, t1


def load_lines():
    d = {}
    with open(os.path.join(AUDIO, "lines.txt"), encoding="utf8") as fh:
        for ln in fh.read().splitlines():
            if "|" in ln:
                k, v = ln.split("|", 1)
                d[k.strip()] = v.strip()
    return d


LINES = load_lines()


def timed_beats():
    """One dict per beat: frames, sentences and their spans (seconds from the start of the take)."""
    out, f0 = [], 1
    for name in BEATS:
        wav = os.path.join(AUDIO, f"{name}.wav")
        secs = wav_seconds(wav)
        n = max(MIN_CLIP, math.ceil((LEAD + secs + TAIL) * FPS))
        text = LINES[name]
        sents = re.split(r"(?<=[.!?])\s+", text.strip())
        ps, s0, s1 = analyse(wav)
        k = len(sents) - 1
        if len(ps) >= k:
            cuts = sorted(sorted(ps, key=lambda p: p[0] - p[1])[:k])
            starts = [s0] + [c[1] for c in cuts]
            ends = [c[0] for c in cuts] + [s1]
        else:                                    # fallback: proportional to characters
            tot = sum(len(s) for s in sents)
            acc, starts, ends = 0.0, [], []
            for s in sents:
                starts.append(s0 + (s1 - s0) * acc / tot)
                acc += len(s)
                ends.append(s0 + (s1 - s0) * acc / tot)
        b = dict(name=name, f0=f0, f1=f0 + n - 1, n=n, wav=wav, secs=secs, sents=sents, spans=list(zip(starts, ends)))
        ks = SPLIT[name]
        b["a_end"] = f0 + int(round((LEAD + 0.5 * (ends[ks - 1] + starts[ks])) * FPS))
        out.append(b)
        f0 += n
    return out


def FR(b, t):
    """Global frame of `t` seconds into the narration of beat b."""
    return b["f0"] + int(round((LEAD + t) * FPS))


def EV(b, i, frag=None, end=False):
    """Frame at which sentence i starts (or ends); or at which `frag` begins inside the sentence."""
    s, e = b["spans"][i]
    if end:
        return FR(b, e)
    if frag is None:
        return FR(b, s)
    j = b["sents"][i].find(frag)
    assert j >= 0, (b["name"], i, frag)
    return FR(b, s + (e - s) * j / len(b["sents"][i]))


# ------------------------------------------------------------------ animation helpers
def vis(objs, spans):
    """Hide the objects except during the given (first, last) frame spans (inclusive)."""
    keys = {1: True}
    for a, z in sorted(spans):
        keys[a] = False
        keys[z + 1] = True
    for o in objs:
        for f in sorted(keys):
            o.hide_render = keys[f]
            o.keyframe_insert("hide_render", frame=f)


def pop(objs, f, n=8):
    """Scale up from nothing over n frames, starting at frame f."""
    for o in objs:
        s = Vector(o.scale)
        o.scale = s
        o.keyframe_insert("scale", frame=1)            # full size before and after (the first key would otherwise hold)
        if f - 1 > 1:
            o.keyframe_insert("scale", frame=f - 1)
        o.scale = s * 0.04
        o.keyframe_insert("scale", frame=f)
        o.scale = s
        o.keyframe_insert("scale", frame=f + n)


def pop_out(objs, f, n=8):
    for o in objs:
        s = Vector(o.scale)
        o.scale = s
        o.keyframe_insert("scale", frame=f)
        o.scale = s * 0.04
        o.keyframe_insert("scale", frame=f + n)


def translate(objs, dx, dy, f0, f1):
    for o in objs:
        o.keyframe_insert("location", frame=f0)
        x, y, z = o.location
        o.location = (x + dx, y + dy, z)
        o.keyframe_insert("location", frame=f1)
        o.location = (x, y, z)                      # leave the static pose at the start


def smooth(u):
    return u * u * (3 - 2 * u)


class Track:
    """A polyline along the river at a lateral offset (km, + north of the centre line), measured from its west end."""

    def __init__(self, i0, i1, offset):
        if callable(offset):                          # offset(i) per river point (e.g. hugging the bank through the pinch)
            self.pts = [geo.offset_pt(i, offset(i)) for i in range(i0, i1 + 1)]
        else:
            self.pts = geo.path_along(i0, i1, offset)
        self.cum = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.cum.append(self.cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def at(self, s):
        k = max(0, min(len(self.pts) - 2, bisect_right(self.cum, s) - 1))
        a, b = self.pts[k], self.pts[k + 1]
        L = (self.cum[k + 1] - self.cum[k]) or 1.0
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        t = s - self.cum[k]
        return a[0] + ux * t, a[1] + uy * t, ux, uy

    def s_at_x(self, x):
        k = min(range(len(self.pts)), key=lambda j: abs(self.pts[j][0] - x))
        return self.cum[k]


_HILLS = []


def ground_z(x, y):
    """Height of the shared hills at (x, y) (0 on bare paper), so a column can walk over a hill's shoulder."""
    best = 0.0
    for r in _HILLS:
        o = r["ob"]
        rr = 0.5 * (o.scale.x + o.scale.y)
        d = math.hypot(x - o.location.x, y - o.location.y)
        if d < rr:
            u = d / rr
            best = max(best, o.location.z + o.scale.z * 0.86 * math.sqrt(1.0 - u * u))
    return best


class Tok:
    """A token that rides a Track: arc position s, lateral offset, optionally travelling the other way."""

    def __init__(self, obj, track, s, lat=0.0, flip=False, off=(0.0, 0.0), scale=1.0):
        self.o, self.tr, self.s, self.lat, self.flip, self.off, self.scale = obj, track, s, lat, flip, off, scale
        self.climb, self.z0 = False, obj.location.z

    def pose(self, s):
        x, y, ux, uy = self.tr.at(s)
        x, y = x - uy * self.lat, y + ux * self.lat
        h = math.degrees(math.atan2(uy, ux)) + (180.0 if self.flip else 0.0)
        hr = math.radians(h)
        fx, fy = math.cos(hr), math.sin(hr)
        u, v = self.off
        x += (-fy * u + fx * v) * self.scale
        y += (fx * u + fy * v) * self.scale
        return x, y, math.radians(h - 90.0)

    def put(self, s, frame=None):
        x, y, rz = self.pose(s)
        self.o.location.x, self.o.location.y = x, y
        if self.climb:
            self.o.location.z = self.z0 + ground_z(x, y)
        self.o.rotation_euler[2] = rz
        if frame is not None:
            self.o.keyframe_insert("location", frame=frame)
            self.o.keyframe_insert("rotation_euler", frame=frame)


def march(toks, f0, f1, ds, step=24, ease=False):
    """Move every token along its track by ds km between frames f0 and f1 (keys every `step` frames)."""
    n = max(2, int(round((f1 - f0) / step)) + 1)
    for k in range(n):
        u = k / (n - 1)
        f = f0 + int(round((f1 - f0) * u))
        uu = smooth(u) if ease else u
        for t in toks:
            t.put(t.s + ds * uu, f)
    for t in toks:                                  # static pose = start
        t.put(t.s)


# ------------------------------------------------------------------ token layout
def lay_column(W, g, kind, tr, s_from, s_to, spacing, files, file_gap, seed, scale=None, taper=False, colour="g",
               mix=None, climb=False):
    """Rows of tokens along a track from s_from (tail) to s_to (head). Returns Toks ordered head first."""
    if g not in W["groups"]:
        mw.new_group(W, g)
    rng = random.Random(seed)
    toks = []
    sc = scale or mw.TOKEN_SCALE.get(kind, 1.2)
    n_rows = int((s_to - s_from) / spacing) + 1
    for r in range(n_rows):
        s = s_to - r * spacing
        nf = min(files, 1 + r // 2) if taper else files
        for f in range(nf):
            lat = (f - (nf - 1) / 2) * file_gap + rng.uniform(-0.5, 0.5)
            k = kind if not mix else mix[(r + f) % len(mix)]
            x, y, ux, uy = tr.at(s)
            o = mw._inst(W, g, f"{k}_{colour}", f"{g}_{r}_{f}", x, y, 0.0, sc)
            t = Tok(o, tr, s + rng.uniform(-0.6, 0.6), lat)
            t.climb = climb
            toks.append(t)
    return toks


def lay_boats(W, g, tr, s_list, lats, colour="g", scale=None, flip=False):
    if g not in W["groups"]:
        mw.new_group(W, g)
    sc = scale or mw.TOKEN_SCALE["boat"]
    toks = []
    for k, s in enumerate(s_list):
        for j, lat in enumerate(lats):
            o = mw._inst(W, g, f"boat_{colour}", f"{g}_{k}_{j}", 0, 0, 0.0, sc, z=mw.Z_RIVER + 0.35)
            t = Tok(o, tr, s, lat, flip)
            t.put(s)
            toks.append(t)
    return toks


# ------------------------------------------------------------------ camera
def hermite_path(keys):
    """keys: [(frame, cx, cy, width)] -> function frame -> (cx, cy, width), smooth with eased ends."""
    fs = [k[0] for k in keys]
    comps = [[k[i] for k in keys] for i in (1, 2, 3)]
    tang = []
    for v in comps:
        m = []
        for i in range(len(keys)):
            if i == 0 or i == len(keys) - 1:
                m.append(0.0)
            else:
                m.append((v[i + 1] - v[i - 1]) / (fs[i + 1] - fs[i - 1]))
        tang.append(m)

    def f(fr):
        i = max(0, min(len(keys) - 2, bisect_right(fs, fr) - 1))
        h = fs[i + 1] - fs[i]
        u = (fr - fs[i]) / h
        u = max(0.0, min(1.0, u))
        h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
        return tuple(h00 * comps[c][i] + h10 * h * tang[c][i] + h01 * comps[c][i + 1] + h11 * h * tang[c][i + 1] for c in range(3))
    return f


def key_camera(keys, step=4):
    path = hermite_path(keys)
    f0, f1 = keys[0][0], keys[-1][0]
    fr = list(range(f0, f1, step)) + [f1]
    for f in fr:
        cx, cy, w = path(f)
        if w < (mw.SX1 - mw.SX0) + 2 * mw.PAD:      # keep the table out of frame: stay inside the paper + its margin
            hh = w * 9.0 / 32.0
            cx = max(mw.SX0 - mw.PAD + w / 2, min(mw.SX1 + mw.PAD - w / 2, cx))
            cy = max(mw.SY0 - mw.PAD + hh, min(mw.SY1 + mw.PAD - hh, cy))
        mw.cam_set(cx, cy, w, 0.0, frame=f)


# ------------------------------------------------------------------ the set (everything, hidden until a beat shows it)
def free_spot(W, x, y, r, step=4.0, limit=70.0):
    k = 0
    while True:
        a, rr = k * 2.4, step * math.sqrt(k)
        cx, cy = x + math.cos(a) * rr, y + math.sin(a) * rr
        if not mw._blocked(W, cx, cy, r):
            return cx, cy
        k += 1
        if rr > limit:
            return x, y


def add_border_manas(W):
    m = mw.image_material("sg_border_manas", os.path.join(mw.TEX, "assam_border_manas.png"), alpha=True, rough=1.0)
    ob = mw.flat_quad("Border_manas", W["coll"], mw.SX0 - mw.PAD, mw.SX1 + mw.PAD, mw.SY0 - mw.PAD, mw.SY1 + mw.PAD,
                      mw.Z_WASH + 0.02, m)
    ob.visible_shadow = False
    ob.color = (1, 1, 1, 0.0)
    W["washes"]["border_manas"] = ob


def make_red_fort(name, coll):
    """A small red stockade fort with corner towers, a hall and a pennant (a toy token, readable from above)."""
    T_, S_ = mw.T, mw.S
    mb = kit.MB(bevel=0.05)
    mb.box(T_(0, 0, 1.0) @ S_(36, 36, 2.0), "tok_red_dk")
    for sx in (-1, 1):
        mb.box(T_(sx * 15.5, 0, 5.0) @ S_(3.0, 31, 6.0), "tok_red")
        mb.box(T_(0, sx * 15.5, 5.0) @ S_(31, 3.0, 6.0), "tok_red")
        for sy in (-1, 1):
            mb.box(T_(sx * 15.5, sy * 15.5, 7.0) @ S_(6.5, 6.5, 10.0), "tok_red_dk")
            mb.cone(T_(sx * 15.5, sy * 15.5, 13.8), "tok_red_lt", segments=4, r1=5.4, r2=0.4, depth=4.2)
    mb.box(T_(0, 0, 6.0) @ S_(14, 12, 8.0), "tok_red")
    mb.cone(T_(0, 0, 13.0) @ mw.Rz(math.pi / 4), "tok_red_dk", segments=4, r1=11.0, r2=2.0, depth=5.0)
    mb.seg((0, 0, 14.0), (0, 0, 30.0), 0.45, 0.3, "sg_wood_dk", sides=4)
    q = [(0.0, 0.0, 29.5), (8.0, 0.8, 28.6), (8.0, 4.0, 28.2), (0.0, 3.2, 29.2)]
    mb.face([mb.bm.verts.new(p_) for p_ in q], "tok_red")
    mb.face([mb.bm.verts.new(p_) for p_ in q[::-1]], "tok_red")
    return mb.obj(name, coll)


def add_red_camp_wash(W, at, half):
    m = mw.image_material("sg_wash_red_camp", os.path.join(mw.TEX, "assam_wash_red_camp.png"), alpha=True, rough=1.0)
    ob = mw.flat_quad("Wash_red_camp", W["coll"], at[0] - half, at[0] + half, at[1] - half, at[1] + half, mw.Z_WASH + 0.01, m)
    ob.visible_shadow = False
    ob.color = (1, 1, 1, 0.0)
    W["washes"]["red_camp"] = ob


def red_patch(W, at, rad):
    """A ragged patch of red paint on the paper (the small Ahom area round the narrows, S04b); origin at its centre."""
    import bmesh
    rng = random.Random(14)
    bm = bmesh.new()
    vs = []
    for k in range(18):
        a = k * math.tau / 18
        rr = rad * (1.0 + 0.16 * math.sin(a * 3 + 0.7) + rng.uniform(-0.07, 0.07))
        vs.append(bm.verts.new((math.cos(a) * rr * 1.25, math.sin(a) * rr, 0.0)))
    bm.faces.new(vs)
    me = bpy.data.meshes.new("RedPatch")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(kit.mat("sg_redpatch", (0.88, 0.36, 0.40)))
    ob = bpy.data.objects.new("RedPatch", me)
    W["coll"].objects.link(ob)
    ob.location = (at[0], at[1], 0.22)
    ob.visible_shadow = False
    return ob


def build_set(W):
    gx = geo.river_index_at_x
    S = {}                                         # name -> list of Toks / objects for the beats
    # ---- S03b: Lachit's token on the south-bank hill, a block of green boats downstream
    ix, iy = geo.site("Itakhuli")
    mw.add_commander_on_hill(W, (ix + 14, iy - 22), bank=-1, scale=2.2)
    S["commander"] = W["groups"]["commander"]
    tr_river = Track(gx(8), gx(540), 0.0)
    S["tr_river"] = tr_river
    S["boats_s03"] = lay_boats(W, "boats_s03", tr_river, [tr_river.s_at_x(x) for x in (30, 54, 78, 102)], [-8.0, 8.0],
                                 scale=6.0)
    # ---- S04: the host in the west, the column, boats, the palace, a small red camp at the narrows
    ARC = ["horse", "foot", "horse", "archer", "foot"]
    mw.fill_region(W, "host_nw", (14, 160, 150, 280), 40, ARC, 3, 4, (6.4, 5.8), 0, "g", seed=3, sep=1.02)
    mw.fill_region(W, "host_sw", (14, 165, 8, 118), 40, ARC, 3, 4, (6.4, 5.8), 0, "g", seed=4, sep=1.02)
    nw_, sw_ = W["blocks"]["host_nw"], W["blocks"]["host_sw"]
    order = []
    for k in range(max(len(nw_), len(sw_))):
        for src in (nw_, sw_):
            if k < len(src):
                order.append(src[k])
    random.Random(5).shuffle(order)
    S["host_blocks"] = order
    tr_n = Track(gx(8), gx(540), 32.0)
    S["column_n"] = lay_column(W, "column_n", "foot", tr_n, tr_n.s_at_x(252), tr_n.s_at_x(420), 5.2, 3, 7.0, 2,
                               scale=1.6, taper=True)
    S["boats_west"] = lay_boats(W, "boats_west", tr_river, [tr_river.s_at_x(x) for x in (22, 46, 70)], [-7.0, 7.0], scale=6.0)
    mw.add_palace(W)
    S["palace"] = W["groups"]["palace"]
    rx, ry = free_spot(W, 216.0, 216.0, 34)          # north of the pinch hills, clear of the green host
    mw.new_group(W, "red_camp")
    mw.add_formation(W, "red_camp", "foot", (rx + 40, ry - 6), 3, 6, (8.0, 7.2), 0, "r", seed=7)
    mw.add_formation(W, "red_camp", "archer", (rx - 40, ry + 6), 3, 5, (8.0, 7.2), 0, "r", seed=8)
    fort = make_red_fort("RedFort", W["coll"])
    fort.location = (rx, ry, 0.3)
    fort.rotation_euler[2] = math.radians(-8)
    W["groups"]["red_camp"].append(fort)
    S["red_camp"] = W["groups"]["red_camp"]
    add_red_camp_wash(W, (rx, ry), 100.0)
    S["red_camp_at"] = (rx, ry)
    # ---- S06b: the chronicle book on the south-east of the paper
    mw.add_book(W, at=(398.0, 72.0))
    S["book"] = W["groups"]["book"]
    # ---- S07b: a green column of troop rows west of the narrows, and boats on the river
    tr_b = Track(gx(8), gx(540), lambda i: -(geo.river_width(i) / 2 + 11.0))     # south bank, hugging the river through the pinch
    s_head = tr_b.s_at_x(240)
    S["column_s07"] = lay_column(W, "column_s07", "foot", tr_b, s_head - 262, s_head, 5.0, 2, 7.0, 5, scale=1.5,
                                 mix=["foot", "foot", "archer", "horse", "foot"], climb=True)
    S["fleet_s07"] = lay_boats(W, "fleet_s07", tr_river, [tr_river.s_at_x(2 + 29 * k) for k in range(14)], [0.0])
    # ---- S09a: the river road and the palanquin (north bank), S09b: the caravan on the south bank
    mw.add_road(W)
    S["road"] = W["groups"]["road"]
    tr_road = Track(gx(8), gx(540), 34.0)
    S["tr_road"] = tr_road
    px_, py_, ux, uy = tr_road.at(tr_road.s_at_x(430))
    mw.add_palanquin(W, (px_, py_), heading=180.0, group="palanquin")
    pal = W["groups"]["palanquin"]
    offs = [(0.0, 0.0), (5.2, 17.0), (-5.2, 17.0), (5.2, -17.0), (-5.2, -17.0)]
    S["palanquin"] = [Tok(o, tr_road, tr_road.s_at_x(430), 0.0, True, of, 2.0) for o, of in zip(pal, offs)]
    tr_s = Track(gx(8), gx(540), -36.0)
    S["tr_south"] = tr_s
    hx = 330.0
    hos_pos = [(0.0, -6.0), (0.0, 6.0), (13.0, -6.0), (13.0, 6.0)]       # (km behind the head, lateral)
    pts = []
    for (dx, lat) in hos_pos:
        x, y, _, _ = tr_s.at(tr_s.s_at_x(hx + dx))
        pts.append((x, y))
    mw.add_hostages(W, "hostages", pts, 180.0)
    S["hostages"] = [Tok(o, tr_s, tr_s.s_at_x(hx + dx), lat, True) for o, (dx, lat) in zip(W["groups"]["hostages"], hos_pos)]
    ele_x, cart_x = [364.0, 428.0, 490.0], [396.0, 460.0]
    mw.add_elephants(W, "elephants", [tr_s.at(tr_s.s_at_x(x))[:2] for x in ele_x], 180.0)
    mw.add_carts(W, "carts", [tr_s.at(tr_s.s_at_x(x))[:2] for x in cart_x], 180.0)
    S["elephants"] = [Tok(o, tr_s, tr_s.s_at_x(x), 0.0, True) for o, x in zip(W["groups"]["elephants"], ele_x)]
    S["carts"] = [Tok(o, tr_s, tr_s.s_at_x(x), 0.0, True) for o, x in zip(W["groups"]["carts"], cart_x)]
    # ---- S15: the small camp, then the whole army and the fleet
    mw.add_camp(W)
    S["camp"] = W["groups"]["camp"]
    for o in S["camp"][1:-1]:                      # tents a little bigger so they read at the wider framing
        o.scale = o.scale * 1.25
    camp = mw.camp_site()
    kinds = ["foot", "horse", "archer", "foot", "cannon", "horse", "foot", "archer"]
    n_blk = 0
    for side, seed in ((+1, 11), (-1, 12)):
        for rank, lats in enumerate(((33.0, 52.0), (72.0, 92.0))):
            for k in range(16):
                x = 40 + k * 29 + rank * 14
                for lat in lats:
                    pt, ang, i = mw.river_pt_at_x(x, side * lat)
                    if not mw._blocked(W, pt[0], pt[1], 10):
                        break
                else:
                    continue
                if math.hypot(pt[0] - camp[0], pt[1] - camp[1]) < 56:
                    continue
                kind = kinds[(k + rank * 2 + (3 if side < 0 else 0)) % len(kinds)]
                gap = (7.0, 6.4) if kind != "cannon" else (14.0, 16.0)
                rows, cols = (4, 5) if kind != "cannon" else (2, 2)
                mw.add_formation(W, f"army_{kind}", kind, pt, rows, cols, gap, ang, "g", seed=seed * 50 + k + rank * 700)
                n_blk += 1
    print("army blocks", n_blk)
    S["army"] = {kd: W["blocks"].get(f"army_{kd}", []) for kd in ("horse", "foot", "archer", "cannon")}
    S["fleet_s15"] = lay_boats(W, "fleet_s15", tr_river, [tr_river.s_at_x(40 + 40 * k) for k in range(11)], [0.0])
    # the camp fire gets a flicker
    S["fire"] = W["groups"]["camp"][-1]
    return S


# ------------------------------------------------------------------ the film
def washes_key(W, name, pts):
    ob = W["washes"][name]
    ob.hide_render = False
    for f, a in sorted(pts):
        ob.color = (1, 1, 1, a)
        ob.keyframe_insert("color", frame=f)


def hills_key(W, frame, pred):
    mw.tint_hills(W, pred, frame=frame)


def east_red(x, y):
    return 1.0 if x > 335.0 else 0.0


def zero(x, y):
    return 0.0


def build_film(W, S, beats):
    B = {b["name"]: b for b in beats}
    end = beats[-1]["f1"]
    ALL_W = ("red_east", "red_ceded", "green_ceded", "green_west", "border", "border_manas", "red_camp")
    wk = {k: [] for k in ALL_W}                    # wash key points
    hk = []                                        # hill tint key points (frame, pred)

    def base(b):
        for k in ALL_W:
            wk[k].append((b["f0"], 0.0))
        hk.append((b["f0"], zero))

    for b in beats:
        base(b)
    review = {}
    story = {}

    def T(frame):
        return round((frame - 1) / FPS, 2)

    # ================================================================= S03: the narrows
    b = B["S03"]
    f0, f1, ae = b["f0"], b["f1"], b["a_end"]
    sick = EV(b, 2)
    fleet_in = EV(b, 3, "The fleet belongs")
    key_camera([(f0, 262, 146, FULL), (ae, 246, 143, 470), (sick + 30, 218, 140, 405), (f1, 188, 138, 335)])
    cmd = S["commander"]
    vis(cmd, [(sick, f1)])
    pop(cmd, sick, 12)
    bt = S["boats_s03"]
    for k, t in enumerate(sorted(bt, key=lambda t: -t.s)):
        vis([t.o], [(fleet_in + k * 5, f1)])
        pop([t.o], fleet_in + k * 5, 8)
    march(bt, fleet_in, f1, 20.0)
    story.update(s03_split=T(ae), s03_lachit=T(sick), s03_fleet=T(fleet_in))
    review["S03a"] = [f0 + 36, ae - 6]
    review["S03b"] = [ae + 12, f1 - 14]

    # ================================================================= S04: eighteen thousand horsemen
    b = B["S04"]
    f0, f1, ae = b["f0"], b["f1"], b["a_end"]
    t_h0 = EV(b, 0, "eighteen thousand")
    t_h1 = EV(b, 0, "army alone", end=False) + 20
    t_col = EV(b, 1, "marched into Assam")
    t_cnt = EV(b, 2, "By every count")
    key_camera([(f0, 150, 152, 360), (t_col, 205, 150, 362), (ae, 250, 150, 364), (f1, 262, 146, FULL + 14)])
    blocks = S["host_blocks"]
    n = len(blocks)
    n_a = int(n * 0.45)
    for k, blk in enumerate(blocks):
        if k < n_a:
            f = t_h0 + int(k * (t_h1 - t_h0) / n_a)
        else:
            f = ae + 6 + int((k - n_a) * (EV(b, 2, end=True) - (ae + 6) - 20) / max(1, n - n_a))
        vis(blk, [(f, f1)])
        pop(blk, f, 8)
    vis(S["palace"], [(f0, f1)])
    vis(S["commander"], [(f0, f1)])
    bw = S["boats_west"]
    for k, t in enumerate(sorted(bw, key=lambda t: t.s)):
        vis([t.o], [(t_h0 + 6 * k, f1)])
        pop([t.o], t_h0 + 6 * k, 8)
    march(bw, f0, f1, 14.0)
    col = S["column_n"]
    for k, t in enumerate(col):                    # head first
        f = t_col + int(k * 36 / max(1, len(col)))
        vis([t.o], [(f, f1)])
        pop([t.o], f, 6)
    march(col, f0, f1, 16.0)
    camp = S["red_camp"]
    cs = sorted(camp, key=lambda o: o.location.x)
    wk["red_camp"] += [(ae + 2, 0.0), (ae + 40, 0.85), (f1, 0.85)]
    for k, o in enumerate(cs):
        f = ae + 14 + int(k * 40 / len(cs))
        vis([o], [(f, f1)])
        pop([o], f, 8)
    story.update(s04_split=T(ae), s04_horsemen=T(t_h0), s04_column=T(t_col), s04_count=T(t_cnt))
    review["S04a"] = [f0 + 36, ae - 6]
    review["S04b"] = [ae + 14, f1 - 14]

    # ================================================================= S06: the valley, red, the palace, the book
    b = B["S06"]
    f0, f1, ae = b["f0"], b["f1"], b["a_end"]
    t_own = EV(b, 3, "belonged")
    t_book = EV(b, 4, "chronicles")
    key_camera([(f0, 262, 146, FULL), (EV(b, 2), 272, 146, 505), (ae, 290, 144, 478), (t_own, 330, 138, 425), (f1, 392, 112, 270)])
    for k in ("red_east", "red_ceded"):
        wk[k] += [(t_own - 20, 0.0), (t_own + 28, 0.85), (f1, 0.85)]
    hk += [(t_own - 20, zero), (t_own + 28, east_red), (f1, east_red)]
    vis(S["palace"], [(t_own + 6, f1)])
    pop(S["palace"], t_own + 6, 14)
    vis(S["book"], [(t_book, f1)])
    pop(S["book"], t_book, 14)
    story.update(s06_split=T(ae), s06_red_palace=T(t_own), s06_book=T(t_book))
    review["S06a"] = [f0 + 30, ae - 6]
    review["S06b"] = [ae + 14, f1 - 14]

    # ================================================================= S07: green west, red valley, border, Mir Jumla
    b = B["S07"]
    f0, f1, ae = b["f0"], b["f1"], b["a_end"]
    t_g = EV(b, 1, "Mughal land is green")
    t_r = EV(b, 1, "Ahom land is red")
    t_col = EV(b, 2, "Mir Jumla")
    key_camera([(f0, 300, 146, 480), (t_g, 272, 146, 505), (ae, 262, 146, FULL), (EV(b, 2) + 90, 252, 145, 505), (f1, 245, 144, 480)])
    wk["green_west"] += [(t_g - 6, 0.0), (t_g + 30, 0.85), (f1, 0.85)]
    for k in ("red_east", "red_ceded"):
        wk[k] += [(t_r - 6, 0.0), (t_r + 30, 0.85), (f1, 0.85)]
    wk["border_manas"] += [(t_r + 18, 0.0), (t_r + 48, 0.9), (f1, 0.9)]
    hk += [(t_r - 6, zero), (t_r + 30, east_red), (f1, east_red)]
    col = S["column_s07"]                              # a long column along the south bank, unrolling from the west edge
    t_b = EV(b, 2)
    f_m = t_b + 6
    order = sorted(col, key=lambda t: t.pose(t.s)[0])
    for k, t in enumerate(order):
        f = f_m + int(k * 72 / len(order))
        vis([t.o], [(f, f1)])
        if t.pose(t.s)[0] > -4.0:
            pop([t.o], f, 6)
    march(col, f_m, f1, 44.0, step=6)
    fl = S["fleet_s07"]                                # a line of boats on the river, gliding east
    for k, t in enumerate(sorted(fl, key=lambda t: t.s)):
        f = f_m + 30 + k * 4
        vis([t.o], [(f, f1)])
        pop([t.o], f, 8)
    march(fl, f_m + 30, f1, 52.0)
    story.update(s07_split=T(ae), s07_green=T(t_g), s07_red=T(t_r), s07_column=T(t_col))
    review["S07a"] = [f0 + 36, ae - 6]
    review["S07b"] = [ae + 14, f1 - 14]

    # ================================================================= S09: the palanquin, the caravan, Guwahati turns green
    b = B["S09"]
    f0, f1, ae = b["f0"], b["f1"], b["a_end"]
    t_dau = EV(b, 1, "daughter")
    t_hos = EV(b, 2)
    t_gold = EV(b, 3)
    t_guw = EV(b, 4, "becomes Mughal land")
    pal = S["palanquin"]
    f_pe = t_hos + 6
    def pal_xy(f):
        t = pal[0]
        x, y, _ = t.pose(t.s - 150.0 * (f - f0) / (f_pe - f0))
        return x, y
    ex = EV(b, 1, "emperor")
    k1, k2, k3 = pal_xy(f0), pal_xy(ex), pal_xy(ae)
    key_camera([(f0, k1[0] - 10, k1[1] - 8, 300), (ex, k2[0] - 24, k2[1] - 12, 318), (ae, k3[0] - 30, k3[1] - 18, 340),
                (t_hos, 312, 146, 348), (f1, 276, 140, 364)])
    vis(S["road"], [(f0, f1)])
    vis([t.o for t in pal], [(f0, t_hos + 6)])
    march(pal, f0, t_hos + 6, -150.0, step=12)
    pop_out([t.o for t in pal], t_hos - 4, 12)
    for k in ("red_east", "red_ceded", "green_west"):
        wk[k] += [(t_hos - 6, 0.0), (t_hos + 30, 0.55), (f1, 0.55)]
    wk["red_ceded"] += [(t_guw - 4, 0.55), (t_guw + 40, 0.0), (f1, 0.0)]
    wk["green_ceded"] += [(t_guw - 4, 0.0), (t_guw + 40, 0.55), (f1, 0.55)]
    hos, ele, car = S["hostages"], S["elephants"], S["carts"]
    vis([t.o for t in hos], [(t_hos, f1)])
    pop([t.o for t in hos], t_hos, 10)
    for k, t in enumerate(ele + car):
        f = t_gold + k * 8
        vis([t.o], [(f, f1)])
        pop([t.o], f, 10)
    march(hos + ele + car, t_hos, f1, -46.0)
    story.update(s09_split=T(ae), s09_daughter=T(t_dau), s09_hostages=T(t_hos), s09_gold=T(t_gold), s09_guwahati=T(t_guw))
    review["S09a"] = [f0 + 30, ae - 6]
    review["S09b"] = [ae + 14, f1 - 14]

    # ================================================================= S15: the camp, then the whole army
    b = B["S15"]
    f0, f1, ae = b["f0"], b["f1"], b["a_end"]
    t_camp = EV(b, 0, "Guru Tegh")
    t_hors = EV(b, 2, "Besides the horsemen")
    t_foot = EV(b, 2, "foot soldiers")
    t_can = EV(b, 2, "cannon")
    t_fleet = EV(b, 2, "a fleet")
    cx, cy = mw.camp_site()
    key_camera([(f0, 170, 152, 420), (t_camp + 30, 152, 152, 370), (ae, 150, 152, 335), (t_hors, 160, 150, 360),
                (t_foot + 20, 235, 148, 460), (f1, 262, 146, 505)])
    camp = S["camp"]
    tents = camp[1:-1]
    vis([camp[0]], [(t_camp, f1)])
    vis(tents + [camp[-1]], [(t_camp + 6, f1)])
    pop([camp[0]], t_camp, 10)
    for k, o in enumerate(tents):
        pop([o], t_camp + 8 + k * 7, 8)
    pop([camp[-1]], t_camp + 8 + len(tents) * 7, 8)
    # fire flicker
    fire = S["fire"]
    s0 = Vector(fire.scale)
    for f in range(t_camp + 20, f1, 6):
        r = random.Random(f)
        fire.scale = (s0.x * r.uniform(0.9, 1.1), s0.y * r.uniform(0.9, 1.1), s0.z * r.uniform(0.8, 1.25))
        fire.keyframe_insert("scale", frame=f)
    fire.scale = s0
    for kd, t0 in (("horse", t_hors), ("foot", t_foot), ("archer", t_foot + 14), ("cannon", t_can)):
        blks = sorted(S["army"][kd], key=lambda blk: sum(o.location.x for o in blk) / len(blk))
        for k, blk in enumerate(blks):
            f = t0 + int(k * 40 / max(1, len(blks)))
            vis(blk, [(f, f1)])
            pop(blk, f, 8)
            translate(blk, 12.0, 0.0, f, f1)
    fl = S["fleet_s15"]
    for k, t in enumerate(sorted(fl, key=lambda t: t.s)):
        f = t_fleet + k * 5
        vis([t.o], [(f, f1)])
        pop([t.o], f, 8)
    march(fl, t_fleet, f1, 40.0)
    story.update(s15_split=T(ae), s15_camp=T(t_camp), s15_horsemen=T(t_hors), s15_foot=T(t_foot), s15_cannon=T(t_can), s15_fleet=T(t_fleet))
    review["S15a"] = [f0 + 36, ae - 6]
    review["S15b"] = [ae + 14, f1 - 14]

    # ---- washes and hill tints, keyed together
    for k in ALL_W:
        pts = {}
        for f, a in wk[k]:
            pts[f] = a
        washes_key(W, k, list(pts.items()))
    hk_sorted = sorted(hk, key=lambda p: p[0])
    seen = {}
    for f, pred in hk_sorted:
        seen[f] = pred
    for f in sorted(seen):
        hills_key(W, f, seen[f])
    return review, story


# ------------------------------------------------------------------ main
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = None
    if "stills" in args:
        stills = args[args.index("stills") + 1]
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1920x1080").split("x"))
    samples = int(opts.get("samples", 16 if stills else 32))
    t0 = time.time()
    beats = timed_beats()
    print("BEATS", [(b["name"], b["f0"], b["f1"], b["a_end"], round(b["secs"], 2)) for b in beats])
    W = mw.build_map(w, h, samples)
    add_border_manas(W)
    _HILLS[:] = [r for r in W["hills"] if r["kind"] == "hill"]
    S = build_set(W)
    t_set = time.time() - t0
    for b in beats:
        print(b["name"], [(round(s, 2), round(e, 2)) for s, e in b["spans"]])
    holder = {}
    kit.keyframe_linear(lambda: holder.update(review=build_film(W, S, beats)))
    review, story = holder["review"]
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, beats[-1]["f1"]
    for b in beats:
        sc.timeline_markers.new(b["name"], frame=b["f0"])
    bpy.context.view_layer.update()
    print("BUILD seconds: set", round(t_set, 1), " + film", round(time.time() - t0 - t_set, 1))
    os.makedirs(OUT, exist_ok=True)
    timing = {"fps": FPS, "lead": LEAD, "story_seconds": story,
              "split_frames": {b["name"]: b["a_end"] for b in beats},
              "review_frames": review,
              "notes": {"S06b": "pending still: no approved Flow reference yet (built from the shot-list description)"},
              "clips": [dict(clip=b["name"], beat=b["name"], first=b["f0"], last=b["f1"], wav=b["wav"],
                             seconds=round(b["secs"], 2), placeholder=False) for b in beats]}
    with open(os.path.join(OUT, "timing_map.json"), "w") as fh:
        json.dump(timing, fh, indent=1)

    if stills:
        if stills == "review":
            frames = [f for k in sorted(review) for f in review[k]]
        else:
            frames = [int(v) for v in stills.split(",")]
        sc.render.image_settings.file_format = "PNG"
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, f"map_f{f:04d}.png")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s", flush=True)
        return
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "map_film.blend"), compress=True)
    print("map film built:", beats[-1]["f1"], "frames,", len(bpy.data.objects), "objects")


main()
