"""Kit lineup (v2): every named character and faction figure side by side at G-shot size, one crowd block at H-shot
size, action strips, boats. Stills only (960x540, 16 samples) in renders/stills/kit_<shot>.jpg.

Run (always through bl.sh, from this folder):
  bash bl.sh -b -P kit_lineup.py -- cast factions riders        # chosen shots
  bash bl.sh -b -P kit_lineup.py                                # all shots
Env:  KIT_DEV=1   test the working copies (saraighat_kit_dev.py / saraighat_look_dev.py / crowd_dev.py)
      LINEUP_RES=960x540  LINEUP_SAMPLES=16
Then `python kit_compare.py` (plain python, PIL) builds renders/compare/kit_lineup_*.jpg next to refs/cast and the
competitor close frames.
"""
import importlib
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DEV = os.environ.get("KIT_DEV") == "1"

sk = importlib.import_module("saraighat_kit_dev" if DEV else "saraighat_kit")
look = importlib.import_module("saraighat_look_dev" if DEV else "saraighat_look")
import colachel_kit as kit          # noqa: E402  (saraighat_kit puts the Colachel kit on sys.path)
import colachel_world as cw         # noqa: E402

T, S, Rz = kit.T, kit.S, kit.Rz
OUT = os.path.join(HERE, "renders", "stills")
os.makedirs(OUT, exist_ok=True)
RES = [int(v) for v in os.environ.get("LINEUP_RES", "960x540").split("x")]
SAMPLES = int(os.environ.get("LINEUP_SAMPLES", "16"))
PI = math.pi

for k, v in {"ground_lineup": (0.80, 0.72, 0.50), "river": (0.45, 0.58, 0.62)}.items():
    kit.PALETTE.setdefault(k, v)

# shot -> (group centre (x, y), camera offset (dx, dy, dz), lens, target height)
GROUPS = {}


def ground(coll):
    mb = kit.MB()
    mb.box(T(0, 0, -0.15) @ S(2000, 2000, 0.3), "ground_lineup")
    return mb.obj("Ground", coll)


def water(coll, y0=150.0, y1=290.0):
    w = kit.MB()
    w.box(T(0, (y0 + y1) / 2, -0.5) @ S(800, y1 - y0, 1.0), "river")
    return w.obj("Water", coll)


def look_at(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_camera(coll, loc, target, lens=35.0):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.clip_end = 3000
    cam = bpy.data.objects.new("Cam", cd)
    coll.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    bpy.context.scene.camera = cam
    return cam


def put(ob, loc, rot=0.0):
    ob.location = loc
    ob.rotation_euler.z = rot
    return ob


def row(coll, y, items, spacing=1.55, x0=None, turn=PI + 0.12):
    """items: list of callables (name, coll) -> object (a Rig is accepted: its root is placed)."""
    n = len(items)
    x0 = -spacing * (n - 1) / 2 if x0 is None else x0
    out = []
    for i, f in enumerate(items):
        ob = f(coll)
        root = getattr(ob, "root", ob)
        put(root, (x0 + i * spacing, y, root.location.z), turn + (0.1 if i % 2 else -0.1))
        out.append(ob)
    return out


def build():
    kit.reset_scene()
    sk.register_palette()
    root = kit.new_collection("Lineup")
    rig = kit.new_collection("Rig", root)
    cw.setup_world()
    cw.add_sun(rig, direction=(0.45, 0.6, -0.55), energy=6.5)
    ground(root)
    c = kit.new_collection("Kit", root)
    ex = {}

    # ---- named characters (y = 0)
    row(c, 0.0, [
        lambda c: sk.make_lachit("Lachit", c),
        lambda c: sk.make_king("King", c, umbrella=True),
        lambda c: sk.make_ram_singh("RamSinghFoot", c, mounted=False),
        lambda c: sk.make_uncle("Uncle", c),
        lambda c: sk.make_envoy("Envoy", c),
        lambda c: sk.make_atan("Atan", c),
        lambda c: sk.make_udayaditya("Udayaditya", c),
    ], spacing=1.6)

    # ---- generic factions (y = 40)
    row(c, 40.0, [
        lambda c: sk.make_ahom_soldier("AhomSoldier", c),
        lambda c: sk.make_ahom_soldier("AhomSoldier2", c, seed=8),
        lambda c: sk.make_mughal_soldier("MughalSoldier", c),
        lambda c: sk.make_mughal_soldier("MughalSoldier2", c, seed=9),
        lambda c: sk.make_rajput_foot("RajputFoot", c),
        lambda c: sk.make_noble("Noble", c, seed=3, variant=1),
        lambda c: sk.make_worker("Worker", c, tool="basket"),
    ], spacing=1.6)

    # ---- riders (y = 80)
    row(c, 80.0, [
        lambda c: sk.make_ram_singh("RamSinghHorse", c),
        lambda c: sk.make_rajput_horseman("RajputHorse", c),
        lambda c: sk.make_mughal_horseman("MughalHorse", c),
    ], spacing=3.4, turn=PI + 0.55)

    # ---- sick Lachit group (y = 120)
    g = (0.0, 120.0)
    sick = sk.make_lachit("LachitSick", c, sick=True)
    put(sick, (g[0], g[1], 0.0), -PI / 2)
    a1 = kit.make_figure("Att1", c, "ahom", seed=7, pose="kneel_tend", armed=False)
    put(a1, (g[0] - 1.03, g[1] + 0.80, 0.03), PI)
    a2 = kit.make_figure("Att2", c, "ahom", seed=8, pose="sit_bowl", armed=False)
    put(a2, (g[0] + 1.9, g[1] + 0.8, 0.03), 1.75)
    pot = sk.make_clay_pot("Pot", c, scale=0.8)
    put(pot, (g[0] + 1.15, g[1] + 1.15, 0.03))
    return c


# name: (camera loc, target, lens)
def shots():
    d = {}
    # G size: figures about a third to a half of the frame height
    d["cast"] = ((0.0, -10.5, 1.5), (0.0, 0.0, 0.95), 35.0)
    d["cast_L"] = ((-2.8, -6.8, 1.35), (-2.8, 0.0, 1.0), 35.0)
    d["cast_R"] = ((2.8, -6.8, 1.35), (2.8, 0.0, 1.0), 35.0)
    d["factions"] = ((0.0, 29.5, 1.5), (0.0, 40.0, 0.95), 35.0)
    d["factions_L"] = ((-2.8, 33.2, 1.35), (-2.8, 40.0, 1.0), 35.0)
    d["factions_R"] = ((2.8, 33.2, 1.35), (2.8, 40.0, 1.0), 35.0)
    d["riders"] = ((0.0, 66.0, 2.2), (0.0, 80.0, 1.3), 35.0)
    d["sick"] = ((-0.2, 116.0, 2.6), (0.2, 120.6, 0.3), 35.0)
    d["sick_face"] = ((-1.6, 118.6, 0.95), (-0.7, 119.8, 0.3), 45.0)
    # faces: head fills a third of the frame
    d["face_lachit"] = ((-4.8 + 0.7, -2.2, 1.75), (-4.8, 0.0, 1.7), 55.0)
    d["face_king"] = ((-3.2 + 0.7, -2.2, 1.75), (-3.2, 0.0, 1.78), 55.0)
    d["face_ram"] = ((-1.6 + 0.7, -2.2, 1.75), (-1.6, 0.0, 1.7), 55.0)
    d["face_mughal"] = ((-1.6 + 0.7, 37.8, 1.75), (-1.6, 40.0, 1.7), 55.0)
    # portraits: one named character, three-quarter view, to set beside refs/cast
    xs = {"lachit": -4.8, "king": -3.2, "ram": -1.6, "uncle": 0.0, "envoy": 1.6, "atan": 3.2, "uday": 4.8}
    for k, x in xs.items():
        d["port_" + k] = ((x + 2.6, -5.0, 1.3), (x, 0.0, 1.0), 42.0)
    fx = {"ahom": -4.8, "mughal": -1.6, "rajput": 1.6}
    for k, x in fx.items():
        d["port_" + k] = ((x + 2.6, 40 - 5.0, 1.3), (x, 40.0, 1.0), 42.0)
    # H size crowd block / actions defined in kit_lineup_crowd.py (imported when present)
    return d


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build()
    extra = {}
    try:
        import kit_lineup_extra as ke  # noqa: E402  (crowd / action scenes, written later)
        extra = ke.register(sys.modules[__name__])
    except ImportError:
        pass
    S_ = shots()
    S_.update(extra.get("shots", {}))
    names = names or list(S_)
    sc = cw.setup_render(RES[0], RES[1], SAMPLES)
    look.apply(sc, "outdoor")
    sc.eevee.use_volumetric_shadows = False
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    rig = bpy.data.collections["Rig"]
    cam = None
    for n in names:
        if n not in S_:
            print("unknown shot", n)
            continue
        loc, tgt, lens = S_[n][:3]
        if cam:
            bpy.data.objects.remove(cam, do_unlink=True)
        cam = add_camera(rig, loc, tgt, lens)
        if hasattr(look, "dof") and len(S_[n]) > 3 and S_[n][3]:
            look.dof(cam, target=tgt, fstop=S_[n][3])
        if n in extra.get("frames", {}):
            sc.frame_set(extra["frames"][n])
        sc.render.filepath = os.path.join(OUT, f"kit_{n}.jpg")
        bpy.ops.render.render(write_still=True)
        print("rendered", sc.render.filepath)


if __name__ == "__main__":
    main()
