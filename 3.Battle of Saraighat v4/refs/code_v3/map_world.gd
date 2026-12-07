class_name MapWorld
extends RefCounted
## Set B: the parchment map of the Brahmaputra valley, built in code. North is -Z, east is +X. Map is 160 x 90 units.
## Guwahati (the pinch where hills squeeze the river) is at the west end, the Ahom capital in the east.

const W := 160.0
const H := 90.0
const RX := [-86.0, -60.0, -40.0, -20.0, 0.0, 20.0, 40.0, 55.0, 70.0, 86.0]
const RZ := [2.0, 0.5, 2.5, 5.5, 4.5, 6.0, 5.0, -2.0, -9.0, -13.0]
const HALF := 2.6
const PINCH_X := -45.0


static func river_z(x: float) -> float:
	if x <= RX[0]:
		return RZ[0]
	for i in RX.size() - 1:
		if x <= RX[i + 1]:
			var t: float = (x - RX[i]) / (RX[i + 1] - RX[i])
			return lerpf(RZ[i], RZ[i + 1], smoothstep(0.0, 1.0, t))
	return RZ[RZ.size() - 1]


static func make_parchment() -> ImageTexture:
	var path := ProjectSettings.globalize_path("res://textures/parchment.png")
	if FileAccess.file_exists(path):
		return ImageTexture.create_from_image(Image.load_from_file(path))
	var w := 1600
	var h := 900
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	var n1 := FastNoiseLite.new()
	n1.seed = 3
	n1.frequency = 0.004
	n1.fractal_octaves = 4
	var n2 := FastNoiseLite.new()
	n2.seed = 8
	n2.frequency = 0.05
	var n3 := FastNoiseLite.new()
	n3.seed = 13
	n3.frequency = 0.012
	for y in h:
		for x in w:
			var u := float(x) / w
			var v := float(y) / h
			var e := minf(minf(u, 1.0 - u) * 1.78, minf(v, 1.0 - v))     # distance to the nearest edge (aspect-corrected)
			var rag := n2.get_noise_2d(x, y) * 0.011 + n3.get_noise_2d(x * 2.0, y * 2.0) * 0.02
			var a := smoothstep(0.012, 0.02, e + rag)
			var base := Color(0.87, 0.79, 0.6)
			var tone := 0.9 + 0.12 * n1.get_noise_2d(x, y) + 0.04 * n2.get_noise_2d(x * 0.5, y * 0.5)
			var edge_dark := smoothstep(0.1, 0.0, e + rag * 2.0)
			var col := Color(base.r * tone, base.g * tone, base.b * tone * 0.97)
			col = col.lerp(Color(0.55, 0.38, 0.17), edge_dark * 0.55)
			# faint grid and a double border
			var gx := absf(fposmod(u * 16.0 + 0.0, 1.0) - 0.5)
			var gy := absf(fposmod(v * 9.0, 1.0) - 0.5)
			if (gx > 0.495 or gy > 0.492) and e > 0.045:
				col = col.lerp(Color(0.5, 0.38, 0.2), 0.32)
			if absf(e - 0.04) < 0.0018 or absf(e - 0.047) < 0.0009:
				col = col.lerp(Color(0.38, 0.27, 0.14), 0.7)
			img.set_pixel(x, y, Color(col.r, col.g, col.b, a))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://textures"))
	img.save_png(path)
	return ImageTexture.create_from_image(img)


static func build(root: Node3D) -> Dictionary:
	var out := {}
	# table + paper
	var tbl := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(900, 700)
	tbl.mesh = pl
	var tm := StandardMaterial3D.new()
	tm.albedo_color = Color(0.2, 0.15, 0.1)
	tm.roughness = 1.0
	tbl.material_override = tm
	tbl.position.y = -0.4
	root.add_child(tbl)
	var paper := MeshInstance3D.new()
	var pp := PlaneMesh.new()
	pp.size = Vector2(W + 8.0, H + 8.0 * H / W * 1.0)
	paper.mesh = pp
	var pm := StandardMaterial3D.new()
	pm.albedo_texture = make_parchment()
	pm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	pm.alpha_scissor_threshold = 0.5
	pm.roughness = 1.0
	paper.material_override = pm
	paper.position.y = 0.0
	root.add_child(paper)
	# river ribbon (flat-shaded blue)
	var m := MB.new()
	m._h = 31
	m.jit = 0.05
	var prev_l := Vector3.ZERO
	var prev_r := Vector3.ZERO
	var x := -86.0
	var first := true
	while x <= 86.0:
		var z := river_z(x)
		var hw := HALF * (1.0 + 0.2 * sin(x * 0.2))
		if x > -52.0 and x < -38.0:
			hw = 1.7
		var l := Vector3(x, 0.08 + 0.04 * sin(x * 3.0), z - hw)
		var r := Vector3(x, 0.08 + 0.04 * cos(x * 3.0), z + hw)
		if not first:
			var col := Color(0.14, 0.38, 0.74).lerp(Color(0.2, 0.46, 0.82), 0.5 + 0.5 * sin(x * 0.4))
			m.quad(prev_l, l, r, prev_r, col)
		prev_l = l
		prev_r = r
		first = false
		x += 2.5
	var rv := MeshInstance3D.new()
	rv.mesh = m.commit()
	root.add_child(rv)
	# hills and tree clusters
	var rng := RandomNumberGenerator.new()
	rng.seed = 12
	var hm := MB.new()
	hm._h = 55
	hm.jit = 0.06
	var greens := [Color(0.27, 0.5, 0.15), Color(0.23, 0.45, 0.13), Color(0.31, 0.53, 0.16)]
	var spots: Array = []
	# the pinch: hills crowd both banks at Guwahati and leave only a narrow gap for the river
	for k in 9:
		var hx := -63.0 + k * 3.9
		for side in [-1.0, 1.0]:
			var r := 4.2 + rng.randf() * 2.6
			spots.append([Vector2(hx, river_z(hx) + side * (r * 0.62 + 2.0)), r])
			if rng.randf() < 0.8:
				var r2 := 3.4 + rng.randf() * 2.4
				spots.append([Vector2(hx + rng.randf_range(-2.0, 2.0), river_z(hx) + side * (r * 1.5 + 5.0 + r2 * 0.4)), r2])
	spots.append([Vector2(-46.0, river_z(-46.0) - 8.4), 6.4])      # Lachit's hill
	for i in 22:
		var side := -1.0 if i % 2 == 0 else 1.0
		var px := rng.randf_range(-30.0, 76.0)
		var pz := river_z(px) + side * rng.randf_range(11.0, 38.0)
		spots.append([Vector2(px, pz), 2.5 + rng.randf() * 4.0])
	var tree_spots: Array = []
	for s in spots:
		var p: Vector2 = s[0]
		var r: float = s[1]
		if absf(p.y - river_z(p.x)) < r * 0.62 + HALF:
			continue
		hm.ico(Vector3(p.x, r * 0.28, p.y), r, greens[rng.randi() % 3], Vector3(1.0, 0.62, 0.8), 0.14,
			Transform3D(Basis(Vector3.UP, rng.randf() * TAU), Vector3.ZERO))
		if rng.randf() < 0.55:
			tree_spots.append(p)
	for p in tree_spots:
		for k in rng.randi_range(5, 11):
			var q := Vector3(p.x + rng.randf_range(-6.0, 6.0), 0.5, p.y + rng.randf_range(-5.0, 5.0))
			if absf(q.z - river_z(q.x)) < HALF + 1.4:
				continue
			hm.ico(q, 0.75 + rng.randf() * 0.35, Color(0.15, 0.36, 0.12), Vector3(1, 1.1, 1), 0.12)
	var hills := MeshInstance3D.new()
	hills.mesh = hm.commit()
	root.add_child(hills)
	out["hills"] = hills
	# ---- tokens
	out["palace"] = _palace(root)
	out["lachit"] = _lachit_token(root)
	out["fleet"] = _fleet_token(root)
	out["ring"] = _ring(root)
	out["blocks"] = _horse_blocks(root)
	out["trail"] = _trail(root)
	return out


static func _pop_root(root: Node3D, pos: Vector3) -> Node3D:
	var n := Node3D.new()
	n.position = pos
	root.add_child(n)
	return n


static func _palace(root: Node3D) -> Node3D:
	var n := _pop_root(root, Vector3(73.0, 0, 2.0))
	var m := MB.new()
	m._h = 3
	var wood := Color(0.62, 0.43, 0.24)
	m.box(Vector3(0, 0.35, 0), Vector3(8.0, 0.7, 7.0), Color(0.72, 0.56, 0.34))
	m.box(Vector3(0, 1.7, 0), Vector3(5.0, 2.0, 4.4), wood)
	m.quad(Vector3(-3.2, 2.7, -2.8), Vector3(3.2, 2.7, -2.8), Vector3(1.4, 4.4, 0), Vector3(-1.4, 4.4, 0), Color(0.5, 0.31, 0.17))
	m.quad(Vector3(-3.2, 2.7, 2.8), Vector3(3.2, 2.7, 2.8), Vector3(1.4, 4.4, 0), Vector3(-1.4, 4.4, 0), Color(0.45, 0.28, 0.15))
	m.tri(Vector3(-3.2, 2.7, -2.8), Vector3(-3.2, 2.7, 2.8), Vector3(-1.4, 4.4, 0), Color(0.42, 0.26, 0.14))
	m.tri(Vector3(3.2, 2.7, -2.8), Vector3(3.2, 2.7, 2.8), Vector3(1.4, 4.4, 0), Color(0.42, 0.26, 0.14))
	for sx in [-1, 1]:
		for sz in [-1, 1]:
			m.box(Vector3(sx * 3.7, 1.0, sz * 3.2), Vector3(0.5, 1.2, 0.5), wood.darkened(0.15))
	var mi := MeshInstance3D.new()
	mi.mesh = m.commit()
	n.add_child(mi)
	return n


static func _lachit_token(root: Node3D) -> Node3D:
	var n := _pop_root(root, Vector3(-46.0, 5.0, river_z(-46.0) - 8.4))
	var m := MB.new()
	m._h = 5
	var red := Color(0.8, 0.12, 0.1)
	m.cone(Vector3(0, 0, 0), Vector3(0, 2.4, 0), 0.9, 10, red)
	m.ico(Vector3(0, 2.8, 0), 0.55, red.lightened(0.1), Vector3.ONE, 0.04)
	m.cyl(Vector3(0.0, 0, 0), Vector3(0.0, 5.6, 0), 0.07, 0.07, 5, Color(0.35, 0.25, 0.15))
	m.quad(Vector3(0, 5.5, 0), Vector3(2.2, 5.3, 0), Vector3(2.0, 4.1, 0), Vector3(0, 4.3, 0), red)
	var mi := MeshInstance3D.new()
	mi.mesh = m.commit()
	n.add_child(mi)
	return n


static func _fleet_token(root: Node3D) -> Node3D:
	var n := _pop_root(root, Vector3(-74.0, 0.12, river_z(-74.0)))
	var m := MB.new()
	m._h = 6
	var gcol := Color(0.15, 0.55, 0.24)
	var offs := [Vector3(0, 0, -1.2), Vector3(-2.4, 0, 0.9), Vector3(2.8, 0, 0.3), Vector3(-4.2, 0, -1.0), Vector3(0.5, 0, 1.6), Vector3(4.6, 0, -1.2)]
	for o in offs:
		m.ico(o + Vector3(0, 0.55, 0), 1.2, Color(0.28, 0.18, 0.1), Vector3(1.7, 0.55, 0.65), 0.05)
		m.cyl(o + Vector3(0, 0.6, 0), o + Vector3(0, 3.0, 0), 0.07, 0.05, 5, Color(0.35, 0.25, 0.15))
		m.tri(o + Vector3(0, 3.0, 0), o + Vector3(0, 1.0, 0.0), o + Vector3(-1.5, 1.8, 0.0), gcol)
	var mi := MeshInstance3D.new()
	mi.mesh = m.commit()
	n.add_child(mi)
	return n


static func _ring(root: Node3D) -> MeshInstance3D:
	var m := MB.new()
	m._h = 9
	m.jit = 0.0
	var r0 := 11.0
	var r1 := 12.4
	for i in 40:
		var a0 := TAU * i / 40.0
		var a1 := TAU * (i + 1) / 40.0
		m.quad(Vector3(cos(a0) * r0, 0, sin(a0) * r0 * 0.7), Vector3(cos(a1) * r0, 0, sin(a1) * r0 * 0.7),
			Vector3(cos(a1) * r1, 0, sin(a1) * r1 * 0.7), Vector3(cos(a0) * r1, 0, sin(a0) * r1 * 0.7), Color(0.95, 0.75, 0.2))
	var mi := MeshInstance3D.new()
	mi.mesh = m.commit()
	mi.position = Vector3(PINCH_X, 0.35, 1.5)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = mat
	mi.scale = Vector3.ZERO
	root.add_child(mi)
	return mi


static func _horse(m: MB, p: Vector3, col: Color, s := 1.0) -> void:
	m.box(p + Vector3(0, 0.55 * s, 0), Vector3(1.0, 0.55, 0.38) * s, col.darkened(0.15))
	m.box(p + Vector3(0.55 * s, 0.85 * s, 0), Vector3(0.28, 0.5, 0.26) * s, col.darkened(0.15))
	for lx in [-0.35, 0.4]:
		m.box(p + Vector3(lx * s, 0.18 * s, 0.1 * s), Vector3(0.12, 0.38, 0.1) * s, col.darkened(0.3))
		m.box(p + Vector3(lx * s, 0.18 * s, -0.1 * s), Vector3(0.12, 0.38, 0.1) * s, col.darkened(0.3))
	m.cone(p + Vector3(-0.05 * s, 0.8 * s, 0), p + Vector3(-0.05 * s, 1.5 * s, 0), 0.26 * s, 6, col)
	m.ico(p + Vector3(-0.05 * s, 1.6 * s, 0), 0.17 * s, col.lightened(0.15), Vector3.ONE, 0.05)


static func _horse_blocks(root: Node3D) -> Array:
	var blocks: Array = []
	var green := Color(0.14, 0.52, 0.22)
	var defs := [[Vector3(-76.0, 0.1, -9.0), 6, 8], [Vector3(-76.0, 0.1, 17.0), 5, 7]]
	for d in defs:
		var n := _pop_root(root, d[0])
		var m := MB.new()
		m._h = 71
		for r in d[1]:
			for c in d[2]:
				_horse(m, Vector3(c * 1.9 + (r % 2) * 0.6, 0, r * 1.7), green, 0.9)
		var mi := MeshInstance3D.new()
		mi.mesh = m.commit()
		n.add_child(mi)
		n.scale = Vector3.ZERO
		blocks.append(n)
	return blocks


static func trail_point(u: float) -> Vector3:
	# the invasion route: up the valley, on the north side of the river, to the palace
	var x := lerpf(-58.0, 69.0, u)
	var z := river_z(x) - 6.5
	if u > 0.93:
		z = lerpf(z, 1.6, smoothstep(0.93, 1.0, u))
	return Vector3(x, 0.25, z)


static func _trail(root: Node3D) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.emission_enabled = true
	mat.emission = Color(0.1, 0.5, 0.2)
	mat.emission_energy_multiplier = 0.35
	mat.roughness = 0.8
	mi.material_override = mat
	root.add_child(mi)
	return mi


static func trail_mesh(p: float) -> ArrayMesh:
	var m := MB.new()
	m._h = 91
	m.jit = 0.04
	var green := Color(0.12, 0.62, 0.24)
	var n := 70
	var last := int(p * n)
	var prev := trail_point(0.0)
	for i in range(1, last + 1):
		var u := float(i) / n
		var cur := trail_point(u)
		var dir := (cur - prev).normalized()
		var side := Vector3(-dir.z, 0, dir.x) * 1.5
		m.quad(prev - side, cur - side, cur + side, prev + side, green)
		prev = cur
	if last >= 2:
		var u2 := minf(float(last) / n + 0.0, 1.0)
		var tip := trail_point(u2)
		var back := trail_point(maxf(u2 - 0.02, 0.0))
		var dir2 := (tip - back).normalized()
		var side2 := Vector3(-dir2.z, 0, dir2.x)
		m.tri(tip + dir2 * 4.0, tip + side2 * 3.2, tip - side2 * 3.2, green.lightened(0.08))
	return m.commit()
