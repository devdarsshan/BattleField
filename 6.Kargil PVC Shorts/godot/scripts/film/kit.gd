class_name Kit
extends RefCounted
## More Hydaspes kit (2026-11-16): cavalry, chariot, levelled-pike soldier, hero gear, props. Built in code with MB.
## Everything faces -Z with feet at y 0 unless noted.

const WHITE := Color(0.94, 0.92, 0.86)
const SKIN := Color(0.44, 0.28, 0.18)
const SKIN_M := Color(0.78, 0.58, 0.44)
const GOLD := Color(1.0, 0.74, 0.12)
const SAFFRON := Color(0.98, 0.45, 0.04)
const BLUE := Color(0.08, 0.28, 0.8)
const BRONZE := Color(0.72, 0.52, 0.22)
const WOOD := Color(0.42, 0.29, 0.16)
const STEEL := Color(0.8, 0.82, 0.84)

static var _cache := {}


static func _torso(m: MB, o: Vector3, coat: Color, skin: Color, head_kind: int, seated := true) -> void:
	# head_kind 0 turban, 1 top-knot, 2 bronze helmet with blue crest
	m.box(o + Vector3(0, 0.4, 0), Vector3(0.42, 0.52, 0.26), coat)
	m.ico(o + Vector3(0, 0.84, 0), 0.14, skin, Vector3(1, 1.1, 1), 0.04)
	if head_kind == 0:
		m.ico(o + Vector3(0, 0.96, 0), 0.16, WHITE, Vector3(1, 0.7, 1), 0.04)
	elif head_kind == 1:
		m.ico(o + Vector3(0, 0.93, 0.03), 0.14, Color(0.07, 0.05, 0.04), Vector3(1, 0.7, 1), 0.04)
	else:
		m.ico(o + Vector3(0, 0.94, 0.01), 0.165, BRONZE, Vector3(1, 0.85, 1.05), 0.03)
		m.box(o + Vector3(0, 1.12, 0.02), Vector3(0.04, 0.14, 0.3), BLUE)
	if seated:
		for s in [-1.0, 1.0]:
			m.cyl(o + Vector3(0.12 * s, 0.05, 0), o + Vector3(0.36 * s, -0.3, -0.1), 0.1, 0.08, 5, coat if head_kind == 2 else WHITE)
			m.cyl(o + Vector3(0.36 * s, -0.3, -0.1), o + Vector3(0.4 * s, -0.75, -0.05), 0.07, 0.06, 5, skin)


## Horse and rider as one mesh (for MultiMesh cavalry). kind: companion (Macedonian), indian. gait 0 stand, 1 gallop.
static func cavalry(kind: String, gait := 0, variant := 0) -> ArrayMesh:
	var key := "cav_%s_%d_%d" % [kind, gait, variant]
	if not _cache.has(key):
		var m := MB.new()
		m._h = 700 + variant * 7 + gait
		m.jit = 0.035
		var coats := [Color(0.42, 0.27, 0.16), Color(0.2, 0.15, 0.12), Color(0.62, 0.5, 0.36)]
		var hc: Color = coats[variant % 3]
		var o := Vector3(0, 1.72, 0.1)
		if kind == "companion":
			Beasts.horse_into(m, hc, false, gait, Color(0.08, 0.28, 0.8, 1.0) if variant % 2 == 0 else Color(0, 0, 0, 0))
			_torso(m, o, Color(0.9, 0.87, 0.78), SKIN_M, 2)
			m.box(o + Vector3(0, 0.36, 0.2), Vector3(0.5, 0.8, 0.05), BLUE, Transform3D(Basis(Vector3.RIGHT, deg_to_rad(14)), Vector3.ZERO))
			for s in [-1.0, 1.0]:
				m.cyl(o + Vector3(0.27 * s, 0.6, 0), o + Vector3(0.32 * s, 0.25, -0.25), 0.06, 0.05, 5, SKIN_M)
			var tip := o + Vector3(0.36, 0.55, -2.3) if gait == 1 else o + Vector3(0.36, 2.3, -0.5)
			var butt := o + Vector3(0.36, 0.2, 0.9) if gait == 1 else o + Vector3(0.36, -0.6, 0.0)
			m.cyl(butt, tip, 0.022, 0.018, 4, WOOD, false, false)
			m.cone(tip, tip + (tip - butt).normalized() * 0.3, 0.04, 4, STEEL)
		else:
			Beasts.horse_into(m, hc, false, gait, Color(0.98, 0.45, 0.04, 1.0) if variant % 2 == 0 else Color(0, 0, 0, 0))
			_torso(m, o, SKIN, SKIN, variant % 2)
			m.box(o + Vector3(0, 0.44, -0.135), Vector3(0.09, 0.6, 0.02), WHITE, Transform3D(Basis(Vector3.BACK, deg_to_rad(32)), Vector3.ZERO))
			for s in [-1.0, 1.0]:
				m.cyl(o + Vector3(0.27 * s, 0.6, 0), o + Vector3(0.32 * s, 0.28, -0.22), 0.06, 0.05, 5, SKIN)
			m.cyl(o + Vector3(0.36, -0.3, 0.3), o + Vector3(0.36, 1.9, -0.6), 0.018, 0.018, 4, WOOD, false, false)
		_cache[key] = m.commit()
	return _cache[key]


## Heavy Indian chariot: four horses abreast, two big wheels, a driver and two archers.
static func chariot(gait := 0) -> ArrayMesh:
	var key := "chariot%d" % gait
	if not _cache.has(key):
		var m := MB.new()
		m._h = 720 + gait
		m.jit = 0.035
		var cols := [Color(0.42, 0.27, 0.16), Color(0.62, 0.5, 0.36), Color(0.2, 0.15, 0.12), Color(0.5, 0.33, 0.2)]
		for i in 4:
			m.xf = Transform3D(Basis.IDENTITY, Vector3(-1.35 + i * 0.9, 0, -2.6))
			Beasts.horse_into(m, cols[i], false, gait)
		m.xf = Transform3D.IDENTITY
		m.cyl(Vector3(0, 1.05, -2.2), Vector3(0, 0.9, 0.2), 0.06, 0.06, 5, WOOD, false, false)
		m.box(Vector3(0, 1.45, -2.9), Vector3(3.3, 0.08, 0.1), WOOD)
		m.box(Vector3(0, 0.95, 1.0), Vector3(1.9, 0.12, 1.7), Color(0.5, 0.33, 0.18))
		m.box(Vector3(0, 1.45, 0.2), Vector3(1.9, 0.9, 0.1), Color(0.6, 0.36, 0.16))
		for s in [-1.0, 1.0]:
			m.box(Vector3(0.95 * s, 1.35, 1.0), Vector3(0.08, 0.7, 1.7), Color(0.6, 0.36, 0.16))
			m.box(Vector3(0.95 * s, 1.72, 1.0), Vector3(0.1, 0.06, 1.75), GOLD)
			m.cyl(Vector3(1.05 * s, 0.85, 1.0), Vector3(1.17 * s, 0.85, 1.0), 0.85, 0.85, 12, Color(0.36, 0.24, 0.13), true, true)
			m.cyl(Vector3(1.17 * s, 0.85, 1.0), Vector3(1.22 * s, 0.85, 1.0), 0.16, 0.16, 6, GOLD, true, true)
		_torso(m, Vector3(0, 1.05, 0.5), SKIN, SKIN, 0, false)
		for s in [-1.0, 1.0]:
			_torso(m, Vector3(0.5 * s, 1.05, 1.3), SKIN, SKIN, 1, false)
			m.cyl(Vector3(0.75 * s, 0.9, 1.1), Vector3(0.8 * s, 2.9, 1.0), 0.02, 0.02, 4, WOOD, false, false)
		m.cyl(Vector3(-0.6, 1.0, 1.8), Vector3(-0.6, 4.6, 1.8), 0.04, 0.04, 4, WOOD, false, false)
		m.tri(Vector3(-0.6, 4.6, 1.8), Vector3(-0.6, 3.8, 1.8), Vector3(-0.6, 4.3, 3.2), SAFFRON)
		_cache[key] = m.commit()
	return _cache[key]


## Phalanx soldier with the sarissa levelled forward (the attack pose). The upright pose is Troops.figure("mac").
static func phalangite_low(variant := 0) -> ArrayMesh:
	var key := "pikelow%d" % variant
	if not _cache.has(key):
		var m := MB.new()
		m._h = 730 + variant
		m.jit = 0.035
		for s in [-1.0, 1.0]:
			m.box(Vector3(0.1 * s, 0.3, 0), Vector3(0.14, 0.6, 0.16), SKIN_M)
			m.box(Vector3(0.1 * s, 0.18, -0.02), Vector3(0.15, 0.34, 0.17), BRONZE)
		m.box(Vector3(0, 0.8, 0), Vector3(0.46, 0.4, 0.3), WHITE)
		m.box(Vector3(0, 1.17, 0), Vector3(0.44, 0.5, 0.28), Color(0.9, 0.87, 0.78))
		m.box(Vector3(0, 0.98, 0), Vector3(0.46, 0.08, 0.3), BLUE)
		m.ico(Vector3(0, 1.6, 0), 0.14, SKIN_M, Vector3(1, 1.1, 1), 0.04)
		m.ico(Vector3(0, 1.7, 0.01), 0.165, BRONZE, Vector3(1, 0.85, 1.05), 0.03)
		m.box(Vector3(0, 1.88, 0.02), Vector3(0.04, 0.14, 0.3), BLUE)
		m.cyl(Vector3(-0.3, 1.15, -0.2), Vector3(-0.3, 1.15, -0.25), 0.3, 0.3, 8, BRONZE, true, true)
		for s in [-1.0, 1.0]:
			m.cyl(Vector3(0.27 * s, 1.36, 0), Vector3(0.24 * s, 1.05, -0.3), 0.06, 0.05, 5, SKIN_M)
		var up := 0.25 * (variant % 3)
		m.cyl(Vector3(0.24, 1.0, 1.4), Vector3(0.24, 1.15 + up, -4.4), 0.02, 0.018, 4, WOOD, false, false)
		m.cone(Vector3(0.24, 1.15 + up, -4.4), Vector3(0.24, 1.16 + up, -4.7), 0.035, 4, STEEL)
		_cache[key] = m.commit()
	return _cache[key]


## Bronze cuirass, cloak and (optional) plumed helmet to hang on a Characters figure (add as a child of the figure).
static func hero_gear(helmet: bool, cloak: Color, with_cuirass := true) -> ArrayMesh:
	var key := "gear%s%s%s" % [helmet, cloak.to_html(), with_cuirass]
	if not _cache.has(key):
		var m := MB.new()
		m._h = 740
		m.jit = 0.03
		if with_cuirass:
			m.sphere(Vector3(0, 1.17, 0), 1.0, BRONZE, Vector3(0.235, 0.29, 0.17), 5, 8)
			m.box(Vector3(0, 0.93, 0), Vector3(0.42, 0.07, 0.3), GOLD)
			for s in [-1.0, 1.0]:
				m.ico(Vector3(0.22 * s, 1.42, 0), 0.085, BRONZE, Vector3(1.2, 0.7, 1.1))
		var rs: Array = []
		for i in 6:
			var u := i / 5.0
			var y := lerpf(1.46, 0.42, u)
			var w := lerpf(0.23, 0.36, u)
			var z := 0.13 + 0.16 * u + 0.03 * sin(u * 6.0)
			rs.append([Vector3(-w, y, z), Vector3(-w * 0.4, y, z + 0.05), Vector3(w * 0.4, y, z + 0.05), Vector3(w, y, z)])
		m.rings(rs, cloak)
		m.ico(Vector3(0.2, 1.45, -0.06), 0.045, GOLD)
		if not helmet:
			# wavy shoulder-length hair
			var hc := Color(0.5, 0.33, 0.14)
			m.ico(Vector3(0, 1.82, 0.02), 0.17, hc, Vector3(1.02, 0.8, 1.05), 0.08)
			m.ico(Vector3(0, 1.62, 0.1), 0.15, hc, Vector3(1.15, 1.2, 0.7), 0.1)
			m.ico(Vector3(0.05, 1.9, -0.08), 0.08, hc.lightened(0.08), Vector3(1.4, 0.7, 1.0), 0.1)
		if helmet:
			m.ico(Vector3(0, 1.83, -0.01), 0.175, BRONZE, Vector3(1, 0.9, 1.08), 0.02)
			m.box(Vector3(0, 2.04, 0.02), Vector3(0.05, 0.2, 0.42), Color(0.95, 0.94, 0.9))
			m.box(Vector3(0, 2.12, 0.04), Vector3(0.06, 0.1, 0.44), Color(0.75, 0.1, 0.08))
		_cache[key] = m.commit()
	return _cache[key]


static func cart() -> ArrayMesh:
	if not _cache.has("cart"):
		var m := MB.new()
		m._h = 750
		m.box(Vector3(0, 0.9, 0), Vector3(1.6, 0.12, 2.8), Color(0.45, 0.31, 0.17))
		for s in [-1.0, 1.0]:
			m.box(Vector3(0.8 * s, 1.2, 0), Vector3(0.08, 0.5, 2.8), Color(0.5, 0.34, 0.18))
			m.cyl(Vector3(0.88 * s, 0.7, 0.3), Vector3(0.98 * s, 0.7, 0.3), 0.7, 0.7, 10, Color(0.34, 0.23, 0.13), true, true)
		m.cyl(Vector3(0, 0.9, -1.4), Vector3(0, 0.6, -3.2), 0.05, 0.05, 4, WOOD, false, false)
		for i in 6:
			m.ico(Vector3((i % 2) * 0.7 - 0.35, 1.3 + (i / 4) * 0.4, (i % 3) * 0.8 - 0.8), 0.42, Color(0.74, 0.63, 0.42), Vector3(1.0, 0.7, 1.2), 0.1)
		_cache["cart"] = m.commit()
	return _cache["cart"]


static func altar() -> ArrayMesh:
	if not _cache.has("altar"):
		var m := MB.new()
		m._h = 760
		var st := Color(0.72, 0.68, 0.6)
		m.box(Vector3(0, 0.4, 0), Vector3(5.2, 0.8, 5.2), st.darkened(0.1))
		m.box(Vector3(0, 1.1, 0), Vector3(4.4, 0.6, 4.4), st)
		m.box(Vector3(0, 6.4, 0), Vector3(3.4, 10.0, 3.4), st.lightened(0.04))
		m.box(Vector3(0, 11.7, 0), Vector3(4.2, 0.6, 4.2), st)
		m.box(Vector3(0, 12.2, 0), Vector3(3.0, 0.5, 3.0), st.darkened(0.08))
		_cache["altar"] = m.commit()
	return _cache["altar"]


## A plain open river boat, about 9 m, long axis on X.
static func boat() -> ArrayMesh:
	if not _cache.has("boat"):
		var m := MB.new()
		m._h = 770
		var rs: Array = []
		for i in 9:
			var u := i / 8.0
			var x := lerpf(-4.5, 4.5, u)
			var b := 1.1 * sin(u * PI) + 0.08
			var rise := 0.5 * pow(absf(u - 0.5) * 2.0, 2.0)
			rs.append([Vector3(x, 0.75 + rise, -b), Vector3(x, 0.1 + rise, -b * 0.6), Vector3(x, -0.1 + rise, 0), Vector3(x, 0.1 + rise, b * 0.6), Vector3(x, 0.75 + rise, b)])
		m.rings(rs, Color(0.4, 0.27, 0.15))
		for i in 4:
			m.box(Vector3(-2.4 + i * 1.6, 0.5, 0), Vector3(0.25, 0.06, 1.7), Color(0.52, 0.37, 0.22))
		_cache["boat"] = m.commit()
	return _cache["boat"]


## Sandstone city wall piece (length on X) with a parapet.
static func wall(length := 30.0) -> ArrayMesh:
	var key := "wall%s" % length
	if not _cache.has(key):
		var m := MB.new()
		m._h = 780
		var st := Color(0.8, 0.64, 0.42)
		m.box(Vector3(0, 4.0, 0), Vector3(length, 8.0, 3.0), st)
		var n := int(length / 2.4)
		for i in n:
			m.box(Vector3(-length * 0.5 + 1.2 + i * 2.4, 8.5, -1.2), Vector3(1.3, 1.0, 0.6), st.lightened(0.05))
		_cache[key] = m.commit()
	return _cache[key]


## Towered gateway, opening on -Z.
static func gate() -> ArrayMesh:
	if not _cache.has("gate"):
		var m := MB.new()
		m._h = 790
		var st := Color(0.82, 0.66, 0.43)
		for s in [-1.0, 1.0]:
			m.box(Vector3(6.5 * s, 7.0, 0), Vector3(6.0, 14.0, 6.0), st)
			m.box(Vector3(6.5 * s, 14.5, 0), Vector3(7.0, 1.0, 7.0), st.lightened(0.05))
			for k in 3:
				m.box(Vector3(6.5 * s + (k - 1) * 2.4, 15.5, -3.0), Vector3(1.3, 1.0, 0.7), st.lightened(0.05))
			m.cone(Vector3(6.5 * s, 15.0, 0), Vector3(6.5 * s, 19.0, 0), 3.2, 8, Color(0.7, 0.3, 0.16))
			m.box(Vector3(3.3 * s, 4.5, -3.2), Vector3(0.3, 9.0, 3.4), Color(0.4, 0.26, 0.14))     # open door leaf
		m.box(Vector3(0, 11.0, 0), Vector3(7.0, 4.0, 4.0), st.darkened(0.04))
		m.box(Vector3(0, 9.2, -2.05), Vector3(7.0, 0.5, 0.2), GOLD)
		_cache["gate"] = m.commit()
	return _cache["gate"]


static func dust() -> ArrayMesh:
	if not _cache.has("dust"):
		var m := MB.new()
		m._h = 800
		m.jit = 0.03
		for sp in [[Vector3(0, 0, 0), 1.0], [Vector3(0.9, -0.1, 0.3), 0.8], [Vector3(-0.8, 0.0, -0.4), 0.85], [Vector3(0.2, 0.6, -0.2), 0.7]]:
			m.sphere(sp[0], sp[1], Color(0.82, 0.72, 0.55), Vector3.ONE, 4, 6)
		_cache["dust"] = m.commit()
	return _cache["dust"]


static func torch_flame() -> ArrayMesh:
	if not _cache.has("tflame"):
		var m := MB.new()
		m.jit = 0.0
		m.cyl(Vector3(0, -0.9, 0), Vector3(0, 0, 0), 0.03, 0.045, 4, WOOD, false, false)
		m.cone(Vector3(0, 0, 0), Vector3(0.02, 0.5, 0), 0.13, 5, Color(1.0, 0.6, 0.15))
		_cache["tflame"] = m.commit()
	return _cache["tflame"]
