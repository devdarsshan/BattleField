class_name Beasts
extends RefCounted
## War elephants and horses for Hydaspes, built in code with MB (flat-shaded low-poly).
## Accuracy (shot list): Asian elephants, NO towers. A driver sits on the neck, one or two fighters sit behind on a cloth.
## An elephant faces -Z, feet at y 0, about 3.0 m at the shoulder at scale 1.
## elephant() returns the animated nodes (head, ears, trunk, legs, tail) plus "seat" and "neck" mounts for riders.

const HIDE := [Color(0.37, 0.36, 0.42), Color(0.43, 0.4, 0.43), Color(0.32, 0.32, 0.39)]
const IVORY := Color(0.93, 0.88, 0.74)
const GOLD := Color(1.0, 0.74, 0.12)
const SAFFRON := Color(0.98, 0.45, 0.04)
const WHITE := Color(0.94, 0.92, 0.86)
const CRIMSON := Color(0.8, 0.09, 0.07)

static var _cache := {}


static func _mi(parent: Node3D, mesh: Mesh, pos := Vector3.ZERO) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.position = pos
	parent.add_child(m)
	return m


static func _body_mesh(v: int) -> ArrayMesh:
	var key := "body%d" % v
	if not _cache.has(key):
		var m := MB.new()
		m._h = 301 + v
		m.jit = 0.045
		var c: Color = HIDE[v]
		m.sphere(Vector3(0, 2.05, 0.15), 1.0, c, Vector3(0.95, 0.98, 1.75), 6, 10)                 # barrel
		m.sphere(Vector3(0, 2.5, 0.25), 1.0, c.lightened(0.03), Vector3(0.72, 0.62, 1.45), 5, 8)   # convex back
		m.sphere(Vector3(0, 1.98, 1.45), 1.0, c.darkened(0.03), Vector3(0.9, 0.95, 0.75), 5, 8)    # hindquarters
		m.sphere(Vector3(0, 2.2, -1.25), 1.0, c, Vector3(0.78, 0.85, 0.7), 5, 8)                   # shoulders and neck
		_cache[key] = m.commit()
	return _cache[key]


static func _head_mesh(v: int, royal: bool) -> ArrayMesh:
	var key := "head%d%s" % [v, royal]
	if not _cache.has(key):
		var m := MB.new()
		m._h = 311 + v
		m.jit = 0.04
		var c: Color = HIDE[v]
		m.sphere(Vector3(0, 0.05, -0.5), 1.0, c, Vector3(0.62, 0.72, 0.72), 6, 9)                  # skull
		for s in [-1.0, 1.0]:
			m.sphere(Vector3(0.2 * s, 0.6, -0.42), 0.34, c.lightened(0.04), Vector3(1, 0.8, 1), 4, 7)   # twin domes
			m.ico(Vector3(0.5 * s, 0.08, -0.86), 0.055, Color(0.07, 0.05, 0.04))                   # eye
			# tusks: two segments curving forward and up
			var t0 := Vector3(0.27 * s, -0.42, -0.92)
			var t1 := Vector3(0.36 * s, -0.95, -1.3)
			var t2 := Vector3(0.38 * s, -1.05, -1.85)
			m.cyl(t0, t1, 0.085, 0.07, 6, IVORY, false, false)
			m.cyl(t1, t2, 0.07, 0.02, 6, IVORY, false, true)
		m.sphere(Vector3(0, -0.3, -0.9), 1.0, c.darkened(0.04), Vector3(0.42, 0.45, 0.4), 4, 7)    # trunk root
		if royal:
			# gold forehead plate with a red stone, and gold tusk bands
			m.box(Vector3(0, 0.38, -1.12), Vector3(0.5, 0.62, 0.05), GOLD, Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-24)), Vector3.ZERO))
			m.ico(Vector3(0, 0.82, -0.86), 0.09, CRIMSON)
			for s2 in [-1.0, 1.0]:
				m.cyl(Vector3(0.33 * s2, -0.76, -1.16), Vector3(0.345 * s2, -0.84, -1.22), 0.092, 0.09, 6, GOLD, false, false)
		_cache[key] = m.commit()
	return _cache[key]


static func _ear_mesh(v: int, side: float) -> ArrayMesh:
	var key := "ear%d%s" % [v, side]
	if not _cache.has(key):
		var m := MB.new()
		m._h = 321 + v
		m.jit = 0.04
		var c: Color = HIDE[v].lightened(0.05)
		var pts := [Vector3(0, 0.02, 0), Vector3(0.02, 0.3, 0.2), Vector3(0.08, 0.22, 0.72), Vector3(0.14, -0.3, 0.92),
			Vector3(0.16, -0.82, 0.62), Vector3(0.08, -0.78, 0.14), Vector3(0, -0.34, -0.04)]
		var cen := Vector3(0.07 * side, -0.25, 0.42)
		for i in pts.size():
			var a: Vector3 = pts[i]
			var b: Vector3 = pts[(i + 1) % pts.size()]
			a.x *= side
			b.x *= side
			m.tri(cen, a, b, c if i % 2 == 0 else c.darkened(0.06))
		_cache[key] = m.commit()
	return _cache[key]


static func _trunk_seg(v: int, i: int) -> ArrayMesh:
	var key := "trunk%d_%d" % [v, i]
	if not _cache.has(key):
		var m := MB.new()
		m._h = 331 + v * 7 + i
		m.jit = 0.04
		var r0 := lerpf(0.3, 0.1, i / 6.0)
		var r1 := lerpf(0.3, 0.1, (i + 1) / 6.0)
		var c: Color = HIDE[v]
		m.cyl(Vector3.ZERO, Vector3(0, -0.44, 0), r0, r1, 7, c.darkened(0.02 * (i % 2)), false, i == 5)
		_cache[key] = m.commit()
	return _cache[key]


static func _leg_mesh(v: int) -> ArrayMesh:
	var key := "leg%d" % v
	if not _cache.has(key):
		var m := MB.new()
		m._h = 341 + v
		m.jit = 0.04
		var c: Color = HIDE[v].darkened(0.04)
		m.cyl(Vector3(0, 0.15, 0), Vector3(0, -0.8, 0), 0.36, 0.29, 7, c, false, false)
		m.cyl(Vector3(0, -0.8, 0), Vector3(0, -1.52, 0), 0.29, 0.33, 7, c, false, true)
		for k in 3:
			var an := deg_to_rad(-35.0 + 35.0 * k)
			m.box(Vector3(sin(an) * 0.3, -1.46, -cos(an) * 0.3), Vector3(0.13, 0.12, 0.06), Color(0.8, 0.76, 0.66))
		_cache[key] = m.commit()
	return _cache[key]


static func _tail_mesh(v: int) -> ArrayMesh:
	var key := "tail%d" % v
	if not _cache.has(key):
		var m := MB.new()
		m._h = 351
		var c: Color = HIDE[v]
		m.cyl(Vector3.ZERO, Vector3(0, -1.15, 0.12), 0.07, 0.035, 5, c.darkened(0.05), false, false)
		m.ico(Vector3(0, -1.25, 0.13), 0.1, Color(0.12, 0.1, 0.09), Vector3(0.7, 1.4, 0.7))
		_cache[key] = m.commit()
	return _cache[key]


static func _cloth_mesh(kind: int) -> ArrayMesh:
	# saddle cloth draped over the back, hanging down both flanks. 0 saffron/gold, 1 white/saffron, 2 crimson/gold, 3 royal
	var key := "cloth%d" % kind
	if not _cache.has(key):
		var m := MB.new()
		m._h = 361 + kind
		m.jit = 0.03
		var main: Color = [SAFFRON, WHITE, CRIMSON, Color(0.96, 0.6, 0.12)][kind]
		var edge: Color = [GOLD, SAFFRON, GOLD, GOLD][kind]
		var rs: Array = []
		var z0 := -0.75
		var z1 := 1.15
		var nz := 5
		for iz in nz + 1:
			var z := lerpf(z0, z1, float(iz) / nz)
			var ring: Array = []
			for ia in 11:
				var an := deg_to_rad(-118.0 + 23.6 * ia)
				# follow the barrel and the back hump, a little proud of the hide
				var ry := 1.04 + 0.42 * maxf(0.0, cos(an)) * (1.0 - absf(z - 0.25) / 2.2)
				ring.append(Vector3(sin(an) * 1.0, 2.05 + cos(an) * ry, z))
			rs.append(ring)
		for iz in nz:
			var a: Array = rs[iz]
			var b: Array = rs[iz + 1]
			for k in 10:
				var border := iz == 0 or iz == nz - 1 or k == 0 or k == 9
				m.quad(a[k], a[k + 1], b[k + 1], b[k], edge if border else main)
		if kind == 3:
			# royal cloth: gold tassels along the lower edges and a crimson seat pad
			for s in [-1.0, 1.0]:
				for iz2 in 5:
					m.ico(Vector3(0.9 * s, 1.5, lerpf(z0 + 0.1, z1 - 0.1, iz2 / 4.0)), 0.07, GOLD)
			m.box(Vector3(0, 3.12, 0.2), Vector3(1.05, 0.08, 1.2), CRIMSON)
			m.box(Vector3(0, 3.13, 0.2), Vector3(1.15, 0.05, 0.14), GOLD)
		m.cyl(Vector3(-0.98, 1.3, 0.2), Vector3(0.98, 1.3, 0.2), 0.035, 0.035, 4, Color(0.5, 0.38, 0.2), false, false)   # girth rope
		_cache[key] = m.commit()
	return _cache[key]


## Build one elephant under `parent`. cloth: 0..3 (3 = royal). Returns the animated nodes.
static func elephant(parent: Node3D, seed := 0, cloth := 0, size := 1.0) -> Dictionary:
	var v := seed % 3
	var royal := cloth == 3
	var root := Node3D.new()
	root.name = "Elephant%d" % seed
	root.scale = Vector3.ONE * size
	parent.add_child(root)
	var body := Node3D.new()
	body.name = "body"
	root.add_child(body)
	_mi(body, _body_mesh(v))
	_mi(body, _cloth_mesh(cloth))
	var head := Node3D.new()
	head.name = "head"
	head.position = Vector3(0, 2.5, -1.6)
	body.add_child(head)
	_mi(head, _head_mesh(v, royal))
	var ears: Array = []
	for s in [-1.0, 1.0]:
		var e := Node3D.new()
		e.position = Vector3(0.6 * s, 0.34, -0.5)
		e.rotation.y = deg_to_rad(-38.0 * s)
		e.scale = Vector3.ONE * 1.3
		head.add_child(e)
		_mi(e, _ear_mesh(v, s))
		ears.append(e)
	var trunk: Array = []
	var tp: Node3D = head
	for i in 6:
		var t := Node3D.new()
		t.position = Vector3(0, -0.5, -1.02) if i == 0 else Vector3(0, -0.42, 0)
		tp.add_child(t)
		_mi(t, _trunk_seg(v, i))
		trunk.append(t)
		tp = t
	var legs: Array = []
	for lp in [Vector3(-0.56, 1.52, -1.1), Vector3(0.56, 1.52, -1.1), Vector3(-0.58, 1.52, 1.3), Vector3(0.58, 1.52, 1.3)]:
		var l := Node3D.new()
		l.position = lp
		root.add_child(l)
		_mi(l, _leg_mesh(v))
		legs.append(l)
	var tail := Node3D.new()
	tail.position = Vector3(0, 2.3, 2.12)
	body.add_child(tail)
	_mi(tail, _tail_mesh(v))
	var seat := Node3D.new()
	seat.name = "seat"
	seat.position = Vector3(0, 3.1, 0.15)
	body.add_child(seat)
	var neck := Node3D.new()
	neck.name = "neck"
	neck.position = Vector3(0, 3.02, -1.2)
	body.add_child(neck)
	return {"root": root, "body": body, "head": head, "ears": ears, "trunk": trunk, "legs": legs, "tail": tail, "seat": seat, "neck": neck,
		"ph": float(seed) * 1.37}


## Idle: weight shift, slow head nod, ear flaps, swaying trunk, swinging tail.
static func idle(e: Dictionary, t: float, energy := 1.0) -> void:
	var ph: float = e["ph"]
	var body: Node3D = e["body"]
	body.rotation.z = sin(t * 0.55 + ph) * 0.018 * energy
	body.position.y = sin(t * 0.8 + ph * 1.7) * 0.015 * energy
	var head: Node3D = e["head"]
	head.rotation.x = sin(t * 0.5 + ph) * 0.05 * energy - 0.04
	head.rotation.y = sin(t * 0.33 + ph * 2.1) * 0.09 * energy
	var ears: Array = e["ears"]
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		var flap := maxf(0.0, sin(t * 1.3 + ph * 3.0 + i * 0.4))
		(ears[i] as Node3D).rotation.y = deg_to_rad(-38.0 * s) - s * flap * flap * 0.55 * energy
	var trunk: Array = e["trunk"]
	for i in trunk.size():
		var n: Node3D = trunk[i]
		n.rotation.x = 0.1 * sin(t * 0.9 + ph + i * 0.55) * energy + (0.06 if i < 3 else -0.22)
		n.rotation.z = 0.07 * sin(t * 0.62 + ph * 1.3 + i * 0.4) * energy
	(e["tail"] as Node3D).rotation.z = sin(t * 1.5 + ph) * 0.3 * energy


## Walk or charge: legs swing in diagonal pairs, body bobs. rate ~1.0 walk, 2.2 charge.
static func walk(e: Dictionary, t: float, rate := 1.0, amp := 0.32) -> void:
	var ph: float = e["ph"]
	var legs: Array = e["legs"]
	for i in legs.size():
		var k := 0.0 if (i == 0 or i == 3) else PI
		(legs[i] as Node3D).rotation.x = sin(t * 3.2 * rate + ph + k) * amp
	var body: Node3D = e["body"]
	body.position.y = absf(sin(t * 3.2 * rate + ph)) * 0.06
	body.rotation.z = sin(t * 1.6 * rate + ph) * 0.03
	var head: Node3D = e["head"]
	head.rotation.x = sin(t * 3.2 * rate + ph) * 0.06 - 0.02
	var trunk: Array = e["trunk"]
	for i in trunk.size():
		(trunk[i] as Node3D).rotation.x = 0.14 * sin(t * 2.4 * rate + ph + i * 0.6) + (0.05 if i < 3 else -0.25)
	(e["tail"] as Node3D).rotation.z = sin(t * 2.5 + ph) * 0.4


## Trunk raised (k 0..1): the trumpet pose
static func trunk_up(e: Dictionary, k: float) -> void:
	var trunk: Array = e["trunk"]
	for i in trunk.size():
		var n: Node3D = trunk[i]
		n.rotation.x = lerpf(n.rotation.x, -0.55 if i < 4 else -0.3, k)
	(e["head"] as Node3D).rotation.x = lerpf((e["head"] as Node3D).rotation.x, -0.3, k)


## Rear up (k 0..1)
static func rear(e: Dictionary, k: float) -> void:
	var body: Node3D = e["body"]
	body.rotation.x = 0.45 * k
	body.position.y += 0.5 * k
	var legs: Array = e["legs"]
	(legs[0] as Node3D).rotation.x = -0.9 * k
	(legs[1] as Node3D).rotation.x = -0.7 * k
	(legs[0] as Node3D).position.y = 1.52 + 0.9 * k
	(legs[1] as Node3D).position.y = 1.52 + 0.9 * k


## Horse built into an MB at the MB's current transform. Faces -Z, about 1.6 m at the withers. gait 0 stand, 1 gallop pose.
static func horse_into(m: MB, col: Color, star := false, gait := 0, cloth := Color(0, 0, 0, 0)) -> void:
	var dark := col.darkened(0.45)
	m.sphere(Vector3(0, 1.28, 0.15), 1.0, col, Vector3(0.44, 0.47, 1.0), 5, 8)                     # barrel
	m.sphere(Vector3(0, 1.36, -0.62), 1.0, col, Vector3(0.4, 0.5, 0.46), 4, 7)                    # chest
	m.sphere(Vector3(0, 1.33, 0.9), 1.0, col, Vector3(0.43, 0.48, 0.4), 4, 7)                      # rump
	m.cyl(Vector3(0, 1.45, -0.8), Vector3(0, 2.12, -1.22), 0.34, 0.19, 6, col, false, false)       # neck, up and forward
	m.cyl(Vector3(0, 2.16, -1.18), Vector3(0, 1.84, -1.74), 0.19, 0.11, 6, col, false, true)        # head, sloping down
	for sx in [-1.0, 1.0]:
		m.cone(Vector3(0.07 * sx, 2.2, -1.16), Vector3(0.09 * sx, 2.38, -1.14), 0.045, 4, col)   # ears
	m.box(Vector3(0, 1.88, -0.98), Vector3(0.05, 0.62, 0.2), dark, Transform3D(Basis(Vector3.RIGHT, deg_to_rad(33)), Vector3.ZERO))   # mane
	var fr := [0.0, 0.0, 0.0, 0.0]
	if gait == 1:
		fr = [-0.9, -0.6, 0.8, 0.55]
	var hips := [Vector3(-0.24, 1.1, -0.66), Vector3(0.24, 1.1, -0.66), Vector3(-0.26, 1.1, 0.88), Vector3(0.26, 1.1, 0.88)]
	for i in 4:
		var d := Vector3(0, -cos(fr[i]), sin(fr[i]))
		var knee: Vector3 = hips[i] + d * 0.58
		var d2 := Vector3(0, -cos(fr[i] * 0.3), sin(fr[i] * 0.3) + (0.25 if gait == 1 and i < 2 else 0.0)).normalized()
		m.cyl(hips[i], knee, 0.15, 0.095, 5, col.darkened(0.06), false, false)
		m.cyl(knee, knee + d2 * 0.54, 0.09, 0.075, 5, dark, false, true)
	m.cyl(Vector3(0, 1.5, 1.2), Vector3(0, 0.75, 1.5 + (0.3 if gait == 1 else 0.0)), 0.07, 0.02, 4, dark, false, true)   # tail
	if star:
		m.ico(Vector3(0, 2.07, -1.44), 0.045, Color(0.97, 0.96, 0.92))
	if cloth.a > 0.0:
		m.box(Vector3(0, 1.66, 0.12), Vector3(0.74, 0.06, 0.72), cloth)
		m.box(Vector3(0, 1.4, 0.12), Vector3(0.72, 0.5, 0.7), cloth.darkened(0.1))


static func horse_mesh(col: Color, star := false, gait := 0, cloth := Color(0, 0, 0, 0)) -> ArrayMesh:
	var key := "horse%s%s%d%s" % [col.to_html(), star, gait, cloth.to_html()]
	if not _cache.has(key):
		var m := MB.new()
		m._h = 401
		m.jit = 0.04
		horse_into(m, col, star, gait, cloth)
		_cache[key] = m.commit()
	return _cache[key]
