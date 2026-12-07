extends RefCounted
## Set C: the Uri brigade camp by the Jhelum, below steep hills (beats S05, S08-S11). Built in code.
## Approved Flow stills to match: K04 (pre-dawn camp), K05 (tents on fire at first light, soldiers running),
## K06 (the quiet morning after: blackened tent frames, thin smoke, soldiers standing far off).
## Axes: the valley and the river run along X (west = -X, toward the Line of Control). The river is at z ~ +65;
## the camp sits on the flat south bank around the origin. No casualties are ever shown (shot list).

const XMIN := -660.0
const XMAX := 660.0
const ZMIN := -520.0
const ZMAX := 600.0
const STEP := 6.0
const RIVER_Z := 65.0
const RIVER_HW := 16.0
const FENCE := [-95.0, 85.0, -48.0, 40.0]      # x0, x1, z0, z1
const BURN := [[1, 2], [1, 3], [1, 4], [1, 5], [0, 4]]   # [row, index] of the tents that burn (K05)

var _n: FastNoiseLite
var _nf: FastNoiseLite
var tents: Array = []           # Vector3 centres, [row][i] flattened as row * 6 + i
var people: Array = []          # {"fig", "a", "b", "t0", "rate", "mode"}
var flames: Array = []          # {"mi", "t0", "s", "ph"}
var fire_lights: Array = []     # {"l", "t0", "e"}
var flashes: Array = []         # {"l", "m", "t"}
var puffs: Array = []           # {"mi", "base", "ph", "rate", "h", "s"}
var shapes: Array = []          # the attackers, seen only as dark shapes in the grass (S09)
var t_fire := 99.0


# ============================================================ ground
func h(x: float, z: float) -> float:
	var a := absf(z - 15.0)
	var b := 0.25 * _n.get_noise_2d(x * 3.0, z * 3.0)
	b += 240.0 * pow(smoothstep(88.0, 420.0, a), 0.85) + 26.0 * _n.get_noise_2d(x, z) * smoothstep(90.0, 220.0, a)
	var rz := absf(z - RIVER_Z)
	if rz < RIVER_HW + 4.0:
		b -= 2.4 * (1.0 - pow(minf(rz / (RIVER_HW + 4.0), 1.0), 2.0))
	var r := Vector2(x * 0.7, z - 15.0).length()
	b += smoothstep(650.0, 1700.0, r) * (300.0 + 500.0 * (0.5 + 0.5 * _nf.get_noise_2d(x, z)))
	return b


func gp(x: float, z: float, lift := 0.0) -> Vector3:
	return Vector3(x, h(x, z) + lift, z)


func _col(p: Vector3, ny: float) -> Color:
	var n := _n.get_noise_2d(p.x * 4.0, p.z * 4.0)
	if p.y > 430.0 + 40.0 * n:
		return Color(0.88, 0.91, 0.96)
	if ny < 0.72:
		return Color(0.33, 0.34, 0.37).darkened(0.06 * n)
	var inside := p.x > FENCE[0] - 2.0 and p.x < FENCE[1] + 2.0 and p.z > FENCE[2] - 2.0 and p.z < FENCE[3] + 2.0
	if absf(p.z) < 4.5 and p.x > FENCE[0] - 30.0 and p.x < FENCE[1]:
		return Color(0.36, 0.3, 0.22).darkened(0.05 * n)                       # the camp road
	if inside:
		return Color(0.33, 0.31, 0.22).lerp(Color(0.28, 0.32, 0.18), 0.5 + 0.5 * n)   # trodden camp ground
	if absf(p.z - RIVER_Z) < RIVER_HW + 3.0:
		return Color(0.4, 0.4, 0.4).darkened(0.1 * n)                          # river stones
	var g := Color(0.2, 0.28, 0.12).lerp(Color(0.32, 0.33, 0.18), 0.5 + 0.5 * n)
	if p.y > 300.0:
		g = g.lerp(Color(0.42, 0.4, 0.33), smoothstep(300.0, 420.0, p.y))
	return g


func _face(m: MB, a: Vector3, b: Vector3, c: Vector3) -> void:
	var nn := (b - a).cross(c - a).normalized()
	if nn.y < 0.0:
		nn = -nn
	m.tri(a, b, c, _col((a + b + c) / 3.0, nn.y))


func _grid(f: Node, x0: float, x1: float, z0: float, z1: float, step: float, hole: Array, sink: float) -> void:
	var nx := int((x1 - x0) / step)
	var nz := int((z1 - z0) / step)
	var m := MB.new()
	m._h = 518
	m.jit = 0.05
	for ix in nx:
		for iz in nz:
			var xa := x0 + ix * step
			var za := z0 + iz * step
			if hole.size() == 4 and xa >= hole[0] and xa + step <= hole[1] and za >= hole[2] and za + step <= hole[3]:
				continue
			var a := Vector3(xa, h(xa, za) - sink, za)
			var b := Vector3(xa + step, h(xa + step, za) - sink, za)
			var c := Vector3(xa + step, h(xa + step, za + step) - sink, za + step)
			var d := Vector3(xa, h(xa, za + step) - sink, za + step)
			if (ix + iz) % 2 == 0:
				_face(m, a, b, c)
				_face(m, a, c, d)
			else:
				_face(m, a, b, d)
				_face(m, b, c, d)
	f.mi(f.world, m.commit())


## The Jhelum: a fast, faceted blue-white river (K04).
func _river(f: Node) -> void:
	var m := MB.new()
	m._h = 65
	m.jit = 0.0
	var rng := RandomNumberGenerator.new()
	rng.seed = 650
	var x := XMIN
	while x < XMAX:
		var z := RIVER_Z - RIVER_HW - 3.0
		while z < RIVER_Z + RIVER_HW + 3.0:
			var y := -0.55
			var a := Vector3(x, y + rng.randf_range(-0.12, 0.12), z)
			var b := Vector3(x + 9.0, y + rng.randf_range(-0.12, 0.12), z)
			var c := Vector3(x + 9.0, y + rng.randf_range(-0.12, 0.12), z + 5.5)
			var d := Vector3(x, y + rng.randf_range(-0.12, 0.12), z + 5.5)
			var k := rng.randf()
			var col := Color(0.28, 0.45, 0.66).lerp(Color(0.8, 0.86, 0.92), 0.0 if k < 0.7 else rng.randf_range(0.4, 0.9))
			m.quad(a, b, c, d, col)
			z += 5.5
		x += 9.0
	var mi: MeshInstance3D = f.mi(f.world, m.commit())
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.35
	mat.metallic_specular = 0.6
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = mat


func _inside(x: float, z: float, margin := 0.0) -> bool:
	return x > FENCE[0] - margin and x < FENCE[1] + margin and z > FENCE[2] - margin and z < FENCE[3] + margin


func _vegetation(f: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 918
	var trees: Array = [[], [], [], []]
	var rocks: Array = [[], [], []]
	var grass: Array = [[], []]
	var x := XMIN + 5.0
	while x < XMAX - 5.0:
		var z := ZMIN + 5.0
		while z < ZMAX - 5.0:
			var px := x + rng.randf_range(-3.5, 3.5)
			var pz := z + rng.randf_range(-3.5, 3.5)
			z += 9.0 if absf(x) < 420.0 else 15.0
			if _inside(px, pz, 18.0) or absf(pz - RIVER_Z) < RIVER_HW + 6.0:
				continue
			if absf(pz) < 6.0 and px < FENCE[0]:
				continue                                         # the road out to the west
			var y := h(px, pz)
			if y > 390.0:
				continue
			var a := absf(pz - 15.0)
			var r := rng.randf()
			var forest := _n.get_noise_2d(px * 2.0 + 40.0, pz * 2.0)
			if a > 95.0 and forest > -0.3 and r < 0.85:
				trees[rng.randi() % 4].append(River.xf(Vector3(px, y - 0.3, pz), rng.randf_range(0.9, 1.4), rng.randf() * TAU))
			elif a < 95.0 and r < 0.12:
				trees[rng.randi() % 4].append(River.xf(Vector3(px, y - 0.3, pz), rng.randf_range(0.8, 1.2), rng.randf() * TAU))
			elif r > 0.93:
				rocks[rng.randi() % 3].append(River.xf(Vector3(px, y - 0.3, pz), rng.randf_range(0.5, 1.3), rng.randf() * TAU))
		x += 9.0 if absf(x) < 420.0 else 15.0
	# tall uncut grass along the perimeter (K04), thickest outside the south and east fences
	for i in 2600:
		var side := rng.randi() % 4
		var p := Vector2.ZERO
		match side:
			0, 1:
				p = Vector2(rng.randf_range(FENCE[0] - 10.0, FENCE[1] + 10.0), FENCE[2] - rng.randf_range(0.5, 14.0))
			2:
				p = Vector2(FENCE[1] + rng.randf_range(0.5, 12.0), rng.randf_range(FENCE[2] - 10.0, FENCE[3]))
			3:
				p = Vector2(rng.randf_range(FENCE[0] - 8.0, FENCE[1] + 8.0), FENCE[2] + rng.randf_range(0.5, 4.0))
		grass[i % 2].append(River.xf(Vector3(p.x, h(p.x, p.y) - 0.05, p.y), rng.randf_range(0.8, 1.25), rng.randf() * TAU))
	for i in 4:
		River.mm(f.world, Mtn.pine(i), trees[i], 0.1)
	for i in 3:
		River.mm(f.world, Mtn.boulder(i), rocks[i], 0.12)
	for i in 2:
		River.mm(f.world, Camp.tall_grass(i), grass[i], 0.12, false)


# ============================================================ the camp
func tent_pos(row: int, i: int) -> Vector3:
	return gp(-5.0 + i * 12.5, -12.0 if row == 0 else -29.0)


func _burns(row: int, i: int) -> bool:
	for b in BURN:
		if b[0] == row and b[1] == i:
			return true
	return false


func _camp(f: Node, burnt: bool) -> void:
	var win := StandardMaterial3D.new()
	win.vertex_color_use_as_albedo = true
	win.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var night: bool = f.beat in ["S05", "S08", "S09"]
	for x in [-72.0, -47.0, -22.0]:
		var p := gp(x, 22.0)
		f.mi(f.world, Camp.barrack(), p)
		var w: MeshInstance3D = f.mi(f.world, Camp.barrack_windows(), p)
		w.material_override = win
		if not night:
			w.visible = false
		elif x > -60.0:
			var ol := OmniLight3D.new()
			ol.position = p + Vector3(-5.0, 2.6, -4.0)
			ol.light_color = Color(1.0, 0.75, 0.45)
			ol.light_energy = 2.5
			ol.omni_range = 14.0
			f.world.add_child(ol)
	for row in 2:
		for i in 6:
			var p := tent_pos(row, i)
			tents.append(p)
			if burnt and _burns(row, i):
				f.mi(f.world, Camp.tent_frame(), p)
			else:
				f.mi(f.world, Camp.tent(i), p)
	f.mi(f.world, Camp.truck(), gp(-58.0, -6.0), 0.0)
	f.mi(f.world, Camp.truck(), gp(-42.0, -7.0), 0.05)
	f.mi(f.world, Camp.crates(), gp(-36.0, -8.5), 0.3)
	f.mi(f.world, Camp.crates(), gp(-14.0, -4.0), -0.2)
	var x0: float = FENCE[0]
	var x1: float = FENCE[1]
	var z0: float = FENCE[2]
	var z1: float = FENCE[3]
	for seg in [[Vector3(x0, 0, z0), Vector3(x1, 0, z0)], [Vector3(x1, 0, z0), Vector3(x1, 0, z1)], [Vector3(x1, 0, z1), Vector3(x0, 0, z1)],
			[Vector3(x0, 0, z1), Vector3(x0, 0, 6.0)], [Vector3(x0, 0, -6.0), Vector3(x0, 0, z0)]]:
		var a: Vector3 = seg[0]
		var b: Vector3 = seg[1]
		f.mi(f.world, Camp.fence(gp(a.x, a.z), gp(b.x, b.z)))
	for c in [Vector2(x0 + 3, z0 + 3), Vector2(x1 - 3, z0 + 3), Vector2(x1 - 3, z1 - 3), Vector2(x0 + 3, z1 - 3)]:
		f.mi(f.world, Camp.watchtower(), gp(c.x, c.y))
		var s := Soldiers.make(f.world, "uri", gp(c.x, c.y, 5.12), atan2(c.x, c.y) + PI, 1)
		if night:
			var ol := OmniLight3D.new()
			ol.position = gp(c.x, c.y, 6.6)
			ol.light_color = Color(1.0, 0.8, 0.55)
			ol.light_energy = 2.0
			ol.omni_range = 16.0
			f.world.add_child(ol)
		people.append({"fig": s, "mode": "stand"})


## A soldier who walks (or runs) from a to b and back, starting at t0.
func _walker(f: Node, a: Vector3, b: Vector3, t0: float, rate: float, mode: String, variant: int) -> void:
	var s := Soldiers.make(f.world, "uri", a, 0.0, variant)
	people.append({"fig": s, "a": a, "b": b, "t0": t0, "rate": rate, "mode": mode})


# ============================================================ looks
func _predawn(f: Node, fire := false) -> void:
	f.look("night")
	f._sky(Color(0.05, 0.09, 0.26), Color(0.5, 0.5, 0.66) if not fire else Color(0.66, 0.62, 0.7), Color(0.12, 0.14, 0.2))
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	f.env.ambient_light_color = Color(0.36, 0.42, 0.62)
	f.env.ambient_light_energy = 0.9
	f.env.fog_density = 0.0007
	f.env.fog_light_color = Color(0.3, 0.36, 0.55)
	f.env.adjustment_saturation = 1.05
	f.sun.light_color = Color(0.7, 0.75, 0.95)
	f.sun.light_energy = 0.7 if not fire else 0.9
	f.sun.basis = Basis.looking_at(Vector3(-0.8, -0.35, 0.3).normalized(), Vector3.UP)
	f.sm.sun_angle_max = 0.6
	f.sm.sun_curve = 0.02


func _morning(f: Node) -> void:
	# K06: a quiet grey-blue morning, soft light, mist on the river
	f.look("day")
	f._sky(Color(0.42, 0.5, 0.6), Color(0.74, 0.76, 0.78), Color(0.4, 0.42, 0.44))
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	f.env.ambient_light_color = Color(0.62, 0.66, 0.72)
	f.env.ambient_light_energy = 0.55
	f.env.fog_density = 0.0008
	f.env.fog_light_color = Color(0.62, 0.66, 0.72)
	f.env.adjustment_saturation = 1.08
	f.env.adjustment_contrast = 1.18
	f.env.tonemap_exposure *= 0.85
	f.sun.light_color = Color(0.88, 0.9, 0.95)
	f.sun.light_energy = 1.1
	f.sun.shadow_opacity = 0.45
	f.sun.basis = Basis.looking_at(Vector3(-0.5, -0.6, 0.4).normalized(), Vector3.UP)


# ============================================================ fire, smoke, flashes
func _flame(f: Node, p: Vector3, size: float, t0: float) -> void:
	var fl: MeshInstance3D = f.mi(f.world, Troops.flame(), p)
	fl.material_override = f.flame_mat()
	fl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fl.scale = Vector3.ZERO
	flames.append({"mi": fl, "t0": t0, "s": size, "ph": float(flames.size()) * 1.9})


func _smoke(f: Node, p: Vector3, n: int, col: Color, alpha: float, rate: float, height: float, size: float, t0: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(p.x * 13.0 + p.z * 7.0) + n
	for i in n:
		var mat: StandardMaterial3D = f.smoke_mat(alpha)
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
		mat.roughness = 1.0
		var mi: MeshInstance3D = f.mi(f.world, Camp.puff(i, col), p)
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var off := Vector3(rng.randf_range(-2.0, 2.0), 0, rng.randf_range(-1.5, 1.5))
		puffs.append({"mi": mi, "mat": mat, "a": alpha, "base": p + off, "ph": float(i) / n + rng.randf() * 0.05,
			"rate": rate * rng.randf_range(0.85, 1.15), "h": height, "s": size * rng.randf_range(0.8, 1.25), "t0": t0,
			"drift": Vector3(rng.randf_range(6.0, 12.0), 0, rng.randf_range(2.0, 6.0))})


func _burning(f: Node, t0: float) -> void:
	var k := 0
	for b in BURN:
		var p := tent_pos(b[0], b[1])
		var st := t0 + k * 0.7
		for j in 3:
			_flame(f, p + Vector3(-2.0 + j * 2.0, 0.2, -0.6 + 0.6 * (j % 3)), 3.6 + 1.0 * (j % 2), st + j * 0.3)
		var ol := OmniLight3D.new()
		ol.position = p + Vector3(0, 4.0, 0)
		ol.light_color = Color(1.0, 0.55, 0.22)
		ol.light_energy = 0.0
		ol.omni_range = 30.0
		f.world.add_child(ol)
		fire_lights.append({"l": ol, "t0": st, "e": 9.0})
		_smoke(f, p + Vector3(0, 3.0, 0), 22, Color(0.2, 0.19, 0.19), 0.6, 0.07, 45.0, 2.6, st + 0.8)
		k += 1


func _flash(f: Node, p: Vector3, t: float) -> void:
	var ol := OmniLight3D.new()
	ol.position = p
	ol.light_color = Color(1.0, 0.85, 0.6)
	ol.light_energy = 0.0
	ol.omni_range = 26.0
	f.world.add_child(ol)
	var m := MB.new()
	m.ico(Vector3.ZERO, 1.0, Color(1.0, 0.9, 0.6), Vector3.ONE, 0.3)
	var mi: MeshInstance3D = f.mi(f.world, m.commit(), p)
	mi.material_override = f.flame_mat()
	mi.scale = Vector3.ZERO
	flashes.append({"l": ol, "m": mi, "t": t})


# ============================================================ build
func build(f: Node) -> void:
	_n = FastNoiseLite.new()
	_n.seed = 1809
	_n.frequency = 0.007
	_n.fractal_octaves = 3
	_nf = FastNoiseLite.new()
	_nf.seed = 2016
	_nf.frequency = 0.0012
	_grid(f, XMIN, XMAX, ZMIN, ZMAX, STEP, [], 0.0)
	_grid(f, -4400.0, 4400.0, -3800.0, 4200.0, 90.0, [XMIN + 90.0, XMAX - 90.0, ZMIN + 90.0, ZMAX - 90.0], 1.5)
	_river(f)
	_vegetation(f)
	var b: String = f.beat
	_camp(f, b in ["S10", "S11"])
	match b:
		"S05", "S08":
			_predawn(f)
			_walker(f, gp(-38.0, -9.0), gp(-6.0, -19.0), 0.0, 1.2, "carry", 2)
			_walker(f, gp(-44.0, -10.0), gp(-4.0, -21.0), 3.0, 1.2, "carry", 3)
			_walker(f, gp(-30.0, 2.0), gp(40.0, 2.0), 0.0, 1.3, "walk", 0)
			_walker(f, gp(60.0, -2.0), gp(-10.0, -2.0), 1.0, 1.2, "walk", 1)
		"S09":
			_predawn(f, true)
			t_fire = f.t_word("tents on fire") - 1.0
			_burning(f, t_fire)
			var tg: float = f.t_word("grenades")
			for i in 7:
				var q: Vector3 = tents[6 + 2 + (i % 4)] if i % 3 else tents[4]
				_flash(f, q + Vector3(randf_range(-4.0, 4.0), 1.5, randf_range(-3.0, 3.0)), tg - 0.6 + i * 0.55)
			# the attackers: four dark shapes in the tall grass by the south fence, slipping in (never shown closely)
			for i in 4:
				var s := Soldiers.make(f.world, "militant", gp(58.0 + i * 2.4, FENCE[2] - 3.0 - i * 0.8), PI + 0.2, i)
				Soldiers.crouch(s, 0.8)
				shapes.append({"fig": s, "a": gp(58.0 + i * 2.4, FENCE[2] - 3.0 - i * 0.8), "b": gp(50.0 + i * 3.0, FENCE[2] + 6.0)})
			# soldiers running from the barracks toward the fire
			for i in 9:
				var a := gp(-40.0 + i * 5.0, 14.0 + (i % 3))
				var bb := gp(10.0 + i * 5.5, -4.0 - (i % 2) * 2.0)
				_walker(f, a, bb, t_fire + 1.0 + i * 0.25, 4.2, "run", i)
		"S10", "S11":
			_morning(f)
			for b2 in BURN:
				_smoke(f, tent_pos(b2[0], b2[1]) + Vector3(0, 0.8, 0), 14, Color(0.5, 0.51, 0.53), 0.22, 0.04, 26.0, 1.6, -40.0)
			# soldiers standing far off with heads bowed (K06), by the barracks
			for i in 11:
				var p := gp(-34.0 + (i % 6) * 1.6, 9.0 + (i / 6) * 1.6)
				var s := Soldiers.make(f.world, "uri", p, PI * 0.15, i)
				Soldiers.look_up(s, -0.45)
				people.append({"fig": s, "mode": "stand"})


# ============================================================ camera
func keys(f: Node) -> Array:
	var d: float = f.dur()
	var mid_burn: Vector3 = (tent_pos(1, 3)).lerp(tent_pos(0, 4), 0.3)
	match f.beat:
		"S05":
			var tc: float = f.t_word("camp full")
			return [
				[0.0, Vector3(-300.0, 150.0, -250.0), Vector3(0.0, 0.0, 5.0), 46.0],
				[tc - 2.0, Vector3(-190.0, 95.0, -175.0), Vector3(10.0, 0.0, -5.0), 44.0],
				[d, Vector3(-70.0, 26.0, -80.0), Vector3(15.0, 1.0, -18.0), 44.0]]
		"S08":
			return [
				[0.0, gp(-30.0, -20.5, 2.3), gp(40.0, -20.5, 1.6), 50.0],
				[d * 0.6, gp(8.0, -20.5, 2.3), gp(60.0, -26.0, 1.4), 50.0],
				[d, gp(30.0, -21.0, 2.2), gp(48.0, -56.0, 1.2), 50.0]]
		"S09":
			var tg: float = f.t_word("grenades")
			return [
				[0.0, gp(30.0, -21.0, 2.2), gp(48.0, -56.0, 1.2), 50.0],
				[tg - 1.0, gp(24.0, -20.0, 3.0), gp(52.0, -48.0, 1.0), 50.0],
				[t_fire + 1.0, gp(10.0, -60.0, 12.0), mid_burn + Vector3(0, 2.0, 0), 50.0],
				[d, Vector3(-10.0, 42.0, -100.0), mid_burn + Vector3(0, 3.0, 0), 48.0]]
		"S10":
			var tn: float = f.t_word("Nineteen")
			return [
				[0.0, Vector3(-10.0, 42.0, -100.0), mid_burn + Vector3(0, 6.0, 0), 48.0],
				[tn - 1.0, Vector3(-40.0, 70.0, -140.0), mid_burn + Vector3(0, 4.0, 0), 46.0],
				[tn + 2.5, mid_burn + Vector3(-18.0, 14.0, -26.0), mid_burn, 44.0],
				[d, mid_burn + Vector3(-15.0, 12.0, -22.0), mid_burn, 42.0]]
		"S11":
			var tw: float = f.t_word("based in Pakistan")
			var grp := gp(-30.0, 10.0, 1.0)
			return [
				[0.0, mid_burn + Vector3(-15.0, 12.0, -22.0), mid_burn, 42.0],
				[5.0, grp + Vector3(28.0, 6.0, -30.0), grp, 40.0],
				[tw - 0.5, grp + Vector3(24.0, 7.0, -26.0), grp + Vector3(-10.0, 1.0, 0.0), 40.0],
				[d, grp + Vector3(22.0, 9.0, -24.0), grp + Vector3(-500.0, 110.0, 30.0), 44.0]]
	return [[0.0, Vector3(-200, 120, -200), Vector3(0, 0, 0), 46.0], [d, Vector3(-200, 120, -200), Vector3(0, 0, 0), 46.0]]


# ============================================================ update
func update(f: Node, t: float) -> void:
	var g: float = f.gt(t)
	var cp: Vector3 = f.cam.position
	if cp.y < h(cp.x, cp.z) + 1.3:
		f.cam.position.y = h(cp.x, cp.z) + 1.3
	for p in people:
		var fig: Dictionary = p["fig"]
		match String(p["mode"]):
			"walk", "carry":
				var a: Vector3 = p["a"]
				var b: Vector3 = p["b"]
				var L := a.distance_to(b)
				var s: float = fposmod((t + float(p["t0"])) * float(p["rate"]), 2.0 * L)
				var fwd := s < L
				var q := a.lerp(b, s / L if fwd else 2.0 - s / L)
				var dir := (b - a).normalized() * (1.0 if fwd else -1.0)
				(fig["root"] as Node3D).position = gp(q.x, q.z)
				(fig["root"] as Node3D).rotation.y = atan2(-dir.x, -dir.z)
				Soldiers.walk(fig, s * 4.6, 0.4, 0.06)
			"run":
				var a2: Vector3 = p["a"]
				var b2: Vector3 = p["b"]
				var u := clampf((t - float(p["t0"])) * float(p["rate"]) / a2.distance_to(b2), 0.0, 1.0)
				var q2 := a2.lerp(b2, u)
				var dir2 := (b2 - a2).normalized()
				(fig["root"] as Node3D).position = gp(q2.x, q2.z)
				(fig["root"] as Node3D).rotation.y = atan2(-dir2.x, -dir2.z)
				if u > 0.0 and u < 1.0:
					Soldiers.run(fig, (t - float(p["t0"])) * 9.0)
				else:
					Soldiers.walk(fig, 0.0, 0.0, 0.0)
	for s2 in shapes:
		var u2 := smoothstep(f.t_word("four armed") - 1.0, f.t_word("four armed") + 4.0, t)
		var q3: Vector3 = (s2["a"] as Vector3).lerp(s2["b"], u2)
		((s2["fig"] as Dictionary)["root"] as Node3D).position = gp(q3.x, q3.z)
		((s2["fig"] as Dictionary)["root"] as Node3D).visible = t < t_fire + 1.5
	for fl in flames:
		var k := smoothstep(float(fl["t0"]), float(fl["t0"]) + 2.5, t)
		var s3: float = float(fl["s"]) * k
		var w := 1.0 + 0.18 * sin(g * 9.0 + fl["ph"]) + 0.1 * sin(g * 14.3 + fl["ph"] * 2.0)
		(fl["mi"] as MeshInstance3D).scale = Vector3(s3, s3 * w, s3)
		(fl["mi"] as MeshInstance3D).rotation.y = g * 1.7 + fl["ph"]
	for l in fire_lights:
		var k2 := smoothstep(float(l["t0"]), float(l["t0"]) + 2.5, t)
		(l["l"] as OmniLight3D).light_energy = float(l["e"]) * k2 * (1.0 + 0.15 * sin(g * 11.0 + float(l["t0"])))
	for fsh in flashes:
		var e := exp(-pow((t - float(fsh["t"])) * 6.0, 2.0))
		(fsh["l"] as OmniLight3D).light_energy = 40.0 * e
		(fsh["m"] as MeshInstance3D).scale = Vector3.ONE * 1.6 * e
	for pf in puffs:
		var mi: MeshInstance3D = pf["mi"]
		if t < float(pf["t0"]):
			mi.visible = false
			continue
		mi.visible = true
		var u3: float = fposmod(g * float(pf["rate"]) + float(pf["ph"]), 1.0)
		var base: Vector3 = pf["base"]
		mi.position = base + (pf["drift"] as Vector3) * u3 * u3 + Vector3(0, u3 * float(pf["h"]), 0)
		var grow := float(pf["s"]) * (0.5 + 2.5 * u3) * smoothstep(float(pf["t0"]), float(pf["t0"]) + 2.0, t)
		mi.scale = Vector3.ONE * grow
		(pf["mat"] as StandardMaterial3D).albedo_color.a = float(pf["a"]) * smoothstep(0.0, 0.08, u3) * (1.0 - u3)
