"""One colour look for every Saraighat scene, so the whole film keeps the same rich, lively grade.

The user rejected the first renders as "dull and dusty, faded" next to the Flow stills (2026-10-27). The causes were
shared settings, not single scenes: AgX with its flattest looks (Medium Low / Base Contrast), a cream haze, a cream sky
and a raised exposure. Every scene now calls apply() after its own setup, and never sets view_transform, look or
exposure itself.

    import saraighat_look as look
    look.apply(mode="outdoor")   # "outdoor" (narrows, camps, plains), "rain", "map", "interior", "night"

Modes share one transform (AgX - Punchy) and differ only in small saturation / contrast steps, so cuts between sets
keep the same colour. The compositor adds a gentle saturation lift and contrast on top.
"""
import bpy

LOOKS = {
    # look: AgX look name; exposure: stops; sat: compositor saturation; contrast/bright: Bright/Contrast node.
    "outdoor":  dict(look="AgX - Punchy", exposure=0.45, sat=1.15, contrast=2.0, bright=0.0),
    "rain":     dict(look="AgX - Punchy", exposure=0.4, sat=1.08, contrast=2.0, bright=0.0),
    "map":      dict(look="AgX - Punchy", exposure=0.2, sat=1.04, contrast=3.0, bright=0.0),
    "interior": dict(look="AgX - Punchy", exposure=0.1, sat=1.15, contrast=6.0, bright=0.0),
    "night":    dict(look="AgX - Punchy", exposure=0.15, sat=1.10, contrast=10.0, bright=0.0),
}

# Haze and sky limits for every outdoor set: haze tints distance, it must never wash the whole frame.
HAZE_MAX_DENSITY = 0.000015          # narrows scale (metres); scale it down with scene size, never up
HAZE_COLOR_DAY = (0.86, 0.91, 0.98)  # cool pale blue aerial perspective, not cream
SKY_DAY = (0.80, 0.88, 0.98)         # clear light sky; warmth comes from the sun, not from a cream sky


def _socket(node, *names):
    for n in names:
        if n in node.inputs:
            return node.inputs[n]
    return None


def _grade_group(sat, contrast, bright):
    ng = bpy.data.node_groups.get("SaraighatGrade")
    if ng:
        bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new("SaraighatGrade", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers")
    hs = ng.nodes.new("CompositorNodeHueSat")
    bc = ng.nodes.new("CompositorNodeBrightContrast")
    out = ng.nodes.new("NodeGroupOutput")
    rl.location, hs.location, bc.location, out.location = (-500, 0), (-200, 0), (50, 0), (300, 0)
    _socket(hs, "Saturation").default_value = sat
    _socket(bc, "Contrast").default_value = contrast
    _socket(bc, "Bright", "Brightness").default_value = bright
    ng.links.new(rl.outputs["Image"], _socket(hs, "Image"))
    ng.links.new(hs.outputs[0], _socket(bc, "Image"))
    ng.links.new(bc.outputs[0], out.inputs[0])
    return ng


def apply(scene=None, mode="outdoor"):
    """Set the film's colour transform, look, exposure and compositor grade. Call last in every scene build."""
    sc = scene or bpy.context.scene
    L = LOOKS[mode]
    vs = sc.view_settings
    vs.view_transform = "AgX"
    vs.look = L["look"]
    vs.exposure = L["exposure"]
    vs.gamma = 1.0
    sc.compositing_node_group = _grade_group(L["sat"], L["contrast"], L["bright"])
    sc.render.use_compositing = True
    return sc


# ============================================================================ depth of field (tilt-shift toy look)
def dof(cam, target=None, distance=None, fstop=1.2, blur=None):
    """Depth of field for a shot camera (object or camera data).

        look.dof(cam, target=(x, y, z), fstop=1.2)     # H shot: focus on the army, tilt-shift look
        look.dof(cam, target=hero_obj, fstop=2.8)      # G shot: focus on the hero, soft background
        look.dof(cam, distance=60.0, fstop=1.0)

    target: a world position, an object (it becomes the focus object) or None; distance: metres, used when no target.
    fstop is the LOOK value from the plan (H shots 0.8-1.4, G shots 2-4: smaller = blurrier). Real lens maths gives almost no
    blur at 60-100 m with a 40 mm lens, so the physical f-stop is solved from the focus distance so that an object at half or
    twice the focus distance blurs by about 0.35 percent of the frame width at f/1.2 (scaled by 1.2 / fstop): the same
    look at every distance. The physical f-stop is clamped to Blender's 0.1 minimum. `blur` overrides that blur directly (as a
    fraction of the frame width, e.g. 0.005). Returns the physical f-stop used."""
    cd = cam.data if hasattr(cam, "data") and hasattr(cam.data, "dof") else cam
    cobj = cam if hasattr(cam, "location") else None
    if cobj is not None:
        bpy.context.view_layer.update()                     # so matrix_world is current for a camera just placed
    d = distance
    cd.dof.use_dof = True
    if target is not None and hasattr(target, "location") and hasattr(target, "type"):
        cd.dof.focus_object = target
        if cobj is not None:
            d = (target.matrix_world.translation - cobj.matrix_world.translation).length
    elif target is not None and cobj is not None:
        from mathutils import Vector
        d = (Vector(target) - cobj.matrix_world.translation).length
    if d is None:
        d = 20.0
    if not (target is not None and hasattr(target, "type")):
        cd.dof.focus_object = None
        cd.dof.focus_distance = d
    f = cd.lens / 1000.0
    w = cd.sensor_width / 1000.0
    b = blur if blur is not None else 0.0035 * (1.2 / max(0.1, fstop))
    n = (f * f * 0.5) / (max(1e-3, d - f) * w * b)
    n = max(0.1, min(32.0, n))
    cd.dof.aperture_fstop = n
    cd.dof.aperture_blades = 0
    return n
