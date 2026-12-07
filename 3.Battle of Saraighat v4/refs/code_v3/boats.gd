class_name Boats
extends RefCounted
## Ahom war boats (long, narrow, many rowers), Mughal war ships (big, high-sided, cannon rows), simple figures. Built with MB.
## Boats are built along +X (bow at +X), origin on the waterline.

static var _cache := {}
const WHITE := Color(0.95, 0.93, 0.88)
const RED := Color(0.78, 0.12, 0.09)
const SKIN := Color(0.58, 0.39, 0.27)
const GREEN := Color(0.14, 0.46, 0.22)


static func _w(t: float, B: float) -> float:
	return B * 0.5 * pow(maxf(1.0 - pow(absf(t), 2.6), 0.0), 0.55) + 0.03


static func hull(m: MB, L: float, B: float, D: float, rise_bow: float, rise_stern: float, out: Color, inn: Color, band := Color(0, 0, 0, 0), deck := -1.0) -> void:
	var N := 18
	var outer: Array = []
	var inner: Array = []
	var rim_o: Array = []
	var rim_i: Array = []
	for i in N + 1:
		var t := -1.0 + 2.0 * i / N
		var x := t * L * 0.5
		var w := _w(t, B)
		var rise := rise_bow if t > 0.0 else rise_stern
		var yt := D * 0.5 + rise * pow(absf(t), 3.0)
		var yb := -D * 0.5 + D * 0.35 * pow(absf(t), 2.0)
		var hgt := yt - yb
		outer.append([Vector3(x, yt, -w), Vector3(x, yt - hgt * 0.3, -w * 0.97), Vector3(x, yb + hgt * 0.25, -w * 0.8),
			Vector3(x, yb + 0.03, -w * 0.4), Vector3(x, yb - 0.05, 0), Vector3(x, yb + 0.03, w * 0.4),
			Vector3(x, yb + hgt * 0.25, w * 0.8), Vector3(x, yt - hgt * 0.3, w * 0.97), Vector3(x, yt, w)])
		var fy := yb + 0.22 if deck < 0.0 else yt - deck
		inner.append([Vector3(x, yt - 0.02, -w * 0.9), Vector3(x, fy, -w * 0.5), Vector3(x, fy, w * 0.5), Vector3(x, yt - 0.02, w * 0.9)])
		rim_o.append([Vector3(x, yt, -w), Vector3(x, yt, w)])
		rim_i.append([Vector3(x, yt - 0.02, -w * 0.9), Vector3(x, yt - 0.02, w * 0.9)])
	var hull_rings: Array = []
	var band_l: Array = []
	var band_r: Array = []
	for r in outer:
		hull_rings.append(r.slice(1, 8))
		band_l.append(r.slice(0, 2))
		band_r.append(r.slice(7, 9))
	m.rings(hull_rings, out)
	var bc := band if band.a > 0.0 else out
	m.rings(band_l, bc)
	m.rings(band_r, bc)
	m.rings(inner, inn)
	for i in N:
		m.quad(rim_o[i][0], rim_o[i + 1][0], rim_i[i + 1][0], rim_i[i][0], out.lightened(0.12))
		m.quad(rim_o[i][1], rim_o[i + 1][1], rim_i[i + 1][1], rim_i[i][1], out.lightened(0.12))


static func ahom_hull(L := 13.0) -> ArrayMesh:
	var key := "ahom%s" % L
	if not _cache.has(key):
		var m := MB.new()
		m._h = 41
		var B := 1.75 * L / 13.0 if L < 13 else 1.75
		hull(m, L, B, 1.0, 0.75, 0.6, Color(0.30, 0.2, 0.13), Color(0.46, 0.33, 0.21))
		var n := int(L / 1.7)
		for i in n:
			var x := -L * 0.40 + i * (L * 0.8 / maxf(n - 1, 1))
			m.box(Vector3(x, 0.1, 0), Vector3(0.28, 0.07, B * 0.92), Color(0.5, 0.36, 0.22))
		m.box(Vector3(-L * 0.38, 0.45, 0), Vector3(2.4, 0.12, B * 0.85), Color(0.5, 0.36, 0.22))      # small stern platform
		_cache[key] = m.commit()
	return _cache[key]


static func rower_mesh() -> ArrayMesh:
	# seated, facing +X, origin at the hip so the torso can rock with the stroke
	if not _cache.has("rower"):
		var m := MB.new()
		m._h = 17
		m.jit = 0.03
		m.box(Vector3(0.28, 0.0, 0), Vector3(0.55, 0.2, 0.3), WHITE)                  # thighs
		m.box(Vector3(0.55, -0.22, 0), Vector3(0.18, 0.4, 0.28), SKIN)              # shins
		m.box(Vector3(0.0, 0.42, 0), Vector3(0.3, 0.7, 0.42), SKIN)                 # bare chest
		m.box(Vector3(0.0, 0.1, 0), Vector3(0.34, 0.14, 0.46), RED)                 # sash
		m.ico(Vector3(0.04, 0.95, 0), 0.14, SKIN, Vector3(1, 1.1, 1), 0.04)
		m.ico(Vector3(0.03, 1.06, 0), 0.15, WHITE, Vector3(1, 0.65, 1), 0.04)
		m.box(Vector3(0.03, 1.0, 0), Vector3(0.3, 0.05, 0.3), RED)
		for s in [-1, 1]:
			m.cyl(Vector3(0.0, 0.7, 0.24 * s), Vector3(0.52, 0.42, 0.18 * s), 0.06, 0.05, 5, SKIN)
		_cache["rower"] = m.commit()
	return _cache["rower"]


static func oar_mesh(length := 4.2) -> ArrayMesh:
	var key := "oar%s" % length
	if not _cache.has(key):
		var m := MB.new()
		m._h = 23
		m.jit = 0.02
		m.cyl(Vector3(0, 0, -1.0), Vector3(0, -0.15, length), 0.045, 0.04, 5, Color(0.5, 0.36, 0.2))
		m.box(Vector3(0, -0.17, length + 0.45), Vector3(0.1, 0.03, 1.0), Color(0.58, 0.42, 0.24))
		_cache[key] = m.commit()
	return _cache[key]


static func figure_mesh(kind: String) -> ArrayMesh:
	# a cheap standing figure for crowds and deck crews, origin at the feet, facing -Z
	var key := "fig_" + kind
	if not _cache.has(key):
		var m := MB.new()
		m._h = 61
		var coat := WHITE
		var trim := RED
		var turban := WHITE
		var band := RED
		var skin := SKIN
		var bare := false
		match kind:
			"mughal":
				coat = Color(0.2, 0.52, 0.28)
				trim = Color(0.93, 0.9, 0.82)
				turban = Color(0.18, 0.5, 0.26)
				band = Color(0.9, 0.85, 0.7)
				skin = Color(0.62, 0.43, 0.3)
			"ahom_bare":
				bare = true
		m.box(Vector3(-0.1, 0.4, 0), Vector3(0.17, 0.8, 0.2), coat)
		m.box(Vector3(0.1, 0.4, 0), Vector3(0.17, 0.8, 0.2), coat)
		m.box(Vector3(0, 1.1, 0), Vector3(0.44, 0.65, 0.28), skin if bare else coat)
		m.box(Vector3(0, 0.82, 0), Vector3(0.46, 0.12, 0.3), trim)
		m.box(Vector3(0, 1.15, -0.15), Vector3(0.1, 0.55, 0.02), trim, Transform3D(Basis(Vector3.BACK, deg_to_rad(30)), Vector3.ZERO))
		m.ico(Vector3(0, 1.64, 0), 0.14, skin, Vector3(1, 1.1, 1), 0.04)
		m.ico(Vector3(0, 1.76, 0), 0.155, turban, Vector3(1, 0.7, 1), 0.04)
		m.box(Vector3(0, 1.7, 0), Vector3(0.32, 0.05, 0.32), band)
		for s in [-1, 1]:
			m.cyl(Vector3(0.27 * s, 1.35, 0), Vector3(0.3 * s, 0.78, -0.05), 0.065, 0.05, 5, skin if bare or kind != "mughal" else coat)
		_cache[key] = m.commit()
	return _cache[key]


static func ship_mesh() -> ArrayMesh:
	if not _cache.has("ship"):
		var m := MB.new()
		m._h = 77
		var L := 30.0
		var B := 8.0
		var D := 4.0
		hull(m, L, B, D, 1.4, 3.4, Color(0.34, 0.22, 0.14), Color(0.45, 0.33, 0.2), GREEN, 1.0)
		# cannon rows: barrels poking through ports, both sides
		for i in 9:
			var x := -L * 0.28 + i * (L * 0.56 / 8.0)
			var w := _w(x / (L * 0.5), B)
			var y := D * 0.5 - 1.3 + 0.15 * pow(absf(x / (L * 0.5)), 3.0) * 3.0
			for s in [-1, 1]:
				m.box(Vector3(x, y, s * (w + 0.02)), Vector3(0.9, 0.7, 0.08), Color(0.08, 0.06, 0.05))
				m.cyl(Vector3(x, y, s * (w - 0.2)), Vector3(x, y, s * (w + 0.75)), 0.2, 0.17, 6, Color(0.12, 0.12, 0.13))
		# stern cabin
		m.box(Vector3(-L * 0.34, D * 0.5 + 3.4 * 0.33 + 1.5, 0), Vector3(7.0, 2.8, B * 0.75), Color(0.5, 0.36, 0.22))
		m.box(Vector3(-L * 0.34, D * 0.5 + 3.4 * 0.33 + 3.1, 0), Vector3(7.8, 0.4, B * 0.85), Color(0.2, 0.46, 0.25))
		m.box(Vector3(-L * 0.34 + 3.6, D * 0.5 + 3.4 * 0.33 + 1.4, 0), Vector3(0.1, 1.5, 1.4), Color(0.12, 0.08, 0.06))
		# mast, yard, square sail, green pennant
		var mx := L * 0.05
		m.cyl(Vector3(mx, 0.6, 0), Vector3(mx, 16.5, 0), 0.28, 0.16, 6, Color(0.4, 0.28, 0.17))
		m.cyl(Vector3(mx, 13.0, -4.6), Vector3(mx, 13.0, 4.6), 0.14, 0.14, 5, Color(0.4, 0.28, 0.17))
		var sc := Color(0.98, 0.93, 0.8)
		var cols := [-4.4, -1.5, 1.5, 4.4]
		var puff := [0.0, 0.9, 0.9, 0.0]
		for k in 3:
			m.quad(Vector3(mx + puff[k], 12.9, cols[k]), Vector3(mx + puff[k + 1], 12.9, cols[k + 1]),
				Vector3(mx + puff[k + 1] * 0.6, 5.2, cols[k + 1] * 0.9), Vector3(mx + puff[k] * 0.6, 5.2, cols[k] * 0.9), sc.darkened(0.04 * k))
		m.tri(Vector3(mx, 16.5, 0), Vector3(mx, 15.0, 0), Vector3(mx - 3.4, 15.7, 0.3), GREEN)
		# deck crew: green-coated soldiers along both rails
		var fm := figure_mesh("mughal")
		_cache["ship_fm"] = fm
		_cache["ship"] = m.commit()
	return _cache["ship"]


static func ship_oar() -> ArrayMesh:
	return oar_mesh(8.5)


# ---------------------------------------------------------------- node builders
static func _mi(parent: Node3D, mesh: Mesh, pos := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = pos
	parent.add_child(mi)
	return mi


static func ahom_boat(parent: Node3D, L := 13.0, seed := 0, rowers := true) -> Dictionary:
	# returns {"root": Node3D, "oars": [{"oar": Node3D, "rower": Node3D, "phase": float, "side": int}]}
	var root := Node3D.new()
	parent.add_child(root)
	_mi(root, ahom_hull(L))
	var rng := RandomNumberGenerator.new()
	rng.seed = seed + 5
	var oars: Array = []
	var pairs := int(L / 1.9)
	var B := 1.75 * L / 13.0 if L < 13 else 1.75
	if rowers:
		for i in pairs:
			var x := -L * 0.30 + i * (L * 0.6 / maxf(pairs - 1, 1))
			for s in [-1, 1]:
				var rw := Node3D.new()
				rw.position = Vector3(x, 0.27, s * B * 0.22)
				root.add_child(rw)
				_mi(rw, rower_mesh())
				var oar := Node3D.new()
				oar.position = Vector3(x + 0.15, 0.62, s * B * 0.48)
				if s < 0:
					oar.rotation.y = PI
				root.add_child(oar)
				_mi(oar, oar_mesh(4.2 * L / 13.0 if L < 13 else 4.2))
				oars.append({"oar": oar, "rower": rw, "phase": rng.randf() * 0.15, "side": s, "base_y": oar.rotation.y})
	return {"root": root, "oars": oars}


static func ship(parent: Node3D, seed := 0) -> Dictionary:
	var root := Node3D.new()
	parent.add_child(root)
	_mi(root, ship_mesh())
	var rng := RandomNumberGenerator.new()
	rng.seed = seed + 11
	# deck crew
	var fm := figure_mesh("mughal")
	var L := 30.0
	var B := 8.0
	for i in 7:
		var x := -L * 0.25 + i * 3.8
		for s in [-1, 1]:
			var f := _mi(root, fm, Vector3(x + rng.randf_range(-0.5, 0.5), 3.0, s * (_w(x / (L * 0.5), B) - 0.9)))
			f.rotation.y = rng.randf_range(-0.4, 0.4) + (0.0 if s > 0 else PI)
			f.scale = Vector3.ONE * rng.randf_range(0.95, 1.1)
	var oars: Array = []
	for i in 9:
		var x := -L * 0.28 + i * (L * 0.56 / 8.0)
		for s in [-1, 1]:
			var oar := Node3D.new()
			oar.position = Vector3(x, 0.8, s * (_w(x / (L * 0.5), B) + 0.05))
			oar.rotation.y = 0.0 if s > 0 else PI
			root.add_child(oar)
			_mi(oar, ship_oar())
			oars.append({"oar": oar, "rower": null, "phase": rng.randf() * 0.1, "side": s, "base_y": oar.rotation.y, "long": true})
	return {"root": root, "oars": oars}


static func animate(oars: Array, t: float, rate := 0.85, amp := 0.42) -> void:
	for o in oars:
		var ph: float = TAU * (rate * t + o["phase"])
		var oar: Node3D = o["oar"]
		var s := float(o["side"])
		var amp_k := 0.5 if o.has("long") else 1.0
		oar.rotation.y = o["base_y"] + s * sin(ph) * amp * amp_k
		oar.rotation.x = -(0.12 + 0.2 * cos(ph))
		if o["rower"] != null:
			(o["rower"] as Node3D).rotation.z = sin(ph + 0.4) * 0.28


static func rest_oars(oars: Array) -> void:
	# oars raised and swept back: boat waiting at the bank
	for o in oars:
		var oar: Node3D = o["oar"]
		oar.rotation.y = o["base_y"] + float(o["side"]) * 0.75
		oar.rotation.x = -0.75
