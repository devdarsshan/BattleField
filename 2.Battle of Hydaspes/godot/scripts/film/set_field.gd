extends RefCounted
## Set F: the battlefield on the east bank. Beats S17-S30 and S38. (G, the meeting, is F in evening light.)
## The Indian line runs along X at z = +40 and faces -Z. The Macedonians form at z = -70 and face +Z.
## The river lies along the west edge (x < -400). No gore: figures tip over, scatter and raise dust.

const LINE_Z := 40.0
const MAC_Z := -70.0
const N_ELE := 30
const GAP := 11.0

var _n1: FastNoiseLite
var elephants: Array = []
var king: Dictionary
var PP := Vector3.ZERO           # Porus's head
var blocks := {}                 # name -> Node3D holding MultiMeshes
var movers: Array = []           # single nodes with their own motion
var dust: Array = []
var alex: Dictionary
var extra := {}


const RIVER_E := -420.0         # east bank of the Hydaspes on this set
const RIVER_W := -750.0         # west bank; Alexander's base camp lies beyond it


func river_k(x: float) -> float:
	# 1 inside the river channel, 0 on land, with a short sloping bank
	return smoothstep(RIVER_E + 10.0, RIVER_E - 20.0, x) * smoothstep(RIVER_W - 10.0, RIVER_W + 20.0, x)


func h(x: float, z: float) -> float:
	var land := 0.45 * _n1.get_noise_2d(x, z) + 0.1 * _n1.get_noise_2d(x * 6.0, z * 6.0)
	return lerpf(land, -2.6, river_k(x))


func gp(x: float, z: float, lift := 0.0) -> Vector3:
	return Vector3(x, h(x, z) + lift, z)


func _terrain(f: Node) -> void:
	_n1 = FastNoiseLite.new()
	_n1.seed = 3260
	_n1.frequency = 0.006
	_n1.fractal_octaves = 3
	var m := MB.new()
	m._h = 17
	m.jit = 0.05
	var step := 10.0
	var x := -900.0
	while x < 900.0:
		var z := -900.0
		while z < 900.0:
			var c := gp(x + step * 0.5, z + step * 0.5)
			var big := _n1.get_noise_2d(x * 2.2 + 70.0, z * 2.2)
			var col := Color(0.1, 0.36, 0.07).lerp(Color(0.24, 0.46, 0.09), clampf(big * 0.9 + 0.45, 0.0, 1.0))
			var wet := _n1.get_noise_2d(x * 4.0, z * 4.0 + 300.0)
			var mud_k := maxf(smoothstep(-0.12, -0.32, big) * 0.55, smoothstep(-300.0, -430.0, x) * (0.45 + 0.3 * clampf(wet + 0.5, 0.0, 1.0)))
			col = col.lerp(Color(0.32, 0.3, 0.14), mud_k * 0.6)
			col = col.lerp(Color(0.36, 0.27, 0.15), river_k(x + step * 0.5))                # river bed and banks                                # mud, blended (no hard edge)
			if absf(z + 15.0) < 70.0 and absf(x) < 330.0:
				col = col.lerp(Color(0.27, 0.19, 0.1), 0.3)                               # the trampled ground between the armies
			m.quad(gp(x, z), gp(x + step, z), gp(x + step, z + step), gp(x, z + step), col)
			z += step
		x += step
	f.mi(f.world, m.commit())
	var w: MeshInstance3D = River.water(f.world)
	w.rotation.y = PI / 2.0
	w.position = Vector3(-585.0, 0.05, 0.0)
	var rng := RandomNumberGenerator.new()
	rng.seed = 55
	var trees: Array = [[], [], [], []]
	var grass: Array = [[], []]
	for i in 900:
		var px := rng.randf_range(-380.0, 880.0)
		var pz := rng.randf_range(-880.0, 880.0)
		var inside := absf(px) < 400.0 and pz > -200.0 and pz < 150.0
		if inside:
			if rng.randf() < 0.5:
				grass[i % 2].append(River.xf(gp(px, pz, -0.1), rng.randf_range(1.0, 2.0), rng.randf() * TAU))
			continue
		trees[i % 4].append(River.xf(gp(px, pz, -0.2), rng.randf_range(1.1, 2.0), rng.randf() * TAU))
	for i in 4:
		River.mm(f.world, Flora.tree(i), trees[i], 0.12)
	for i in 2:
		River.mm(f.world, Flora.grass(i), grass[i], 0.16, false)


# ------------------------------------------------------------------ builders
## A loose block of figures facing -Z around a centre; returns the parent node (move it to move the block).
func block(f: Node, name: String, meshes: Array, centre: Vector3, cols: int, rows: int, dx: float, dz: float, yaw := 0.0, jitter := 0.25, seed := 1) -> Node3D:
	var parent := Node3D.new()
	parent.position = centre
	parent.rotation.y = yaw
	f.world.add_child(parent)
	var lists: Array = []
	for i in meshes.size():
		lists.append([])
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	for r in rows:
		for c in cols:
			var lx := (c - (cols - 1) * 0.5) * dx + rng.randf_range(-jitter, jitter)
			var lz := r * dz + rng.randf_range(-jitter, jitter)
			lists[rng.randi() % meshes.size()].append(River.xf(Vector3(lx, 0, lz), rng.randf_range(0.96, 1.05), rng.randf_range(-0.1, 0.1) * (jitter * 4.0)))
	for i in meshes.size():
		River.mm(parent, meshes[i], lists[i], 0.07)
	blocks[name] = parent
	return parent


func _ele(f: Node, seed: int, cloth: int, size: float, pos: Vector3, yaw: float, is_king := false) -> Dictionary:
	var e := Beasts.elephant(f.world, seed, cloth, size)
	(e["root"] as Node3D).position = pos
	(e["root"] as Node3D).rotation.y = yaw
	e["home"] = pos
	e["yaw"] = yaw
	f.mi(e["neck"], Troops.figure("mahout", seed))
	if is_king:
		var fig: Node3D = f.hero(e["seat"], "Porus", Vector3(0, -0.9 * f.KING + 0.06, 0.05), 0.0, f.KING)
		f.astride(fig)
		e["king"] = fig
	else:
		f.mi(e["seat"], Troops.figure("rider_bow", seed), Vector3(0, 0.02, -0.1))
		if seed % 3 != 0:
			f.mi(e["seat"], Troops.figure("rider_jav", seed + 1), Vector3(0, -0.03, 0.75))
	return e


func _indian_line(f: Node, with_wings := true) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 2020
	for i in N_ELE:
		var x := (i - (N_ELE - 1) * 0.5) * GAP
		elephants.append(_ele(f, i, [0, 1, 0, 2, 1][i % 5], rng.randf_range(0.94, 1.05), gp(x, LINE_Z + rng.randf_range(-1.0, 1.0)), deg_to_rad(rng.randf_range(-4.0, 4.0))))
	king = _ele(f, 3, 3, 1.2, gp(0.0, LINE_Z + 15.0), 0.0, true)
	var foot := [Troops.figure("archer", 0), Troops.figure("archer", 1), Troops.figure("sword", 0), Troops.figure("javelin", 1), Troops.figure("sword", 2)]
	var bx := -250.0
	var bi := 0
	while bx < 245.0:
		if absf(bx + 22.0) > 16.0:
			block(f, "foot%d" % bi, foot, gp(bx + 22.0, LINE_Z + 7.0), 28, 9, 1.5, 1.9, 0.0, 0.3, bi + 3)
		else:
			block(f, "foot%d" % bi, foot, gp(bx + 22.0, LINE_Z + 26.0), 28, 5, 1.5, 1.9, 0.0, 0.3, bi + 3)
		bx += 49.0
		bi += 1
	var stds: Array = [[], []]
	for i in 22:
		var sx := -250.0 + i * 23.5
		if absf(sx) > 14.0:
			stds[i % 2].append(River.xf(gp(sx, LINE_Z + 6.0), rng.randf_range(0.95, 1.15), rng.randf_range(-0.4, 0.4)))
	River.mm(f.world, Troops.standard(0), stds[0], 0.05)
	River.mm(f.world, Troops.standard(1), stds[1], 0.05)
	if with_wings:
		for s in [-1.0, 1.0]:
			var nm := "L" if s < 0.0 else "R"
			block(f, "icav" + nm, [Kit.cavalry("indian", 0, 0), Kit.cavalry("indian", 0, 1), Kit.cavalry("indian", 0, 2)], gp(s * 300.0, LINE_Z - 2.0), 14, 5, 3.0, 4.2, 0.0, 0.5, 31)
			block(f, "char" + nm, [Kit.chariot(0)], gp(s * 300.0, LINE_Z - 16.0), 8, 1, 6.5, 1.0, 0.0, 0.4, 37)
	var kf: Node3D = king["king"]
	PP = kf.global_position + Vector3(0, 1.72 * f.KING * 1.2, 0)


func _mac_line(f: Node, low := false, with_cav := true) -> void:
	var pm: Array = [Kit.phalangite_low(0), Kit.phalangite_low(1), Kit.phalangite_low(2)] if low else [Troops.figure("mac", 0), Troops.figure("mac", 1)]
	for i in 6:
		block(f, "phal%d" % i, pm, gp(-110.0 + i * 44.0, MAC_Z), 26, 8, 1.3, 1.5, PI, 0.08, 60 + i)
	if with_cav:
		block(f, "comp", [Kit.cavalry("companion", 0, 0), Kit.cavalry("companion", 0, 1), Kit.cavalry("companion", 0, 2)], gp(250.0, MAC_Z - 10.0), 16, 5, 3.0, 4.2, PI, 0.4, 71)


func _dust(f: Node, n: int, area: Rect2, seed := 9, y := 1.5) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var mat: StandardMaterial3D = f.smoke_mat(0.16)
	for i in n:
		var p := gp(area.position.x + rng.randf() * area.size.x, area.position.y + rng.randf() * area.size.y, y)
		var mi: MeshInstance3D = f.mi(f.world, Kit.dust(), p, rng.randf() * TAU, rng.randf_range(1.6, 3.4))
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		dust.append({"mi": mi, "p": p, "ph": rng.randf() * TAU, "s": mi.scale.x})


func _wreck(f: Node, n: int, seed := 4) -> void:
	# after the fight: broken chariots, fallen standards, a resting elephant. No bodies in close-up.
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	for i in n:
		var p := gp(rng.randf_range(-200.0, 200.0), rng.randf_range(-60.0, 50.0))
		if i % 3 == 0:
			var c: MeshInstance3D = f.mi(f.world, Kit.chariot(0), p + Vector3(0, -0.5, 0), rng.randf() * TAU)
			c.rotation.z = rng.randf_range(0.5, 1.2)
		else:
			var s: MeshInstance3D = f.mi(f.world, Troops.standard(i % 2), p, rng.randf() * TAU)
			s.rotation.x = rng.randf_range(1.2, 1.5)


var mud: Array = []
var shots: Array = []            # arrows and javelins in flight
var knocked: Array = []          # front-rank men thrown back by the elephants


func _shaft(kind: int) -> ArrayMesh:
	# along -Z so look_at points it along its flight. 0 arrow, 1 javelin
	var m := MB.new()
	m._h = 4400 + kind
	m.jit = 0.0
	var ln := 1.3 if kind == 0 else 2.4
	m.box(Vector3(0, 0, 0), Vector3(0.05, 0.05, ln), Kit.WOOD)
	m.cone(Vector3(0, 0, -ln * 0.5), Vector3(0, 0, -ln * 0.5 - 0.25), 0.07, 4, Color(0.75, 0.75, 0.78))
	if kind == 0:
		m.box(Vector3(0, 0, ln * 0.45), Vector3(0.18, 0.02, 0.22), Color(0.95, 0.93, 0.88))
	return m.commit()


func _volley(f: Node, n: int, from: Rect2, to: Rect2, t0: float, t1: float, kind: int, seed: int, lift := 2.5) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var mesh := _shaft(kind)
	var speed := 42.0 if kind == 0 else 24.0
	for i in n:
		var a := gp(from.position.x + rng.randf() * from.size.x, from.position.y + rng.randf() * from.size.y, 2.0)
		var b2 := gp(to.position.x + rng.randf() * to.size.x, to.position.y + rng.randf() * to.size.y, lift)
		var dist := a.distance_to(b2)
		var mi: MeshInstance3D = f.mi(f.world, mesh)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		var dur := dist / speed
		shots.append({"mi": mi, "a": a, "b": b2, "dur": dur, "arc": dist * (0.16 if kind == 0 else 0.1), "t0": t0, "t1": t1, "ph": rng.randf() * (dur + 1.5), "per": dur + 1.5})


func _arc_at(sh: Dictionary, u: float) -> Vector3:
	var a: Vector3 = sh["a"]
	var b2: Vector3 = sh["b"]
	return a.lerp(b2, u) + Vector3(0, 4.0 * float(sh["arc"]) * u * (1.0 - u), 0)


func _shots_update(t: float) -> void:
	for sh in shots:
		var mi: MeshInstance3D = sh["mi"]
		if t < float(sh["t0"]) or t > float(sh["t1"]):
			mi.visible = false
			continue
		var u: float = fmod(t - float(sh["t0"]) + float(sh["ph"]), float(sh["per"])) / float(sh["dur"])
		if u > 1.0:
			mi.visible = false
			continue
		var p := _arc_at(sh, u)
		var p2 := _arc_at(sh, minf(u + 0.02, 1.0))
		mi.visible = true
		mi.position = p
		if p2.distance_to(p) > 0.001:
			mi.look_at(p2, Vector3.UP)


func _front_rank(f: Node) -> void:
	# a few pikemen in each elephant's path, thrown back when it arrives (no gore: they tip over)
	var rng := RandomNumberGenerator.new()
	rng.seed = 2222
	for e in elephants:
		var hm: Vector3 = e["home"]
		for j in 4:
			var n := Node3D.new()
			f.world.add_child(n)
			f.mi(n, Kit.phalangite_low(j % 3), Vector3.ZERO, PI)
			knocked.append({"n": n, "x": hm.x + rng.randf_range(-3.0, 3.0), "z": MAC_Z + rng.randf_range(-0.5, 1.5), "e": e, "dx": rng.randf_range(-2.5, 2.5), "back": rng.randf_range(4.0, 8.0), "ph": rng.randf() * TAU})


func _knock_update(t: float, t_hit_base: float, all_down: bool) -> void:
	for kn in knocked:
		var n: Node3D = kn["n"]
		var e: Dictionary = kn["e"]
		var t_hit: float = t_hit_base + fmod(float(e["ph"]) * 3.0, 1.6)
		var k := 1.0 if all_down else smoothstep(t_hit, t_hit + 0.7, t)
		var up := sin(k * PI) * 1.6
		n.position = gp(float(kn["x"]) + float(kn["dx"]) * k, float(kn["z"]) - float(kn["back"]) * k, up - 0.25 * k)
		n.rotation = Vector3(-1.45 * k, sin(float(kn["ph"])) * 0.5 * k, 0.0)


func _el_front(e: Dictionary) -> float:
	# where each elephant ends up: in the front of the phalanx
	return MAC_Z + 5.0 + fmod(float(e["ph"]) * 7.0, 6.0)



func _mud_update(t: float, speed: float) -> void:
	for c in mud:
		var u: float = fmod(t * 1.6 + float(c["ph"]), 1.0)
		var mi: MeshInstance3D = c["mi"]
		mi.position = Vector3(float(c["side"]) * (1.0 + u * 0.6), 0.3 + sin(u * PI) * 1.6 * speed, 1.4 + u * 3.5 * speed)
		mi.rotation = Vector3(u * 9.0, u * 5.0, 0.0)
		mi.visible = speed > 0.05


func build(f: Node) -> void:
	var b: String = f.beat
	_terrain(f)
	match b:
		"S17", "S18":
			f.look("break")                          # the storm clearing, warm sun on the wet meadow (K13)
			f.env.fog_density = 0.0009
			_vanguard(f)
		"S19", "S20":
			f.look("break")
			_indian_line(f)
			if b == "S19":
				block(f, "rear", [Troops.figure("archer", 0), Troops.figure("sword", 1)], gp(-330.0, LINE_Z + 130.0), 20, 6, 1.6, 2.0, PI / 2.0, 0.3, 90)
		"S21":
			f.look("break")
			_indian_line(f)
			_mac_line(f, false, false)
			block(f, "alexcav", [Kit.cavalry("companion", 1, 0), Kit.cavalry("companion", 1, 1), Kit.cavalry("companion", 1, 2)], gp(300.0, MAC_Z), 16, 5, 3.0, 4.4, PI, 0.4, 72)
			block(f, "coenus", [Kit.cavalry("companion", 1, 0), Kit.cavalry("companion", 1, 2)], gp(120.0, MAC_Z - 20.0), 10, 4, 3.0, 4.4, 0.0, 0.4, 73)
		"S22", "S23":
			f.look("break" if b == "S22" else "dust")
			_indian_line(f, false)
			_mac_line(f, true, false)
			_front_rank(f)
			_dust(f, 40 if b == "S22" else 60, Rect2(-200, MAC_Z - 6.0, 400, 40), 5, 1.2)
			var d0: float = f.dur()
			# arrows from the archers behind the elephants; in S23 javelins and arrows back at drivers and animals
			_volley(f, 70, Rect2(-120, LINE_Z + 4.0, 240, 18), Rect2(-120, MAC_Z - 14.0, 240, 12), 0.0, d0, 0, 221, 1.0)
			if b == "S23":
				_volley(f, 60, Rect2(-120, MAC_Z - 10.0, 240, 8), Rect2(-120, MAC_Z + 4.0, 240, 10), 0.0, d0, 1, 231, 3.2)
				_volley(f, 40, Rect2(-120, MAC_Z - 16.0, 240, 8), Rect2(-120, MAC_Z + 3.0, 240, 12), 0.0, d0, 0, 232, 3.5)
		"S24":
			f.look("dust")
			_indian_line(f, false)
			_mac_line(f, true, false)
			_dust(f, 80, Rect2(-260, -80, 520, 170), 6, 1.4)
			_front_rank(f)
			var fh := {}
			for k in blocks.keys():
				if String(k).begins_with("foot"):
					fh[k] = (blocks[k] as Node3D).position
			extra["foothome"] = fh
			block(f, "craterus", [Troops.figure("mac", 0), Troops.figure("mac", 1), Troops.figure("mac_cloak", 0)], gp(-640.0, -10.0), 40, 12, 1.4, 1.6, -PI / 2.0, 0.2, 80)
			block(f, "craterus2", [Troops.figure("mac", 1), Troops.figure("mac_cloak", 1)], gp(-790.0, 30.0), 36, 10, 1.4, 1.6, -PI / 2.0, 0.2, 82)
			# Alexander's base camp on the far (west) bank
			var tr := RandomNumberGenerator.new()
			tr.seed = 2424
			var tents: Array = [[], []]
			for i in 70:
				var tx := tr.randf_range(-900.0, -805.0)
				var tz := tr.randf_range(-160.0, 120.0)
				tents[i % 2].append(River.xf(gp(tx, tz, -0.05), tr.randf_range(1.3, 1.7), tr.randf_range(-0.3, 0.3)))
			River.mm(f.world, Troops.tent(0), tents[0], 0.07)
			River.mm(f.world, Troops.tent(1), tents[1], 0.07)
		"S25", "S26", "S27":
			f.look("dust")
			f.env.fog_density = 0.0024
			_last_stand(f)
			if b == "S26" or b == "S27":
				var d2: float = f.dur()
				var fade_t: float = d2 if b == "S26" else f.t_word("Then Alexander sends")
				_volley(f, 30 if b == "S26" else 18, Rect2(-70, -40, 140, 20), Rect2(-25, 5, 50, 30), 0.0, fade_t, 0, 261, 2.0)
				var sp: MeshInstance3D = f.mi(f.world, _shaft(1))
				sp.visible = false
				extra["spear"] = sp
			if b == "S25":
				var d1: float = f.dur()
				_volley(f, 50, Rect2(-70, -40, 140, 20), Rect2(-25, 5, 50, 30), 0.0, d1, 0, 251, 2.0)
				_volley(f, 30, Rect2(-30, 10, 60, 30), Rect2(-80, -30, 160, 30), 0.0, d1, 0, 252, 1.5)
				extra["jav"] = f.mi(f.world, _shaft(1))
		"S28", "S29":
			f.look("evening")
			_meeting(f)
		"S30", "S38":
			f.look("evening")
			_wreck(f, 30)
			var re := _ele(f, 7, 1, 1.0, gp(30.0, 10.0), 0.6)
			elephants.append(re)
			_dust(f, 10, Rect2(-200, -50, 400, 100), 7, 0.8)
			block(f, "watch", [Troops.figure("mac", 0), Troops.figure("mac_cloak", 1)], gp(-60.0, -40.0), 12, 2, 2.4, 2.4, 2.4, 0.6, 81)


func _vanguard(f: Node) -> void:
	# S17-S18: the son of Porus races to the crossing with chariots and horsemen; the chariots stick in the mud
	var stuck: bool = f.beat == "S18"
	for i in 30:
		var n := Node3D.new()
		f.world.add_child(n)
		f.mi(n, Kit.chariot(0 if stuck else 1))
		movers.append({"n": n, "x": -390.0 + (i % 5) * 9.0 + (i / 5) * 4.0, "z": 120.0 - (i / 5) * 16.0, "ph": i * 1.7, "kind": "chariot"})
	var son := Node3D.new()
	f.world.add_child(son)
	f.mi(son, Kit.chariot(0 if stuck else 1))
	extra["sonfig"] = f.hero(son, "PorusSon", Vector3(0.0, 1.05, 1.1), 0.0, 1.25)
	extra["sonpos"] = (extra["sonfig"] as Node3D).position
	movers.append({"n": son, "x": -372.0, "z": 134.0, "ph": 0.3, "kind": "chariot"})
	extra["son"] = son
	for i in 44:
		var n2 := Node3D.new()
		f.world.add_child(n2)
		f.mi(n2, Kit.cavalry("indian", 0 if stuck else 1, i))
		movers.append({"n": n2, "x": -350.0 + (i % 11) * 4.0, "z": 150.0 + (i / 11) * 5.5, "ph": i * 0.9, "kind": "icav", "fall": 3.0 + (i * 37 % 100) * 0.1})
	# mud thrown up by the wheels and hooves (K13): a few dark clods cycling behind each of the leading chariots
	var cm := MB.new()
	cm._h = 1717
	cm.ico(Vector3.ZERO, 0.16, Color(0.24, 0.16, 0.1), Vector3(1.0, 0.8, 1.2), 0.25)
	var clod := cm.commit()
	for i in 18:
		var host: Node3D = movers[i]["n"] if i < 17 else son
		for j in 7:
			var c: MeshInstance3D = f.mi(host, clod)
			c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mud.append({"mi": c, "ph": (i * 7 + j) * 0.137, "side": -1.1 if j % 2 == 0 else 1.1})
	f.add_rain(700)
	if stuck:
		block(f, "greek", [Kit.cavalry("companion", 1, 0), Kit.cavalry("companion", 1, 1), Kit.cavalry("companion", 1, 2)], gp(-360.0, -40.0), 14, 5, 3.2, 4.6, PI, 0.5, 74)
		_dust(f, 16, Rect2(-400, 60, 90, 90), 8, 1.0)


func _last_stand(f: Node) -> void:
	# S25-S27: Porus fights on from his elephant with what is left of his army around him
	king = _ele(f, 3, 3, 1.2, gp(0.0, 20.0), 0.0, true)
	var kf: Node3D = king["king"]
	PP = kf.global_position + Vector3(0, 1.72 * f.KING * 1.2, 0)
	var foot := [Troops.figure("archer", 0), Troops.figure("sword", 0), Troops.figure("javelin", 1), Troops.figure("sword", 2)]
	block(f, "guard1", foot, gp(-14.0, 14.0), 9, 5, 1.7, 2.0, 0.0, 0.5, 11)
	block(f, "guard2", foot, gp(15.0, 16.0), 9, 5, 1.7, 2.0, 0.0, 0.5, 12)
	block(f, "guard3", foot, gp(0.0, 34.0), 16, 4, 1.7, 2.0, 0.0, 0.5, 13)
	for i in 3:
		elephants.append(_ele(f, 10 + i, i % 3, 1.0, gp(-34.0 + i * 34.0, 30.0 + (i % 2) * 8.0), deg_to_rad(-20.0 + i * 20.0)))
	_mac_line(f, true, false)
	for i in 6:
		(blocks["phal%d" % i] as Node3D).position.z = -52.0
	block(f, "ring", [Kit.cavalry("companion", 0, 0), Kit.cavalry("companion", 0, 1)], gp(70.0, 10.0), 5, 8, 3.2, 4.5, -PI / 2.0, 0.5, 14)
	block(f, "ring2", [Kit.cavalry("companion", 0, 1), Kit.cavalry("companion", 0, 2)], gp(-72.0, 14.0), 5, 8, 3.2, 4.5, PI / 2.0, 0.5, 15)
	_dust(f, 22, Rect2(-120, -50, 240, 110), 15)
	_wreck(f, 10, 16)
	if f.beat == "S27":
		var tx: Dictionary = f.rider(f.world, "Taxiles", Color(0.62, 0.5, 0.36), gp(-6.0, -40.0), PI)
		var me: Dictionary = f.rider(f.world, "Meroes", Color(0.42, 0.27, 0.16), gp(8.0, -60.0), PI)
		extra["taxiles"] = tx["root"]
		extra["meroes"] = me["root"]


func _meeting(f: Node) -> void:
	# S28-S29: evening. Alexander rides out; Porus stands, tall and wounded; face to face
	var pf: Node3D = f.hero(f.world, "Porus", gp(0.0, 0.0), 0.0, 1.32)
	extra["porus"] = pf
	(pf.get_node("body/armR") as Node3D).rotation.x = -0.1
	# the wound: a white cloth bound round his right shoulder (K19)
	var bw := MB.new()
	bw._h = 2828
	bw.box(Vector3(0, -0.06, 0), Vector3(0.24, 0.16, 0.24), Color(0.96, 0.94, 0.88))
	bw.box(Vector3(-0.12, 0.02, 0), Vector3(0.3, 0.07, 0.26), Color(0.96, 0.94, 0.88), Transform3D(Basis(Vector3.BACK, 0.6), Vector3.ZERO))
	f.mi(pf.get_node("body/armR"), bw.commit())
	alex = f.rider(f.world, "Alexander", Color(0.09, 0.08, 0.09), gp(0.0, -5.2), PI, true, Kit.hero_gear(false, Kit.BLUE))
	if f.beat == "S29":
		# S29: Alexander on foot, leading Bucephalus, walks beside Porus (K19b); the rider is hidden
		(alex["root"] as Node3D).visible = false
		var aw: Node3D = f.hero(f.world, "Alexander", gp(-2.4, 0.0), 0.0, 1.0, Kit.hero_gear(false, Kit.BLUE))
		extra["alex_walk"] = aw
		var hn := Node3D.new()
		f.world.add_child(hn)
		f.mi(hn, Beasts.horse_mesh(Color(0.09, 0.08, 0.09), true))
		extra["led_horse"] = hn
		pf.position = gp(0.0, 0.0)
	var e := _ele(f, 3, 3, 1.2, gp(9.0, 9.0), 0.5)
	elephants.append(e)
	for i in 7:      # Alexander's escort; in S29 they stand off to the side, clear of the walk and the camera
		var cz := -16.0 - (i % 2) * 3.0 if f.beat == "S28" else 10.0 + (i % 2) * 3.0
		var cx := -12.0 + i * 4.0 if f.beat == "S28" else -26.0 - i * 3.5
		f.mi(f.world, Kit.cavalry("companion", 0, i), gp(cx, cz), PI if f.beat == "S28" else -PI / 2.0)
	f.rider(f.world, "Meroes", Color(0.42, 0.27, 0.16), gp(-6.0, 5.0), 0.2)
	block(f, "ind", [Troops.figure("archer", 1), Troops.figure("sword", 0)], gp(-8.0, 16.0), 14, 2, 1.8, 2.0, 0.0, 0.6, 21)
	_wreck(f, 14, 22)
	_dust(f, 8, Rect2(-120, -40, 240, 80), 23, 0.8)
	PP = gp(0.0, 0.0) + Vector3(0, 1.72 * 1.32, 0)


# ------------------------------------------------------------------ cameras
func keys(f: Node) -> Array:
	var d: float = f.dur()
	match f.beat:
		"S17":     # keeps pace with the charge (8.5 m/s) just outside the column, then lifts to show the whole column coming on
			return [[0.0, Vector3(-322.0, 3.2, 96.0), Vector3(-368.0, 2.0, 130.0), 44.0], [d * 0.6, Vector3(-320.0, 4.0, 96.0 - 8.5 * d * 0.6), Vector3(-368.0, 2.0, 130.0 - 8.5 * d * 0.6), 44.0], [d, Vector3(-312.0, 20.0, 30.0 - 8.5 * d), Vector3(-368.0, 0.0, 90.0 - 8.5 * d), 46.0]]
		"S18":
			return [[0.0, Vector3(-340.0, 4.0, 104.0), Vector3(-372.0, 1.6, 126.0), 44.0], [7.0, Vector3(-338.0, 8.0, 96.0), Vector3(-372.0, 1.5, 124.0), 44.0], [d, Vector3(-336.0, 17.0, 88.0), Vector3(-368.0, 0.0, 122.0), 46.0]]
		"S19":
			return [[0.0, PP + Vector3(-7.0, 0.6, -10.0), PP + Vector3(0, -0.4, 0), 36.0], [9.0, PP + Vector3(9.0, 1.4, -9.0), PP + Vector3(0, -0.4, 0), 36.0], [d, PP + Vector3(16.0, 9.0, 12.0), Vector3(-120.0, 2.0, LINE_Z - 10.0), 44.0]]
		"S20":
			return [[0.0, Vector3(-215.0, 6.0, 16.0), Vector3(-150.0, 3.0, LINE_Z + 2.0), 46.0], [d, Vector3(70.0, 8.0, 12.0), Vector3(150.0, 3.0, LINE_Z + 2.0), 46.0]]
		"S21":
			return [[0.0, Vector3(210.0, 70.0, -150.0), Vector3(280.0, 0.0, -10.0), 46.0], [9.0, Vector3(330.0, 86.0, -120.0), Vector3(300.0, 0.0, 30.0), 46.0], [d, Vector3(420.0, 96.0, 20.0), Vector3(270.0, 0.0, 70.0), 46.0]]
		"S22":
			# low, at ground level beside the point of impact, looking up at the elephants coming on (K16)
			# on the open flank, in the gap between the armies, looking along the front as the elephants hit it
			return [[0.0, Vector3(-140.0, 3.2, MAC_Z + 17.0), Vector3(-96.0, 4.0, MAC_Z + 10.0), 40.0], [d, Vector3(-133.0, 2.6, MAC_Z + 13.0), Vector3(-104.0, 4.2, MAC_Z + 3.0), 40.0]]
		"S23":
			return [[0.0, Vector3(-46.0, 7.0, MAC_Z - 18.0), Vector3(0.0, 3.0, MAC_Z + 10.0), 42.0], [d * 0.5, Vector3(-50.0, 9.0, MAC_Z + 26.0), Vector3(0.0, 3.0, MAC_Z + 10.0), 42.0], [d, Vector3(-8.0, 11.0, MAC_Z + 48.0), Vector3(0.0, 3.0, MAC_Z + 10.0), 42.0]]
		"S24":     # from the fight, rise backwards over the rout; on "Then the Greek camp crosses" sweep west to the river
			var tcr: float = f.t_word("Then the Greek camp") - 2.5
			return [[0.0, Vector3(-8.0, 11.0, MAC_Z + 48.0), Vector3(0.0, 3.0, MAC_Z + 10.0), 42.0], [6.0, Vector3(-14.0, 40.0, 40.0), Vector3(-30.0, 0.0, -40.0), 44.0], [maxf(tcr, 8.0), Vector3(-380.0, 30.0, 70.0), Vector3(-580.0, 0.0, 0.0), 44.0], [d, Vector3(-470.0, 13.0, 42.0), Vector3(-570.0, -1.0, -12.0), 40.0]]
		"S25":
			return [[0.0, PP + Vector3(-26.0, 5.0, -34.0), PP + Vector3(0, -1.5, 0), 40.0], [d + 3.0, PP + Vector3(-5.0, 0.6, -9.0), PP + Vector3(0, -0.3, 0), 33.0]]   # last key past the end: still moving at the cut
		"S26":
			return [[0.0, PP + Vector3(-7.0, 0.8, -11.0), PP + Vector3(0, -0.3, 0), 34.0], [d, PP + Vector3(8.5, 0.4, -9.5), PP + Vector3(0, -0.6, -1.0), 32.0]]
		"S27":
			return [[0.0, Vector3(-14.0, 3.2, -52.0), Vector3(-4.0, 2.4, -30.0), 42.0], [8.0, Vector3(14.0, 4.0, -34.0), PP + Vector3(0, -2.0, -6.0), 42.0], [d, Vector3(9.0, 4.2, 2.0), PP + Vector3(0, -2.2, -1.0), 38.0]]
		"S28":
			return [[0.0, Vector3(20.0, 3.4, -22.0), Vector3(0.0, 2.0, -6.0), 40.0], [d, Vector3(9.5, 2.4, -2.8), Vector3(0.0, 2.1, -2.6), 36.0]]
		"S29":
			# walk backwards ahead of the two kings as they come on (1 m/s toward -Z), then rise high over the field
			var tm: float = f.t_word("adds more land") - 1.5
			var zt := -1.0 * maxf(tm - 0.5, 0.0)
			return [[0.0, Vector3(-3.0, 2.6, -10.0), Vector3(-1.2, 2.0, 0.0), 38.0], [tm, Vector3(-4.0, 3.0, zt - 10.0), Vector3(-1.2, 2.0, zt), 38.0], [d, Vector3(8.0, 38.0, zt - 38.0), Vector3(-1.0, 0.0, zt - 4.0), 44.0]]
		"S30":
			return [[0.0, Vector3(-140.0, 30.0, -110.0), Vector3(-20.0, 0.0, 0.0), 46.0], [d, Vector3(-60.0, 36.0, -130.0), Vector3(40.0, 0.0, 10.0), 46.0]]
		"S38":
			return [[0.0, Vector3(70.0, 8.0, -34.0), Vector3(30.0, 2.0, 10.0), 44.0], [d, Vector3(84.0, 12.0, 40.0), Vector3(30.0, 2.0, 10.0), 44.0]]
	return [[0.0, Vector3(0, 40, -120), Vector3.ZERO, 46.0], [100.0, Vector3(0, 40, -120), Vector3.ZERO, 46.0]]


# ------------------------------------------------------------------ motion
func _bob(n: Node3D, x: float, z: float, t: float, ph: float, yaw: float, amp := 0.13) -> void:
	n.position = gp(x, z, absf(sin(t * 9.0 + ph)) * amp)
	n.rotation.y = yaw


func update(f: Node, t: float) -> void:
	var g: float = f.gt(t)
	var b: String = f.beat
	var d: float = f.dur()
	for e in elephants:
		Beasts.idle(e, g)
	if king.size() > 0:
		Beasts.idle(king, g)
	for du in dust:
		var mi: MeshInstance3D = du["mi"]
		var p: Vector3 = du["p"]
		mi.position = p + Vector3(sin(g * 0.3 + du["ph"]) * 3.0, 0.6 + sin(g * 0.5 + du["ph"]) * 0.6, g * 0.4 * sin(du["ph"]))
		mi.scale = Vector3.ONE * float(du["s"]) * (1.0 + 0.15 * sin(g * 0.7 + du["ph"]))
	_shots_update(t)
	match b:
		"S17":
			for m in movers:
				_bob(m["n"], m["x"], float(m["z"]) - 8.5 * t, t, m["ph"], 0.0)
				(m["n"] as Node3D).rotation.x = 0.03 * sin(t * 9.0 + m["ph"])
			_mud_update(t, 1.0)
		"S18":
			var tk: float = f.t_word("stick")
			for m in movers:
				var n: Node3D = m["n"]
				_mud_update(t, 1.0 - smoothstep(tk - 0.5, tk + 0.6, t))
				if m["kind"] == "chariot":
					var u := smoothstep(0.0, tk + 0.6, t)
					n.position = gp(m["x"], float(m["z"]) - 14.0 * u, -0.45 * u)
					n.rotation = Vector3(0.06 * u * sin(m["ph"]), 0.0, 0.16 * u * cos(m["ph"] * 2.0))
				else:
					var tf: float = f.t_word("About four hundred") + float(m["fall"]) - 3.0
					var k := smoothstep(tf, tf + 0.8, t)
					n.position = gp(m["x"], float(m["z"]) - 4.0 * smoothstep(0.0, 6.0, t), -1.2 * k)
					n.rotation = Vector3(0, sin(m["ph"]) * 0.6, 1.45 * k)
			var ts: float = f.t_word("son of Porus dies")
			var ks := smoothstep(ts - 0.2, ts + 0.7, t)
			var sf: Node3D = extra["sonfig"]
			sf.position = (extra["sonpos"] as Vector3) + Vector3(1.3 * ks, -0.8 * ks, 0.0)
			sf.rotation = Vector3(0.0, 0.0, -1.35 * ks)
			(blocks["greek"] as Node3D).position = gp(-360.0, -40.0 + 15.0 * maxf(0.0, t - 3.0)).move_toward(gp(-360.0, 150.0), 0.0)
			(blocks["greek"] as Node3D).position.z = minf(-40.0 + 15.0 * maxf(0.0, t - 3.0), 132.0)
		"S19":
			var tt: float = f.t_word("turns his army")
			var k2 := smoothstep(tt - 1.0, tt + 2.5, t)
			var kf: Node3D = king["king"]
			kf.get_node("body").rotation.y = lerpf(-1.0, 0.0, smoothstep(3.0, 7.0, t)) * (1.0 - k2 * 0.0)
			(blocks["rear"] as Node3D).position.x = -330.0 - 12.0 * k2
		"S21":
			var a: Node3D = blocks["alexcav"]
			var ua := smoothstep(1.0, 8.0, t)
			a.position = gp(lerpf(300.0, 300.0, ua), lerpf(MAC_Z, LINE_Z - 26.0, ua), absf(sin(t * 9.0)) * 0.1)
			var c: Node3D = blocks["coenus"]
			var tc: float = f.t_word("Coenus") - 0.5
			var uc := smoothstep(tc, d - 1.0, t)
			var path := [Vector3(120, 0, MAC_Z - 20.0), Vector3(380, 0, MAC_Z), Vector3(430, 0, 40.0), Vector3(380, 0, 110.0), Vector3(310, 0, 96.0)]
			var fi := uc * (path.size() - 1)
			var i0 := mini(int(fi), path.size() - 2)
			var p0: Vector3 = path[i0]
			var p1: Vector3 = path[i0 + 1]
			var pc := p0.lerp(p1, fi - i0)
			c.position = gp(pc.x, pc.z, absf(sin(t * 9.0 + 1.0)) * 0.1)
			c.rotation.y = atan2(-(p1.x - p0.x), -(p1.z - p0.z))
			var squeeze := smoothstep(tc + 4.0, d, t)
			(blocks["icavR"] as Node3D).position = gp(300.0 - 70.0 * squeeze, LINE_Z - 2.0 + 6.0 * squeeze)
			(blocks["charR"] as Node3D).position = gp(300.0 - 50.0 * squeeze, LINE_Z - 16.0 + 14.0 * squeeze)
		"S22":
			var u2 := smoothstep(0.5, d - 2.5, t)
			for e in elephants:
				var hm: Vector3 = e["home"]
				(e["root"] as Node3D).visible = absf(hm.x) < 125.0          # the two outermost would walk past the lens
				(e["root"] as Node3D).position = gp(hm.x, lerpf(hm.z, _el_front(e), u2))
				Beasts.walk(e, g, 2.4 * (1.0 - 0.6 * smoothstep(0.9, 1.0, u2)), 0.5)
				Beasts.trunk_up(e, 0.4 + 0.5 * u2)
			_knock_update(t, lerpf(0.5, d - 2.5, 0.86), false)
			var bend := smoothstep(d - 4.5, d, t)
			for i in 6:
				(blocks["phal%d" % i] as Node3D).position.z = MAC_Z - bend * (7.0 + 5.0 * sin(i * 1.9))
		"S23", "S24":
			var wild := 0.0 if b == "S23" else smoothstep(1.0, 6.0, t)
			for i in elephants.size():
				var e2: Dictionary = elephants[i]
				var hm2: Vector3 = e2["home"]
				var bz := _el_front(e2)
				var sway := sin(g * 0.5 + e2["ph"]) * 4.0
				var run := wild * (26.0 + 9.0 * (i % 5)) * maxf(0.0, t - 1.0 - (i % 4) * 0.8) * 0.35
				var dirx := sin(float(e2["ph"]) * 3.0)
				(e2["root"] as Node3D).position = gp(hm2.x + sway + dirx * run * 0.6, bz + sway * 0.5 + run)
				(e2["root"] as Node3D).rotation.y = lerp_angle(float(e2["yaw"]) + sin(g * 0.7 + e2["ph"]) * 0.5, PI + dirx * 0.7, wild)
				Beasts.walk(e2, g, 1.3 + 1.2 * wild, 0.4)
				Beasts.rear(e2, maxf(0.0, sin(g * 0.8 + e2["ph"] * 2.0)) * (0.7 if i % 3 == 0 else 0.0) * (1.0 - wild))
			for i in 6:
				(blocks["phal%d" % i] as Node3D).position.z = MAC_Z - 8.0 - 4.0 * sin(i * 1.9) + sin(g * 0.6 + i) * 1.5
			_knock_update(t, 0.0, true)
			if b == "S23":
				# the fight: elephants toss their trunks at the men around their feet
				for i in elephants.size():
					Beasts.trunk_up(elephants[i], 0.5 + 0.5 * sin(g * 1.7 + i))
			if b == "S24":
				var fh: Dictionary = extra["foothome"]
				var wild2 := smoothstep(2.0, 8.0, t)
				var fi2 := 0
				for k in fh.keys():
					var fb: Node3D = blocks[k]
					fb.position = (fh[k] as Vector3) + Vector3(sin(fi2 * 2.3) * 9.0, 0.0, 8.0 + 7.0 * cos(fi2 * 1.3)) * wild2
					fb.rotation.y = sin(fi2 * 1.7) * 0.7 * wild2
					fi2 += 1
				var tcx: float = f.t_word("Then the Greek camp") - 0.5
				# the camp's column wades across (waist deep in the water, x < -430) and a second column follows down to the bank
				var cx := -640.0 + 11.0 * maxf(0.0, t - (tcx - 3.0))
				(blocks["craterus"] as Node3D).position = Vector3(cx, lerpf(h(cx, -10.0), -0.8, river_k(cx)), -10.0)
				var cx2 := -790.0 + 8.0 * maxf(0.0, t - (tcx - 3.0))
				(blocks["craterus2"] as Node3D).position = Vector3(cx2, lerpf(h(cx2, 30.0), -0.8, river_k(cx2)), 30.0)
		"S25", "S26", "S27":
			var kf2: Node3D = king["king"]
			var throw := maxf(0.0, sin(g * 1.4))
			var rz := smoothstep(0.0, d, t) * (28.0 if b == "S25" else 34.0)
			(blocks["ring"] as Node3D).position = gp(70.0 - rz, 10.0, absf(sin(t * 7.0)) * 0.08)
			(blocks["ring2"] as Node3D).position = gp(-72.0 + rz, 14.0, absf(sin(t * 7.0 + 1.0)) * 0.08)
			if b == "S25":
				# a javelin leaves his hand at the top of each throw and flies at the horsemen closing in
				var cyc := g * 1.4 - (PI * 0.5 + 0.35)
				var rel: float = fposmod(cyc, TAU) / 1.4
				var jv: MeshInstance3D = extra["jav"]
				var uj := rel / 1.1
				jv.visible = uj <= 1.0
				var side := "ring" if posmod(int(floor(cyc / TAU)), 2) == 0 else "ring2"
				var ja := PP + Vector3(0.5, 0.3, 0.0)
				var jb := (blocks[side] as Node3D).position + Vector3(0, 1.5, 0)
				var uc := minf(uj, 1.0)
				var uc2 := minf(uj + 0.02, 1.0)
				var jp := ja.lerp(jb, uc) + Vector3(0, 6.0 * uc * (1.0 - uc), 0)
				var jp2 := ja.lerp(jb, uc2) + Vector3(0, 6.0 * uc2 * (1.0 - uc2), 0)
				jv.position = jp
				if jp2.distance_to(jp) > 0.001:
					jv.look_at(jp2, Vector3.UP)
			(kf2.get_node("body/armR") as Node3D).rotation.x = (0.4 + 2.2 * throw) if b == "S25" else 0.2
			kf2.get_node("body").rotation.y = sin(g * 0.6) * 0.3
			if b == "S26" or b == "S27":
				# the spear in his right shoulder; in S26 his elephant draws it out with its trunk and tosses it aside
				var sp: MeshInstance3D = extra["spear"]
				var th0: float = f.t_word("wounded") if b == "S26" else -10.0
				var tp0: float = f.t_word("Plutarch") if b == "S26" else -10.0
				var sh := kf2.global_position + Vector3(0.0, 1.35 * f.KING * 1.2, 0.0) + kf2.global_transform.basis.x * 0.35
				var pull := smoothstep(tp0 + 0.8, tp0 + 2.6, t)
				var tip := (king["root"] as Node3D).global_position + Vector3(0.0, 3.6, -4.2)
				var p0 := sh + Vector3(0.6, 0.5, -0.8)
				var aside := tip + Vector3(-4.0, -3.0, -2.0)
				var pos := p0.lerp(tip, smoothstep(0.0, 0.5, pull)).lerp(aside, smoothstep(0.5, 1.0, pull))
				sp.visible = (b == "S26") and t > th0 and pull < 0.999
				sp.position = pos
				sp.look_at(pos + Vector3(-0.6, -0.3, 0.8) if pull < 0.5 else pos + Vector3(-1.0, -1.2, -0.3), Vector3.UP)
			if b == "S26":
				var th: float = f.t_word("wounded")
				var hit := smoothstep(th, th + 0.5, t)
				kf2.get_node("body").rotation.x = 0.22 * hit
				(kf2.get_node("body/armR") as Node3D).rotation.x = -0.3 * hit
				var tp: float = f.t_word("Plutarch")
				Beasts.trunk_up(king, 0.9 * smoothstep(tp, tp + 1.5, t))
			if b == "S27":
				var tx: Node3D = extra["taxiles"]
				var tn: float = f.t_word("nearly spears")
				var back := smoothstep(tn, tn + 1.0, t)
				var zt := lerpf(-40.0, -8.0, smoothstep(0.5, tn, t)) - 60.0 * smoothstep(tn + 0.6, tn + 6.0, t)
				tx.position = gp(-6.0, zt, absf(sin(t * 9.0)) * 0.08)
				tx.rotation.y = lerp_angle(PI, 0.0, back)
				(kf2.get_node("body/armR") as Node3D).rotation.x = 2.4 * smoothstep(tn - 0.8, tn, t) * (1.0 - smoothstep(tn + 1.5, tn + 3.0, t))
				var me: Node3D = extra["meroes"]
				var tmr: float = f.t_word("Then Alexander sends")
				me.position = gp(8.0, lerpf(-60.0, -4.0, smoothstep(tmr, tmr + 5.0, t)), absf(sin(t * 9.0)) * 0.06 * (1.0 - smoothstep(tmr + 4.5, tmr + 5.0, t)))
				# "Porus stops, drinks some water, and comes": the left hand to the mouth, then the elephant kneels to let him down
				var tdk: float = f.t_word("drinks")
				var drink := smoothstep(tdk - 0.3, tdk + 0.6, t) * (1.0 - smoothstep(tdk + 2.2, tdk + 3.0, t))
				(kf2.get_node("body/armL") as Node3D).rotation.x = -2.3 * drink
				kf2.get_node("body").rotation.x = -0.15 * drink
				var tcm: float = f.t_word("and comes")
				var kneel := smoothstep(tcm - 0.2, tcm + 1.6, t)
				var kr: Node3D = king["root"]
				kr.position = (king["home"] as Vector3) + Vector3(0.0, -1.1 * kneel, 0.0)
				kr.rotation.x = 0.12 * kneel
		"S28", "S29":
			var ar: Node3D = alex["root"]
			if b == "S28":
				ar.position = gp(0.0, lerpf(-34.0, -5.2, smoothstep(0.5, 8.0, t)), absf(sin(t * 7.0)) * 0.05 * (1.0 - smoothstep(7.0, 8.0, t)))
			else:
				ar.position = gp(0.0, -5.2)
				# side by side: both walk toward -Z at about 1 m/s, legs and arms swinging; the elephant and attendants follow
				var tm2: float = f.t_word("adds more land") - 1.5
				var wz := -1.0 * clampf(t - 0.5, 0.0, maxf(tm2 - 0.5, 0.0)) - 0.6 * maxf(0.0, t - tm2)
				var walking := 1.0 if t > 0.5 else smoothstep(0.0, 0.5, t)
				var ph := t * 5.2
				var pf2: Node3D = extra["porus"]
				var aw2: Node3D = extra["alex_walk"]
				pf2.position = gp(0.0, wz, absf(sin(ph)) * 0.04)
				aw2.position = gp(-2.4, wz + 0.2, absf(sin(ph + 0.6)) * 0.04)
				pf2.rotation.y = 0.0
				aw2.rotation.y = 0.0
				for fig in [pf2, aw2]:
					var o := 0.0 if fig == pf2 else 0.6
					(fig.get_node("legL") as Node3D).rotation.x = 0.45 * sin(ph + o) * walking
					(fig.get_node("legR") as Node3D).rotation.x = -0.45 * sin(ph + o) * walking
					(fig.get_node("body/armL") as Node3D).rotation.x = -0.3 * sin(ph + o) * walking
				(aw2.get_node("body/armR") as Node3D).rotation.x = -0.9             # holding the reins
				var hn: Node3D = extra["led_horse"]
				hn.position = gp(-4.4, wz + 1.6, absf(sin(ph * 1.1)) * 0.05)
				hn.rotation.y = 0.0
				var e3: Dictionary = elephants[0]
				(e3["root"] as Node3D).position = gp(4.5, wz + 8.0)
				(e3["root"] as Node3D).rotation.y = 0.0
				Beasts.walk(e3, g, 0.9, 0.25)
				(blocks["ind"] as Node3D).position = gp(-8.0, 16.0 + wz)
