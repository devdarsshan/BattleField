"""Saraighat v2: the parchment-map beats S03, S04, S06, S07, S09, S15 as one timeline (v2 shot grammar).

Same parchment, washes and story events as v1 (map_film.py), but filmed like the competitor's map: a tilted camera close to
clear 3D miniatures (troop blocks of many small figures, boats, the palace, a fort, elephants, a closed palanquin, a closed
chronicle book), slow camera moves, cuts on the sentence breaks, tilt-shift depth of field. No text anywhere.

Headless (always through bl.sh):
  bash bl.sh -b -P v2_map_film.py                                   build, save v2_map.blend, write renders/timing_v2_map.json
  bash bl.sh -b -P v2_map_film.py -- stills 120,400 [res=960x540] [samples=16]   stills only -> renders/stills/map_fNNNN.jpg
  bash bl.sh -b -P v2_map_film.py -- stills shots                    one key still per shot (the frame in the middle of the shot)
"""
import json
import math
import os
import random
import re
import sys
import time
import wave
import zlib
from bisect import bisect_right

import numpy as np

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat v2\blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy                                       # noqa: E402
from mathutils import Matrix, Vector             # noqa: E402

import map_world as mw                           # noqa: E402
import assam_geo as geo                          # noqa: E402
import saraighat_kit as sk                       # noqa: E402
import saraighat_look as look                    # noqa: E402
import crowd                                     # noqa: E402

kit = sk.kit
kit.PALETTE["flag_green"] = (0.15, 0.45, 0.21)        # brighter Mughal banners (the kit's dark green reads black from above)
MB, T, S, Rx, Ry, Rz = sk.MB, sk.T, sk.S, sk.Rx, sk.Ry, sk.Rz

FPS = 24
LEAD, TAIL, MIN_CLIP = 0.8, 0.6, 240
BEATS = ["S03", "S04", "S06", "S07", "S09", "S15"]
AUDIO = os.path.normpath(os.path.join(HERE, "..", "audio"))
OUT = os.path.join(HERE, "renders")
# natural, rich colours (the narrows review rejected lime greens and cyan water): olive hills, grey-teal river, brick red
mw.PAL.update({"sg_river_a": (0.30, 0.52, 0.62), "sg_river_b": (0.36, 0.58, 0.67), "sg_river_c": (0.25, 0.46, 0.57),
               "sg_meadow": (0.52, 0.58, 0.32), "sg_mound": (0.44, 0.52, 0.27)})
mw.HILL_GREEN[:] = [(0.42, 0.54, 0.26), (0.36, 0.48, 0.22), (0.47, 0.59, 0.29)]
mw.TREE_GREEN[:] = [(0.26, 0.40, 0.17), (0.29, 0.44, 0.19), (0.23, 0.36, 0.15)]
mw.HILL_RED[:] = [(0.66, 0.30, 0.22), (0.58, 0.25, 0.19), (0.72, 0.36, 0.26)]
mw.TREE_RED[:] = [(0.48, 0.18, 0.12), (0.54, 0.22, 0.14), (0.42, 0.15, 0.10)]
mw.WASH_FILES.update({"red_east": "v2_wash_red_east.png", "red_ceded": "v2_wash_red_ceded.png",
                      "green_ceded": "v2_wash_green_ceded.png", "green_west": "v2_wash_green_west.png"})
FIG = 3.6                                         # a person is about 7.6 m tall on the map (1 m = 1 km)


# ------------------------------------------------------------------ audio timing (v1 method)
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
    out, f0 = [], 1
    for name in BEATS:
        wav = os.path.join(AUDIO, f"{name}.wav")
        secs = wav_seconds(wav)
        n = max(MIN_CLIP, math.ceil((LEAD + secs + TAIL) * FPS))
        sents = re.split(r"(?<=[.!?])\s+", LINES[name].strip())
        ps, s0, s1 = analyse(wav)
        k = len(sents) - 1
        if len(ps) >= k:
            cuts = sorted(sorted(ps, key=lambda p: p[0] - p[1])[:k])
            starts = [s0] + [c[1] for c in cuts]
            ends = [c[0] for c in cuts] + [s1]
        else:
            tot = sum(len(s) for s in sents)
            acc, starts, ends = 0.0, [], []
            for s in sents:
                starts.append(s0 + (s1 - s0) * acc / tot)
                acc += len(s)
                ends.append(s0 + (s1 - s0) * acc / tot)
        out.append(dict(name=name, f0=f0, f1=f0 + n - 1, n=n, wav=wav, secs=secs, sents=sents, spans=list(zip(starts, ends))))
        f0 += n
    return out


def FR(b, t):
    return b["f0"] + int(round((LEAD + t) * FPS))


def EV(b, i, frag=None, end=False):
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
    for o in objs:
        s = Vector(o.scale)
        o.scale = s
        o.keyframe_insert("scale", frame=1)
        if f - 1 > 1:
            o.keyframe_insert("scale", frame=f - 1)
        o.scale = s * 0.04
        o.keyframe_insert("scale", frame=f)
        o.scale = s
        o.keyframe_insert("scale", frame=f + n)


def smooth(u):
    return u * u * (3 - 2 * u)


def move(objs, d0, d1, f0, f1, bob=0.0, step=6, ease=False, period=14):
    """Slide every object from base+d0 to base+d1 between f0 and f1 (linear unless ease), hopping a little (bob metres).
    The static pose afterwards is base + d1 for a glide-in (d1 = 0) or base for a drift (d0 = 0)."""
    n = max(2, int(round((f1 - f0) / step)) + 1)
    for o in objs:
        bx, by, bz = o.location
        ph = random.Random(zlib.crc32(o.name.encode()) & 0xFFFF).uniform(0, 6.28)
        for k in range(n):
            u = k / (n - 1)
            f = f0 + int(round((f1 - f0) * u))
            uu = smooth(u) if ease else u
            hop = bob * abs(math.sin(ph + math.tau * (f - f0) / period)) if bob else 0.0
            o.location = (bx + d0[0] + (d1[0] - d0[0]) * uu, by + d0[1] + (d1[1] - d0[1]) * uu, bz + hop)
            o.keyframe_insert("location", frame=f)
        o.location = (bx, by, bz)


class Track:
    """A polyline along the river at a lateral offset (km, + north of the centre line), measured from its west end."""

    def __init__(self, i0, i1, offset):
        if callable(offset):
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
    """An object that rides a Track: arc position s, lateral offset lat, optionally flipped (travelling west)."""

    def __init__(self, obj, track, s, lat=0.0, flip=False, off=(0.0, 0.0), scale=1.0, climb=False, hop=0.0):
        self.o, self.tr, self.s, self.lat, self.flip, self.off, self.scale = obj, track, s, lat, flip, off, scale
        self.climb, self.z0, self.hop = climb, obj.location.z, hop
        self.ph = random.Random(zlib.crc32(obj.name.encode()) & 0xFFFF).uniform(0, 6.28)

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

    def put(self, s, frame=None, hop_t=None):
        x, y, rz = self.pose(s)
        self.o.location.x, self.o.location.y = x, y
        z = self.z0 + (ground_z(x, y) if self.climb else 0.0)
        if hop_t is not None and self.hop:
            z += self.hop * abs(math.sin(self.ph + hop_t))
        self.o.location.z = z
        self.o.rotation_euler[2] = rz
        if frame is not None:
            self.o.keyframe_insert("location", frame=frame)
            self.o.keyframe_insert("rotation_euler", frame=frame)


def march(toks, f0, f1, ds, step=6, ease=False, period=14):
    """Move every Tok along its track by ds km between f0 and f1 (hopping a little if it has a hop height)."""
    n = max(2, int(round((f1 - f0) / step)) + 1)
    for k in range(n):
        u = k / (n - 1)
        f = f0 + int(round((f1 - f0) * u))
        uu = smooth(u) if ease else u
        for t in toks:
            t.put(t.s + ds * uu, f, hop_t=math.tau * (f - f0) / period)
    for t in toks:
        t.put(t.s)


# ------------------------------------------------------------------ camera
class Shots:
    def __init__(self):
        self.list = []

    def add(self, name, f0, f1, A, B, lens=45.0, fstop=0.35, beat=None):
        """A and B: (tx, ty, tz, azimuth_deg, elevation_deg, distance). Azimuth is the direction the camera looks
        (0 = east, 90 = north); elevation the downward angle. The camera moves from A to B, eased gently."""
        sc = bpy.context.scene
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.sensor_fit = "HORIZONTAL"
        cd.sensor_width = 36.0
        cd.clip_start, cd.clip_end = 3.0, 8000.0
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop * float(os.environ.get('DOFX', '0.12'))
        cam = bpy.data.objects.new(name, cd)
        sc.collection.objects.link(cam)
        cam.rotation_mode = "QUATERNION"
        frames = list(range(f0, f1, 4)) + [f1]
        for f in frames:
            u = (f - f0) / max(1, f1 - f0)
            u = 0.5 * u + 0.5 * smooth(u)
            v = [a + (b - a) * u for a, b in zip(A, B)]
            pos, tgt = cam_pose(*v)
            cam.location = pos
            cam.rotation_quaternion = (tgt - pos).to_track_quat("-Z", "Y")
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_quaternion", frame=f)
            cd.dof.focus_distance = v[5]
            cd.dof.keyframe_insert("focus_distance", frame=f)
        mk = sc.timeline_markers.new(name, frame=f0)
        mk.camera = cam
        self.list.append(dict(name=name, f0=f0, f1=f1, beat=beat, cam=cam))
        return cam


def cam_pose(tx, ty, tz, az, el, dist):
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), -math.sin(e)))
    tgt = Vector((tx, ty, tz))
    return tgt - d * dist, tgt


# ------------------------------------------------------------------ miniature library
class Lib:
    def __init__(self, W):
        self.W = W
        self.coll = kit.new_collection("SGMapV2Lib")
        self.L = {}

    def reg(self, key, ob):
        kit.hide_source(ob)
        self.L[key] = ob
        return ob

    def reg_tree(self, key, root):
        for o in [root] + list(root.children_recursive):
            o.hide_render = True
            o.hide_viewport = True
        root.location = (0, 0, -500)
        self.L[key] = root
        return root


def clone_tree(src, name, coll, loc, rot_z=0.0, scale=1.0):
    """A copy of a multi-part library object (children share meshes). Returns (root, {src_part: clone_part})."""
    mp = {}

    def rec(o, parent):
        n = bpy.data.objects.new(f"{name}_{o.name}", o.data)
        n.rotation_mode = o.rotation_mode
        n.parent = parent
        n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        n.location = o.location.copy()
        n.rotation_euler = o.rotation_euler.copy()
        n.scale = o.scale.copy()
        coll.objects.link(n)
        n.hide_render = False
        n.hide_viewport = False
        mp[o] = n
        for c in o.children:
            rec(c, n)
        return n
    root = rec(src, None)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)
    root.scale = (scale, scale, scale) if not hasattr(scale, "__len__") else scale
    return root, mp


def join_meshes(parts, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    return ob


def make_static_elephant(name, coll, howdah=False):
    root, parts = kit.make_elephant(name, coll, howdah=howdah, mahout=True)
    meshes = [o for o in root.children_recursive if o.type == "MESH"]
    bpy.context.view_layer.update()
    for o in meshes:                                   # bake the hierarchy into world space, then join
        mw_ = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw_
    bpy.data.objects.remove(root, do_unlink=True)
    ob = join_meshes(meshes, name)
    ob.data.transform(ob.matrix_world)                 # the joined mesh keeps the active part's offset: bake it so instances sit on the ground
    ob.matrix_world = Matrix.Identity(4)
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob


def make_archer(name, coll, kind="mughal", seed=0):
    f = sk.make_figure(name + "_f", coll, kind, seed=seed, armed=False)
    mb = MB(bevel=0.0)
    pts = [(0.42 + 0.14 * math.sin(a) * 0.0 - 0.1 * math.cos(a * 1.2), 0.3 + 0.55 * math.sin(a), 1.15 + 0.42 * math.cos(a) * 1.0)
           for a in (-1.5, -0.75, 0, 0.75, 1.5)]
    pts = [(0.50 - 0.16 * abs(math.sin(a)) * 0 + 0.06 * (1 - math.cos(a)), 0.3 + 0.0, 1.10 + 0.62 * math.sin(a)) for a in
           (-1.4, -0.7, 0, 0.7, 1.4)]
    for p0, p1 in zip(pts, pts[1:]):
        mb.seg(p0, p1, 0.035, 0.032, "bamboo_dk", sides=4)
    mb.seg(pts[0], pts[-1], 0.01, 0.01, "mughal_white", sides=3)
    b = mb.obj(name + "_b", coll)
    return join_meshes([f, b], name)


def make_palanquin_small(name, coll):
    """A closed curtained palanquin on two poles (real scale, 1.3 m x 1.9 m cabin, poles 4.6 m), heading +Y. Nobody inside."""
    mb = MB(bevel=0.0)
    for sx in (-1, 1):
        mb.seg((sx * 0.62, -2.3, 1.05), (sx * 0.62, 2.3, 1.05), 0.05, 0.05, "wood_pal_dk", sides=5)
    mb.box(T(0, 0, 1.18) @ S(1.3, 2.0, 0.14), "wood_pal")
    mb.box(T(0, 0, 1.95) @ S(1.22, 1.9, 1.45), "flag_red")
    for sx in (-1, 1):
        mb.box(T(sx * 0.62, 0, 1.95) @ S(0.06, 1.7, 1.2), "gold")
    for sy in (-1, 1):
        mb.box(T(0, sy * 0.96, 1.95) @ S(1.0, 0.05, 1.25), "gold")
    mb.box(T(0, 0, 2.78) @ S(1.5, 2.2, 0.16), "wood_pal_dk")
    mb.box(T(0, 0, 2.95) @ S(1.2, 1.8, 0.2), "gold")
    mb.ico(T(0, 0, 3.1), "gold", r=0.2, sub=1)
    return mb.obj(name, coll)


def make_book_v2(name, coll):
    """A closed blank chronicle book (no writing): deep blue cover with a gold frame and plain diamond, cream page edge,
    gold clasp strap, standing on a small cream plinth so it reads on any wash. Real-ish scale 4 m x 3 m."""
    kit.PALETTE.setdefault("book_blue", (0.10, 0.18, 0.46))
    kit.PALETTE.setdefault("book_blue_dk", (0.06, 0.11, 0.30))
    mb = MB(bevel=0.0)
    mb.box(T(0, 0, 0.15) @ S(5.2, 4.2, 0.3), "mughal_white")
    mb.box(T(0, 0, 0.42) @ S(4.8, 3.8, 0.24), "pale_gold_dk")
    z = 0.54
    mb.box(T(0, 0, z + 0.11) @ S(4.0, 3.0, 0.22), "book_blue_dk")
    mb.box(T(0.08, 0, z + 0.4) @ S(3.84, 2.84, 0.36), "mughal_white")
    mb.box(T(0, 0, z + 0.72) @ S(4.0, 3.0, 0.26), "book_blue")
    mb.box(T(-1.92, 0, z + 0.4) @ S(0.22, 3.0, 0.9), "book_blue_dk")
    zt = z + 0.86
    for sy in (-1, 1):
        mb.box(T(0, sy * 1.25, zt) @ S(3.3, 0.1, 0.05), "gold")
    for sx in (-1, 1):
        mb.box(T(sx * 1.6, 0, zt) @ S(0.1, 2.5, 0.05), "gold")
    mb.box(T(0, 0, zt + 0.02) @ Rz(math.pi / 4) @ S(0.85, 0.85, 0.05), "gold")
    mb.box(T(1.2, 0, z + 0.45) @ S(0.5, 3.04, 0.5), "gold")
    return mb.obj(name, coll)


def make_chest(name, coll):
    mb = MB(bevel=0.0)
    mb.box(T(0, 0, 0.3) @ S(1.0, 0.7, 0.6), "wood_pal")
    mb.box(T(0, 0, 0.66) @ S(1.04, 0.74, 0.14), "wood_pal_dk")
    mb.box(T(0, 0, 0.72) @ S(0.2, 0.76, 0.1), "gold")
    for sx in (-0.38, 0.38):
        mb.box(T(sx, 0, 0.32) @ S(0.08, 0.76, 0.62), "gold")
    return mb.obj(name, coll)


def build_lib(W):
    lib = Lib(W)
    c = lib.coll
    lib.reg("ahom", sk.make_figure("LAhom", c, "ahom", seed=1))
    lib.reg("ahom2", sk.make_figure("LAhom2", c, "ahom", seed=2))
    lib.reg("mughal", sk.make_figure("LMughal", c, "mughal", seed=1))
    lib.reg("mughal2", sk.make_figure("LMughal2", c, "mughal", seed=2))
    lib.reg("horse_g", sk.make_mounted("LHorseG", c, "mughal", coat="horse_brown", seed=1))
    lib.reg("cannon", kit.make_cannon("LCannon", c))
    ele = make_static_elephant("LElephant", c)
    kit.recolor(ele, None, strip=("carpet_red", "capa_green", "red", "brass", "gold"))
    xb = MB(bevel=0.0)                                                   # fitted saddle cloth, gold border, small howdah
    xb.box(T(0, -0.1, 3.58) @ S(1.9, 2.5, 0.1), "flag_red")
    for sx in (-1, 1):
        xb.box(T(sx * 1.0, -0.1, 3.0) @ Ry(sx * 0.32) @ S(0.1, 2.5, 1.3), "flag_red")
        xb.box(T(sx * 1.09, -0.1, 2.38) @ Ry(sx * 0.32) @ S(0.12, 2.56, 0.1), "gold")
        xb.box(T(sx * 0.95, -0.1, 3.64) @ S(0.1, 2.56, 0.07), "gold")
    for sy in (-1, 1):
        xb.box(T(0, -0.1 + sy * 1.27, 3.64) @ S(1.9, 0.1, 0.07), "gold")
    xb.box(T(0, -0.3, 3.8) @ S(1.1, 1.2, 0.2), "gold")
    for sx in (-1, 1):
        for sy in (-1, 1):
            xb.box(T(sx * 0.5, -0.3 + sy * 0.55, 4.25) @ S(0.08, 0.08, 0.9), "gold")
    xb.box(T(0, -0.3, 4.74) @ S(1.3, 1.4, 0.1), "flag_red")
    xe = xb.obj("LEleExtra", c)
    ele = join_meshes([ele, xe], "LElephant")
    lib.reg("elephant", ele)
    lib.reg("pal", make_palanquin_small("LPal", c))
    lib.reg("chest", make_chest("LChest", c))
    for i in range(4):
        kd = sk.make_figure(f"LKid{i}", c, "ahom", seed=10 + i, armed=False)
        kit.recolor(kd, {"ahom_red": "ahom_white"})                     # plain white clothes
        lib.reg(f"kid{i}", kd)
    return lib


def inst(W, lib, key, name, x, y, heading, scale=FIG, z=0.3):
    """Place a library figure; its local +Y faces `heading` degrees (0 = east, 90 = north)."""
    return kit.instance(lib.L[key], name, W["coll"], (x, y, z), rot_z=math.radians(heading - 90.0), scale=scale)


def block(W, lib, key, name, centre, rows, cols, gap, heading, scale=FIG, seed=1, jitter=0.35, z=0.3, keys=None):
    """A dense block of figures: `rows` along the heading, `cols` across. gap = (along, across) in metres."""
    rng = random.Random(seed)
    h = math.radians(heading)
    fx, fy = math.cos(h), math.sin(h)
    sx_, sy_ = -fy, fx
    out = []
    for r in range(rows):
        for c in range(cols):
            u = (c - (cols - 1) / 2) * gap[1]
            v = (r - (rows - 1) / 2) * gap[0]
            x = centre[0] + sx_ * u + fx * v + rng.uniform(-jitter, jitter)
            y = centre[1] + sy_ * u + fy * v + rng.uniform(-jitter, jitter)
            k = key if not keys else keys[(r + c) % len(keys)]
            out.append(inst(W, lib, k, f"{name}_{r}_{c}", x, y, heading + rng.uniform(-5, 5), scale, z=z))
    return out


# ------------------------------------------------------------------ props of the map
def make_palace_compound(W, lib, at, heading=0.0, scale=1.6, name="Palace"):
    """The Garhgaon palace (kit hall) with red banners round it and a few white-and-red Ahom guards. Returns all objects."""
    out = []
    hall = sk.make_ahom_palace(name + "_hall", W["coll"])
    hall.location = (at[0], at[1], 0.2)
    hall.rotation_euler[2] = math.radians(heading)
    hall.scale = (scale, scale, scale)
    out.append(hall)
    c, s = math.cos(math.radians(heading)), math.sin(math.radians(heading))
    for k, (px, py) in enumerate(((-17, -14), (17, -14), (-17, 14), (17, 14))):
        pole = sk.make_banner_pole(f"{name}_ban{k}", W["coll"], "flag_red", h=7.0, w=1.6, bh=3.2)
        pole.location = (at[0] + (c * px - s * py) * scale / 1.6 * 1.0, at[1] + (s * px + c * py) * scale / 1.6, 0.2)
        pole.rotation_euler[2] = math.radians(heading)
        pole.scale = (scale * 0.9, scale * 0.9, scale * 0.9)
        out.append(pole)
    for k in range(7):                                  # guards along the front of the hall
        px, py = -13.5 + k * 4.5, 13.0
        x, y = at[0] + (c * px - s * py) * scale / 1.6, at[1] + (s * px + c * py) * scale / 1.6
        out.append(inst(W, lib, "ahom" if k % 2 else "ahom2", f"{name}_g{k}", x, y, heading + 90.0, FIG * 0.9))
    return out


def make_fort_tok(W, flag, at, scale=1.9, name="Fort", rot=0.0):
    f = sk.make_hill_fort(name, W["coll"], w=16.0, d=12.0, flag=flag, seed=4)
    f.location = (at[0], at[1], 0.2)
    f.rotation_euler[2] = math.radians(rot)
    f.scale = (scale, scale, scale)
    return f


def clear(W, x, y, r, hill_pad=0.95, river_pad=1.0):
    """True if a circle of radius r at (x, y) is clear of hills, trees' hills and the river (and inside the paper)."""
    if not (mw.SX0 + 6 + r < x < mw.SX1 - 6 - r and mw.SY0 + 6 + r < y < mw.SY1 - 6 - r):
        return False
    for rec in W["hills"]:
        if rec["kind"] == "hill" and math.hypot(x - rec["x"], y - rec["y"]) < rec["r"] * hill_pad + r:
            return False
    d, i, _ = geo.river_nearest(x, y)
    return d > geo.river_width(i) / 2 * river_pad + r


def pack(W, region, n, r, seed, taken=None, stride=6.0, sep=1.7):
    """Up to n centres inside region (x0, x1, y0, y1), each clear of hills and the river, spaced sep*r apart."""
    rng = random.Random(seed)
    pts = [(x, y) for x in np.arange(region[0], region[1] + 0.1, stride) for y in np.arange(region[2], region[3] + 0.1, stride)]
    rng.shuffle(pts)
    out = list(taken or [])
    new = []
    for x, y in pts:
        if len(new) >= n:
            break
        if clear(W, x, y, r) and all(math.hypot(x - a, y - b) >= sep * r for a, b in out):
            out.append((x, y))
            new.append((x, y))
    return new


def free_spot(W, x, y, r, step=4.0, limit=90.0):
    k = 0
    while True:
        a, rr = k * 2.4, step * math.sqrt(k)
        cx, cy = x + math.cos(a) * rr, y + math.sin(a) * rr
        if clear(W, cx, cy, r):
            return cx, cy
        k += 1
        if rr > limit:
            return x, y


def lachit_hill(W, lib, near, scale=1.25):
    """The commander's shelter on top of the hill nearest `near` on the south bank: shelter, Lachit lying on his mat, a red banner,
    two Ahom attendants. Returns (objects, (x, y, z_top))."""
    best, bd = None, 1e9
    for rec in W["hills"]:
        if rec["kind"] != "hill":
            continue
        d, i, side = geo.river_nearest(rec["x"], rec["y"])
        if side != -1:
            continue
        dd = math.hypot(rec["x"] - near[0], rec["y"] - near[1])
        if dd < bd:
            best, bd = rec, dd
    o = best["ob"]
    top = o.location.z + o.scale.z * 0.93
    x, y = best["x"], best["y"]
    out = []
    mbp = MB(bevel=0.0)
    mbp.cone(T(0, 0, -0.5), "soil", segments=14, r1=12.5, r2=10.5, depth=1.6)
    mbp.cone(T(0, 0, 0.32), "dry_grass", segments=14, r1=10.6, r2=10.4, depth=0.1)
    pad = mbp.obj("LachitPad", W["coll"])
    pad.location = (x, y, top)
    out.append(pad)
    sh = sk.make_thatch_shelter("LachitShelter", W["coll"], w=4.2, d=3.6, h=2.5, seed=1, mat_floor=False, pot=True)
    sh.location = (x, y + 5.0, top + 0.3)
    k_ = 1.9
    sh.scale = (k_, k_, k_)
    out.append(sh)
    lach = sk.make_lachit("LachitSick", W["coll"], sick=True, pose="lie", hero=True, face="sick")
    k2 = 3.4
    lach.location = (x + 0.5, y - 3.2, top + 0.4)
    lach.rotation_euler[2] = math.radians(-90.0)
    lach.scale = (k2, k2, k2)
    out += [lach] + list(lach.children)
    att = sk.make_ahom_soldier("LachitAtt", W["coll"], pose="kneel_tend", armed=False, seed=7, hero=True)
    att.location = (x - 9.0, y - 3.6, top + 0.4)
    att.rotation_euler[2] = math.radians(-90.0)
    att.scale = (3.2, 3.2, 3.2)
    out.append(att)
    ban = sk.make_banner_pole("LachitBanner", W["coll"], "flag_red", h=7.0, w=1.5, bh=3.0)
    ban.location = (x + 8.5, y + 0.5, top + 0.4)
    ban.scale = (1.7, 1.7, 1.7)
    out.append(ban)
    att2 = sk.make_ahom_soldier("LachitAtt1", W["coll"], pose="stand", armed=False, seed=8, hero=True)
    att2.location = (x + 8.0, y - 5.5, top + 0.4)
    att2.rotation_euler[2] = math.radians(160.0)
    att2.scale = (3.2, 3.2, 3.2)
    out.append(att2)
    return out, (x, y, top)


CAMP_AT = (40.0, 186.0)


def camp_v2(W, lib):
    """The small separate camp at Dhubri: six plain tents round a fire on a meadow patch, a few sacks and pots, no figures at all
    (Guru Tegh Bahadur is never shown). Returns the objects; the last one is the fire (it flickers)."""
    import bmesh
    at = CAMP_AT
    rng = random.Random(8)
    out = []
    bm = bmesh.new()
    vs = []
    for k in range(16):
        a = k * math.tau / 16
        rr = 27 + 4 * math.sin(a * 3 + 1) + rng.uniform(-1.5, 1.5)
        vs.append(bm.verts.new((at[0] + math.cos(a) * rr, at[1] + math.sin(a) * rr * 0.9, 0.22)))
    bm.faces.new(vs)
    me = bpy.data.meshes.new("CampMeadow")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(kit.mat("sg_meadow"))
    ob = bpy.data.objects.new("CampMeadow", me)
    W["coll"].objects.link(ob)
    ob.visible_shadow = False
    out.append(ob)
    src = kit.make_ridge_tent("CampTentSrc", lib.coll, w=2.6, length=3.6, h=2.2)
    kit.hide_source(src)
    tent_scale = 2.4
    for k in range(6):
        a = k * math.tau / 6 + 0.35
        r = 17.0
        t = kit.instance(src, f"CampTent{k}", W["coll"], (at[0] + math.cos(a) * r, at[1] + math.sin(a) * r * 0.9, 0.25),
                         rot_z=a + math.pi / 2 + math.pi, scale=(tent_scale,) * 3)
        out.append(t)
    sack = kit.make_sack("CampSackSrc", lib.coll)
    kit.hide_source(sack)
    for k, (dx, dy, rz) in enumerate(((5, 4, 0.4), (6.5, 2.2, 1.2), (-5, 5, 2.4), (-6, -3, 0.2))):
        out.append(kit.instance(sack, f"CampSack{k}", W["coll"], (at[0] + dx, at[1] + dy, 0.25), rot_z=rz, scale=3.0))
    mbf = MB()
    mbf.cone(T(0, 0, 0.7), "wood_pal_dk", segments=7, r1=3.8, r2=3.2, depth=1.4)
    mbf.cone(T(0, 0, 2.6), "torch_flame", segments=5, r1=2.2, r2=0.0, depth=4.2)
    fire = mbf.obj("CampFire", W["coll"])
    fire.location = (at[0], at[1], 0.25)
    out.append(fire)
    return out


# ------------------------------------------------------------------ the set
def cblock(W, kind, centre, rows, cols, spacing, heading_deg, seed, action="idle", name="Crowd", banners=0.05, z=0.3):
    """A crowd.formation block at miniature scale (one object). heading_deg: 0 = east, 90 = north."""
    return crowd.formation(W["coll"], kind, rows, cols, spacing, origin=(centre[0], centre[1], z),
                           heading=math.radians(heading_deg - 90.0), jitter=0.4, seed=seed, action=action, name=name,
                           scale=FIG * 1.15, banners=banners)


def river_fleet(W, tr, kind, n, x_front, cols, spacing, ds, f0, f1, seed, sc, hold=0.0):
    """A crowd.fleet of rowing boats on the river, front boats at map x = x_front, rowing east by ds metres between f0 and f1.
    Returns the anchor empties (one per boat; the boat is their child), scaled to the map."""
    s0 = tr.s_at_x(x_front)
    x, y, ux, uy = tr.at(s0)
    hd = math.atan2(uy, ux) - math.pi / 2
    path = [tr.at(s0 + ds * k / 6)[:2] for k in range(7)]
    boats = crowd.fleet(W["coll"], kind, n=n, origin=(x, y, 0.0), heading=hd, spacing=spacing, cols=cols, jitter=0.2, seed=seed,
                        f0=f0, f1=f1, path=path, ground_z=1.9 / sc, period=40)
    anchors = [b.parent for b in boats]
    for a in anchors:
        a.scale = (sc, sc, sc)
    return anchors


def track_pts(tr, s0, s1, step=10.0):
    n = max(2, int(abs(s1 - s0) / step) + 1)
    return [tr.at(s0 + (s1 - s0) * k / (n - 1))[:2] for k in range(n)]


def march_block(form, pts, f0, f1, ground=None, dust=False):
    crowd.move_formation(form, [(p[0], p[1], 0.3) for p in pts], f0, f1, ground=(lambda x, y: ground(x, y) + 0.3) if ground else None,
                         stride=1.5 * FIG, dust=dust)


def build_set(W, lib):
    gx = geo.river_index_at_x
    S_ = {}
    tr_river = Track(gx(8), gx(520), 0.0)
    S_["tr_river"] = tr_river
    ix, iy = geo.site("Itakhuli")

    # ---------------- S03: Lachit's hill and the Mughal fleet
    S_["lachit"], S_["lachit_at"] = lachit_hill(W, lib, (ix + 6, iy - 22))

    # ---------------- S04: green horsemen blocks in the west, the column, the palace
    host = []
    cs = pack(W, (12, 118, 152, 216), 10, 19, 1, sep=1.5)
    cs += pack(W, (6, 104, 52, 116), 6, 19, 2, taken=cs, sep=1.5)
    S_["host_centres"] = cs
    for k, c in enumerate(cs):
        host.append(cblock(W, "mughal_cav", c, 3, 6, (5.4, 11.5), 0, seed=k, action="trot", name=f"Host{k}"))
    S_["host"] = host
    print("host blocks:", len(host))
    S_["palace"] = make_palace_compound(W, lib, geo.site("Garhgaon"), heading=174.0, scale=1.7)
    tr_n = Track(gx(8), gx(520), -33.0)
    S_["tr_n"] = tr_n
    s_head = tr_n.s_at_x(384)
    s_c = s_head - 67.0
    x_, y_, ux_, uy_ = tr_n.at(s_c)
    col = cblock(W, "mughal", (x_, y_), 26, 3, (4.6, 5.2), math.degrees(math.atan2(uy_, ux_)), 3, action="march", name="Col04", banners=0.06)
    S_["col04_c"] = s_c
    S_["col04"] = col
    S_["col04_head_s"] = s_head

    # ---------------- S06: Ahom blocks round the palace, the chronicle book
    pal_at = geo.site("Garhgaon")
    ahom_blk = []
    for k, (dx, dy) in enumerate(((-62, 8), (-52, -34), (-98, 24), (30, -50))):
        c = free_spot(W, pal_at[0] + dx, pal_at[1] + dy, 24)
        ahom_blk.append(cblock(W, "ahom", c, 3, 5, (4.6, 5.0), 90.0 + 30 * (k % 2), 20 + k, action="idle", name=f"Ahom{k}", banners=0.14))
    S_["ahom_blocks"] = ahom_blk
    bk_at = free_spot(W, pal_at[0] - 28, pal_at[1] - 26, 14)
    bk = make_book_v2("ChronV2", W["coll"])
    bk.location = (bk_at[0], bk_at[1], 0.2)
    bk.rotation_euler[2] = math.radians(14)
    bk.scale = (4.2, 4.2, 4.2)
    S_["book"] = [bk]
    S_["book_at"] = bk_at

    # ---------------- S07: green fort and troops in the west, Mir Jumla's column and boats
    fx, fy = free_spot(W, 52.0, 196.0, 26)
    S_["mughal_fort"] = [make_fort_tok(W, "green", (fx, fy), 2.0, "MughalFort")] + \
        block(W, lib, "mughal", "FortTroops", (fx + 34, fy - 6), 3, 6, (4.4, 3.8), 0, seed=40) + \
        block(W, lib, "mughal2", "FortTroops2", (fx - 38, fy - 8), 3, 5, (4.4, 3.8), 0, seed=41)
    tr_b = Track(gx(8), gx(520), lambda i: -(geo.river_width(i) / 2 + 9.0))
    S_["tr_b"] = tr_b
    s_h = tr_b.s_at_x(62)
    s_c7 = s_h - 55.0
    x_, y_, ux_, uy_ = tr_b.at(s_c7)
    col07 = [cblock(W, "mughal", (x_, y_), 22, 2, (4.8, 5.0), math.degrees(math.atan2(uy_, ux_)), 5, action="march", name="Col07", banners=0.08)]
    S_["col07_c"] = s_c7
    # Mir Jumla: a mounted commander with a green banner at the head of the column
    mj = inst(W, lib, "horse_g", "MirJumla", 0, 0, 0, FIG * 1.15)
    tmj = Tok(mj, tr_b, s_h + 9.0, 0.0, climb=True, hop=0.3)
    tmj.put(tmj.s)
    ban = sk.make_banner_pole("MJBanner", W["coll"], "flag_green", h=8.0, w=1.8, bh=3.6)
    ban.scale = (1.5, 1.5, 1.5)
    tban = Tok(ban, tr_b, s_h + 9.0, 5.0, climb=True)
    tban.put(tban.s)
    S_["col07"] = col07
    S_["col07_tok"] = [tmj, tban]

    # ---------------- S09: palanquin, hostages, caravan, the Guwahati fort (red then green)
    mw.add_road(W)
    S_["road"] = W["groups"]["road"]
    tr_road = Track(gx(8), gx(520), 34.0)
    S_["tr_road"] = tr_road
    s_p = tr_road.s_at_x(400)
    pal = inst(W, lib, "pal", "Palanquin", 0, 0, 0, FIG)
    pal_toks = [Tok(pal, tr_road, s_p, 0.0, flip=True, hop=0.15)]
    for k, (u, v) in enumerate(((0.78, 2.3), (-0.78, 2.3), (0.78, -2.3), (-0.78, -2.3))):
        o = inst(W, lib, "ahom" if k % 2 else "ahom2", f"Bearer{k}", 0, 0, 0, FIG)
        pal_toks.append(Tok(o, tr_road, s_p, 0.0, flip=True, off=(u, v), scale=FIG, hop=0.4))
    hos = []
    for k, v in enumerate((3.4, 1.2, -1.0, -3.2)):                      # the four hostages walk in a file beside the palanquin
        o = inst(W, lib, f"kid{k}", f"Hostage{k}", 0, 0, 0, FIG * 0.8)
        hos.append(Tok(o, tr_road, s_p, 0.0, flip=True, off=(2.1, v), scale=FIG, hop=0.3))
    pal_toks += hos
    S_["hostages"] = hos
    for t in pal_toks:
        t.put(t.s)
    S_["pal"] = pal_toks
    tr_s = Track(gx(8), gx(520), -34.0)
    S_["tr_s"] = tr_s
    car = []
    for k, x in enumerate((366, 404, 442, 480)):
        s = tr_s.s_at_x(x)
        if k % 2 == 0:
            o = inst(W, lib, "elephant", f"Ele{k}", 0, 0, 0, FIG)
            t = Tok(o, tr_s, s, 0.0, flip=True, hop=0.35)
            t.put(t.s)
            car.append(t)
            for j, dv in enumerate((-0.9, -0.1)):                  # gold and silver chests on its back, behind the driver
                ch = inst(W, lib, "chest", f"EleChest{k}{j}", 0, 0, 0, FIG * 0.8, z=0.3 + 2.75 * FIG)
                tc = Tok(ch, tr_s, s, 0.0, flip=True, off=(0.0, dv), scale=FIG, hop=0.35)
                tc.put(tc.s)
                car.append(tc)
        else:
            ch = inst(W, lib, "chest", f"Cart{k}", 0, 0, 0, FIG, z=0.3 + 2.6)
            tc = Tok(ch, tr_s, s, 0.0, flip=True, off=(0.0, 0.0), scale=FIG, hop=0.5)
            tc.put(tc.s)
            car.append(tc)
            for j, u in enumerate((-0.95, 0.95)):
                o = inst(W, lib, "ahom" if j else "ahom2", f"Carrier{k}{j}", 0, 0, 0, FIG)
                car.append(Tok(o, tr_s, s, 0.0, flip=True, off=(u, 0.0), scale=FIG, hop=0.5))
                car[-1].put(car[-1].s)
    S_["caravan"] = car
    gw = geo.site("Guwahati")
    gfx, gfy = free_spot(W, gw[0] - 6, gw[1] + 38, 22)
    S_["fort_red"] = [make_fort_tok(W, "red", (gfx, gfy), 1.9, "FortRed")]
    S_["fort_green"] = [make_fort_tok(W, "green", (gfx, gfy), 1.9, "FortGreen")]
    for k, (dx, dy) in enumerate(((-9, -2), (-3, -4), (4, -3), (10, -1), (-7, 4), (0, 5), (8, 5))):
        S_["fort_red"].append(inst(W, lib, "ahom" if k % 2 else "ahom2", f"FortAhom{k}", gfx + dx, gfy + dy, 270.0 + (k * 37) % 40, FIG * 0.85, z=0.45))
        S_["fort_green"].append(inst(W, lib, "mughal" if k % 2 else "mughal2", f"FortMug{k}", gfx + dx, gfy + dy, 270.0 + (k * 37) % 40, FIG * 0.85, z=0.45))
    S_["fort_at"] = (gfx, gfy)

    # ---------------- S15: the Dhubri camp, then the army and its fleet
    S_["camp"] = camp_v2(W, lib)
    S_["camp_at"] = CAMP_AT
    army = {"horse": [], "rajput": [], "foot": [], "archer": [], "cannon": []}
    n = 0
    spots = []
    lanes = ((30.0, ["horse", "rajput"]), (66.0, ["foot", "archer"]), (102.0, ["foot", "cannon", "archer"]))
    for side in (-1, +1):
        for li, (lat, kinds) in enumerate(lanes):
            for k in range(8):
                spots.append((side, lat, 246 + k * 30 + li * 12, kinds[(k + (side > 0)) % len(kinds)]))
    for side, lat, x, kind in spots:
        if True:
            if True:
                pt, ang, i = mw.river_pt_at_x(x, side * lat)
                if not clear(W, pt[0], pt[1], 13):
                    continue
                nm = f"Army{n}"
                n += 1
                rlat = side * lat
                if kind == "horse":
                    army["horse"].append(cblock(W, "mughal_cav", pt, 2, 4, (5.4, 11.0), ang, n, action="trot", name=nm))
                    army["horse"][-1]["rx"], army["horse"][-1]["rlat"] = x, rlat
                elif kind == "rajput":
                    army["rajput"].append(cblock(W, "rajput_cav", pt, 2, 4, (5.4, 11.0), ang, n, action="trot", name=nm))
                    army["rajput"][-1]["rx"], army["rajput"][-1]["rlat"] = x, rlat
                elif kind == "foot":
                    army["foot"].append(cblock(W, "mughal", pt, 3, 5, (4.6, 5.0), ang, n, action="march", name=nm, banners=0.08))
                    army["foot"][-1]["rx"], army["foot"][-1]["rlat"] = x, rlat
                elif kind == "archer":
                    army["archer"].append(cblock(W, "mughal", pt, 3, 5, (4.6, 5.0), ang, n, action="march", name=nm, banners=0.0))
                    army["archer"][-1]["rx"], army["archer"][-1]["rlat"] = x, rlat
                else:
                    cb = []
                    for j in range(2):
                        u = (j - 0.5) * 12.0
                        hh = math.radians(ang)
                        cx_, cy_ = pt[0] - math.sin(hh) * u, pt[1] + math.cos(hh) * u
                        cb.append(inst(W, lib, "cannon", f"{nm}_c{j}", cx_, cy_, ang, FIG * 1.0))
                        for q in (-1, 1):
                            cb.append(inst(W, lib, "mughal", f"{nm}_g{j}{q}", cx_ - math.sin(hh) * q * 3.6 - math.cos(hh) * 3.0,
                                           cy_ + math.cos(hh) * q * 3.6 - math.sin(hh) * 3.0, ang, FIG))
                    army["cannon"].append(cb)
    S_["army"] = army
    print("army blocks:", {k: len(v) for k, v in army.items()})
    return S_


def add_border_manas(W):
    m = mw.image_material("sg_border_manas", os.path.join(mw.TEX, "assam_border_manas.png"), alpha=True, rough=1.0)
    ob = mw.flat_quad("Border_manas", W["coll"], mw.SX0 - mw.PAD, mw.SX1 + mw.PAD, mw.SY0 - mw.PAD, mw.SY1 + mw.PAD, mw.Z_WASH + 0.02, m)
    ob.visible_shadow = False
    ob.color = (1, 1, 1, 0.0)
    W["washes"]["border_manas"] = ob


# ------------------------------------------------------------------ the film
def washes_key(W, name, pts):
    ob = W["washes"][name]
    ob.hide_render = False
    for f, a in sorted(pts):
        ob.color = (1, 1, 1, a)
        ob.keyframe_insert("color", frame=f)


def row_boats(pairs, f0, f1, ds, shown=None):
    """Boats (Tok, oars): march along the river and row."""
    toks = [t for t, _ in pairs]
    march(toks, f0, f1, ds, step=8)
    for t, oars in pairs:
        kit.animate_oars(oars, f0, f1, period=34, phase=random.Random(zlib.crc32(t.o.name.encode()) & 255).randint(0, 20))


def whole(objs):
    """Every object including children."""
    out = []
    for o in objs:
        out.append(o)
        out += list(o.children_recursive)
    return out


def tok_objs(toks):
    return [t.o for t in toks]


def boat_all(pairs):
    out = []
    for t, oars in pairs:
        out += [t.o] + list(t.o.children_recursive)
    return out


def build_film(W, S_, beats, shots):
    B = {b["name"]: b for b in beats}
    ALL_W = ("red_east", "red_ceded", "green_ceded", "green_west", "border", "border_manas")
    wk = {k: [] for k in ALL_W}
    hk = []

    def east_red(x, y):                      # hills and trees keep their natural colours in every beat: only the paper is tinted
        return 0.0

    def east_red_manas(x, y):
        return 0.0

    def zero(x, y):
        return 0.0

    for b in beats:
        for k in ALL_W:
            wk[k].append((b["f0"], 0.0))
        hk.append((b["f0"], zero))
    story, review = {}, {}

    # visibility registry: every object is hidden until a beat shows it; spans are merged per object, keyed at the end
    spans = {}
    pops = {}

    def show(objs, f0, f1, popf=None, popn=8, stagger=0):
        seen_, flat = set(), []
        if isinstance(objs, bpy.types.Object):
            objs = [objs]
        objs = [getattr(o, "o", o) for o in objs]
        for o in objs:
            for q in [o] + list(o.children_recursive):
                if q.name not in seen_:
                    seen_.add(q.name)
                    flat.append(q)
        tops = {o.name: k for k, o in enumerate(objs)}
        for o in flat:
            top = o
            while top.parent is not None and top.parent.name in seen_:
                top = top.parent
            k = tops.get(top.name, 0)
            f = (popf if popf else f0) + (k * stagger if stagger else 0)
            spans.setdefault(o.name, [o, []])[1].append((f, f1))
            if popf and o is top:
                pops[o.name] = (o, f, popn)

    def T_(frame):
        return round((frame - 1) / FPS, 2)

    # ================================================================= S03
    b = B["S03"]
    f0, f1 = b["f0"], b["f1"]
    t_s2, t_s3 = EV(b, 2), EV(b, 3)
    lx, ly, lz = S_["lachit_at"]
    t_s1 = EV(b, 1)
    shots.add("S03_a", f0, t_s1 - 1, (110, 140, 0, 6, 40, 430), (150, 138, 0, 5, 40, 360), 45, 0.12, "S03")
    shots.add("S03_a2", t_s1, t_s2 - 1, (236, 140, 0, 186, 36, 250), (200, 138, 0, 184, 34, 190), 45, 0.2, "S03")
    A_b = (lx - 3, ly - 2, lz + 1.2, 84, 28, 56)
    B_b = (lx + 1, ly - 3.5, lz + 1.2, 78, 30, 38)
    if os.environ.get("CAMTEST"):
        A_b = B_b = tuple(float(v) for v in os.environ["CAMTEST"].split(","))
        A_b = (lx + A_b[0], ly + A_b[1], lz + A_b[2]) + A_b[3:]
        B_b = A_b
    shots.add("S03_b", t_s2, t_s3 - 1, A_b, B_b, 45, 0.4, "S03")
    shots.add("S03_c", t_s3, f1, (128, 136, 0, 188, 40, 250), (100, 136, 0, 188, 42, 215), 45, 0.2, "S03")
    show(S_["lachit"], f0, f1, popf=None)
    fl = river_fleet(W, S_["tr_river"], "mughal", 8, 150, 2, (11.0, 26.0), 62.0, f0, f1, 3, 0.72)
    show(fl, f0, f1, popf=t_s3 - 24, stagger=3)
    story.update(s03_lachit=T_(t_s2), s03_fleet=T_(t_s3))

    # ================================================================= S04
    b = B["S04"]
    f0, f1 = b["f0"], b["f1"]
    t_h0 = EV(b, 0, "eighteen thousand")
    t_s1, t_s2 = EV(b, 1), EV(b, 2)
    host = S_["host"]
    shots.add("S04_a", f0, t_s1 - 1, (74, 192, 0, -25, 32, 120), (88, 195, 0, -8, 28, 100), 45, 0.3, "S04")
    col = S_["col04"]
    head_s = S_["col04_head_s"]
    tr = S_["tr_n"]
    ds = 88.0
    hx0, hy0, _, _ = tr.at(head_s - 26)
    hx1, hy1, _, _ = tr.at(head_s - 26 + ds)
    shots.add("S04_b", t_s1, t_s2 - 1, (hx0 + 18, hy0 + 2, 0, 78, 28, 84), (hx1 + 52, hy1 + 4, 0, 62, 29, 100), 45, 0.4, "S04")
    pa = geo.site("Garhgaon")
    shots.add("S04_c", t_s2, f1, (84, 188, 0, -40, 30, 190), (104, 192, 0, -50, 36, 250), 45, 0.2, "S04")
    n = len(host)
    for k, blk in enumerate(host):
        f = t_h0 - 10 + int(k * 80 / max(1, n))
        cx_, cy_ = blk.location.x, blk.location.y
        show([blk], f0, f1, popf=f, popn=1)
        march_block(blk, [(cx_ - 46.0, cy_), (cx_, cy_)], f, f + 54)
    show([col], f0, f1)
    s_c = S_["col04_c"]
    march_block(col, track_pts(S_["tr_n"], s_c, s_c + ds), t_s1, t_s2 - 1)
    show(S_["palace"], t_s1 - 4, t_s2 - 1)
    story.update(s04_horsemen=T_(t_h0), s04_column=T_(t_s1), s04_count=T_(t_s2))

    # ================================================================= S06
    b = B["S06"]
    f0, f1 = b["f0"], b["f1"]
    t2, t3, t4 = EV(b, 2), EV(b, 3), EV(b, 4)
    pa = geo.site("Garhgaon")
    bx, by = S_["book_at"]
    shots.add("S06_a", f0, t2 - 1, (250, 150, 0, 8, 42, 560), (300, 152, 0, 10, 42, 500), 45, 0.1, "S06")
    shots.add("S06_b", t2, t3 - 1, (200, 138, 0, 192, 38, 330), (165, 137, 0, 190, 34, 270), 45, 0.15, "S06")
    shots.add("S06_c", t3, t4 - 1, (400, 130, 0, 16, 36, 190), (pa[0] - 36, pa[1] - 8, 0, 28, 30, 100), 45, 0.2, "S06")
    shots.add("S06_d", t4, f1, (bx + 6, by + 6, 3, 52, 30, 96), (bx + 10, by + 10, 3, 46, 34, 74), 45, 0.4, "S06")
    for k in ("red_east", "red_ceded"):
        wk[k] += [(t3 - 14, 0.0), (t3 + 36, 0.50), (f1, 0.50)]
    hk += [(t3 - 14, zero), (t3 + 36, east_red), (f1, east_red)]
    show(S_["palace"], f0, f1, popf=t3 + 12, popn=12)
    for blk in S_["ahom_blocks"]:
        show(blk, f0, f1, popf=t3 + 26, popn=6, stagger=0)
    show(S_["book"], f0, f1, popf=t4, popn=14)
    ab = river_fleet(W, S_["tr_river"], "ahom", 4, 396, 2, (12.0, 20.0), 40.0, t3 + 20, f1, 4, 2.1)
    show(ab, f0, f1, popf=t3 + 20, stagger=4)
    story.update(s06_red=T_(t3), s06_book=T_(t4))

    # ================================================================= S07
    b = B["S07"]
    f0, f1 = b["f0"], b["f1"]
    t1, t2 = EV(b, 1), EV(b, 2)
    t_g = EV(b, 1, "Mughal land is green")
    t_r = EV(b, 1, "Ahom land is red")
    mf = S_["mughal_fort"]
    shots.add("S07_a", f0, t1 - 1, (60, 190, 0, -35, 30, 140), (62, 190, 0, -15, 34, 120), 45, 0.3, "S07")
    shots.add("S07_b", t1, t2 - 1, (140, 150, 0, 70, 52, 260), (118, 160, 0, 40, 46, 230), 45, 0.15, "S07")
    col = S_["col07"]
    xh, yh, _, _ = S_["tr_b"].at(S_["tr_b"].s_at_x(62) + 9)
    shots.add("S07_c", t2, f1, (xh + 4, yh + 2, 0, 38, 34, 92), (xh + 50, yh + 4, 0, 30, 34, 100), 45, 0.4, "S07")
    wk["green_west"] += [(t_g - 6, 0.0), (t_g + 30, 0.34), (f1, 0.34)]
    for k in ("red_east", "red_ceded"):
        wk[k] += [(t_r - 6, 0.0), (t_r + 30, 0.50), (f1, 0.50)]
    wk["border_manas"] += [(t_r + 18, 0.0), (t_r + 48, 0.7), (f1, 0.7)]
    hk += [(t_r - 6, zero), (t_r + 30, east_red_manas), (f1, east_red_manas)]
    show(mf, f0, f1)
    show(col, f0, f1)
    s_c7 = S_["col07_c"]
    march_block(col[0], track_pts(S_["tr_b"], s_c7, s_c7 + 52.0, 6.0), t2 - 6, f1, ground=ground_z)
    mjt = S_["col07_tok"]
    show(tok_objs(mjt), f0, f1)
    march(mjt, t2 - 6, f1, 52.0, step=6, period=12)
    fl = river_fleet(W, S_["tr_river"], "mughal", 6, 112, 1, (0.0, 26.0), 58.0, t2 - 6, f1, 5, 0.72)
    show(fl, t2 - 6, f1)
    story.update(s07_green=T_(t_g), s07_red=T_(t_r), s07_column=T_(t2))

    # ================================================================= S09
    b = B["S09"]
    f0, f1 = b["f0"], b["f1"]
    t_pal2, t_hos, t_gold, t_guw = EV(b, 1), EV(b, 2), EV(b, 3), EV(b, 4)
    pal = S_["pal"]
    hos = S_["hostages"]
    tr = S_["tr_road"]
    s0 = pal[0].s
    d_pal = 46.0
    f_end_pal = t_hos - 1
    f_walk = t_gold + 10
    d_all = -d_pal * 1.1 * (f_walk - f0) / float(f_end_pal + 20 - f0)

    def pal_xy(frame):
        x, y, _, _ = tr.at(s0 + d_all * (frame - f0) / float(f_walk - f0))
        return x, y
    p0, p1 = pal_xy(f0), pal_xy(t_hos - 1)
    shots.add("S09_a", f0, t_hos - 1, (p0[0] - 4, p0[1] + 2, 4, 14, 26, 50), (p1[0] - 4, p1[1] + 2, 4, 20, 27, 46), 45, 0.4, "S09")
    q0, q1 = pal_xy(t_hos), pal_xy(t_gold - 1)
    shots.add("S09_b", t_hos, t_gold - 1, (q0[0] - 10, q0[1] - 4, 4, 28, 24, 50), (q1[0] - 10, q1[1] - 4, 4, 34, 24, 46), 45, 0.4, "S09")
    car = S_["caravan"]
    e0 = car[0]
    c_a = t_gold - 20
    d_car = -58.0

    def car_xy(frame):
        x, y, _, _ = e0.tr.at(e0.s + d_car * (frame - c_a) / (f1 - c_a))
        return x, y
    ca, cb_ = car_xy(t_gold), car_xy(t_guw - 1)
    shots.add("S09_c", t_gold, t_guw - 1, (ca[0] + 8, ca[1] + 2, 5, 98, 24, 70), (cb_[0] + 6, cb_[1] + 2, 5, 104, 25, 62), 45, 0.4, "S09")
    fx, fy = S_["fort_at"]
    shots.add("S09_d", t_guw, f1, (fx, fy, 5, 80, 34, 120), (fx + 6, fy - 6, 5, 66, 38, 82), 45, 0.4, "S09")
    for k in ("red_ceded", "red_east"):
        wk[k] += [(t_pal2 - 20, 0.0), (t_pal2 + 10, 0.46), (f1, 0.30)] if k == "red_east" else [(t_pal2 - 20, 0.0), (t_pal2 + 10, 0.46), (t_guw - 6, 0.46), (t_guw + 40, 0.0), (f1, 0.0)]
    wk["green_west"] += [(t_pal2 - 20, 0.0), (t_pal2 + 10, 0.3), (f1, 0.3)]
    wk["green_ceded"] += [(t_guw - 6, 0.0), (t_guw + 40, 0.32), (f1, 0.32)]
    hk += [(t_pal2 - 20, zero), (t_pal2 + 10, east_red_manas), (f1, east_red_manas)]
    show(S_["road"], f0, f1)
    show(tok_objs(pal[:5]), f0, f_walk)
    show(tok_objs(hos), t_hos - 6, f_walk, popf=t_hos - 6, popn=8)
    march(pal, f0, f_walk, d_all, step=6, period=14)
    show(tok_objs(car), t_gold - 20, f1)
    march(car, t_gold - 20, f1, d_car, step=6, period=16)
    show(S_["fort_red"], f0, t_guw - 1, popf=None)
    show(S_["fort_green"], t_guw + 8, f1, popf=t_guw + 8, popn=10)
    # the red fort is shown from the start of S09d only (it is the subject of the last shot)
    story.update(s09_hostages=T_(t_hos), s09_gold=T_(t_gold), s09_guwahati=T_(t_guw))

    # ================================================================= S15
    b = B["S15"]
    f0, f1 = b["f0"], b["f1"]
    t_s1, t_s2 = EV(b, 1), EV(b, 2)
    t_hors = EV(b, 2, "Besides the horsemen")
    t_foot = EV(b, 2, "foot soldiers")
    t_can = EV(b, 2, "cannon")
    t_fleet = EV(b, 2, "a fleet")
    cx, cy = S_["camp_at"]
    def ctr(blk):
        if not isinstance(blk, (list, tuple)):
            return (blk.location.x, blk.location.y)
        return (sum(o.location.x for o in blk) / len(blk), sum(o.location.y for o in blk) / len(blk))

    army = S_["army"]
    DRIFT = 40.0
    paths = {}
    for kd in ("horse", "rajput", "foot", "archer"):
        for blk in army[kd]:
            rx, rl = blk["rx"], blk["rlat"]
            paths[blk.name] = [mw.river_pt_at_x(rx + DRIFT * k / 5.0, rl)[0] for k in range(6)]

    def blk_at(blk, frame):
        u = max(0.0, min(1.0, (frame - f0) / float(f1 - f0))) * 5.0
        k = min(4, int(u))
        a_, b_ = paths[blk.name][k], paths[blk.name][k + 1]
        return (a_[0] + (b_[0] - a_[0]) * (u - k), a_[1] + (b_[1] - a_[1]) * (u - k))

    shots.add("S15_a", f0, t_s1 - 1, (cx + 4, cy - 2, 2, 8, 27, 84), (cx + 8, cy - 1, 2, 16, 30, 66), 45, 0.4, "S15")
    shots.add("S15_b", t_s1, t_hors - 1, (cx - 4, cy, 2, 120, 30, 78), (cx - 2, cy + 2, 2, 90, 38, 118), 45, 0.3, "S15")
    HB = ([b_ for b_ in army["horse"] if b_["rlat"] > 0] or army["horse"])[0]
    hb = blk_at(HB, (t_hors + t_can) // 2)
    hb0, hb1 = blk_at(HB, t_hors), blk_at(HB, t_can)
    fb = blk_at(army["foot"][0], t_foot)
    CB = ([c_ for c_ in army["cannon"] if c_[0].location.y > 140] or army["cannon"])[0]
    cb = ctr(CB)
    side = lambda p: (-90.0 if p[1] > 140 else 90.0)
    print("S15 targets", hb, fb, cb)
    shots.add("S15_c", t_hors, t_can - 1, (hb0[0] - 8, hb0[1], 2, side(hb) + 20, 30, 68), (hb1[0] + 8, hb1[1], 2, side(hb) + 20, 30, 66), 45, 0.4, "S15")
    shots.add("S15_d", t_can, f1, (cb[0] - 6, cb[1], 2, side(cb) + 35, 27, 52), (cb[0] + 8, cb[1] - 4, 0, side(cb) + 12, 42, 130), 45, 0.3, "S15")
    show(S_["camp"], f0, f1)
    # the army is on the move all through the beat; each branch appears with its words
    for kd in ("horse", "rajput", "foot", "archer", "cannon"):
        for blk in army[kd]:
            if kd == "cannon":
                show(blk, f0, f1)
                pass                                   # the guns stand in position (a drift would run them into the hills)
            else:
                show([blk], f0, f1)
                march_block(blk, paths[blk.name], f0, f1)
    fl = river_fleet(W, S_["tr_river"], "mughal", 7, 406, 1, (0.0, 24.0), 70.0, f0, f1, 6, 0.72)
    show(fl, f0, f1)
    fire = S_["camp"][-1]
    s0_ = Vector(fire.scale)
    for f in range(f0 + 10, f1, 6):
        r = random.Random(f)
        fire.scale = (s0_.x * r.uniform(0.9, 1.1), s0_.y * r.uniform(0.9, 1.1), s0_.z * r.uniform(0.8, 1.25))
        fire.keyframe_insert("scale", frame=f)
    fire.scale = s0_
    story.update(s15_camp=T_(f0), s15_horsemen=T_(t_hors), s15_foot=T_(t_foot), s15_cannon=T_(t_can), s15_fleet=T_(t_fleet))

    for o, sp in spans.values():
        vis([o], sp)
    for o, f, n in pops.values():
        pop([o], f, n)
    # washes and hill tints
    for k in ALL_W:
        pts = {}
        for f, a in wk[k]:
            pts[f] = a
        washes_key(W, k, list(pts.items()))
    seen = {}
    for f, pred in sorted(hk, key=lambda p: p[0]):
        seen[f] = pred
    for f in sorted(seen):
        mw.tint_hills(W, seen[f], frame=f)
    return story


# ------------------------------------------------------------------ main
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    stills = args[args.index("stills") + 1] if "stills" in args else None
    w, h = (int(v) for v in opts.get("res", "960x540" if stills else "1920x1080").split("x"))
    samples = int(opts.get("samples", 16 if stills else 32))
    t0 = time.time()
    beats = timed_beats()
    print("BEATS", [(b["name"], b["f0"], b["f1"], round(b["secs"], 2)) for b in beats])
    W = mw.build_map(w, h, samples)
    mw.set_sun(ambient=0.5, color=(1.0, 0.96, 0.90))
    rng_t = random.Random(11)
    for rec in W["hills"]:
        if rec["kind"] == "tree" and rng_t.random() < 0.4:
            rec["ob"].hide_render = True
    add_border_manas(W)
    _HILLS[:] = [r for r in W["hills"] if r["kind"] == "hill"]
    lib = build_lib(W)
    S_ = build_set(W, lib)
    t_set = time.time() - t0
    for b in beats:
        print(b["name"], [(round(s, 2), round(e, 2)) for s, e in b["spans"]])
    shots = Shots()
    holder = {}
    kit.keyframe_linear(lambda: holder.update(story=build_film(W, S_, beats, shots)))
    story = holder["story"]
    sc = bpy.context.scene
    old = bpy.data.objects.get("MapCam")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    sc.camera = shots.list[0]["cam"]
    sc.frame_start, sc.frame_end = 1, beats[-1]["f1"]
    look.apply(sc, "map")
    bpy.context.view_layer.update()
    print("BUILD seconds: set", round(t_set, 1), " + film", round(time.time() - t0 - t_set, 1))
    os.makedirs(OUT, exist_ok=True)
    timing = {"fps": FPS, "lead": LEAD, "story_seconds": story,
              "shots": [dict(name=s["name"], beat=s["beat"], first=s["f0"], last=s["f1"]) for s in shots.list],
              "clips": [dict(clip=b["name"], beat=b["name"], first=b["f0"], last=b["f1"], wav=b["wav"],
                             seconds=round(b["secs"], 2), placeholder=False) for b in beats]}
    with open(os.path.join(OUT, "timing_v2_map.json"), "w") as fh:
        json.dump(timing, fh, indent=1)

    if stills:
        if stills.startswith("shots"):
            want = stills.split(":", 1)[1].split("+") if ":" in stills else None
            frames = [(s["f0"] + s["f1"]) // 2 for s in shots.list if not want or s["name"] in want]
            frames = [(s["f0"] + int(0.55 * (s["f1"] - s["f0"]))) for s in shots.list if not want or s["name"] in want]
        else:
            frames = [int(v) for v in stills.split(",")]
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 90
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, "stills", f"map_f{f:04d}.jpg")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print("RENDER frame", f, round(time.time() - t1, 1), "s", flush=True)
        return
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "v2_map.blend"), compress=True)
    print("v2 map film built:", beats[-1]["f1"], "frames,", len(bpy.data.objects), "objects")


main()
