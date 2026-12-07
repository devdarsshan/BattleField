class_name Mtn
extends RefCounted
## Kashmir mountain props for Uri, built in code with MB (flat-shaded low-poly), matched to the approved Flow stills
## K01, K02, K10 and K16: faceted pines, grey-blue boulders, the stone sangar (Pakistani post) with a lit slit, and the
## launch-pad shelters of stacked stone, timber and blue tarpaulin. Props sit on y 0 and face -Z.

const STONE := [Color(0.33, 0.33, 0.34), Color(0.28, 0.28, 0.3), Color(0.38, 0.37, 0.36), Color(0.25, 0.26, 0.28)]
const PINE := [Color(0.09, 0.19, 0.08), Color(0.11, 0.22, 0.09), Color(0.08, 0.17, 0.08), Color(0.12, 0.24, 0.1)]
const BARK := Color(0.28, 0.2, 0.14)
const TIMBER := Color(0.42, 0.3, 0.19)
const TARP := Color(0.16, 0.3, 0.62)

static var _cache := {}


## Conifer: a thin trunk and four or five stacked faceted cones (K01's pines). About 9-14 m tall.
static func pine(seed: int) -> ArrayMesh:
	var key := "pine%d" % seed
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = seed * 4093 + 17
	m.jit = 0.06
	var g: Color = PINE[seed % 4]
	var h := 9.0 + float(seed % 3) * 2.2
	m.cyl(Vector3.ZERO, Vector3(0, h * 0.4, 0), 0.32, 0.22, 5, BARK)
	var tiers := 4 + seed % 2
	for i in tiers:
		var u := float(i) / tiers
		var base := h * (0.18 + 0.66 * u)
		var top := base + h * (0.42 - 0.12 * u)
		var r := 2.7 * (1.0 - 0.7 * u) * (0.9 + 0.2 * m.rnd())
		m.cone(Vector3(0, base, 0), Vector3(0, top, 0), r, 7, g.lightened(0.05 * (i % 2)))
	_cache[key] = m.commit()
	return _cache[key]


static func boulder(seed: int) -> ArrayMesh:
	var key := "rock%d" % seed
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = seed * 811 + 3
	m.jit = 0.08
	var c: Color = [Color(0.3, 0.31, 0.33), Color(0.26, 0.27, 0.3), Color(0.34, 0.34, 0.35)][seed % 3]
	m.ico(Vector3(0, 0.55, 0), 1.4, c, Vector3(1.25, 0.8, 1.0), 0.28)
	if seed % 2 == 0:
		m.ico(Vector3(1.1, 0.35, 0.5), 0.8, c.darkened(0.06), Vector3(1.1, 0.8, 1.0), 0.3)
	_cache[key] = m.commit()
	return _cache[key]


## A dark grass tuft (K01's foreground).
static func tuft(seed: int) -> ArrayMesh:
	var key := "tuft%d" % seed
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = seed * 271 + 5
	for i in 9:
		var an := m.rnd() * TAU
		var o := Vector3(cos(an), 0, sin(an)) * m.rnd() * 0.35
		var lean := Vector3(m.rnd() - 0.5, 0, m.rnd() - 0.5) * 0.6
		var hh := 0.35 + m.rnd() * 0.45
		m.tri(o + Vector3(-0.05, 0, 0), o + Vector3(0.05, 0, 0), o + lean + Vector3(0, hh, 0), Color(0.22, 0.25, 0.11).lerp(Color(0.3, 0.27, 0.15), m.rnd()))
	_cache[key] = m.commit()
	return _cache[key]


## A dark, bare, twiggy shrub (K01's thorny bushes).
static func shrub(seed: int) -> ArrayMesh:
	var key := "shrub%d" % seed
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = seed * 389 + 11
	var c := Color(0.1, 0.1, 0.09)
	for i in 10:
		var an := m.rnd() * TAU
		var tip := Vector3(cos(an) * (0.4 + m.rnd() * 0.5), 0.45 + m.rnd() * 0.7, sin(an) * (0.4 + m.rnd() * 0.5))
		m.cyl(Vector3(0, 0, 0), tip, 0.035, 0.01, 3, c, false, false)
		m.cyl(tip * 0.6, tip * 0.6 + Vector3(m.rnd() - 0.5, 0.4, m.rnd() - 0.5) * 0.5, 0.02, 0.006, 3, c, false, false)
	_cache[key] = m.commit()
	return _cache[key]


## A wall of stacked stones from a to b (on the ground), height h, thickness th.
static func _stone_wall(m: MB, a: Vector3, b: Vector3, h: float, th: float) -> void:
	var length := a.distance_to(b)
	var dir := (b - a) / length
	var rows := int(round(h / 0.36))
	for r in rows:
		var x := -0.25 * (r % 2)
		var y := (r + 0.5) * h / rows
		while x < length:
			var w := 0.55 + m.rnd() * 0.45
			var x1 := minf(x + w, length)
			if x1 - maxf(x, 0.0) > 0.12:
				var mid := a + dir * ((maxf(x, 0.0) + x1) * 0.5)
				var basis := Basis(Vector3.UP, atan2(-dir.z, dir.x))
				m.box(Vector3.ZERO, Vector3(x1 - maxf(x, 0.0) - 0.03, h / rows - 0.03, th * (0.92 + m.rnd() * 0.16)), STONE[int(m.rnd() * 97.0) % 4], Transform3D(basis, mid + Vector3(0, y, 0)))
			x = x1


## Sangar: the Pakistani post. Stacked stone walls about 6 x 4.5 m, a low flat roof of timber and earth,
## a firing slit in the front (-Z) wall. The lamp glow inside is added by the set (glow()).
static func sangar() -> ArrayMesh:
	if _cache.has("sangar"):
		return _cache["sangar"]
	var m := MB.new()
	m._h = 777
	m.jit = 0.04
	var hw := 3.0
	var hd := 2.25
	var h := 2.0
	_stone_wall(m, Vector3(-hw, 0, hd), Vector3(hw, 0, hd), h, 0.6)          # back
	_stone_wall(m, Vector3(-hw, 0, -hd), Vector3(-hw, 0, hd), h, 0.6)        # sides
	_stone_wall(m, Vector3(hw, 0, -hd), Vector3(hw, 0, hd), h, 0.6)
	_stone_wall(m, Vector3(-hw, 0, -hd), Vector3(-0.9, 0, -hd), h, 0.6)      # front, left of the door
	_stone_wall(m, Vector3(0.5, 0, -hd), Vector3(hw, 0, -hd), 1.15, 0.6)     # front, below the slit
	_stone_wall(m, Vector3(0.5, 1.55, -hd), Vector3(hw, 1.55, -hd), 0.45, 0.6)   # above the slit
	m.box(Vector3(-0.2, 1.85, -hd), Vector3(1.4, 0.3, 0.6), STONE[1])                 # lintel over the door
	m.box(Vector3(0, h + 0.15, 0), Vector3(2 * hw + 0.7, 0.3, 2 * hd + 0.7), Color(0.33, 0.27, 0.2))   # roof timbers
	m.box(Vector3(0, h + 0.42, 0), Vector3(2 * hw + 0.4, 0.26, 2 * hd + 0.4), Color(0.4, 0.36, 0.3))  # earth on the roof
	for i in 7:
		m.box(Vector3(-hw + 0.5 + i * 0.85, h + 0.6, -hd - 0.1 + m.rnd() * 0.3), Vector3(0.6, 0.18, 0.4), STONE[i % 4])   # weight stones
	m.box(Vector3(0, -0.05, 0), Vector3(2 * hw - 0.6, 0.1, 2 * hd - 0.6), Color(0.2, 0.17, 0.14))   # floor
	_cache["sangar"] = m.commit()
	return _cache["sangar"]


## The warm light seen through a sangar's door and slit (use with Film.flame_mat()-style emission).
static func sangar_glow() -> ArrayMesh:
	if _cache.has("sglow"):
		return _cache["sglow"]
	var m := MB.new()
	m.jit = 0.0
	var c := Color(1.0, 0.62, 0.26)
	m.box(Vector3(1.75, 1.35, -1.9), Vector3(2.4, 0.38, 0.06), c)     # slit
	m.box(Vector3(-0.2, 0.85, -1.85), Vector3(1.3, 1.6, 0.06), c)     # door
	_cache["sglow"] = m.commit()
	return _cache["sglow"]


## Launch-pad shelter (K02, K10): kind 0 = low stone walls with a blue tarpaulin roof on timber posts,
## kind 1 = a timber lean-to roofed with tarpaulin and branches.
static func shelter(kind := 0) -> ArrayMesh:
	var key := "shel%d" % kind
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = 900 + kind * 31
	m.jit = 0.05
	var hw := 2.2
	var hd := 1.7
	if kind == 0:
		_stone_wall(m, Vector3(-hw, 0, hd), Vector3(hw, 0, hd), 1.1, 0.45)
		_stone_wall(m, Vector3(-hw, 0, -hd), Vector3(-hw, 0, hd), 1.1, 0.45)
		_stone_wall(m, Vector3(hw, 0, -hd), Vector3(hw, 0, hd), 1.1, 0.45)
		for s in [-1.0, 1.0]:
			m.cyl(Vector3(hw * s, 0, -hd - 0.2), Vector3(hw * s, 1.7, -hd - 0.2), 0.08, 0.07, 5, TIMBER)
			m.cyl(Vector3(hw * s, 0, hd), Vector3(hw * s, 1.25, hd), 0.08, 0.07, 5, TIMBER)
		m.quad(Vector3(-hw - 0.4, 1.75, -hd - 0.6), Vector3(hw + 0.4, 1.75, -hd - 0.6), Vector3(hw + 0.4, 1.25, hd + 0.4), Vector3(-hw - 0.4, 1.25, hd + 0.4), TARP)
		m.quad(Vector3(-hw - 0.4, 1.73, -hd - 0.6), Vector3(-hw - 0.5, 1.0, -hd - 0.75), Vector3(hw + 0.5, 1.0, -hd - 0.75), Vector3(hw + 0.4, 1.73, -hd - 0.6), TARP.darkened(0.1))   # front flap
		for i in 4:
			m.box(Vector3(-hw + 0.6 + i * 1.2, 1.62 - 0.12 * i * 0.0, -0.3 + m.rnd() * 0.6), Vector3(0.4, 0.14, 0.3), STONE[i % 4], Transform3D(Basis(Vector3.RIGHT, 0.24), Vector3.ZERO))
	else:
		for s in [-1.0, 1.0]:
			m.cyl(Vector3(hw * s, 0, -hd), Vector3(hw * s, 1.9, -hd), 0.09, 0.08, 5, TIMBER)
		m.cyl(Vector3(-hw - 0.2, 1.9, -hd), Vector3(hw + 0.2, 1.9, -hd), 0.08, 0.08, 5, TIMBER)
		m.quad(Vector3(-hw - 0.3, 1.95, -hd - 0.2), Vector3(hw + 0.3, 1.95, -hd - 0.2), Vector3(hw + 0.3, 0.1, hd + 0.3), Vector3(-hw - 0.3, 0.1, hd + 0.3), TARP.lightened(0.06))
		for i in 6:
			var x := -hw + 0.3 + i * 0.8
			m.cyl(Vector3(x, 1.95, -hd - 0.1), Vector3(x + 0.2, 0.15, hd + 0.3), 0.05, 0.05, 4, BARK)   # branches over the tarp
		_stone_wall(m, Vector3(-hw, 0, -hd - 0.5), Vector3(-0.6, 0, -hd - 0.5), 0.5, 0.4)
	m.box(Vector3(0.4, 0.2, -hd - 1.2), Vector3(0.6, 0.4, 0.4), Color(0.18, 0.18, 0.2))      # a pack or crate
	_cache[key] = m.commit()
	return _cache[key]


## Kashmiri village house (K12): stone ground floor, timber upper storey, steep corrugated tin roof. Faces -Z.
static func house(seed: int) -> ArrayMesh:
	var key := "house%d" % seed
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = 300 + seed * 17
	m.jit = 0.04
	var hw := 3.2 + float(seed % 2) * 0.6
	var hd := 2.6
	_stone_wall(m, Vector3(-hw, 0, -hd), Vector3(hw, 0, -hd), 2.2, 0.5)
	_stone_wall(m, Vector3(-hw, 0, hd), Vector3(hw, 0, hd), 2.2, 0.5)
	_stone_wall(m, Vector3(-hw, 0, -hd), Vector3(-hw, 0, hd), 2.2, 0.5)
	_stone_wall(m, Vector3(hw, 0, -hd), Vector3(hw, 0, hd), 2.2, 0.5)
	m.box(Vector3(0, 3.3, 0), Vector3(2 * hw + 0.3, 2.2, 2 * hd + 0.3), Color(0.38, 0.27, 0.17))
	for i in 5:
		m.box(Vector3(-hw + 0.6 + i * (2 * hw - 1.2) / 4.0, 3.3, -hd - 0.17), Vector3(0.12, 2.2, 0.06), Color(0.28, 0.19, 0.12))
	var ridge := 6.2
	var tin := Color(0.4, 0.42, 0.46) if seed % 3 else Color(0.48, 0.3, 0.22)
	for sd in [-1.0, 1.0]:
		m.quad(Vector3(-hw - 0.5, ridge, 0), Vector3(hw + 0.5, ridge, 0), Vector3(hw + 0.5, 4.2, (hd + 0.8) * sd), Vector3(-hw - 0.5, 4.2, (hd + 0.8) * sd), tin)
		m.tri(Vector3(hw * sd, 4.4, -hd), Vector3(hw * sd, 4.4, hd), Vector3(hw * sd, ridge, 0), Color(0.38, 0.27, 0.17))
	m.box(Vector3(-1.0, 1.0, -hd - 0.27), Vector3(1.0, 2.0, 0.06), Color(0.25, 0.17, 0.1))
	_cache[key] = m.commit()
	return _cache[key]


## The lit window of a house (give it an unshaded warm material).
static func house_window() -> ArrayMesh:
	if _cache.has("hwin"):
		return _cache["hwin"]
	var m := MB.new()
	m.jit = 0.0
	m.box(Vector3(1.2, 3.4, -2.95), Vector3(0.9, 0.8, 0.05), Color(1.0, 0.72, 0.38))
	_cache["hwin"] = m.commit()
	return _cache["hwin"]


## Animals as small jointed groups so the head can lift. Returns {"root", "head"}; faces -Z. kind: dog or leopard.
static func animal(parent: Node3D, kind: String, pos: Vector3, yaw := 0.0) -> Dictionary:
	var root := Node3D.new()
	root.position = pos
	root.rotation.y = yaw
	parent.add_child(root)
	var m := MB.new()
	m._h = 11 if kind == "leopard" else 23
	var leopard := kind == "leopard"
	var fur := Color(0.78, 0.58, 0.25) if leopard else Color(0.42, 0.32, 0.22)
	var L := 1.5 if leopard else 0.85
	var H := 0.75 if leopard else 0.5
	m.box(Vector3(0, H, 0), Vector3(0.36 * L, 0.32 * L, L), fur)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			m.box(Vector3(0.12 * L * sx, H * 0.5, 0.38 * L * sz), Vector3(0.1 * L, H, 0.1 * L), fur.darkened(0.08))
	var tail: Array = [Vector3(0, H + 0.05, 0.5 * L), Vector3(0, H - 0.1, 0.9 * L), Vector3(0, H + 0.1, 1.25 * L)]
	if not leopard:
		tail = [Vector3(0, H + 0.05, 0.45 * L), Vector3(0, H + 0.3, 0.65 * L)]
	for i in tail.size() - 1:
		m.cyl(tail[i], tail[i + 1], 0.04 * L, 0.03 * L, 5, fur.darkened(0.05))
	if leopard:
		for i in 22:
			m.box(Vector3((m.rnd() - 0.5) * 0.3 * L, H + 0.165 * L * (0.6 + m.rnd() * 0.4), (m.rnd() - 0.5) * 0.9 * L), Vector3(0.07, 0.03, 0.07), Color(0.12, 0.09, 0.06))
	var body := MeshInstance3D.new()
	body.mesh = m.commit()
	root.add_child(body)
	var head := Node3D.new()
	head.position = Vector3(0, H + 0.1 * L, -0.5 * L)
	root.add_child(head)
	var hm := MB.new()
	hm._h = 5
	hm.box(Vector3(0, 0.05, -0.12 * L), Vector3(0.24 * L, 0.22 * L, 0.3 * L), fur)
	hm.box(Vector3(0, 0.0, -0.32 * L), Vector3(0.14 * L, 0.12 * L, 0.16 * L), fur.lightened(0.1) if leopard else fur.darkened(0.15))
	for sd in [-1.0, 1.0]:
		hm.box(Vector3(0.08 * L * sd, 0.2 * L, -0.08 * L), Vector3(0.06 * L, 0.1 * L, 0.04 * L), fur.darkened(0.2))
	var hmi := MeshInstance3D.new()
	hmi.mesh = hm.commit()
	head.add_child(hmi)
	return {"root": root, "head": head}
