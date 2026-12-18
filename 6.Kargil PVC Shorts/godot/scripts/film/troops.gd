class_name Troops
extends RefCounted
## Crowd figures and camp props for Hydaspes, built in code with MB. Cheap meshes meant for MultiMesh crowds and riders.
## Accuracy (shot list): Indian infantry in white cotton, bare chests, long bows taller than a man, broad swords, light shields,
## no metal armour. Macedonians: blue cloaks and tunics, bronze helmets, small round shields, long pikes.
## Figures face -Z, feet at y 0 (riders: hips at y 0).

const WHITE := Color(0.94, 0.92, 0.86)
const SKIN := Color(0.44, 0.28, 0.18)
const SKIN_M := Color(0.78, 0.58, 0.44)
const GOLD := Color(1.0, 0.74, 0.12)
const SAFFRON := Color(0.98, 0.45, 0.04)
const BLUE := Color(0.08, 0.28, 0.8)
const BRONZE := Color(0.72, 0.52, 0.22)
const WOOD := Color(0.42, 0.29, 0.16)
const CANVAS := Color(0.95, 0.84, 0.6)

static var _cache := {}


static func _head(m: MB, y: float, skin: Color, turban: bool) -> void:
	m.ico(Vector3(0, y, 0), 0.14, skin, Vector3(1, 1.1, 1), 0.04)
	if turban:
		m.ico(Vector3(0, y + 0.12, 0), 0.16, WHITE, Vector3(1, 0.7, 1), 0.04)
	else:
		m.ico(Vector3(0, y + 0.09, 0.03), 0.14, Color(0.07, 0.05, 0.04), Vector3(1, 0.7, 1), 0.04)
		m.ico(Vector3(0, y + 0.2, 0.02), 0.07, Color(0.07, 0.05, 0.04))             # top-knot


static func _bow(m: MB, x: float) -> void:
	# long bow held upright in the left hand, lower tip near the ground
	var p := [Vector3(x, 0.12, -0.12), Vector3(x - 0.05, 0.6, -0.26), Vector3(x - 0.06, 1.1, -0.3), Vector3(x - 0.05, 1.6, -0.26), Vector3(x, 2.05, -0.12)]
	for i in 4:
		m.cyl(p[i], p[i + 1], 0.022, 0.022, 4, WOOD, false, false)
	m.cyl(p[0], p[4], 0.006, 0.006, 3, Color(0.85, 0.8, 0.7), false, false)


## kind: archer, sword, javelin (Indian foot); mahout, rider_bow, rider_jav (seated astride, hips at y 0); mac, mac_cloak (Macedonians)
static func figure(kind: String, variant := 0) -> ArrayMesh:
	var key := "%s_%d" % [kind, variant]
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = 500 + variant * 13 + kind.hash() % 97
	m.jit = 0.035
	var turban := variant % 2 == 0
	var skin := SKIN.lightened(0.04 * (variant % 3))
	match kind:
		"archer", "sword", "javelin":
			for s in [-1.0, 1.0]:
				m.box(Vector3(0.1 * s, 0.22, 0), Vector3(0.13, 0.44, 0.15), skin)                # shins
				m.box(Vector3(0.1 * s, 0.64, 0), Vector3(0.19, 0.44, 0.22), WHITE)              # dhoti
			m.box(Vector3(0, 0.88, 0), Vector3(0.44, 0.12, 0.28), SAFFRON if variant % 3 == 0 else WHITE)   # waist cloth
			m.box(Vector3(0, 1.17, 0), Vector3(0.42, 0.5, 0.26), skin)                          # bare chest
			m.box(Vector3(0, 1.2, -0.135), Vector3(0.09, 0.6, 0.02), WHITE, Transform3D(Basis(Vector3.BACK, deg_to_rad(32)), Vector3.ZERO))   # shoulder cloth
			_head(m, 1.6, skin, turban)
			if kind == "archer":
				m.cyl(Vector3(-0.26, 1.36, 0), Vector3(-0.34, 1.08, -0.26), 0.06, 0.05, 5, skin)
				m.cyl(Vector3(0.26, 1.36, 0), Vector3(0.3, 0.86, -0.04), 0.06, 0.05, 5, skin)
				_bow(m, -0.36)
				m.box(Vector3(0.12, 1.25, 0.18), Vector3(0.12, 0.5, 0.1), Color(0.5, 0.33, 0.18), Transform3D(Basis(Vector3.BACK, deg_to_rad(-18)), Vector3.ZERO))   # quiver
			elif kind == "sword":
				m.cyl(Vector3(-0.26, 1.36, 0), Vector3(-0.34, 1.02, -0.2), 0.06, 0.05, 5, skin)
				m.box(Vector3(-0.36, 1.0, -0.26), Vector3(0.42, 0.95, 0.05), Color(0.62, 0.47, 0.28))      # long hide shield
				m.box(Vector3(-0.36, 1.0, -0.29), Vector3(0.1, 0.1, 0.03), GOLD)
				m.cyl(Vector3(0.26, 1.36, 0), Vector3(0.36, 1.1, -0.22), 0.06, 0.05, 5, skin)
				m.box(Vector3(0.38, 1.55, -0.3), Vector3(0.09, 0.95, 0.025), Color(0.78, 0.8, 0.82), Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-14)), Vector3.ZERO))   # broad sword
			else:
				m.cyl(Vector3(-0.26, 1.36, 0), Vector3(-0.3, 0.86, -0.04), 0.06, 0.05, 5, skin)
				m.cyl(Vector3(0.26, 1.36, 0), Vector3(0.34, 1.12, -0.2), 0.06, 0.05, 5, skin)
				m.cyl(Vector3(0.36, 0.05, -0.2), Vector3(0.36, 2.3, -0.26), 0.02, 0.02, 4, WOOD, false, false)
				m.cone(Vector3(0.36, 2.3, -0.26), Vector3(0.36, 2.55, -0.27), 0.04, 4, Color(0.78, 0.8, 0.82))
		"mahout", "rider_bow", "rider_jav":
			for s in [-1.0, 1.0]:
				m.cyl(Vector3(0.12 * s, 0.0, 0), Vector3(0.5 * s, -0.28, -0.12), 0.1, 0.085, 5, WHITE)       # thighs down the flank
				m.cyl(Vector3(0.5 * s, -0.28, -0.12), Vector3(0.6 * s, -0.72, -0.08), 0.075, 0.06, 5, skin)
			m.box(Vector3(0, 0.08, 0), Vector3(0.44, 0.16, 0.3), SAFFRON if kind == "mahout" else WHITE)
			m.box(Vector3(0, 0.4, 0), Vector3(0.42, 0.52, 0.26), skin)
			m.box(Vector3(0, 0.44, -0.135), Vector3(0.09, 0.6, 0.02), WHITE, Transform3D(Basis(Vector3.BACK, deg_to_rad(32)), Vector3.ZERO))
			_head(m, 0.84, skin, true)
			if kind == "mahout":
				for s in [-1.0, 1.0]:
					m.cyl(Vector3(0.26 * s, 0.6, 0), Vector3(0.24 * s, 0.22, -0.3), 0.06, 0.05, 5, skin)
				m.cyl(Vector3(0.24, 0.2, -0.3), Vector3(0.3, 0.75, -0.55), 0.02, 0.02, 4, WOOD, false, false)   # goad
			elif kind == "rider_bow":
				m.cyl(Vector3(-0.26, 0.6, 0), Vector3(-0.36, 0.42, -0.3), 0.06, 0.05, 5, skin)
				m.cyl(Vector3(0.26, 0.6, 0), Vector3(0.28, 0.22, -0.1), 0.06, 0.05, 5, skin)
				var p := [Vector3(-0.4, -0.5, -0.3), Vector3(-0.46, 0.0, -0.44), Vector3(-0.47, 0.45, -0.48), Vector3(-0.46, 0.9, -0.44), Vector3(-0.4, 1.4, -0.3)]
				for i in 4:
					m.cyl(p[i], p[i + 1], 0.022, 0.022, 4, WOOD, false, false)
			else:
				m.cyl(Vector3(-0.26, 0.6, 0), Vector3(-0.28, 0.22, -0.1), 0.06, 0.05, 5, skin)
				m.cyl(Vector3(0.26, 0.6, 0), Vector3(0.36, 0.5, -0.26), 0.06, 0.05, 5, skin)
				for k in 3:
					m.cyl(Vector3(0.36 + k * 0.04, -0.4, -0.2), Vector3(0.38 + k * 0.05, 1.6, -0.34), 0.016, 0.016, 4, WOOD, false, false)
		"mac", "mac_cloak":
			for s in [-1.0, 1.0]:
				m.box(Vector3(0.1 * s, 0.3, 0), Vector3(0.14, 0.6, 0.16), SKIN_M)
				m.box(Vector3(0.1 * s, 0.18, -0.02), Vector3(0.15, 0.34, 0.17), BRONZE)         # greaves
			m.box(Vector3(0, 0.8, 0), Vector3(0.46, 0.4, 0.3), WHITE)                             # tunic skirt
			m.box(Vector3(0, 1.17, 0), Vector3(0.44, 0.5, 0.28), Color(0.9, 0.87, 0.78))        # linen armour
			m.box(Vector3(0, 0.98, 0), Vector3(0.46, 0.08, 0.3), BLUE)
			m.ico(Vector3(0, 1.6, 0), 0.14, SKIN_M, Vector3(1, 1.1, 1), 0.04)
			m.ico(Vector3(0, 1.7, 0.01), 0.165, BRONZE, Vector3(1, 0.85, 1.05), 0.03)           # helmet
			m.box(Vector3(0, 1.88, 0.02), Vector3(0.04, 0.14, 0.3), BLUE)                         # crest
			for s in [-1.0, 1.0]:
				m.cyl(Vector3(0.27 * s, 1.36, 0), Vector3(0.32 * s, 0.9, -0.08), 0.06, 0.05, 5, SKIN_M)
			if kind == "mac_cloak":
				m.box(Vector3(0, 1.05, 0.17), Vector3(0.5, 0.95, 0.05), BLUE, Transform3D(Basis(Vector3.RIGHT, deg_to_rad(6)), Vector3.ZERO))
			else:
				m.cyl(Vector3(-0.36, 1.1, -0.12), Vector3(-0.36, 1.1, -0.17), 0.3, 0.3, 8, BRONZE, true, true)   # small round shield
				m.cyl(Vector3(0.34, 0.02, -0.1), Vector3(0.34, 4.6, -0.3), 0.02, 0.018, 4, WOOD, false, false)   # sarissa (carried upright, about 4.6 m showing)
	_cache[key] = m.commit()
	return _cache[key]


static func tent(kind := 0) -> ArrayMesh:
	# ridge tent, long axis on Z. kind 0 plain, 1 blue stripe, 2 the king's tent (bigger, blue and gold)
	var key := "tent%d" % kind
	if not _cache.has(key):
		var m := MB.new()
		m._h = 600 + kind
		m.jit = 0.04
		var w := 2.2 if kind < 2 else 4.2
		var h := 2.3 if kind < 2 else 4.0
		var l := 3.6 if kind < 2 else 6.5
		var col: Color = CANVAS if kind < 2 else Color(0.9, 0.86, 0.74)
		var a := Vector3(-w, 0, -l)
		var b := Vector3(w, 0, -l)
		var c := Vector3(w, 0, l)
		var d := Vector3(-w, 0, l)
		var r0 := Vector3(0, h, -l * 0.86)
		var r1 := Vector3(0, h, l * 0.86)
		m.quad(a, d, r1, r0, col)
		m.quad(b, r0, r1, c, col.darkened(0.06))
		m.tri(a, r0, b, col.darkened(0.12))
		m.tri(d, c, r1, col.darkened(0.12))
		if kind >= 1:
			var sc: Color = BLUE if kind == 1 else Color(0.2, 0.25, 0.7)
			for s in [-1.0, 1.0]:
				var e0 := Vector3(w * 0.52 * s, h * 0.5, -l * 0.94)
				var e1 := Vector3(w * 0.52 * s, h * 0.5, l * 0.94)
				var f0 := Vector3(w * 0.4 * s, h * 0.62, -l * 0.93)
				var f1 := Vector3(w * 0.4 * s, h * 0.62, l * 0.93)
				m.quad(e0 + Vector3(0.02 * s, 0.02, 0), e1 + Vector3(0.02 * s, 0.02, 0), f1 + Vector3(0.02 * s, 0.02, 0), f0 + Vector3(0.02 * s, 0.02, 0), sc)
		if kind == 2:
			m.cyl(Vector3(0, h, 0), Vector3(0, h + 1.6, 0), 0.05, 0.05, 4, WOOD, false, false)
			m.tri(Vector3(0, h + 1.6, 0), Vector3(0, h + 1.1, 0), Vector3(0, h + 1.35, 1.3), Color(0.2, 0.25, 0.7))
			m.ico(Vector3(0, h + 1.65, 0), 0.12, GOLD)
		_cache[key] = m.commit()
	return _cache[key]


static func standard(kind := 0) -> ArrayMesh:
	# Indian standard: tall pole with a swallow-tailed pennant. 0 saffron, 1 gold
	var key := "std%d" % kind
	if not _cache.has(key):
		var m := MB.new()
		m._h = 610 + kind
		var col: Color = SAFFRON if kind == 0 else GOLD
		m.cyl(Vector3.ZERO, Vector3(0, 5.2, 0), 0.05, 0.04, 5, WOOD, false, false)
		m.ico(Vector3(0, 5.3, 0), 0.12, GOLD)
		m.tri(Vector3(0, 5.1, 0), Vector3(0, 4.1, 0), Vector3(1.9, 4.9, 0.1), col)
		m.tri(Vector3(0, 4.6, 0), Vector3(0, 4.1, 0), Vector3(1.7, 4.2, -0.1), col.darkened(0.1))
		_cache[key] = m.commit()
	return _cache[key]


static func fire_logs() -> ArrayMesh:
	if not _cache.has("logs"):
		var m := MB.new()
		m._h = 620
		for k in 5:
			var an := TAU * k / 5.0
			m.cyl(Vector3(cos(an) * 0.6, 0.05, sin(an) * 0.6), Vector3(-cos(an) * 0.15, 0.45, -sin(an) * 0.15), 0.09, 0.07, 5, Color(0.2, 0.13, 0.08))
		_cache["logs"] = m.commit()
	return _cache["logs"]


static func flame() -> ArrayMesh:
	if not _cache.has("flame"):
		var m := MB.new()
		m._h = 630
		m.jit = 0.0
		m.cone(Vector3(0, 0.1, 0), Vector3(0.05, 1.5, 0), 0.42, 6, Color(1.0, 0.55, 0.12))
		m.cone(Vector3(0.12, 0.1, 0.1), Vector3(0.2, 1.0, 0.12), 0.26, 5, Color(1.0, 0.8, 0.3))
		m.cone(Vector3(-0.14, 0.1, -0.08), Vector3(-0.22, 0.9, -0.1), 0.24, 5, Color(1.0, 0.42, 0.08))
		_cache["flame"] = m.commit()
	return _cache["flame"]


static func sacks() -> ArrayMesh:
	if not _cache.has("sacks"):
		var m := MB.new()
		m._h = 640
		for i in 9:
			var lvl := 0 if i < 5 else (1 if i < 8 else 2)
			var x := (i % 5) * 0.75 - 1.5 + lvl * 0.38 if lvl == 0 else ((i - 5) % 3) * 0.75 - 0.75 + (lvl - 1) * 0.38
			m.ico(Vector3(x, 0.3 + lvl * 0.5, m.rnd() * 0.3), 0.42, Color(0.72, 0.62, 0.42), Vector3(1.0, 0.7, 1.3), 0.1)
		_cache["sacks"] = m.commit()
	return _cache["sacks"]
