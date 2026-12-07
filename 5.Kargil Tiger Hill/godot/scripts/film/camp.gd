class_name Camp
extends RefCounted
## Uri brigade camp props (set C), built in code with MB, matched to the approved Flow stills K04-K06:
## low barracks with corrugated tin roofs and lit windows, olive canvas army tents, timber watchtowers, olive army trucks,
## a wire perimeter fence, tall uncut grass, and the burnt-out tent frames of the morning after.
## Props sit on y 0; long axes along X unless noted.

const CANVAS := Color(0.27, 0.33, 0.19)
const TIN := Color(0.42, 0.45, 0.5)
const WALL := Color(0.5, 0.47, 0.4)
const TIMBER := Color(0.38, 0.27, 0.17)
const OLIVE := Color(0.24, 0.3, 0.16)
const SOOT := Color(0.06, 0.055, 0.05)

static var _cache := {}


## Barrack: 14 x 6 m, low walls, a gabled corrugated tin roof with ribs, a door and windows on the long sides.
static func barrack() -> ArrayMesh:
	if _cache.has("barrack"):
		return _cache["barrack"]
	var m := MB.new()
	m._h = 31
	m.jit = 0.03
	var hx := 7.0
	var hz := 3.0
	var wh := 2.6
	m.box(Vector3(0, wh * 0.5, 0), Vector3(2 * hx, wh, 2 * hz), WALL)
	m.box(Vector3(0, 0.15, 0), Vector3(2 * hx + 0.4, 0.3, 2 * hz + 0.4), Color(0.4, 0.38, 0.34))      # plinth
	# gable ends
	for s in [-1.0, 1.0]:
		m.tri(Vector3(hx * s, wh, -hz), Vector3(hx * s, wh, hz), Vector3(hx * s, wh + 1.3, 0), WALL.darkened(0.05))
	# roof: two pitches with ribs
	var ridge := wh + 1.35
	for s in [-1.0, 1.0]:
		m.quad(Vector3(-hx - 0.4, ridge, 0), Vector3(hx + 0.4, ridge, 0), Vector3(hx + 0.4, wh - 0.1, (hz + 0.6) * s), Vector3(-hx - 0.4, wh - 0.1, (hz + 0.6) * s), TIN)
		var x := -hx
		while x <= hx:
			m.box(Vector3(x, (ridge + wh) * 0.5 + 0.03, (hz + 0.6) * 0.5 * s), Vector3(0.05, 0.04, hz + 0.75), TIN.darkened(0.12), Transform3D(Basis(Vector3.RIGHT, atan2(1.45, hz + 0.6) * -s), Vector3.ZERO))
			x += 0.7
	m.box(Vector3(0, ridge + 0.04, 0), Vector3(2 * hx + 0.8, 0.08, 0.3), TIN.darkened(0.2))
	m.box(Vector3(-hx + 2.0, 1.0, -hz - 0.03), Vector3(1.0, 2.0, 0.06), Color(0.3, 0.22, 0.15))       # door
	_cache["barrack"] = m.commit()
	return _cache["barrack"]


## The windows of a barrack (give them a warm emissive material at night).
static func barrack_windows() -> ArrayMesh:
	if _cache.has("bwin"):
		return _cache["bwin"]
	var m := MB.new()
	m.jit = 0.0
	for s in [-1.0, 1.0]:
		for i in 4:
			m.box(Vector3(-3.0 + i * 2.6, 1.55, 3.03 * s), Vector3(0.9, 0.7, 0.04), Color(1.0, 0.75, 0.4))
	_cache["bwin"] = m.commit()
	return _cache["bwin"]


## Olive canvas army tent: ridge tent about 6 x 4.4 m, walls 1.4 m, ridge 2.8 m, door flap on -Z... (long axis X).
static func tent(variant := 0) -> ArrayMesh:
	var key := "tent%d" % variant
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = 70 + variant
	m.jit = 0.05
	var c := CANVAS.lightened(0.04 * (variant % 3))
	var hx := 3.0
	var hz := 2.2
	var wall := 1.4
	var ridge := 2.8
	for s in [-1.0, 1.0]:
		m.quad(Vector3(-hx, 0, hz * s), Vector3(hx, 0, hz * s), Vector3(hx, wall, hz * s), Vector3(-hx, wall, hz * s), c.darkened(0.06))      # side walls
		m.quad(Vector3(-hx - 0.15, ridge, 0), Vector3(hx + 0.15, ridge, 0), Vector3(hx + 0.15, wall - 0.05, (hz + 0.25) * s), Vector3(-hx - 0.15, wall - 0.05, (hz + 0.25) * s), c)   # roof
		# end walls
		m.quad(Vector3(hx * s, 0, -hz), Vector3(hx * s, 0, hz), Vector3(hx * s, wall, hz), Vector3(hx * s, wall, -hz), c.darkened(0.1))
		m.tri(Vector3(hx * s, wall, -hz), Vector3(hx * s, wall, hz), Vector3(hx * s, ridge, 0), c.darkened(0.1))
	m.quad(Vector3(-hx - 0.02, 0, -0.5), Vector3(-hx - 0.02, 0, 0.5), Vector3(-hx - 0.02, 1.9, 0.3), Vector3(-hx - 0.02, 1.9, -0.3), c.darkened(0.3))   # door flap
	for s in [-1.0, 1.0]:      # guy ropes and pegs
		for k in 3:
			var x := -2.0 + k * 2.0
			m.cyl(Vector3(x, wall, (hz + 0.2) * s), Vector3(x, 0.05, (hz + 1.1) * s), 0.012, 0.012, 3, Color(0.6, 0.56, 0.45), false, false)
	_cache[key] = m.commit()
	return _cache[key]


## What is left of a tent after the fire (K06): the black pole frame and a scorched floor.
static func tent_frame() -> ArrayMesh:
	if _cache.has("frame"):
		return _cache["frame"]
	var m := MB.new()
	m._h = 99
	m.jit = 0.08
	var hx := 3.0
	var hz := 2.2
	m.quad(Vector3(-hx - 0.6, 0.03, -hz - 0.6), Vector3(hx + 0.6, 0.03, -hz - 0.6), Vector3(hx + 0.6, 0.03, hz + 0.6), Vector3(-hx - 0.6, 0.03, hz + 0.6), Color(0.09, 0.08, 0.07))
	for x in [-hx, 0.0, hx]:
		m.cyl(Vector3(x, 0, 0), Vector3(x, 2.8, 0), 0.06, 0.05, 4, SOOT)
		for s in [-1.0, 1.0]:
			m.cyl(Vector3(x, 1.4, hz * s), Vector3(x, 2.8, 0), 0.04, 0.04, 4, SOOT)
			m.cyl(Vector3(x, 0, hz * s), Vector3(x, 1.4, hz * s), 0.04, 0.04, 4, SOOT)
	m.cyl(Vector3(-hx, 2.8, 0), Vector3(hx * 0.4, 2.6, 0), 0.05, 0.05, 4, SOOT)                    # ridge pole, broken
	m.cyl(Vector3(hx * 0.4, 2.6, 0), Vector3(hx, 1.2, 0.3), 0.05, 0.05, 4, SOOT)
	for i in 6:      # charred scraps of canvas
		m.box(Vector3(-2.4 + i * 0.9, 0.08, -1.0 + m.rnd() * 2.0), Vector3(0.7, 0.06, 0.5), Color(0.13, 0.12, 0.1))
	_cache["frame"] = m.commit()
	return _cache["frame"]


## Timber watchtower: four legs, platform at 5 m with a rail and a small tin roof.
static func watchtower() -> ArrayMesh:
	if _cache.has("tower"):
		return _cache["tower"]
	var m := MB.new()
	m._h = 55
	var hw := 1.2
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			m.cyl(Vector3(hw * sx * 1.25, 0, hw * sz * 1.25), Vector3(hw * sx, 5.0, hw * sz), 0.09, 0.08, 5, TIMBER)
	for y in [1.7, 3.4]:
		m.box(Vector3(0, y, -hw * 1.15), Vector3(2.6, 0.08, 0.08), TIMBER, Transform3D(Basis(Vector3.BACK, 0.6), Vector3.ZERO))
		m.box(Vector3(0, y, hw * 1.15), Vector3(2.6, 0.08, 0.08), TIMBER, Transform3D(Basis(Vector3.BACK, -0.6), Vector3.ZERO))
	m.box(Vector3(0, 5.05, 0), Vector3(2 * hw + 0.6, 0.15, 2 * hw + 0.6), TIMBER.darkened(0.1))
	for s in [-1.0, 1.0]:
		m.box(Vector3(0, 5.6, (hw + 0.25) * s), Vector3(2 * hw + 0.6, 0.9, 0.06), TIMBER)
		m.box(Vector3((hw + 0.25) * s, 5.6, 0), Vector3(0.06, 0.9, 2 * hw + 0.6), TIMBER)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			m.cyl(Vector3(hw * sx, 5.0, hw * sz), Vector3(hw * sx, 7.0, hw * sz), 0.05, 0.05, 4, TIMBER)
	m.quad(Vector3(-hw - 0.5, 7.1, -hw - 0.5), Vector3(hw + 0.5, 7.1, -hw - 0.5), Vector3(hw + 0.5, 6.8, hw + 0.5), Vector3(-hw - 0.5, 6.8, hw + 0.5), TIN)
	_cache["tower"] = m.commit()
	return _cache["tower"]


## Olive army truck, about 7 m long (cab at -X), canvas tilt over the back.
static func truck() -> ArrayMesh:
	if _cache.has("truck"):
		return _cache["truck"]
	var m := MB.new()
	m._h = 12
	m.jit = 0.03
	m.box(Vector3(0, 0.9, 0), Vector3(6.8, 0.25, 2.2), Color(0.12, 0.12, 0.12))                     # chassis
	m.box(Vector3(-2.6, 1.75, 0), Vector3(1.6, 1.5, 2.3), OLIVE)                                      # cab
	m.box(Vector3(-3.25, 1.35, 0), Vector3(0.5, 0.8, 2.2), OLIVE.darkened(0.1))                       # bonnet
	m.box(Vector3(-2.65, 2.1, 0), Vector3(1.5, 0.6, 2.32), Color(0.16, 0.2, 0.24))                    # windscreen band
	m.box(Vector3(1.0, 1.5, 0), Vector3(4.2, 1.0, 2.4), OLIVE.darkened(0.05))                         # load bed
	m.box(Vector3(1.0, 2.55, 0), Vector3(4.2, 1.2, 2.4), Color(0.3, 0.33, 0.2))                       # canvas tilt
	for x in [-2.6, 0.4, 2.2]:
		for s in [-1.0, 1.0]:
			m.cyl(Vector3(x, 0.5, 1.05 * s), Vector3(x, 0.5, 1.3 * s), 0.5, 0.5, 8, Color(0.08, 0.08, 0.08), true, true)
	m.box(Vector3(-3.52, 1.25, 0.75), Vector3(0.05, 0.2, 0.3), Color(1.0, 0.95, 0.75))                 # headlamps
	m.box(Vector3(-3.52, 1.25, -0.75), Vector3(0.05, 0.2, 0.3), Color(1.0, 0.95, 0.75))
	_cache["truck"] = m.commit()
	return _cache["truck"]


## Fence: posts every 3.5 m from a to b with three strands of wire.
static func fence(a: Vector3, b: Vector3) -> ArrayMesh:
	var m := MB.new()
	m._h = 3
	m.jit = 0.0
	var length := a.distance_to(b)
	var n := int(length / 3.5)
	var post := Color(0.3, 0.3, 0.3)
	for i in n + 1:
		var p := a.lerp(b, float(i) / n)
		m.cyl(p, p + Vector3(0, 2.2, 0), 0.05, 0.05, 4, post)
	for y in [0.6, 1.3, 2.0]:
		m.cyl(a + Vector3(0, y, 0), b + Vector3(0, y, 0), 0.015, 0.015, 3, Color(0.5, 0.5, 0.52), false, false)
	return m.commit()


## Tall uncut grass, 1.6-2.4 m (K04's perimeter grass the attackers came through).
static func tall_grass(seed: int) -> ArrayMesh:
	var key := "tg%d" % seed
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = seed * 433 + 9
	for i in 14:
		var an := m.rnd() * TAU
		var o := Vector3(cos(an), 0, sin(an)) * m.rnd() * 0.6
		var lean := Vector3(m.rnd() - 0.5, 0, m.rnd() - 0.5) * 0.7
		var hh := 1.6 + m.rnd() * 0.8
		var c := Color(0.25, 0.3, 0.13).lerp(Color(0.4, 0.38, 0.2), m.rnd())
		m.tri(o + Vector3(-0.06, 0, 0), o + Vector3(0.06, 0, 0), o + lean + Vector3(0, hh, 0), c)
		m.tri(o + Vector3(0, 0, -0.06), o + Vector3(0, 0, 0.06), o + lean * 0.8 + Vector3(0, hh * 0.9, 0), c.darkened(0.1))
	_cache[key] = m.commit()
	return _cache[key]


## A smoke puff (use with Film.smoke_mat()).
static func puff(seed: int, col: Color) -> ArrayMesh:
	var m := MB.new()
	m._h = seed * 17 + 1
	m.jit = 0.06
	m.ico(Vector3.ZERO, 1.0, col, Vector3(1.0, 0.85, 1.0), 0.25)
	return m.commit()


## A low stack of supply boxes.
static func crates() -> ArrayMesh:
	if _cache.has("crates"):
		return _cache["crates"]
	var m := MB.new()
	m._h = 8
	for i in 5:
		m.box(Vector3((i % 3) * 0.75 - 0.75, 0.3 + (i / 3) * 0.6, 0), Vector3(0.7, 0.55, 0.6), Color(0.35, 0.3, 0.18).darkened(0.05 * (i % 2)))
	_cache["crates"] = m.commit()
	return _cache["crates"]
