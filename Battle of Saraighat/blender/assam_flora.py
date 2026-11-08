"""Assam vegetation library for the Battle of Saraighat diorama (Blender 5.x, EEVEE).

Same look as the Colachel kit: flat-shaded, faceted, matte, built with colachel_kit.MB and the kit palette.
Everything is made at DIORAMA SCALE (see narrows_world.py): the river is about 1000 m wide at the narrows and the
plants are exaggerated about 2.5x so they still read from a camera hundreds of metres up. Sizes are in metres:

    broadleaf tree     24 m tall, crown about 18 m   (blobs of faceted ico spheres, darker below, lighter on top)
    areca palm         24 m tall, thin straight trunk, small crown of arching fronds
    bamboo clump       24 m culms, 8-10 stalks, tufted leaf plumes
    banana plant        9 m, fat pale stem, big light-green leaves
    riverbank grass     4 m tufts of blades (green or dry gold)
    far tree            low-poly blobs (20 faces) for the distant forest

Builders return a Blender object with its origin on the ground at (0, 0, 0), like the kit's make_palm.

  build_library(coll)            -> Library with lists .tree .areca .bamboo .banana .grass .grass_dry .bush .far
  Baker                          -> bakes thousands of placements into a few merged chunk meshes (fast to render)
  scatter_instances(...)         -> the same placements as linked-data object instances (for small counts)

Both ways use the library meshes, so every plant is the same part wherever it is placed.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:                                            # pasted into a console
    HERE = r"C:\Users\sdevdarsshan\Desktop\Dev\Devv\BattleField\Battle of Saraighat\blender"
KIT_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "Battle of Colachel", "blender"))
for _p in (KIT_DIR, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import colachel_kit as kit                                   # noqa: E402
from colachel_kit import MB, S, T, Rz                        # noqa: E402

FLORA_COLORS = {
    # broadleaf canopy: a few greens so a forest is never one flat colour
    "leaf_a":        (0.17, 0.29, 0.11),
    "leaf_b":        (0.24, 0.36, 0.14),
    "leaf_c":        (0.13, 0.23, 0.10),
    "leaf_d":        (0.31, 0.41, 0.16),
    "bark":          (0.34, 0.27, 0.19),
    # bamboo
    "bamboo":        (0.60, 0.66, 0.27),
    "bamboo_dk":     (0.45, 0.55, 0.21),
    "bamboo_leaf":   (0.33, 0.56, 0.18),
    "bamboo_leaf2":  (0.27, 0.47, 0.15),
    # areca palm
    "areca_trunk":   (0.66, 0.60, 0.44),
    "areca_crown":   (0.38, 0.58, 0.22),
    # banana
    "banana_leaf":   (0.40, 0.64, 0.20),
    "banana_leaf2":  (0.31, 0.53, 0.17),
    "banana_stem":   (0.62, 0.70, 0.34),
    "banana_fruit":  (0.72, 0.55, 0.18),
    # grass
    "reed":          (0.46, 0.60, 0.22),
    "reed_dk":       (0.34, 0.50, 0.18),
    "reed_dry":      (0.72, 0.68, 0.38),
}


def register_palette():
    for k, v in FLORA_COLORS.items():
        kit.PALETTE.setdefault(k, v)
        kit.mat(k, kit.PALETTE[k])


register_palette()

CANOPIES = (("leaf_a", "leaf_b"), ("leaf_c", "leaf_a"), ("leaf_a", "leaf_d"), ("leaf_c", "leaf_b"),
            ("leaf_b", "leaf_d"), ("leaf_c", "leaf_d"))


# ================================================================== builders
def _blade(mb, base, out, length, width, bend, m, up=(0, 0, 1)):
    """A bent two-face leaf blade from `base` leaning along unit vector `out`."""
    base = Vector(base)
    out = Vector(out).normalized()
    up = Vector(up)
    side = out.cross(up)
    side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
    mid = base + out * (length * 0.5) + up * (length * 0.18)
    tip = mid + out * (length * 0.5) + up * (length * 0.08 - bend * length * 0.35)
    v = [mb.bm.verts.new(base - side * width * 0.5), mb.bm.verts.new(base + side * width * 0.5),
         mb.bm.verts.new(mid + side * width * 0.6), mb.bm.verts.new(mid - side * width * 0.6),
         mb.bm.verts.new(tip)]
    mb.face([v[0], v[1], v[2], v[3]], m)
    mb.face([v[3], v[2], v[4]], m)


def make_broadleaf(name, collection, seed=0, height=24.0, crown=1.0, blobs=3, detail=1, canopy=None):
    """Rounded broadleaf tree: a short trunk under 3-5 faceted blobs, darker low, lighter on top."""
    rng = random.Random(seed)
    mb = MB()
    pal = canopy or CANOPIES[seed % len(CANOPIES)]
    mb.seg((0, 0, -0.5), (0, 0, height * 0.62), height * 0.034, height * 0.022, "bark", sides=5)
    spec = []
    spec.append((Vector((0, 0, height * 0.74)), height * 0.30 * crown, pal[0]))
    for k in range(blobs - 1):
        a = rng.uniform(0, math.tau) if k == 0 else a + math.tau / max(1, blobs - 1) + rng.uniform(-0.5, 0.5)
        r = height * rng.uniform(0.19, 0.25) * crown
        off = Vector((math.cos(a), math.sin(a), 0)) * height * rng.uniform(0.15, 0.22) * crown
        z = height * rng.uniform(0.55, 0.72)
        spec.append((off + Vector((0, 0, z)), r, pal[0] if rng.random() < 0.6 else pal[1]))
    spec.append((Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * height * 0.05 + Vector((0, 0, height * 0.94)),
                 height * 0.17 * crown, pal[1]))
    for c, r, m in spec:
        mb.ico(T(c) @ S(1, 1, 0.82) @ Rz(rng.uniform(0, 3)), m, r=r, sub=detail, jitter=0.14, rng=rng)
    return mb.obj(name, collection)


def make_far_tree(name, collection, seed=0, height=24.0):
    """Distant tree: two 20-face blobs (flat icosahedra), enough to read as forest texture from far away."""
    rng = random.Random(seed)
    mb = MB()
    pal = (("leaf_b", "leaf_d"), ("leaf_a", "leaf_d"), ("leaf_a", "leaf_b"))[seed % 3]
    mb.ico(T(0, 0, height * 0.55) @ S(1, 1, 0.85) @ Rz(rng.uniform(0, 3)), pal[0], r=height * 0.36, sub=1,
           jitter=0.16, rng=rng)
    mb.ico(T(rng.uniform(-1, 1) * height * 0.1, rng.uniform(-1, 1) * height * 0.1, height * 0.88) @ S(1, 1, 0.8),
           pal[1], r=height * 0.22, sub=0, jitter=0.18, rng=rng)
    return mb.obj(name, collection)


def make_bamboo_clump(name, collection, seed=0, culms=9, height=24.0, radius=3.4):
    """A clump of tall segmented culms leaning slightly outward, each ending in feathery leaf plumes."""
    rng = random.Random(seed)
    mb = MB()
    for k in range(culms):
        a = rng.uniform(0, math.tau)
        r0 = radius * math.sqrt(rng.random())
        base = Vector((math.cos(a) * r0, math.sin(a) * r0, -0.3))
        lean = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.04, 0.16)
        H = height * rng.uniform(0.75, 1.1)
        rad = rng.uniform(0.55, 0.8)
        nseg = 5
        pts = [base + Vector((lean.x * (H * i / nseg) * (i / nseg), lean.y * (H * i / nseg) * (i / nseg), H * i / nseg))
               for i in range(nseg + 1)]
        for i in range(nseg):
            mb.seg(pts[i], pts[i + 1], rad * (1 - 0.35 * i / nseg), rad * (1 - 0.35 * (i + 1) / nseg),
                   "bamboo" if i % 2 == 0 else "bamboo_dk", sides=5, spin=rng.uniform(0, 1))
        # leaf plumes from the upper third
        for j in range(3):
            t = 0.62 + 0.17 * j
            pb = base + Vector((lean.x * H * t * t, lean.y * H * t * t, H * t))
            for b in range(4):
                az = rng.uniform(0, math.tau)
                out = Vector((math.cos(az), math.sin(az), rng.uniform(0.15, 0.55)))
                _blade(mb, pb, out, rng.uniform(3.4, 5.2), rng.uniform(0.7, 1.0), rng.uniform(0.1, 0.5),
                       "bamboo_leaf" if rng.random() < 0.55 else "bamboo_leaf2")
        pt = pts[-1]
        for b in range(5):
            az = rng.uniform(0, math.tau)
            _blade(mb, pt, Vector((math.cos(az), math.sin(az), rng.uniform(0.3, 0.9))), rng.uniform(3.0, 4.6), 0.8,
                   rng.uniform(0.1, 0.4), "bamboo_leaf")
    return mb.obj(name, collection)


def make_areca(name, collection, seed=0, height=24.0):
    """Thin, tall, straight areca palm: pale ringed trunk, green crownshaft, a small crown of arching fronds."""
    rng = random.Random(seed)
    mb = MB()
    az = rng.uniform(0, math.tau)
    lean = Vector((math.cos(az), math.sin(az), 0)) * rng.uniform(0.02, 0.1)

    def p(t):
        return Vector((lean.x * height * t * t, lean.y * height * t * t, height * t - 0.4))

    n = 5
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        mb.seg(p(t0), p(t1), 0.85 * (1 - 0.3 * t0), 0.85 * (1 - 0.3 * t1), "areca_trunk", sides=5,
               spin=rng.uniform(0, 1))
    top = p(1.0)
    mb.seg(top, top + Vector((0, 0, 2.6)), 0.85, 0.6, "areca_crown", sides=5)
    top = top + Vector((0, 0, 2.4))
    for k in range(3):
        a = rng.uniform(0, math.tau)
        mb.ico(T(top + Vector((0.5 * math.cos(a), 0.5 * math.sin(a), -0.5))), "banana_fruit", r=0.34, sub=0)
    nf = rng.randint(6, 8)
    for k in range(nf):
        a = k * math.tau / nf + rng.uniform(-0.25, 0.25)
        kit._frond(mb, top, a, math.radians(rng.uniform(15, 50)), rng.uniform(5.6, 7.4), rng.uniform(0.85, 1.1),
                   math.radians(rng.uniform(70, 110)), "areca_crown" if rng.random() < 0.65 else "frond", rng,
                   steps=5, fold=0.4)
    return mb.obj(name, collection)


def make_banana(name, collection, seed=0, height=9.0):
    """Banana plant: fat pale pseudostem under a spray of big light leaves and a hanging bunch."""
    rng = random.Random(seed)
    mb = MB()
    sh = height * 0.38
    mb.seg((0, 0, -0.3), (0, 0, sh), 0.95, 0.7, "banana_stem", sides=6)
    top = Vector((0, 0, sh))
    nf = rng.randint(7, 9)
    for k in range(nf):
        a = k * math.tau / nf + rng.uniform(-0.3, 0.3)
        kit._frond(mb, top, a, math.radians(rng.uniform(35, 78)), height * rng.uniform(0.62, 0.82),
                   height * rng.uniform(0.14, 0.2), math.radians(rng.uniform(45, 95)),
                   "banana_leaf" if rng.random() < 0.6 else "banana_leaf2", rng, steps=5, fold=0.2)
    mb.seg(top + Vector((0.9, 0, -0.2)), top + Vector((1.25, 0, -2.0)), 0.18, 0.12, "bark", sides=4)
    mb.ico(T(top + Vector((1.25, 0, -2.4))) @ S(0.8, 0.8, 1.5), "banana_fruit", r=0.8, sub=1)
    return mb.obj(name, collection)


def make_grass_tuft(name, collection, seed=0, height=4.0, blades=16, dry=False):
    """Tall riverbank grass: a fan of long thin blades leaning out and bending over."""
    rng = random.Random(seed)
    mb = MB()
    cols = ("reed_dry", "reed") if dry else ("reed", "reed_dk")
    for k in range(blades):
        a = rng.uniform(0, math.tau)
        r0 = rng.uniform(0, height * 0.18)
        base = Vector((math.cos(a) * r0, math.sin(a) * r0, -0.1))
        out = Vector((math.cos(a), math.sin(a), rng.uniform(1.4, 3.2)))
        _blade(mb, base, out, height * rng.uniform(0.6, 1.1), height * rng.uniform(0.07, 0.12), rng.uniform(0.2, 0.8),
               cols[0] if rng.random() < 0.65 else cols[1])
    return mb.obj(name, collection)


# ================================================================== library
class Library:
    """Hidden source meshes (kit.hide_source) for every plant kind, several variants each."""

    def __init__(self):
        self.tree, self.areca, self.bamboo, self.banana = [], [], [], []
        self.grass, self.grass_dry, self.bush, self.far = [], [], [], []

    def kinds(self):
        return {"tree": self.tree, "areca": self.areca, "bamboo": self.bamboo, "banana": self.banana,
                "grass": self.grass, "grass_dry": self.grass_dry, "bush": self.bush, "far": self.far}


def build_library(coll, seed=0, nvar=6):
    lib = Library()
    for i in range(nvar):
        lib.tree.append(make_broadleaf(f"LibTree{i}", coll, seed=seed + i, height=22 + 1.2 * i, blobs=3 + (i % 2),
                                       crown=0.95 + 0.05 * (i % 3)))
        lib.far.append(make_far_tree(f"LibFar{i}", coll, seed=seed + 40 + i, height=24 + 1.0 * i))
    for i in range(4):
        lib.areca.append(make_areca(f"LibAreca{i}", coll, seed=seed + 100 + i, height=21 + 1.5 * i))
        lib.bamboo.append(make_bamboo_clump(f"LibBamboo{i}", coll, seed=seed + 200 + i, culms=8 + i,
                                            height=22 + 1.5 * i))
        lib.banana.append(make_banana(f"LibBanana{i}", coll, seed=seed + 300 + i, height=8 + 0.8 * i))
        lib.grass.append(make_grass_tuft(f"LibGrass{i}", coll, seed=seed + 400 + i, height=3.6 + 0.5 * i))
        lib.grass_dry.append(make_grass_tuft(f"LibGrassDry{i}", coll, seed=seed + 500 + i, height=3.6 + 0.5 * i,
                                             dry=True))
        lib.bush.append(kit.make_bush(f"LibBush{i}", coll, seed=seed + 600 + i, size=4.5 + 1.0 * i))
    for lst in lib.kinds().values():
        for ob in lst:
            kit.hide_source(ob)
    return lib


# ================================================================ placement
def scatter_instances(coll, sources, points, prefix="Plant"):
    """points: iterable of (x, y, z, rot_z, scale). Object instances sharing the source mesh data."""
    out = []
    for i, (x, y, z, rot, sc) in enumerate(points):
        out.append(kit.instance(sources[i % len(sources)], f"{prefix}{i}", coll, (x, y, z), rot_z=rot, scale=sc))
    return out


def _template(ob):
    """(verts Nx3, tris Mx3, tri material slot names list per tri) of a source mesh."""
    me = ob.data
    me.calc_loop_triangles()
    nv, nt = len(me.vertices), len(me.loop_triangles)
    co = np.empty(nv * 3, np.float32)
    me.vertices.foreach_get("co", co)
    tr = np.empty(nt * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tr)
    mi = np.empty(nt, np.int32)
    me.loop_triangles.foreach_get("material_index", mi)
    names = [m.name for m in me.materials]
    return co.reshape(-1, 3), tr.reshape(-1, 3), [names[i] if i < len(names) else names[0] for i in mi]


class Baker:
    """Collect placements, then bake them into merged chunk meshes (one object per chunk). The merged
    mesh is exactly the library mesh repeated, so it renders far faster than thousands of objects."""

    def __init__(self, chunk=300.0):
        self.chunk = chunk
        self.items = {}                 # chunk key -> {id(src): (src, [x, y, z, rot, scale])}
        self.count = 0

    def add(self, src, x, y, z, rot, scale):
        key = (int(math.floor(x / self.chunk)), int(math.floor(y / self.chunk)))
        d = self.items.setdefault(key, {})
        d.setdefault(id(src), (src, []))[1].append((x, y, z, rot, scale))
        self.count += 1

    def bake(self, coll, prefix="Forest"):
        cache = {}
        mat_names = []
        out = []
        for key in sorted(self.items):
            vs, fs, ms = [], [], []
            base = 0
            for src, plist in self.items[key].values():
                if id(src) not in cache:
                    cache[id(src)] = _template(src)
                v, tr, names = cache[id(src)]
                for nm in names:
                    if nm not in mat_names:
                        mat_names.append(nm)
                midx = np.array([mat_names.index(nm) for nm in names], np.int32)
                P = np.array(plist, np.float32)                     # (m, 5)
                m = len(P)
                c, s = np.cos(P[:, 3])[:, None], np.sin(P[:, 3])[:, None]
                sc = P[:, 4][:, None]
                X = (v[None, :, 0] * c - v[None, :, 1] * s) * sc + P[:, 0:1]
                Y = (v[None, :, 0] * s + v[None, :, 1] * c) * sc + P[:, 1:2]
                Z = v[None, :, 2] * sc + P[:, 2:3]
                vs.append(np.stack([X, Y, Z], axis=2).reshape(-1, 3))
                fs.append((tr[None, :, :] + (np.arange(m) * len(v))[:, None, None] + base).reshape(-1, 3))
                ms.append(np.tile(midx, m))
                base += m * len(v)
            if not vs:
                continue
            V, F, M = np.concatenate(vs), np.concatenate(fs), np.concatenate(ms)
            me = bpy.data.meshes.new(f"{prefix}_{key[0]}_{key[1]}")
            me.vertices.add(len(V))
            me.vertices.foreach_set("co", V.astype(np.float32).ravel())
            me.loops.add(len(F) * 3)
            me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
            me.polygons.add(len(F))
            me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 3).astype(np.int32))
            me.polygons.foreach_set("material_index", M.astype(np.int32))
            me.polygons.foreach_set("use_smooth", np.zeros(len(F), bool))
            me.update()
            out.append((me, key))
        # every chunk carries the same material slot list, so indices stay valid
        objs = []
        for me, key in out:
            for nm in mat_names:
                me.materials.append(kit.mat(nm))
            ob = bpy.data.objects.new(me.name, me)
            coll.objects.link(ob)
            objs.append(ob)
        return objs
