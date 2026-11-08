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
