class_name Flora
extends RefCounted
## Assam vegetation, huts and small props, all built in code with MB (flat-shaded low-poly).

static func tree(seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = seed * 7919 + 13
	var greens := [Color(0.19, 0.39, 0.13), Color(0.25, 0.45, 0.15), Color(0.16, 0.34, 0.14), Color(0.30, 0.47, 0.15)]
	var g: Color = greens[seed % 4]
	m.cyl(Vector3(0, 0, 0), Vector3(0.2, 5.0, 0), 0.5, 0.3, 6, Color(0.36, 0.27, 0.18))
	m.ico(Vector3(0, 7.0, 0), 3.7, g, Vector3(1, 0.88, 1), 0.2)
	m.ico(Vector3(1.9, 5.4, 0.6), 2.4, g.lightened(0.06), Vector3(1, 0.85, 1), 0.2)
	m.ico(Vector3(-1.7, 5.9, -0.9), 2.6, g.darkened(0.06), Vector3(1, 0.85, 1), 0.2)
	return m.commit()


static func bamboo(seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = seed * 104729 + 7
	for i in 9:
		var a := m.rnd() * TAU
		var rr := m.rnd() * 1.5
		var base := Vector3(cos(a) * rr, 0, sin(a) * rr)
		var h := 9.0 + m.rnd() * 5.0
		var lean := Vector3(m.rnd() - 0.5, 0, m.rnd() - 0.5) * 2.4
		var top := base + lean + Vector3(0, h, 0)
		m.cyl(base, top, 0.13, 0.07, 5, Color(0.58, 0.66, 0.26))
		for k in 3:
			var lp := top - Vector3(0, 0.4 + k * 0.9, 0) - lean * 0.0
			for q in 4:
				var an := m.rnd() * TAU
				var d := Vector3(cos(an), -0.25, sin(an)) * (1.3 + m.rnd() * 0.5)
				m.tri(lp, lp + d + Vector3(0.0, 0.0, 0.25), lp + d * 0.55 + Vector3(0.25, 0.3, 0), Color(0.32, 0.55, 0.17))
	return m.commit()


static func areca(seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = seed * 31337 + 5
	var h := 9.0 + (seed % 5)
	var lean := Vector3(0.6, 0, 0.3) * ((seed % 3) - 1)
	var top := Vector3(0, h, 0) + lean
	m.cyl(Vector3.ZERO, top, 0.24, 0.16, 6, Color(0.62, 0.56, 0.42))
	for i in 7:
		var an := TAU * i / 7.0 + m.rnd() * 0.4
		var dir := Vector3(cos(an), 0, sin(an))
		var side := Vector3(-dir.z, 0, dir.x) * 0.38
		var p0 := top
		var p1 := top + dir * 1.8 + Vector3(0, 0.8, 0)
		var p2 := top + dir * 3.4 + Vector3(0, 0.2, 0)
		var p3 := top + dir * 4.4 + Vector3(0, -1.0, 0)
		var col := Color(0.22, 0.5, 0.16)
		m.strip([p0 - side * 0.2, p1 - side, p2 - side * 0.8, p3], [p0 + side * 0.2, p1 + side, p2 + side * 0.8, p3], col)
	m.ico(top + Vector3(0, -0.5, 0), 0.4, Color(0.8, 0.45, 0.12), Vector3.ONE, 0.2)
	return m.commit()


static func banana(seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = seed * 5557 + 3
	m.cyl(Vector3.ZERO, Vector3(0, 2.2, 0), 0.3, 0.2, 6, Color(0.55, 0.65, 0.3))
	for i in 6:
		var an := TAU * i / 6.0 + m.rnd() * 0.5
		var dir := Vector3(cos(an), 0, sin(an))
		var side := Vector3(-dir.z, 0, dir.x) * 0.55
		var p0 := Vector3(0, 2.1, 0)
		var p1 := p0 + dir * 1.5 + Vector3(0, 1.1, 0)
		var p2 := p0 + dir * 3.0 + Vector3(0, 0.7, 0)
		var p3 := p0 + dir * 3.9 + Vector3(0, -0.4, 0)
		m.strip([p0 - side * 0.3, p1 - side, p2 - side * 0.7, p3], [p0 + side * 0.3, p1 + side, p2 + side * 0.7, p3], Color(0.36, 0.62, 0.16))
	return m.commit()


static func grass(seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = seed * 977 + 1
	for i in 8:
		var an := m.rnd() * TAU
		var o := Vector3(cos(an), 0, sin(an)) * m.rnd() * 0.5
		var lean := Vector3(m.rnd() - 0.5, 0, m.rnd() - 0.5) * 0.9
		var h := 1.1 + m.rnd() * 0.9
		m.tri(o + Vector3(-0.07, 0, 0), o + Vector3(0.07, 0, 0), o + lean + Vector3(0, h, 0), Color(0.52, 0.64, 0.26))
	return m.commit()


static func rock(seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = seed * 613 + 9
	m.ico(Vector3(0, 0.5, 0), 1.6, Color(0.5, 0.44, 0.35), Vector3(1.2, 0.7, 1.0), 0.3)
	return m.commit()


static func hut(seed: int) -> ArrayMesh:
	# Assamese stilt house (chang ghar): posts, raised floor, woven walls, thatched hip roof
	var m := MB.new()
	m._h = seed * 211 + 4
	var wall := Color(0.62, 0.5, 0.32)
	var wood := Color(0.4, 0.28, 0.17)
	var straw := Color(0.72, 0.6, 0.28)
	for sx in [-1, 1]:
		for sz in [-1, 1]:
			m.cyl(Vector3(sx * 1.6, 0, sz * 1.2), Vector3(sx * 1.6, 1.4, sz * 1.2), 0.1, 0.1, 5, wood)
	m.box(Vector3(0, 1.45, 0), Vector3(3.8, 0.14, 3.0), wood)
	m.box(Vector3(0, 2.3, 0), Vector3(3.2, 1.6, 2.4), wall)
	m.box(Vector3(0.0, 2.1, -1.22), Vector3(0.7, 1.1, 0.05), Color(0.22, 0.14, 0.09))
	var e := 2.9
	var top := 4.1
	var rw := 2.5
	var rd := 2.0
	var a := Vector3(-rw, e, -rd)
	var b := Vector3(rw, e, -rd)
	var cc := Vector3(rw, e, rd)
	var d := Vector3(-rw, e, rd)
	var r1 := Vector3(-1.1, top, 0)
	var r2 := Vector3(1.1, top, 0)
	m.quad(a, b, r2, r1, straw)
	m.quad(d, cc, r2, r1, straw.darkened(0.06))
	m.tri(a, d, r1, straw.darkened(0.1))
	m.tri(b, cc, r2, straw.darkened(0.1))
	m.box(Vector3(2.2, 0.7, 0), Vector3(0.5, 0.06, 1.0), wood, Transform3D(Basis(Vector3.BACK, deg_to_rad(-35)), Vector3.ZERO))
	return m.commit()


static func shelter() -> ArrayMesh:
	# thatched bamboo shelter over Lachit's mat: 4 posts, hip roof, ridge poles
	var m := MB.new()
	m._h = 99
	var bam := Color(0.66, 0.6, 0.3)
	var straw := Color(0.82, 0.66, 0.26)
	var w := 3.4
	var d := 2.8
	var h := 3.2
	for sx in [-1, 1]:
		for sz in [-1, 1]:
			var base := Vector3(sx * w, 0, sz * d)
			m.cyl(base, base + Vector3(0, h + 0.3, 0), 0.14, 0.12, 6, bam)
			for k in 3:
				m.cyl(base + Vector3(0, 0.6 + k, 0), base + Vector3(0, 0.66 + k, 0), 0.16, 0.16, 6, bam.darkened(0.15))
	var e := h + 0.1
	var ow := 0.9
	var a := Vector3(-w - ow, e, -d - ow)
	var b := Vector3(w + ow, e, -d - ow)
	var cc := Vector3(w + ow, e, d + ow)
	var dd := Vector3(-w - ow, e, d + ow)
	var r1 := Vector3(-w * 0.55, e + 1.7, 0)
	var r2 := Vector3(w * 0.55, e + 1.7, 0)
	m.quad(a, b, r2, r1, straw)
	m.quad(dd, cc, r2, r1, straw.darkened(0.05))
	m.tri(a, dd, r1, straw.darkened(0.1))
	m.tri(b, cc, r2, straw.darkened(0.1))
	# ragged thatch fringe
	for i in 34:
		var u := float(i) / 33.0
		var p := a.lerp(b, u)
		m.tri(p, p + Vector3(0.2, 0, 0), p + Vector3(0.1, -0.3 - (i % 3) * 0.08, -0.05), straw.darkened(0.12))
		var q := dd.lerp(cc, u)
		m.tri(q, q + Vector3(0.2, 0, 0), q + Vector3(0.1, -0.3 - (i % 3) * 0.08, 0.05), straw.darkened(0.12))
	return m.commit()


static func mat_floor() -> ArrayMesh:
	var m := MB.new()
	m._h = 5
	m.jit = 0.02
	m.box(Vector3(0, 0.04, 0), Vector3(7.4, 0.08, 5.6), Color(0.62, 0.42, 0.22))        # raised wooden floor
	m.box(Vector3(0, 0.1, 0), Vector3(5.0, 0.04, 2.6), Color(0.78, 0.66, 0.38))         # woven mat
	for i in 8:
		m.box(Vector3(-2.2 + i * 0.63, 0.125, 0), Vector3(0.05, 0.01, 2.6), Color(0.62, 0.5, 0.28))
	return m.commit()


static func pot() -> ArrayMesh:
	var m := MB.new()
	m._h = 8
	m.ico(Vector3(0, 0.3, 0), 0.32, Color(0.62, 0.3, 0.17), Vector3(1, 1.05, 1), 0.04)
	m.cyl(Vector3(0, 0.55, 0), Vector3(0, 0.68, 0), 0.17, 0.2, 8, Color(0.55, 0.26, 0.15), false, false)
	return m.commit()


static func sword(col_blade := Color(0.78, 0.8, 0.82)) -> ArrayMesh:
	# hengdang: broad straight blade, gold handle
	var m := MB.new()
	m._h = 3
	m.jit = 0.01
	m.box(Vector3(0.0, 0.0, 0.0), Vector3(0.22, 0.03, 0.04), Color(0.9, 0.7, 0.2))
	m.box(Vector3(0.12, 0.0, 0.0), Vector3(0.04, 0.03, 0.12), Color(0.9, 0.7, 0.2))
	m.tri(Vector3(0.14, 0.012, -0.045), Vector3(0.14, 0.012, 0.045), Vector3(1.05, 0.012, 0.0), col_blade)
	m.tri(Vector3(0.14, 0.012, -0.045), Vector3(0.14, 0.012, 0.045), Vector3(1.05, 0.012, 0.0), col_blade.darkened(0.2))
	return m.commit()


static func cloud(seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = seed * 71 + 2
	m.jit = 0.015
	for i in 6:
		m.ico(Vector3(m.rnd() * 36 - 18, m.rnd() * 3, m.rnd() * 16 - 8), 7 + m.rnd() * 7, Color(1, 1, 1, 0.8), Vector3(1.5, 0.5, 1.0), 0.18)
	return m.commit()
