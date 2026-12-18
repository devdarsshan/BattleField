extends RefCounted
class_name Characters
## Saraighat v3 character kit (started from the S24 exploration, 2026-11-08). No Blender kit involved: every figure is
## assembled here from smooth primitives and lofted limbs with soft materials.
## Public API:
##   build_standing(parent, spec) -> Node3D   a standing figure with joints: body, armL/armL_lo, armR/armR_lo, legL/..
##                                            (node names follow the Blender rig, so motion code can drive them)
##   apply(scene)                             re-dress a Blender-exported set (rig nodes from the glb keep the animation)
## Next for the kit (V3_PLAN.md phase 2): Lachit, Ram Singh, Mughal and Rajput costumes, Udayaditya, Munawwar Khan,
## horses; expressions; bending elbow/knee; cloth folds.
##
## The Blender export still provides the staging and animation: each figure in the glb is a small rig of nodes
## (<Name>, <Name>_body, _armL/_armL_lo, _armR/_armR_lo, _legL/_legL_lo, _legR/_legR_lo). We hide the old meshes and hang the
## new shapes on the same animated nodes, so the walk, gestures and letter-holding stay exactly as staged.
## Static background figures (Noble*, Guard*) are single meshes; they get a fresh standing figure in their place.
## Local axes (Godot, after glTF import): +Y up, face toward -Z, shoulders at y 1.4, hips ~0.9.

const SPECS := {
	"Alexander": {"robe": Color(0.93, 0.9, 0.84), "trim": Color(0.93, 0.7, 0.2), "skin": Color(0.84, 0.64, 0.5),
		"turban": "none", "band": Color(0.93, 0.7, 0.2), "sash": "waist", "sash_col": Color(0.08, 0.28, 0.8),
		"necklace": false, "moustache": "", "hair": Color(0.5, 0.33, 0.14), "brow_tilt": 6.0, "beard": "",
		"robe_len": "short", "age": 0.1},
	"Taxiles": {"robe": Color(0.8, 0.62, 0.36), "trim": Color(0.93, 0.7, 0.2), "skin": Color(0.55, 0.37, 0.25),
		"turban": "royal", "band": Color(0.93, 0.7, 0.2), "sash": "diagonal", "sash_col": Color(0.55, 0.2, 0.1),
		"necklace": true, "moustache": "curl", "hair": Color(0.1, 0.08, 0.06), "brow_tilt": -4.0, "beard": "",
		"robe_len": "long", "age": 0.5, "girth": 1.35},
	"Coenus": {"robe": Color(0.9, 0.87, 0.78), "trim": Color(0.72, 0.52, 0.22), "skin": Color(0.8, 0.6, 0.47),
		"turban": "none", "band": Color(0.72, 0.52, 0.22), "sash": "waist", "sash_col": Color(0.08, 0.28, 0.8),
		"necklace": false, "moustache": "full", "hair": Color(0.7, 0.7, 0.68), "brow_tilt": 8.0, "beard": "full",
		"robe_len": "short", "age": 0.6},
	"Meroes": {"robe": Color(0.94, 0.92, 0.86), "trim": Color(0.93, 0.5, 0.1), "skin": Color(0.5, 0.33, 0.22),
		"turban": "plain", "band": Color(0.93, 0.5, 0.1), "sash": "waist", "sash_col": Color(0.93, 0.5, 0.1),
		"necklace": false, "moustache": "full", "hair": Color(0.75, 0.74, 0.7), "brow_tilt": -6.0, "beard": "full",
		"robe_len": "knee", "age": 0.7},
	"Attalus": {"robe": Color(0.42, 0.12, 0.5), "trim": Color(0.93, 0.7, 0.2), "skin": Color(0.4, 0.3, 0.26),
		"turban": "none", "band": Color(0.93, 0.7, 0.2), "sash": "diagonal", "sash_col": Color(0.93, 0.7, 0.2),
		"necklace": true, "moustache": "", "hair": Color(0.3, 0.2, 0.1), "brow_tilt": 0.0, "beard": "",
		"robe_len": "long", "age": 0.1},
	"PorusSon": {"robe": Color(0.95, 0.93, 0.88), "trim": Color(0.93, 0.7, 0.2), "skin": Color(0.52, 0.35, 0.23),
		"turban": "plain", "band": Color(0.93, 0.7, 0.2), "sash": "diagonal", "sash_col": Color(0.93, 0.5, 0.1),
		"necklace": true, "moustache": "", "hair": Color(0.06, 0.05, 0.04), "brow_tilt": 4.0, "beard": "",
		"robe_len": "dhoti", "age": 0.05},
	# Hydaspes (2026-11-16). Porus: very tall, dark beard, white and gold (shot list accuracy notes).
	"Porus": {"robe": Color(0.95, 0.93, 0.88), "trim": Color(0.93, 0.7, 0.2), "skin": Color(0.5, 0.33, 0.22),
		"turban": "royal", "band": Color(0.93, 0.7, 0.2), "sash": "diagonal", "sash_col": Color(0.93, 0.5, 0.1),
		"necklace": true, "moustache": "full", "hair": Color(0.06, 0.05, 0.04), "brow_tilt": 8.0, "beard": "full",
		"robe_len": "dhoti", "age": 0.25, "girth": 1.12},
	"KingSeated": {"robe": Color(0.88, 0.86, 0.81), "trim": Color(0.92, 0.7, 0.22), "skin": Color(0.64, 0.43, 0.3),
		"turban": "royal", "band": Color(0.92, 0.7, 0.22), "sash": "diagonal", "sash_col": Color(0.78, 0.1, 0.08),
		"necklace": true, "moustache": "curl", "hair": Color(0.07, 0.05, 0.04), "brow_tilt": 14.0, "beard": "",
		"robe_len": "short", "age": 0.2},
	"Atan": {"robe": Color(0.86, 0.85, 0.81), "trim": Color(0.72, 0.12, 0.09), "skin": Color(0.6, 0.41, 0.3),
		"turban": "plain", "band": Color(0.86, 0.85, 0.81), "sash": "vest", "sash_col": Color(0.72, 0.12, 0.09),
		"necklace": false, "moustache": "full", "hair": Color(0.82, 0.81, 0.78), "brow_tilt": -6.0, "beard": "full",
		"robe_len": "long", "age": 0.9, "gamosa": true},
	"Lachit": {"robe": Color(0.93, 0.92, 0.88), "trim": Color(0.78, 0.12, 0.09), "skin": Color(0.66, 0.5, 0.4),
		"turban": "plain", "band": Color(0.78, 0.12, 0.09), "sash": "waist", "sash_col": Color(0.78, 0.12, 0.09),
		"necklace": false, "moustache": "thin", "hair": Color(0.08, 0.06, 0.05), "brow_tilt": -8.0, "beard": "",
		"robe_len": "dhoti", "age": 0.5},
	"Captain": {"robe": Color(0.93, 0.92, 0.88), "trim": Color(0.78, 0.12, 0.09), "skin": Color(0.58, 0.4, 0.28),
		"turban": "plain", "band": Color(0.78, 0.12, 0.09), "sash": "waist", "sash_col": Color(0.78, 0.12, 0.09),
		"necklace": false, "moustache": "full", "hair": Color(0.08, 0.06, 0.05), "brow_tilt": 6.0, "beard": "",
		"robe_len": "dhoti", "age": 0.4},
	"Bearer": {"robe": Color(0.85, 0.83, 0.78), "trim": Color(0.78, 0.13, 0.1), "skin": Color(0.55, 0.36, 0.25),
		"turban": "cloth", "band": Color(0.78, 0.13, 0.1), "sash": "waist", "sash_col": Color(0.78, 0.13, 0.1),
		"necklace": false, "moustache": "thin", "hair": Color(0.07, 0.05, 0.04), "brow_tilt": 0.0, "beard": "",
		"robe_len": "dhoti", "age": 0.3},
	"noble": {"robe": Color(0.87, 0.86, 0.81), "trim": Color(0.85, 0.66, 0.26), "skin": Color(0.62, 0.42, 0.3),
		"turban": "plain", "band": Color(0.85, 0.66, 0.26), "sash": "waist", "sash_col": Color(0.85, 0.66, 0.26),
		"necklace": false, "moustache": "thin", "hair": Color(0.07, 0.05, 0.04), "brow_tilt": 0.0, "beard": "",
		"robe_len": "knee", "age": 0.4, "gamosa": true},
	"guard": {"robe": Color(0.85, 0.83, 0.78), "trim": Color(0.78, 0.13, 0.1), "skin": Color(0.56, 0.37, 0.26),
		"turban": "cloth", "band": Color(0.78, 0.13, 0.1), "sash": "waist", "sash_col": Color(0.78, 0.13, 0.1),
		"necklace": false, "moustache": "thin", "hair": Color(0.07, 0.05, 0.04), "brow_tilt": 6.0, "beard": "",
		"robe_len": "dhoti", "bare_chest": true, "age": 0.3},
}

var _mats := {}
var _rng := RandomNumberGenerator.new()


# ------------------------------------------------------------------ entry point
func apply(scene: Node) -> void:
	_rng.seed = 7
	var bodies := scene.find_children("*_body", "MeshInstance3D", true, false)
	for b in bodies:
		var root_name := String(b.name).trim_suffix("_body")
		var spec := _spec_for(root_name)
		_rebuild_rig(scene, root_name, spec)
	for n in scene.find_children("Noble*", "MeshInstance3D", true, false):
		_replace_static(n, _varied(SPECS["noble"]))
	for n in scene.find_children("Guard*", "MeshInstance3D", true, false):
		_replace_static(n, _varied(SPECS["guard"]))


func _spec_for(root_name: String) -> Dictionary:
	if SPECS.has(root_name):
		return SPECS[root_name]
	return _varied(SPECS["noble"])


func _varied(base: Dictionary) -> Dictionary:
	# background people: same costume, varied skin tone, build and face so the line does not look cloned
	var s := base.duplicate()
	var k := _rng.randf_range(-0.07, 0.07)
	s["skin"] = Color(base["skin"].r + k, base["skin"].g + k * 0.8, base["skin"].b + k * 0.6)
	s["brow_tilt"] = _rng.randf_range(-6.0, 10.0)
	s["moustache"] = ["thin", "full", "curl", "thin"][_rng.randi() % 4]
	s["girth"] = _rng.randf_range(0.92, 1.12)
	return s


# ------------------------------------------------------------------ rigged figures (animated parts from the glb)
func _rebuild_rig(scene: Node, root_name: String, spec: Dictionary) -> void:
	var body: MeshInstance3D = scene.find_child(root_name + "_body", true, false)
	if body == null:
		return
	var seated := false
	var thigh: Node3D = scene.find_child(root_name + "_legL", true, false)
	var shin: Node3D = scene.find_child(root_name + "_legL_lo", true, false)
	if thigh and shin and absf(shin.position.z) > absf(shin.position.y):
		seated = true                                     # thigh points forward: the figure sits
	var body_aabb := body.mesh.get_aabb()
	_hide(body)
	_build_body(body, spec, seated, body_aabb)
	for side in ["L", "R"]:
		var up: MeshInstance3D = scene.find_child(root_name + "_arm" + side, true, false)
		var lo: MeshInstance3D = scene.find_child(root_name + "_arm" + side + "_lo", true, false)
		if up and lo:
			var hand := _tip_point(lo, Vector3(0, -0.3, 0))        # read before the old mesh is removed
			_hide(up)
			_hide(lo)
			_build_upper_arm(up, lo.position, spec)
			var medial_body := Vector3(-signf(up.position.x), 0.0, -0.4).normalized()
			var to_lo := (up.transform * lo.transform).basis.inverse()
			_build_forearm(lo, hand, spec, to_lo * medial_body)
		var tu: MeshInstance3D = scene.find_child(root_name + "_leg" + side, true, false)
		var tl: MeshInstance3D = scene.find_child(root_name + "_leg" + side + "_lo", true, false)
		if tu and tl:
			var foot := _tip_point(tl, Vector3(0, -0.42, 0), true)
			_hide(tu)
			_hide(tl)
			_build_thigh(tu, tl.position, spec)
			_build_shin(tl, foot, spec)


func _hide(mi: MeshInstance3D) -> void:
	# hide only this mesh, keep the node (its children carry the animation)
	mi.mesh = null


# ------------------------------------------------------------------ static figures (single meshes, standing)
func _replace_static(old: MeshInstance3D, spec: Dictionary) -> void:
	var h := old.mesh.get_aabb().size.y
	old.mesh = null
	var fig := build_standing(old, spec)
	fig.scale = Vector3.ONE * clampf(h / 1.98, 0.85, 1.1)


## A standing figure under `parent`, facing -Z, feet at y 0. Joint nodes are named like the Blender rig.
func build_standing(parent: Node3D, spec: Dictionary, name := "Figure") -> Node3D:
	var fig := Node3D.new()
	fig.name = name
	parent.add_child(fig)
	var body := Node3D.new()
	body.name = "body"
	fig.add_child(body)
	_build_body(body, spec, false, AABB(Vector3(-0.25, 0.05, -0.2), Vector3(0.5, 1.9, 0.4)))
	for side in [1.0, -1.0]:
		var sfx := "L" if side > 0.0 else "R"
		var up := Node3D.new()
		up.name = "arm" + sfx
		up.position = Vector3(0.225 * side, 1.4, 0.0)
		up.rotation = Vector3(deg_to_rad(_rng.randf_range(0, 8)), 0, deg_to_rad(3.0 * side))
		body.add_child(up)
		var lo := Node3D.new()
		lo.name = "arm" + sfx + "_lo"
		lo.position = Vector3(0, -0.28, -0.02)
		lo.rotation = Vector3(deg_to_rad(_rng.randf_range(15, 40)), 0, 0)
		up.add_child(lo)
		_build_upper_arm(up, lo.position, spec)
		_build_forearm(lo, Vector3(0, -0.3, -0.02), spec, (up.transform * lo.transform).basis.inverse() * Vector3(-side, 0, -0.3).normalized())
		var th := Node3D.new()
		th.name = "leg" + sfx
		th.position = Vector3(0.1 * side, 0.88, 0)
		fig.add_child(th)
		var sh := Node3D.new()
		sh.name = "leg" + sfx + "_lo"
		sh.position = Vector3(0, -0.45, 0)
		th.add_child(sh)
		_build_thigh(th, sh.position, spec)
		_build_shin(sh, Vector3(0, -0.4, 0), spec)
	return fig


# ------------------------------------------------------------------ body: torso, robe, head, costume
func _build_body(parent: Node3D, s: Dictionary, seated: bool, aabb: AABB) -> void:
	var g: float = s.get("girth", 1.0)
	var robe: Color = s["robe"]
	var trim: Color = s["trim"]
	var bare: bool = s.get("bare_chest", false)
	var torso_col: Color = s["skin"] if bare else robe
	var stoop := deg_to_rad(8.0 * float(s["age"]) - 2.0)
	var chest := Node3D.new()
	chest.rotation.x = -stoop
	chest.position.y = 0.92
	parent.add_child(chest)
	# torso: soft tapered capsule (wider chest, narrower waist)
	_capsule(chest, Vector3(0, 0.04, 0), Vector3(0, 0.42, 0), 0.16, torso_col, Vector3(1.22 * g, 1, 0.8 * g))       # waist-chest
	_capsule(chest, Vector3(-0.12, 0.43, 0), Vector3(0.12, 0.43, 0), 0.105, torso_col, Vector3(1, 0.85, 0.95 * g))  # shoulder line joins the arms
	for side in [1.0, -1.0]:
		pass
	if bare:
		_box(chest, Vector3(0.05, 0.25, -0.13), Vector3(0.05, 0.52, 0.02), trim, Vector3(0, 0, deg_to_rad(28)))   # cross strap
	else:
		_torus(chest, Vector3(0, 0.505, 0), 0.075, 0.1, trim, Vector3(deg_to_rad(-12), 0, 0))   # collar trim
		_box(chest, Vector3(0, 0.22, -0.152 * g), Vector3(0.025, 0.42, 0.012), trim)            # front placket
	match s["sash"]:
		"diagonal":
			_box(chest, Vector3(0.0, 0.22, -0.158 * g), Vector3(0.125, 0.62, 0.012), trim, Vector3(0, 0, deg_to_rad(-36)), 0.6)
			_box(chest, Vector3(0.0, 0.22, -0.168 * g), Vector3(0.095, 0.64, 0.014), s["sash_col"], Vector3(0, 0, deg_to_rad(-36)))
		"vest":
			_torus(chest, Vector3(0, 0.5, 0), 0.08, 0.11, s["sash_col"], Vector3(deg_to_rad(-12), 0, 0))
	# waist sash (everyone)
	_torus(parent, Vector3(0, 0.95, 0), 0.165 * g, 0.215 * g, s["sash_col"] if s["sash"] == "waist" else trim, Vector3.ZERO, Vector3(1.15, 1.6, 0.85))
	if s["sash"] == "waist":
		_capsule(parent, Vector3(0.06, 0.92, -0.18 * g), Vector3(0.08, 0.62, -0.2 * g), 0.035, s["sash_col"], Vector3(1.4, 1, 0.5))
	# robe / dhoti below the waist
	if not seated:
		var bottom := 0.3
		match s["robe_len"]:
			"long": bottom = maxf(aabb.position.y, 0.08)
			"knee": bottom = 0.42
			"dhoti": bottom = 0.5
			"short": bottom = 0.6
		_flared(parent, 0.95, bottom, 0.2 * g, 0.29 * g if s["robe_len"] != "dhoti" else 0.22 * g, robe, trim)
	else:
		_sphere(parent, Vector3(0, 0.86, -0.05), 0.23, robe, Vector3(1.2 * g, 0.55, 1.1))      # robe pooled on the lap
	# neck + head
	_capsule(chest, Vector3(0, 0.48, 0), Vector3(0, 0.62, -0.01), 0.055, s["skin"])
	var head := Node3D.new()
	head.position = Vector3(0, 0.79, -0.02)
	head.rotation.x = stoop * 0.6
	chest.add_child(head)
	_build_head(head, s)
	if s.get("necklace", false):
		_torus(chest, Vector3(0, 0.49, -0.03), 0.095, 0.118, Color(0.95, 0.75, 0.25), Vector3(deg_to_rad(-25), 0, 0), Vector3.ONE, true)
		_sphere(chest, Vector3(0, 0.4, -0.15), 0.022, Color(0.8, 0.08, 0.1), Vector3.ONE, true)
	if s.get("gamosa", false):
		_gamosa(chest, g)


func _gamosa(chest: Node3D, g: float) -> void:
	# Assamese gamosa: white cloth with red borders, draped round the neck, both ends hanging down the chest
	var white := Color(0.97, 0.96, 0.93)
	var red := Color(0.75, 0.08, 0.07)
	_torus(chest, Vector3(0, 0.5, 0.0), 0.115, 0.15, white, Vector3(deg_to_rad(-20), 0, 0), Vector3(1.1, 0.9, 1.05))   # thin fold round the neck
	for side in [1.0, -1.0]:
		var a := Vector3(0.1 * side, 0.47, -0.12 * g)
		var b := Vector3(0.12 * side, 0.1, -0.17 * g)
		_capsule(chest, a, b, 0.036, white, Vector3(1.35, 1, 0.22))
		_capsule(chest, b + Vector3(0, 0.02, -0.004), b + Vector3(0.0, -0.01, -0.006), 0.041, red, Vector3(1.3, 1, 0.4))   # red end border
		_capsule(chest, a + (b - a) * 0.1 + Vector3(0.042 * side, 0, -0.003), b + Vector3(0.042 * side, 0.03, -0.003), 0.007, red)   # red edge line


func _build_head(h: Node3D, s: Dictionary) -> void:
	var skin: Color = s["skin"]
	var hair: Color = s["hair"]
	_sphere(h, Vector3.ZERO, 0.145, skin, Vector3(0.95, 1.1, 1.0))                     # skull/face
	_sphere(h, Vector3(0, -0.075, -0.035), 0.1, skin, Vector3(1.0, 0.85, 1.0))            # jaw/cheeks
	for side in [1.0, -1.0]:
		_sphere(h, Vector3(0.138 * side, -0.005, 0.0), 0.032, skin.darkened(0.08), Vector3(0.5, 1.0, 0.8))   # ears
		# eyes: white, iris, catch-light
		var e := Vector3(0.05 * side, 0.025, -0.122)
		_sphere(h, e, 0.03, Color(0.96, 0.95, 0.92), Vector3(1.0, 1.1, 0.55))
		_sphere(h, e + Vector3(0, -0.002, -0.013), 0.017, Color(0.12, 0.07, 0.05), Vector3(1, 1, 0.5))
		_sphere(h, e + Vector3(0.006, 0.007, -0.022), 0.0055, Color(1, 1, 1), Vector3.ONE, false, true)
		# upper lid line gives the eye shape
		_capsule(h, e + Vector3(-0.026, 0.024, -0.008), e + Vector3(0.026, 0.024, -0.008), 0.006, skin.darkened(0.2))
		# brow: tilt > 0 frowns (inner end down)
		var t: float = deg_to_rad(float(s["brow_tilt"])) * side
		var bc := Vector3(0.052 * side, 0.072, -0.124)
		var bd := Vector3(0.03, 0, 0).rotated(Vector3.FORWARD, t)
		_capsule(h, bc - bd, bc + bd, 0.011, hair.darkened(0.1) if hair.v < 0.5 else hair)
	_sphere(h, Vector3(0, -0.012, -0.142), 0.024, skin.darkened(0.06), Vector3(0.85, 1.15, 1.0))   # nose
	_capsule(h, Vector3(-0.022, -0.075, -0.124), Vector3(0.022, -0.075, -0.124), 0.007, Color(0.42, 0.2, 0.16))   # mouth
	match s["moustache"]:
		"curl":
			for side in [1.0, -1.0]:
				_capsule(h, Vector3(0.004 * side, -0.048, -0.138), Vector3(0.055 * side, -0.062, -0.122), 0.012, hair)
				_sphere(h, Vector3(0.062 * side, -0.052, -0.118), 0.012, hair)
		"full":
			for side in [1.0, -1.0]:
				_capsule(h, Vector3(0.004 * side, -0.05, -0.138), Vector3(0.05 * side, -0.07, -0.124), 0.016, hair)
		"thin":
			for side in [1.0, -1.0]:
				_capsule(h, Vector3(0.004 * side, -0.05, -0.137), Vector3(0.045 * side, -0.06, -0.125), 0.008, hair)
	if s["beard"] == "full":
		_sphere(h, Vector3(0, -0.12, -0.065), 0.095, hair, Vector3(1.05, 1.15, 0.8))
		_sphere(h, Vector3(0, -0.19, -0.075), 0.06, hair, Vector3(1.0, 1.0, 0.8))
		for side in [1.0, -1.0]:
			_sphere(h, Vector3(0.105 * side, -0.07, -0.02), 0.05, hair, Vector3(0.7, 1.3, 1.0))
	_sphere(h, Vector3(0, 0.03, 0.035), 0.145, hair.darkened(0.15) if hair.v > 0.5 else hair, Vector3(0.98, 0.95, 0.95))   # hair at back/sides
	var tb := Node3D.new()
	tb.position = Vector3(0, 0.022, 0.006)          # turban sits a little higher: brows stay visible
	h.add_child(tb)
	_build_turban(tb, s)


func _build_turban(h: Node3D, s: Dictionary) -> void:
	var white := Color(0.97, 0.96, 0.92)
	var band: Color = s["band"]
	match s["turban"]:
		"royal":
			_torus(h, Vector3(0, 0.085, 0.01), 0.1, 0.165, white, Vector3(deg_to_rad(-6), 0, 0), Vector3(1, 1.7, 1))
			_torus(h, Vector3(0, 0.15, 0.015), 0.085, 0.15, white, Vector3(deg_to_rad(-6), 0, 0), Vector3(1, 1.6, 1))
			_torus(h, Vector3(0, 0.21, 0.02), 0.065, 0.125, white, Vector3(deg_to_rad(-6), 0, 0), Vector3(1, 1.5, 1))
			_sphere(h, Vector3(0, 0.25, 0.02), 0.1, white, Vector3(1, 0.7, 1))
			_torus(h, Vector3(0, 0.07, 0.005), 0.155, 0.172, band, Vector3(deg_to_rad(-6), 0, 0), Vector3(1, 1.2, 1), true)
			_cone(h, Vector3(0, 0.3, -0.03), 0.025, 0.14, band, true)                              # gold crest
			_sphere(h, Vector3(0, 0.13, -0.155), 0.024, Color(0.8, 0.06, 0.1), Vector3.ONE, true)  # jewel
		"plain":
			_torus(h, Vector3(0, 0.1, 0.012), 0.1, 0.178, white, Vector3(deg_to_rad(-8), 0, 0), Vector3(1, 2.0, 1))
			_torus(h, Vector3(0, 0.17, 0.02), 0.07, 0.15, white, Vector3(deg_to_rad(-14), deg_to_rad(20), 0), Vector3(1, 1.7, 1))
			_sphere(h, Vector3(0, 0.19, 0.02), 0.135, white, Vector3(1.05, 0.62, 1.05))
			_torus(h, Vector3(0, 0.072, 0.008), 0.15, 0.166, band, Vector3(deg_to_rad(-8), 0, 0), Vector3(1, 1.1, 1), band.v > 0.6 and band.s > 0.4)
		"cloth":
			_torus(h, Vector3(0, 0.085, 0.01), 0.1, 0.168, white, Vector3(deg_to_rad(-10), 0, 0), Vector3(1, 1.6, 1))
			_sphere(h, Vector3(0, 0.12, 0.02), 0.12, white, Vector3(1.0, 0.5, 1.0))
			_torus(h, Vector3(0, 0.07, 0.005), 0.15, 0.162, band, Vector3(deg_to_rad(-10), 0, 0))


# ------------------------------------------------------------------ limbs (lofted: tapered, flared, with real hands)
func _build_upper_arm(up: Node3D, elbow: Vector3, s: Dictionary) -> void:
	var g: float = s.get("girth", 1.0)
	var bare: bool = s.get("bare_chest", false)
	var col: Color = s["skin"] if bare else s["robe"]
	# shoulder cap (starts inside the torso) -> deltoid -> slimmer above the elbow
	_loft(up, Vector3.ZERO, elbow, [[-0.12, 0.0], [-0.06, 0.048], [0.0, 0.062], [0.22, 0.064], [0.6, 0.055], [0.95, 0.05], [1.06, 0.03], [1.1, 0.0]], col, 0.9 * g, 0.95)
	if not bare:
		var d := elbow.normalized()
		_loft(up, elbow * 0.1, elbow * 0.1 + d * 0.012, [[0.0, 0.066], [1.0, 0.066]], s["trim"], 0.92 * g, 0.97, false)        # shoulder seam
		_loft(up, elbow * 0.86, elbow * 0.86 + d * 0.03, [[0.0, 0.053], [0.5, 0.058], [1.0, 0.053]], col.darkened(0.05), 0.92 * g, 0.97, false)   # cloth fold at the elbow


func _build_forearm(lo: Node3D, hand_tip: Vector3, s: Dictionary, medial: Vector3) -> void:
	var g: float = s.get("girth", 1.0)
	var bare: bool = s.get("bare_chest", false)
	var dir := hand_tip.normalized() if hand_tip.length() > 0.01 else Vector3.DOWN
	var wrist := hand_tip - dir * 0.1                  # hand is ~10 cm from wrist to fingertips
	var skin: Color = s["skin"]
	# forearm: muscle near the elbow, slim oval wrist
	_loft(lo, Vector3.ZERO, wrist, [[-0.08, 0.0], [-0.04, 0.045], [0.0, 0.05], [0.25, 0.049], [0.7, 0.038], [1.0, 0.031], [1.04, 0.0]], skin, 1.12 * g, 0.85)
	if not bare:
		# loose sleeve over the elbow, flaring open at the cuff, with a trim band
		# close-fitting sleeve to just below the elbow, easing out a little at the cuff
		var cuff := wrist * 0.38
		_loft(lo, -dir * 0.02, cuff, [[0.0, 0.054], [0.6, 0.053], [1.0, 0.056]], s["robe"], 1.05 * g, 0.92, false)
		_loft(lo, cuff - dir * 0.008, cuff + dir * 0.008, [[0.0, 0.057], [1.0, 0.056]], s["trim"], 1.05 * g, 0.92, false)
	_hand(lo, wrist, dir, medial, skin)


func _hand(p: Node3D, wrist: Vector3, dir: Vector3, medial: Vector3, skin: Color) -> void:
	# palm normal faces the body midline; fingers slightly curled toward it
	var n := (medial - dir * medial.dot(dir)).normalized()
	if n.length() < 0.1:
		n = Vector3.FORWARD
	var side := dir.cross(n).normalized()               # across the knuckles
	var palm_end := wrist + dir * 0.06
	_loft_oriented(p, wrist, palm_end, n, [[-0.1, 0.0], [0.0, 0.03], [0.5, 0.042], [1.0, 0.04], [1.12, 0.0]], skin, 1.0, 0.45)
	for i in 4:
		var off := side * (-0.024 + 0.016 * i)
		var length: float = [0.044, 0.05, 0.048, 0.04][i]
		var base := palm_end + off - dir * 0.006
		var mid := base + dir * length * 0.55 + n * 0.006
		var tip := mid + (dir * 0.6 + n * 0.8).normalized() * length * 0.45
		_capsule(p, base, mid, 0.0095, skin)
		_capsule(p, mid, tip, 0.0088, skin)
	var tb := wrist + dir * 0.02 + side * 0.03 + n * 0.01            # thumb
	_capsule(p, tb, tb + (dir * 0.5 + n * 0.7 - side * 0.2).normalized() * 0.042, 0.011, skin)


func _build_thigh(tu: Node3D, knee: Vector3, s: Dictionary) -> void:
	var g: float = s.get("girth", 1.0)
	_loft(tu, Vector3.ZERO, knee, [[-0.1, 0.0], [-0.05, 0.07], [0.0, 0.085], [0.4, 0.08], [0.9, 0.062], [1.05, 0.04], [1.1, 0.0]], s["robe"], 1.0 * g, 1.0)


func _build_shin(tl: Node3D, foot: Vector3, s: Dictionary) -> void:
	var ankle := foot + Vector3(0, 0.06, 0.02)
	var long_robe: bool = s["robe_len"] == "long"
	var col: Color = s["robe"] if long_robe else s["skin"]
	# calf bulge behind, slim ankle
	_loft(tl, Vector3.ZERO, ankle, [[-0.06, 0.0], [-0.02, 0.05], [0.0, 0.056], [0.28, 0.06], [0.7, 0.044], [1.0, 0.035], [1.05, 0.0]], col, 1.0, 1.05)
	# foot / slipper: heel to toe, flattened
	var heel := ankle + Vector3(0, -0.045, 0.035)
	var toe := heel + Vector3(0, -0.005, -0.17)
	_loft_oriented(tl, heel, toe, Vector3.UP, [[-0.15, 0.0], [0.0, 0.03], [0.4, 0.042], [0.85, 0.04], [1.0, 0.026], [1.08, 0.0]], Color(0.36, 0.22, 0.14), 1.0, 0.55)


# a smooth tube from a to b; profile = [[t, radius], ...] with t in units of |b-a| (t<0 / t>1 extend past the ends,
# radius 0 closes the end into a dome). sx/sz scale the cross-section (oval limbs). cap=false leaves the ends open.
func _loft(p: Node3D, a: Vector3, b: Vector3, profile: Array, col: Color, sx := 1.0, sz := 1.0, cap := true) -> void:
	var ax := (b - a)
	var ref := Vector3.FORWARD if absf(ax.normalized().dot(Vector3.FORWARD)) < 0.9 else Vector3.RIGHT
	_loft_oriented(p, a, b, ax.cross(ref).cross(ax).normalized(), profile, col, sx, sz, cap)


func _loft_oriented(p: Node3D, a: Vector3, b: Vector3, up_hint: Vector3, profile: Array, col: Color, sx := 1.0, sz := 1.0, cap := true) -> void:
	var length := a.distance_to(b)
	if length < 0.0005:
		return
	var y := (b - a) / length
	var z := (up_hint - y * up_hint.dot(y)).normalized()     # sz scales along this axis
	var x := y.cross(z).normalized()
	var seg := 18
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var rings: Array = []
	for pr in profile:
		var t: float = pr[0]
		var r: float = maxf(pr[1], 0.0005)
		var c := a + y * (t * length)
		var ring: Array = []
		for k in seg:
			var ang := TAU * k / seg
			ring.append(c + x * (cos(ang) * r * sx) + z * (sin(ang) * r * sz))
		rings.append(ring)
	for i in rings.size() - 1:
		for k in seg:
			var k2 := (k + 1) % seg
			var p00: Vector3 = rings[i][k]
			var p01: Vector3 = rings[i][k2]
			var p10: Vector3 = rings[i + 1][k]
			var p11: Vector3 = rings[i + 1][k2]
			st.add_vertex(p00); st.add_vertex(p11); st.add_vertex(p10)
			st.add_vertex(p00); st.add_vertex(p01); st.add_vertex(p11)
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = _mat(col)
	if not cap:
		mi.material_override = _mat_two_sided(col)
	p.add_child(mi)


func _mat_two_sided(col: Color) -> StandardMaterial3D:
	var key := "2s_" + col.to_html()
	if not _mats.has(key):
		var m: StandardMaterial3D = _mat(col).duplicate()
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		_mats[key] = m
	return _mats[key]


func _tip_point(mi: MeshInstance3D, fallback: Vector3, lowest := false) -> Vector3:
	# where the old hand/foot ended: the vertex farthest from the joint (or the lowest one, for feet)
	if mi.mesh == null:
		return fallback
	var best := fallback
	var best_d := -1.0e9
	for si in mi.mesh.get_surface_count():
		var verts: PackedVector3Array = mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
		for v in verts:
			var d := -v.y if lowest else v.length()
			if d > best_d:
				best_d = d
				best = v
	if lowest:
		return Vector3(0, best.y, 0)
	return best * 0.92


func _skin_point(mi: MeshInstance3D, fallback: Vector3) -> Vector3:
	# centroid of the old mesh's skin surface = where the hand/foot was staged
	if mi.mesh == null:
		return fallback
	for si in mi.mesh.get_surface_count():
		var m := mi.mesh.surface_get_material(si)
		if m and String(m.resource_name).begins_with("skin"):
			var verts: PackedVector3Array = mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
			var c := Vector3.ZERO
			for v in verts:
				c += v
			return c / max(verts.size(), 1)
	return fallback


# ------------------------------------------------------------------ primitives
func _mat(col: Color, metal := false, unshaded := false) -> StandardMaterial3D:
	var key := "%s_%s_%s" % [col.to_html(), metal, unshaded]
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	if unshaded:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	else:
		m.roughness = 0.35 if metal else 0.72
		m.metallic = 0.8 if metal else 0.0
		var is_skin := col.r > col.b + 0.15 and col.r < 0.8 and col.g > 0.3
		m.rim_enabled = is_skin
		m.rim = 0.2
		m.rim_tint = 0.6
		if not is_skin and col.v > 0.7:
			m.roughness = 0.85
			m.specular_mode = BaseMaterial3D.SPECULAR_SCHLICK_GGX
			m.metallic_specular = 0.3
		if col.r > col.b + 0.15 and col.r < 0.8 and col.g > 0.3:          # skin: a touch of subsurface warmth
			m.subsurf_scatter_enabled = true
			m.subsurf_scatter_strength = 0.25
	_mats[key] = m
	return m


func _add(parent: Node3D, mesh: Mesh, col: Color, xf: Transform3D, metal := false, unshaded := false) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = _mat(col, metal, unshaded)
	mi.transform = xf
	parent.add_child(mi)
	return mi


func _basis_y_to(dir: Vector3) -> Basis:
	var y := dir.normalized()
	var x := y.cross(Vector3.FORWARD)
	if x.length() < 0.01:
		x = y.cross(Vector3.RIGHT)
	x = x.normalized()
	var z := x.cross(y).normalized()
	return Basis(x, y, z)


func _align_basis_euler(dir: Vector3) -> Vector3:
	return _basis_y_to(dir).get_euler()


func _capsule(p: Node3D, a: Vector3, b: Vector3, r: float, col: Color, scl := Vector3.ONE) -> void:
	var m := CapsuleMesh.new()
	var length := a.distance_to(b)
	m.radius = r
	m.height = length + 2.0 * r
	m.radial_segments = 20
	m.rings = 6
	var bs := _basis_y_to(b - a if length > 0.0001 else Vector3.UP).scaled_local(scl)
	_add(p, m, col, Transform3D(bs, (a + b) * 0.5))


func _sphere(p: Node3D, c: Vector3, r: float, col: Color, scl := Vector3.ONE, metal := false, unshaded := false) -> void:
	var m := SphereMesh.new()
	m.radius = r
	m.height = 2.0 * r
	m.radial_segments = 28
	m.rings = 14
	_add(p, m, col, Transform3D(Basis.from_scale(scl), c), metal, unshaded)


func _torus(p: Node3D, c: Vector3, inner: float, outer: float, col: Color, rot := Vector3.ZERO, scl := Vector3.ONE, metal := false) -> void:
	var m := TorusMesh.new()
	m.inner_radius = inner
	m.outer_radius = outer
	m.rings = 32
	m.ring_segments = 12
	_add(p, m, col, Transform3D(Basis.from_euler(rot).scaled_local(scl), c), metal)


func _box(p: Node3D, c: Vector3, size: Vector3, col: Color, rot := Vector3.ZERO, metal := 0.0) -> void:
	var m := BoxMesh.new()
	m.size = size
	_add(p, m, col, Transform3D(Basis.from_euler(rot), c), metal > 0.0)


func _cone(p: Node3D, c: Vector3, r: float, h: float, col: Color, metal := false) -> void:
	var m := CylinderMesh.new()
	m.top_radius = 0.0
	m.bottom_radius = r
	m.height = h
	m.radial_segments = 16
	_add(p, m, col, Transform3D(Basis(), c + Vector3(0, h * 0.5, 0)), metal)


func _flared(p: Node3D, top_y: float, bottom_y: float, r_top: float, r_bot: float, col: Color, trim: Color) -> void:
	var m := CylinderMesh.new()
	m.top_radius = r_top
	m.bottom_radius = r_bot
	m.height = top_y - bottom_y
	m.radial_segments = 32
	m.cap_top = false
	_add(p, m, col, Transform3D(Basis.from_scale(Vector3(1.0, 1.0, 0.86)), Vector3(0, (top_y + bottom_y) * 0.5, 0)))
	_torus(p, Vector3(0, bottom_y + 0.02, 0), r_bot - 0.012, r_bot + 0.008, trim, Vector3.ZERO, Vector3(1, 1.4, 0.86))
