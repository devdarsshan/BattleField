extends RefCounted
## Set A/D/H "the line": a slice of steep forested Kashmir mountains across the Line of Control, built in code.
## Beats S01-S04, S16, S22-S29, S34, S37-S40, S43 (night, dusk, strike, dawn and day versions).
## Axes: +Z climbs toward the Pakistani ridge. The stream on the valley floor (z = Z0) is where the teams cross; -Z is
## the Indian side. Two launch pads (shelters among pines) sit on shelves below the ridge, about 420 m apart, each with
## a Pakistani sangar on the crest just above it (K02). Approved Flow stills to match: K01-K03, K10, K14-K19, K22.

const Z0 := -60.0
const XMIN := -760.0
const XMAX := 760.0
const ZMIN := -640.0
const ZMAX := 900.0
const STEP := 8.0
## The route in: from the Indian side, down to the stream, then up a gully toward the western launch pad.
const PATH_IN := [Vector2(-20, -150), Vector2(-35, -60), Vector2(-50, 0), Vector2(-75, 60), Vector2(-100, 115),
	Vector2(-125, 160), Vector2(-132, 178)]
const PAD_X := [-120.0, 110.0]  # the two launch pads (x), drawn ~230 m apart (diorama compression; the script says 500 m)
const POST_X := [-106.0, 124.0]  # the Pakistani posts, on the crest just above each pad
const CREST := 350.0            # the ridge crest is about CREST m beyond the stream (z ~ 290)
## The detail patch along the route (finer, lumpier ground with tufts and shrubs), aligned to the main grid
const DX0 := -296.0
const DX1 := 80.0
const DZ0 := -216.0
const DZ1 := 264.0
const POST_SIZE := 1.6
## Wide and aerial shots look west along the line (camera on the +X side), so India (-Z) is on screen right and Pakistan
## (+Z) on screen left, as on the maps. Close shots behind the column are free.
const AERIAL := Vector3(300.0, 170.0, -40.0)          # the posts are drawn a little larger than life so they read from the slope below

var _n: FastNoiseLite
var _n2: FastNoiseLite
var _nf: FastNoiseLite
var _n3: FastNoiseLite
var PADS_XZ: Array = []
var POSTS_XZ: Array = []
var _pad_h: Array = []
var _cum: Array = []            # cumulative length along PATH_IN
var pads: Array = []            # Vector3 on the ground
var posts: Array = []
var column: Array = []          # S01: the commandos in single file
var stars: MeshInstance3D
var s_head0 := 316.0
var speed := 0.85
## The way home (S26-S29): a different route from the one they came in on (Tango's account), west of the route in,
## across an open meadow (S28) and the stream, back to the Indian side.
const PATH_OUT := [Vector2(-132, 178), Vector2(-168, 150), Vector2(-198, 102), Vector2(-214, 52), Vector2(-210, 0),
	Vector2(-192, -60), Vector2(-180, -118), Vector2(-170, -172)]
const MEADOW := Vector2(-213, 45)
const MEADOW_R := 40.0
var _cum_out: Array = []
var shelter_pos: Array = []      # ground positions of the launch-pad shelters (both pads)
var fx: Array = []               # timed effects: flashes, tracers, flames, dust, rockets
var team_out: Array = []         # S26-S29: the team on the way home


# ============================================================ terrain
func _init_noise() -> void:
	_n = FastNoiseLite.new()
	_n.seed = 2916
	_n.frequency = 0.006
	_n.fractal_octaves = 4
	_n2 = FastNoiseLite.new()
	_n2.seed = 929
	_n2.frequency = 0.03
	_nf = FastNoiseLite.new()
	_nf.seed = 61
	_nf.frequency = 0.0011
	_nf.fractal_octaves = 3
	_n3 = FastNoiseLite.new()
	_n3.seed = 77
	_n3.frequency = 0.11
	_cum = [0.0]
	for i in PATH_IN.size() - 1:
		_cum.append(float(_cum[i]) + (PATH_IN[i + 1] as Vector2).distance_to(PATH_IN[i]))
	PADS_XZ = []
	POSTS_XZ = []
	for i in PAD_X.size():
		POSTS_XZ.append(Vector2(POST_X[i], _crest_z(POST_X[i])))
		PADS_XZ.append(Vector2(PAD_X[i], _crest_z(PAD_X[i]) - 58.0))
	_pad_h = []
	for p in PADS_XZ:
		_pad_h.append(_raw(p.x, p.y))


## z of the highest ground along x near the crest
func _crest_z(x: float) -> float:
	var best := -1e9
	var bz := Z0 + CREST
	var z := Z0 + CREST - 70.0
	while z < Z0 + CREST + 70.0:
		var y := _raw(x, z)
		if y > best:
			best = y
			bz = z
		z += 2.0
	return bz


func _raw(x: float, z: float) -> float:
	var d := z - Z0
	var b := 0.0
	if d >= 0.0:
		# up to a real crest (the posts stand on it against the sky), then down the far side
		if d <= CREST:
			b = 230.0 * pow(sin(0.5 * PI * d / CREST), 1.25)
		else:
			b = maxf(230.0 - 0.45 * (d - CREST), 120.0)
	else:
		b = 170.0 * (1.0 - exp(d / 230.0))
	b += 32.0 * _n.get_noise_2d(x, z) * smoothstep(10.0, 150.0, absf(d))
	b += 5.0 * _n2.get_noise_2d(x, z) * smoothstep(4.0, 40.0, absf(d))
	b -= 3.0 * exp(-d * d / 300.0)                                 # the stream bed
	b += _detail(x, z) * (1.3 * _n3.get_noise_2d(x, z) + 0.5 * _n2.get_noise_2d(x * 4.0, z * 4.0))   # lumpy ground near the route
	var r := Vector2(x, z - 150.0).length()
	b += smoothstep(780.0, 1900.0, r) * (260.0 + 520.0 * (0.5 + 0.5 * _nf.get_noise_2d(x, z)))   # the far ranges
	return b


func _detail(x: float, z: float) -> float:
	return smoothstep(DX0, DX0 + 30.0, x) * smoothstep(DX1, DX1 - 30.0, x) * smoothstep(DZ0, DZ0 + 30.0, z) * smoothstep(DZ1, DZ1 - 30.0, z)


## Distance (xz) from a point to the route in, and the route parameter s of the nearest point.
func path_d(x: float, z: float) -> Vector2:
	var best := 1e9
	var best_s := 0.0
	var p := Vector2(x, z)
	for i in PATH_IN.size() - 1:
		var a: Vector2 = PATH_IN[i]
		var b: Vector2 = PATH_IN[i + 1]
		var ab := b - a
		var u := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
		var dd := p.distance_to(a + ab * u)
		if dd < best:
			best = dd
			best_s = float(_cum[i]) + u * ab.length()
	return Vector2(best, best_s)


func h(x: float, z: float) -> float:
	var b := _raw(x, z)
	var pd := path_d(x, z).x
	b -= 1.2 * maxf(0.0, 1.0 - pd * pd / 64.0)                    # the route runs in a shallow gully (never a trench)
	for q in POSTS_XZ:
		var rq := Vector2(x, z).distance_to(q)
		b += 30.0 * exp(-rq * rq / 2400.0)                        # each post stands on a knoll above the slope (K01)
	for i in PADS_XZ.size():
		var r := Vector2(x, z).distance_to(PADS_XZ[i])
		b = lerpf(b, float(_pad_h[i]), smoothstep(34.0, 14.0, r))   # small shelves for the launch pads
	return b


func gp(x: float, z: float, lift := 0.0) -> Vector3:
	return Vector3(x, h(x, z) + lift, z)


func _land_color(p: Vector3, ny: float) -> Color:
	var n := _n2.get_noise_2d(p.x * 1.7, p.z * 1.7)
	var big := _n.get_noise_2d(p.x * 1.9 + 300.0, p.z * 1.9)
	if p.y > 430.0 + 50.0 * big:
		return Color(0.86, 0.9, 0.96).darkened(0.04 * n)              # snow on the far peaks
	if ny < 0.72:
		return Color(0.2, 0.21, 0.24).darkened(0.08 * n)              # rock faces
	if absf(p.z - Z0) < 6.0:
		return Color(0.2, 0.19, 0.17)                                  # wet stream bed
	var pd := path_d(p.x, p.z).x
	if pd < 2.6:
		return Color(0.27, 0.21, 0.15).darkened(0.05 * n)              # the trodden path
	var g := Color(0.12, 0.15, 0.07).lerp(Color(0.21, 0.17, 0.11), clampf(big * 0.8 + 0.4, 0.0, 1.0))
	if p.y > 300.0:
		g = g.lerp(Color(0.42, 0.38, 0.3), smoothstep(300.0, 420.0, p.y))
	if ny < 0.82:
		g = g.lerp(Color(0.2, 0.21, 0.24), 0.45)
	return g.darkened(0.06 * n)


func _face(m: MB, a: Vector3, b: Vector3, c: Vector3) -> void:
	var nn := (b - a).cross(c - a).normalized()
	if nn.y < 0.0:
		nn = -nn
	m.tri(a, b, c, _land_color((a + b + c) / 3.0, nn.y))


## Ground mesh over [x0,x1] x [z0,z1]. hole = [hx0, hx1, hz0, hz1]: cells fully inside are left out (another grid covers them).
func _grid(f: Node, x0: float, x1: float, z0: float, z1: float, step: float, hole: Array, sink: float) -> void:
	var nx := int((x1 - x0) / step)
	var nz := int((z1 - z0) / step)
	var hs := PackedFloat32Array()
	hs.resize((nx + 1) * (nz + 1))
	for ix in nx + 1:
		for iz in nz + 1:
			hs[ix * (nz + 1) + iz] = h(x0 + ix * step, z0 + iz * step) - sink
	var m := MB.new()
	m._h = 2916 + int(step)
	m.jit = 0.05
	for ix in nx:
		for iz in nz:
			var xa := x0 + ix * step
			var za := z0 + iz * step
			if hole.size() == 4 and xa >= hole[0] and xa + step <= hole[1] and za >= hole[2] and za + step <= hole[3]:
				continue
			var a := Vector3(xa, hs[ix * (nz + 1) + iz], za)
			var b := Vector3(xa + step, hs[(ix + 1) * (nz + 1) + iz], za)
			var c := Vector3(xa + step, hs[(ix + 1) * (nz + 1) + iz + 1], za + step)
			var d := Vector3(xa, hs[ix * (nz + 1) + iz + 1], za + step)
			if (ix + iz) % 2 == 0:
				_face(m, a, b, c)
				_face(m, a, c, d)
			else:
				_face(m, a, b, d)
				_face(m, b, c, d)
	f.mi(f.world, m.commit())


## Where the column halts in S02 (route parameter of the head) and the open patch around it.
func _halt_xz(f: Node) -> Vector2:
	var p := path_at(s_head0 + speed * (float(f.BEATS["S01"]["len"]) + 1.25) - 4.0)
	return Vector2(p.x, p.z)


func _vegetation(f: Node) -> void:
	var halt := _halt_xz(f)
	var rng := RandomNumberGenerator.new()
	rng.seed = 2909
	var trees: Array = [[], [], [], []]
	var rocks: Array = [[], [], []]
	var x := XMIN + 6.0
	while x < XMAX - 6.0:
		var z := ZMIN + 6.0
		while z < ZMAX - 6.0:
			var far := Vector2(x, z - 120.0).length() > 480.0
			var px := x + rng.randf_range(-4.0, 4.0)
			var pz := z + rng.randf_range(-4.0, 4.0)
			z += 9.0 if not far else 15.0
			if absf(pz - Z0) < 7.0 or path_d(px, pz).x < 7.5:
				continue
			if _near_any(px, pz, PADS_XZ, 34.0) or _near_any(px, pz, POSTS_XZ, 42.0) or _spur_d(px, pz) < 11.0:
				continue
			if Vector2(px, pz).distance_to(halt) < 30.0:
				continue
			if Vector2(px, pz).distance_to(MEADOW) < MEADOW_R or _out_d(px, pz) < 5.0:
				continue                                   # the open meadow and the way home stay clear
			var y := h(px, pz)
			if y > 400.0 or (y > 200.0 and rng.randf() < 0.65):
				continue                                   # the crest is mostly bare grass and rock
			var forest := _n.get_noise_2d(px * 2.3 + 77.0, pz * 2.3)
			var r := rng.randf()
			if forest > -0.22 and r < 0.8:
				trees[rng.randi() % 4].append(River.xf(Vector3(px, y - 0.3, pz), rng.randf_range(0.85, 1.35), rng.randf() * TAU))
			elif r > 0.9:
				rocks[rng.randi() % 3].append(River.xf(Vector3(px, y - 0.4, pz), rng.randf_range(0.6, 1.6), rng.randf() * TAU))
		x += 9.0 if absf(x) < 480.0 else 15.0
	for i in 4:
		River.mm(f.world, Mtn.pine(i), trees[i], 0.1)
	for i in 3:
		River.mm(f.world, Mtn.boulder(i), rocks[i], 0.12)
	# boulders along the route, as in K01 and K03
	var along: Array = [[], [], []]
	for k in 160:
		var s := rng.randf_range(20.0, float(_cum[_cum.size() - 1]))
		var p := path_at(s)
		var side := Vector3(-path_dir(s).z, 0, path_dir(s).x) * (rng.randf_range(4.0, 9.0) * (1.0 if rng.randf() < 0.5 else -1.0))
		if Vector2(p.x, p.z).distance_to(halt) < 30.0:
			continue                                   # the halt clearing stays open for the camera (S02-S04)
		along[k % 3].append(River.xf(gp(p.x + side.x, p.z + side.z, -0.3), rng.randf_range(0.4, 1.0), rng.randf() * TAU))
	for i in 3:
		River.mm(f.world, Mtn.boulder(i), along[i], 0.12)


## Grass tufts, dark shrubs and small stones on the detail patch (K01's foreground).
func _clutter(f: Node) -> void:
	var halt := _halt_xz(f)
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	var tufts: Array = [[], []]
	var shrubs: Array = [[], []]
	var stones: Array = [[], [], []]
	for i in 9000:
		var px := rng.randf_range(DX0 + 4.0, DX1 - 4.0)
		var pz := rng.randf_range(DZ0 + 4.0, DZ1 - 4.0)
		var pd := path_d(px, pz).x
		if pd < 1.6 or absf(pz - Z0) < 5.0:
			continue
		var y := h(px, pz)
		var r := rng.randf()
		var xf := River.xf(Vector3(px, y - 0.05, pz), rng.randf_range(0.7, 1.4), rng.randf() * TAU)
		if r < 0.55:
			tufts[i % 2].append(xf)
		elif r < 0.8:
			shrubs[i % 2].append(xf)
		elif pd < 14.0 or r > 0.93:
			stones[i % 3].append(River.xf(Vector3(px, y - 0.15, pz), rng.randf_range(0.12, 0.45), rng.randf() * TAU))
	# denser along the route, where the camera is close (K01's foreground)
	for i in 7000:
		var s := rng.randf_range(0.0, float(_cum[_cum.size() - 1]))
		var p := path_at(s)
		var dd := path_dir(s)
		var off := rng.randf_range(1.8, 22.0) * (1.0 if rng.randf() < 0.5 else -1.0)
		var q := Vector2(p.x - dd.z * off, p.z + dd.x * off) + Vector2(rng.randf_range(-2.0, 2.0), rng.randf_range(-2.0, 2.0))
		var y2 := h(q.x, q.y)
		var r2 := rng.randf()
		if q.distance_to(halt) < 12.0 and r2 > 0.45:
			continue                                   # only grass where the camera moves round Tango
		if r2 < 0.45:
			tufts[i % 2].append(River.xf(Vector3(q.x, y2 - 0.05, q.y), rng.randf_range(0.7, 1.5), rng.randf() * TAU))
		elif r2 < 0.75:
			shrubs[i % 2].append(River.xf(Vector3(q.x, y2 - 0.05, q.y), rng.randf_range(0.6, 1.3), rng.randf() * TAU))
		else:
			stones[i % 3].append(River.xf(Vector3(q.x, y2 - 0.2, q.y), rng.randf_range(0.15, 0.7), rng.randf() * TAU))
	for i in 2:
		River.mm(f.world, Mtn.tuft(i), tufts[i], 0.15, false)
		River.mm(f.world, Mtn.shrub(i), shrubs[i], 0.15, false)
	for i in 3:
		River.mm(f.world, Mtn.boulder(i), stones[i], 0.15)


## Distance from the open spur that runs from the end of the route up to the western post.
func _spur_d(x: float, z: float) -> float:
	var a: Vector2 = PATH_IN[PATH_IN.size() - 1]
	var b: Vector2 = POSTS_XZ[0]
	var ab := b - a
	var u := clampf((Vector2(x, z) - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
	return Vector2(x, z).distance_to(a + ab * u)


func _near_any(x: float, z: float, pts: Array, r: float) -> bool:
	for p in pts:
		if Vector2(x, z).distance_to(p) < r:
			return true
	return false


# ============================================================ the route
func path_at(s: float) -> Vector3:
	s = clampf(s, 0.0, float(_cum[_cum.size() - 1]))
	for i in PATH_IN.size() - 1:
		if s <= float(_cum[i + 1]) or i == PATH_IN.size() - 2:
			var a: Vector2 = PATH_IN[i]
			var b: Vector2 = PATH_IN[i + 1]
			var u := (s - float(_cum[i])) / a.distance_to(b)
			var q := a.lerp(b, u)
			return gp(q.x, q.y)
	return Vector3.ZERO


func path_dir(s: float) -> Vector3:
	var a := path_at(s - 1.5)
	var b := path_at(s + 1.5)
	var d := b - a
	d.y = 0.0
	return d.normalized()


# ============================================================ posts, pads, sky
func _posts(f: Node) -> void:
	var gm := StandardMaterial3D.new()
	gm.vertex_color_use_as_albedo = true
	gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gm.emission_enabled = true
	gm.emission = Color(1.0, 0.55, 0.2)
	gm.emission_energy_multiplier = 4.0
	for q in POSTS_XZ:
		var p := gp(q.x, q.y, -0.2)
		posts.append(p)
		var yaw := 0.15 if q.x < 0.0 else -0.15
		f.mi(f.world, Mtn.sangar(), p, yaw, POST_SIZE)
		var g: MeshInstance3D = f.mi(f.world, Mtn.sangar_glow(), p, yaw, POST_SIZE)
		g.material_override = gm
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var ol := OmniLight3D.new()
		ol.position = p + Vector3(0, 2.0, -4.6).rotated(Vector3.UP, yaw)
		ol.light_color = Color(1.0, 0.6, 0.28)
		ol.light_energy = 5.0
		ol.omni_range = 26.0
		f.world.add_child(ol)


func _pads(f: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 200
	for i in PADS_XZ.size():
		var c: Vector2 = PADS_XZ[i]
		var cp := gp(c.x, c.y)
		pads.append(cp)
		var lamp := OmniLight3D.new()
		lamp.position = cp + Vector3(rng.randf_range(-4.0, 4.0), 2.2, rng.randf_range(-4.0, 4.0))
		lamp.light_color = Color(1.0, 0.62, 0.3)
		lamp.light_energy = 6.0
		lamp.omni_range = 28.0
		f.world.add_child(lamp)
		f.mi(f.world, Troops.fire_logs(), lamp.position - Vector3(0, 2.2, 0))
		for k in 7:
			var a := TAU * k / 7.0 + rng.randf_range(-0.3, 0.3)
			var r := rng.randf_range(7.0, 18.0)
			var q := c + Vector2(cos(a), sin(a)) * r
			f.mi(f.world, Mtn.shelter(k % 2), gp(q.x, q.y, -0.1), rng.randf() * TAU)
			shelter_pos.append(gp(q.x, q.y))


func _stars(f: Node) -> void:
	var m := MB.new()
	m.jit = 0.0
	var rng := RandomNumberGenerator.new()
	rng.seed = 929
	for i in 900:
		var az := rng.randf() * TAU
		var el := asin(rng.randf_range(0.12, 0.98))
		var d := Vector3(cos(el) * cos(az), sin(el), cos(el) * sin(az))
		var c := d * 3500.0
		var s := rng.randf_range(2.0, 5.5)
		var t := d.cross(Vector3.UP).normalized()
		var u := t.cross(d).normalized()
		m.tri(c - t * s, c + t * s, c + u * s * 1.6, Color(0.9, 0.93, 1.0))
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.disable_fog = true
	stars = f.mi(f.world, m.commit())
	stars.material_override = mat
	stars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _night(f: Node) -> void:
	# K01: deep blue-black sky with stars, cool blue moonlight on the slopes, warm lamp points; figures always readable
	f.look("night")
	f._sky(Color(0.01, 0.025, 0.1), Color(0.07, 0.12, 0.3), Color(0.03, 0.05, 0.1))
	f.env.fog_density = 0.0005
	f.env.fog_light_color = Color(0.1, 0.16, 0.36)
	# a soft blue fill so shadows read mid blue, never black; a cool moon from the side picks out the facets
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	f.env.ambient_light_color = Color(0.3, 0.36, 0.55)
	f.env.ambient_light_energy = 0.8
	f.env.adjustment_saturation = 1.05
	f.sun.light_energy = 0.8
	f.sun.light_color = Color(0.7, 0.78, 0.96)
	f.sun.basis = Basis.looking_at(Vector3(0.72, -0.5, 0.3).normalized(), Vector3.UP)
	f.sm.sun_angle_max = 0.6
	f.sm.sun_curve = 0.02
	f.env.tonemap_exposure *= 1.0
	f.sun.directional_shadow_max_distance = 300.0
	_stars(f)


# ============================================================ build, camera, update
func build(f: Node) -> void:
	_init_noise()
	_grid(f, XMIN, XMAX, ZMIN, ZMAX, STEP, [DX0, DX1, DZ0, DZ1], 0.0)
	_grid(f, DX0, DX1, DZ0, DZ1, 4.0, [], 0.0)
	_grid(f, -4600.0, 4600.0, -3600.0, 5600.0, 92.0, [XMIN + 92.0, XMAX - 92.0, ZMIN + 92.0, ZMAX - 92.0], 1.5)
	_vegetation(f)
	_clutter(f)
	_posts(f)
	_pads(f)
	match f.beat:
		"S01", "S02":
			_night(f)
			_column(f)
		"S16":
			_dusk(f)
			_pad_dusk(f)
		"S22", "S23":
			_night(f)
			_column(f)
			if f.beat == "S22":
				_artillery(f)
		"S24", "S25":
			_night(f)
			_column(f)
			if f.beat == "S25":
				_strike(f)
		"S26", "S27", "S28", "S29":
			if f.beat == "S29":
				_dawn(f, 1.0)
			elif f.beat == "S28":
				_dawn(f, 0.55)
			else:
				_night(f)
				_dawn_band(f, 0.5)
			_column(f)
			if f.beat == "S26" or f.beat == "S27":
				_fire_back(f)
				_burning_pads(f, -20.0)
		"S34":
			_day(f)
			_reporters(f)
		"S37":
			_night(f)
		"S38", "S39", "S40":
			_day(f)
		"S43":
			_night(f)
			_column(f)
			_dawn_band(f, 1.0)
		"S03", "S04":
			_night(f)
			_column(f)
			_dawn_band(f, 0.9)          # the faint promise of first light, far east (S03 "before first light", K03)


## A pale band of coming dawn low over the far peaks to the east (+X, spreading toward +Z). k: strength 0..1.
## It follows the camera like the stars, so it always sits on the horizon.
var dawn: MeshInstance3D


func _dawn_band(f: Node, k: float) -> void:
	var m := MB.new()
	m.jit = 0.0
	var r := 3300.0
	var rows := [[0.1, Color(1.0, 0.72, 0.5, 0.8 * k)], [0.17, Color(0.92, 0.76, 0.66, 0.6 * k)],
		[0.27, Color(0.55, 0.65, 0.9, 0.25 * k)], [0.4, Color(0.3, 0.4, 0.8, 0.0)]]
	var segs := 24
	for i in segs:
		var a0 := deg_to_rad(-25.0 + 105.0 * i / segs)
		var a1 := deg_to_rad(-25.0 + 105.0 * (i + 1) / segs)
		var fade0 := sin(PI * float(i) / segs)
		var fade1 := sin(PI * float(i + 1) / segs)
		for j in rows.size() - 1:
			var e0: float = rows[j][0]
			var e1: float = rows[j + 1][0]
			var c0: Color = rows[j][1]
			var c1: Color = rows[j + 1][1]
			var p00 := Vector3(cos(a0) * cos(e0), sin(e0), sin(a0) * cos(e0)) * r
			var p10 := Vector3(cos(a1) * cos(e0), sin(e0), sin(a1) * cos(e0)) * r
			var p01 := Vector3(cos(a0) * cos(e1), sin(e1), sin(a0) * cos(e1)) * r
			var p11 := Vector3(cos(a1) * cos(e1), sin(e1), sin(a1) * cos(e1)) * r
			# per-vertex colours: build the quad as two triangles by hand (MB.tri takes one colour), so use SurfaceTool
			m.v.append_array([p00, p10, p11, p00, p11, p01])
			for c in [Color(c0, c0.a * fade0), Color(c0, c0.a * fade1), Color(c1, c1.a * fade1), Color(c0, c0.a * fade0), Color(c1, c1.a * fade1), Color(c1, c1.a * fade0)]:
				m.c.append(c)
				m.n.append(Vector3.UP)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.disable_fog = true
	mat.no_depth_test = false
	dawn = f.mi(f.world, m.commit())
	dawn.material_override = mat
	dawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## The column after the halt (S03, S04): everyone crouched on the route, Tango with his fist up.
func _halted(f: Node, look_k := 0.0, tango_down := 0.0) -> void:
	_place_column(0.0, _s02_head(f, 99.0), 0.0)
	for i in column.size():
		var fig: Dictionary = column[i]
		if i == 1:
			Soldiers.crouch(fig, 0.55 * tango_down)
			Soldiers.halt_signal(fig, 1.0)
		else:
			Soldiers.crouch(fig, 0.85)
		Soldiers.look_up(fig, 0.15 + 0.35 * look_k)


# ============================================================ the way home, looks, effects (S16, S22-S43)
func _out_cum() -> Array:
	if _cum_out.is_empty():
		_cum_out = [0.0]
		for i in PATH_OUT.size() - 1:
			_cum_out.append(float(_cum_out[i]) + (PATH_OUT[i + 1] as Vector2).distance_to(PATH_OUT[i]))
	return _cum_out


func _out_d(x: float, z: float) -> float:
	var best := 1e9
	var p := Vector2(x, z)
	for i in PATH_OUT.size() - 1:
		var a: Vector2 = PATH_OUT[i]
		var b: Vector2 = PATH_OUT[i + 1]
		var ab := b - a
		var u := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
		best = minf(best, p.distance_to(a + ab * u))
	return best


func out_at(sv: float) -> Vector3:
	var c := _out_cum()
	sv = clampf(sv, 0.0, float(c[c.size() - 1]))
	for i in PATH_OUT.size() - 1:
		if sv <= float(c[i + 1]) or i == PATH_OUT.size() - 2:
			var a: Vector2 = PATH_OUT[i]
			var b: Vector2 = PATH_OUT[i + 1]
			var q := a.lerp(b, (sv - float(c[i])) / a.distance_to(b))
			return gp(q.x, q.y)
	return Vector3.ZERO


func out_dir(sv: float) -> Vector3:
	var d := out_at(sv + 1.5) - out_at(sv - 1.5)
	d.y = 0.0
	return d.normalized()


func out_len() -> float:
	var c := _out_cum()
	return float(c[c.size() - 1])


## The team on the way home: head at route parameter `head`, running (gait 1) or crouched (gait 0); pairs keeps them
## two by two (S28).
func _place_out(head: float, gait: float, pairs := false, run := true) -> void:
	for i in column.size():
		var fig: Dictionary = column[i]
		var sv := head - (float(i / 2) * 3.4 + (i % 2) * 0.6 if pairs else i * 2.6)
		var p := out_at(sv)
		var d := out_dir(sv)
		var side := Vector3(-d.z, 0, d.x) * ((0.9 if i % 2 else -0.9) if pairs else 0.5 * sin(i * 1.7))
		(fig["root"] as Node3D).position = gp(p.x + side.x, p.z + side.z)
		(fig["root"] as Node3D).rotation.y = atan2(-d.x, -d.z)
		if gait > 0.0:
			if run:
				Soldiers.run(fig, sv * 3.2 + i * 0.9)
			else:
				Soldiers.walk(fig, sv * 4.4 + i * 0.7, 0.4, 0.12)
		else:
			Soldiers.crouch(fig, 0.75)


func _dusk(f: Node) -> void:
	# K10: deep orange and violet sky behind the ridge, cool blue shadows on the slope, a warm campfire
	f.look("dusk")
	f._sky(Color(0.12, 0.12, 0.36), Color(0.95, 0.5, 0.28), Color(0.15, 0.13, 0.2))
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	f.env.ambient_light_color = Color(0.42, 0.42, 0.62)
	f.env.ambient_light_energy = 0.8
	f.env.fog_density = 0.0006
	f.sun.light_color = Color(1.0, 0.62, 0.36)
	f.sun.light_energy = 1.2
	f.sun.basis = Basis.looking_at(Vector3(-0.3, -0.25, -0.9).normalized(), Vector3.UP)
	f.sm.sun_angle_max = 0.6


func _day(f: Node) -> void:
	# K21/K22: clear bright day, sunlit pines and grass, snow on the far peaks
	f.look("day")
	f.env.fog_density = 0.00015
	f.env.tonemap_exposure *= 0.82
	f.env.adjustment_saturation = 1.25
	f.env.adjustment_contrast = 1.18
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	f.sun.basis = Basis.looking_at(Vector3(0.45, -0.6, 0.5).normalized(), Vector3.UP)


## Night that greys toward dawn: k 0 = night, 1 = first light (K18, K19).
func _dawn(f: Node, k: float) -> void:
	_night(f)
	f._sky(Color(0.01, 0.025, 0.1).lerp(Color(0.2, 0.3, 0.55), k), Color(0.07, 0.12, 0.3).lerp(Color(0.95, 0.75, 0.55), k), Color(0.03, 0.05, 0.1))
	f.env.ambient_light_color = Color(0.3, 0.36, 0.55).lerp(Color(0.55, 0.55, 0.62), k)
	f.env.ambient_light_energy = 0.8 + 0.4 * k
	f.sun.light_color = Color(0.7, 0.78, 0.96).lerp(Color(1.0, 0.8, 0.6), k)
	f.sun.light_energy = 0.8 + 0.6 * k
	f.sun.basis = Basis.looking_at(Vector3(-0.85, -0.25 - 0.1 * k, -0.2).normalized(), Vector3.UP)
	if stars:
		stars.visible = k < 0.8
	_dawn_band(f, 0.6 + 0.6 * k)


func _fx_flash(f: Node, p: Vector3, t: float, e := 30.0, size := 1.6, col := Color(1.0, 0.85, 0.55)) -> void:
	var ol := OmniLight3D.new()
	ol.position = p
	ol.light_color = col
	ol.light_energy = 0.0
	ol.omni_range = 26.0
	f.world.add_child(ol)
	var m := MB.new()
	m.ico(Vector3.ZERO, 1.0, col, Vector3.ONE, 0.3)
	var mi: MeshInstance3D = f.mi(f.world, m.commit(), p)
	mi.material_override = f.flame_mat()
	mi.scale = Vector3.ZERO
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx.append({"k": "flash", "l": ol, "m": mi, "t": t, "e": e, "s": size})


## A glowing streak (tracer or rocket) flying from a to b, starting at t, taking dur; repeat > 0 makes it come again.
func _fx_streak(f: Node, a: Vector3, b: Vector3, t: float, dur: float, col: Color, thick := 0.12, length := 6.0, repeat := 0.0) -> void:
	var m := MB.new()
	m.jit = 0.0
	m.box(Vector3(0, 0, -length * 0.5), Vector3(thick, thick, length), col)
	var mi: MeshInstance3D = f.mi(f.world, m.commit(), a)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	mat.emission_enabled = true
	mat.emission = col
	mat.emission_energy_multiplier = 6.0
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visible = false
	fx.append({"k": "streak", "m": mi, "a": a, "b": b, "t": t, "d": dur, "r": repeat})


func _fx_flame(f: Node, p: Vector3, t: float, size: float) -> void:
	var fl: MeshInstance3D = f.mi(f.world, Troops.flame(), p)
	fl.material_override = f.flame_mat()
	fl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fl.scale = Vector3.ZERO
	var ol := OmniLight3D.new()
	ol.position = p + Vector3(0, 2.5, 0)
	ol.light_color = Color(1.0, 0.55, 0.22)
	ol.light_energy = 0.0
	ol.omni_range = 22.0
	f.world.add_child(ol)
	fx.append({"k": "flame", "m": fl, "l": ol, "t": t, "s": size, "ph": float(fx.size()) * 1.7})


func _fx_dust(f: Node, p: Vector3, t: float) -> void:
	var mat: StandardMaterial3D = f.smoke_mat(0.7)
	var mi: MeshInstance3D = f.mi(f.world, Camp.puff(fx.size(), Color(0.45, 0.38, 0.3)), p)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visible = false
	fx.append({"k": "dust", "m": mi, "mat": mat, "t": t})


## S16: the western launch pad at dusk: militants waiting by the shelters round a small fire, a sentry by the post.
func _pad_dusk(f: Node) -> void:
	var c: Vector3 = pads[0]
	f.fire(f.world, c + Vector3(2.0, 0, -3.0), 1.4, 7.0, 20.0)
	var rng := RandomNumberGenerator.new()
	rng.seed = 16
	for i in 8:
		var a := TAU * i / 8.0
		var p := c + Vector3(2.0, 0, -3.0) + Vector3(cos(a), 0, sin(a)) * rng.randf_range(2.4, 3.6)
		var fig := Soldiers.make(f.world, "militant", gp(p.x, p.z), atan2(cos(a), sin(a)), i)
		if i % 3 != 0:
			Soldiers.crouch(fig, 0.8)
	var post: Vector3 = posts[0]
	Soldiers.make(f.world, "sentry", post + Vector3(-5.5, 0.1, -3.5), PI, 1, 1.0)


## S22: far ridges lit by distant artillery flashes, again and again through the beat.
func _artillery(f: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 22
	for i in 26:
		var p := Vector3(rng.randf_range(-900.0, 900.0), rng.randf_range(260.0, 420.0), rng.randf_range(650.0, 1300.0))
		_fx_flash(f, p, rng.randf_range(0.5, float(f.dur()) - 0.5), 900.0, 18.0, Color(1.0, 0.65, 0.3))


## S25: grenades and rockets hit the shelters at both pads, the shelters start to burn, the posts above open up.
func _strike(f: Node) -> void:
	var t0: float = f.t_word("they strike")
	var team: Vector3 = path_at(_s02_head(f, 99.0) - 6.0) + Vector3(0, 1.4, 0)
	var rng := RandomNumberGenerator.new()
	rng.seed = 25
	for i in shelter_pos.size():
		var sp: Vector3 = shelter_pos[i]
		var ti := t0 + 0.4 + float(i % 7) * 0.35 + (0.2 if i >= 7 else 0.0)
		if i % 3 == 0:
			var from := team if i < 7 else sp + Vector3(rng.randf_range(-30.0, 30.0), 3.0, -40.0)
			_fx_streak(f, from, sp + Vector3(0, 1.0, 0), ti - 0.5, 0.5, Color(1.0, 0.85, 0.5), 0.3, 4.0)
		_fx_flash(f, sp + Vector3(0, 1.2, 0), ti, 60.0, 2.6)
		_fx_flame(f, sp + Vector3(0, 0.3, 0), ti + 0.3, 2.4)
	for q in posts:
		for k in 10:
			_fx_flash(f, (q as Vector3) + Vector3(rng.randf_range(-4.0, 4.0), 2.0, -5.0), t0 + 3.0 + k * 0.6, 20.0, 0.9)
	_burning_pads(f, 99.0)


## Shelters still burning on the hill above (S26, S27); t < 0 means burning from the start.
func _burning_pads(f: Node, t: float) -> void:
	if t > 50.0:
		return
	for i in range(0, shelter_pos.size(), 2):
		_fx_flame(f, (shelter_pos[i] as Vector3) + Vector3(0, 0.3, 0), t, 2.2)


## S26-S27: the posts are awake: tracer lines from the ridge streak over the team's heads, rounds kick up dirt.
func _fire_back(f: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 26
	var d: float = f.dur()
	for i in 22:
		var q: Vector3 = posts[i % 2]
		var aim := out_at(rng.randf_range(10.0, 90.0)) + Vector3(rng.randf_range(-12.0, 12.0), rng.randf_range(2.0, 7.0), rng.randf_range(-12.0, 12.0))
		var from := q + Vector3(0, 2.2, -5.0)
		_fx_streak(f, from, from + (aim - from) * 1.6, rng.randf_range(0.0, d), 1.1, Color(1.0, 0.45, 0.2), 0.1, 5.0, rng.randf_range(2.2, 3.6))
	if f.beat == "S27":
		for i in 14:
			var sv: float = 40.0 + rng.randf_range(0.0, 40.0)
			var p := out_at(sv) + Vector3(rng.randf_range(-3.0, 3.0), 0.2, rng.randf_range(-3.0, 3.0))
			_fx_dust(f, p, rng.randf_range(1.0, d))


## S34: foreign reporters walking a quiet mountain path in daylight behind Pakistani escorts (K21).
func _reporters(f: Node) -> void:
	var start: float = 300.0
	for i in 9:
		var kind := "sentry" if i < 2 or i == 8 else "reporter"
		var fig := Soldiers.make(f.world, kind, Vector3.ZERO, 0.0, i)
		team_out.append({"fig": fig, "off": i * 2.4, "start": start})


## S01: eight commandos in single file climbing the route; Tango second from the front.
func _column(f: Node) -> void:
	var kinds := ["para", "tango", "radio", "para", "gunner", "para", "para", "gunner"]
	for i in kinds.size():
		var fig := Soldiers.make(f.world, kinds[i], Vector3.ZERO, 0.0, i)
		column.append(fig)


## Head of the column along the route in S02: S01's end, slowing to a halt over the first 2.5 s.
func _s02_head(f: Node, t: float) -> float:
	var h0: float = s_head0 + speed * float(f.BEATS["S01"]["len"])
	var tt := minf(t, 2.5)
	return h0 + speed * (tt - tt * tt / 5.0)


func _place_column(t: float, head := -1.0, gait := 1.0) -> void:
	if head < 0.0:
		head = s_head0 + speed * t
	for i in column.size():
		var fig: Dictionary = column[i]
		var s := head - i * 2.7 - (0.3 if i % 2 else 0.0)
		var p := path_at(s)
		var d := path_dir(s)
		var side := Vector3(-d.z, 0, d.x) * (0.5 * sin(i * 1.7))
		var q := gp(p.x + side.x, p.z + side.z)
		(fig["root"] as Node3D).position = q
		(fig["root"] as Node3D).rotation.y = atan2(-d.x, -d.z)
		Soldiers.walk(fig, s * 4.4 + i * 0.7, 0.38 * gait, 0.1 * gait, 0.85 * gait)


## Camera keys never sit closer than `clear` metres above the ground under them.
func _safe(ks: Array, clear := 3.0) -> Array:
	for k in ks:
		var p: Vector3 = k[1]
		k[1] = Vector3(p.x, maxf(p.y, h(p.x, p.z) + clear), p.z)
	return ks


func keys(f: Node) -> Array:
	return _safe(_keys(f))


## A key behind and above the whole column (head at route parameter head), looking along it and up toward `toward`
## by `k` (0 = straight along the column): back metres behind its middle, up metres above it.
func _follow(head: float, back: float, up: float, toward: Vector3, k: float) -> Array:
	var c := Vector3.ZERO
	for i in 8:
		c += path_at(head - i * 2.7)
	c /= 8.0
	var dc := path_dir(head - 10.0)
	var sd := Vector3(-dc.z, 0, dc.x)
	var tgt := (c + dc * 10.0 + Vector3(0, 1.5, 0)).lerp(toward, k)
	return [0.0, c - dc * back + sd * 3.0 + Vector3(0, up, 0), tgt, 48.0]


## Camera low on the route `back` metres behind Tango at the halt (1.4 m above the ground there), looking up the route
## at `pitch` degrees: about 20 puts the crouched team low in frame and the post on the ridge above them.
## Returns [position, target].
func _behind_team(f: Node, back: float, pitch: float) -> Array:
	var hs := _s02_head(f, 99.0)
	var tango := path_at(hs - 3.0)
	var p := path_at(hs - 3.0 - back)
	var dir := Vector3(tango.x - p.x, 0, tango.z - p.z).normalized()
	var pos := Vector3(p.x, h(p.x, p.z) + 1.4, p.z)
	return [pos, pos + dir * 10.0 + Vector3(0, 10.0 * tan(deg_to_rad(pitch)), 0)]


## The orbit round the halted team (S03-S04): [centre, the route direction (the way the team faces), radius, height].
func _orbit(f: Node) -> Array:
	var hs := _s02_head(f, 99.0)
	var c := path_at(hs - 10.0)
	return [c, path_dir(hs - 10.0), 14.0, 3.6]


## A point on that orbit: u 0 and 1 are behind the team, u 0.5 in front of them (full turn, anticlockwise).
func _orbit_pos(orb: Array, u: float) -> Vector3:
	var c: Vector3 = orb[0]
	var td: Vector3 = orb[1]
	var sd := Vector3(-td.z, 0, td.x)
	var a := PI + TAU * u
	return c + (td * cos(a) + sd * sin(a)) * float(orb[2]) + Vector3(0, float(orb[3]), 0)


func _keys(f: Node) -> Array:
	var d: float = f.dur()
	match f.beat:
		"S01":
			# low behind the last man, looking up the column; on "into land held by Pakistan" rise to show the ridge
			# and the post's glow ahead
			var tr: float = f.t_word("into land")
			var tail0 := path_at(s_head0 - 20.0)
			var dir0 := path_dir(s_head0 - 20.0)
			var sd0 := Vector3(-dir0.z, 0, dir0.x)
			var tail1 := path_at(s_head0 - 20.0 + speed * tr)
			var head1 := path_at(s_head0 + speed * tr)
			var tail2 := path_at(s_head0 - 20.0 + speed * d)
			var head2 := path_at(s_head0 + speed * d)
			var post: Vector3 = posts[0]
			var kend := _follow(s_head0 + speed * d, 12.0, 6.0, post, 0.06)
			kend[0] = d
			return [
				[0.0, tail0 - dir0 * 4.0 + sd0 * 1.4 + Vector3(0, 1.5, 0), path_at(s_head0 - 11.0) + Vector3(0, 1.2, 0), 44.0],
				[tr - 1.0, tail1 - dir0 * 4.8 + sd0 * 1.7 + Vector3(0, 2.2, 0), head1.lerp(post, 0.3) + Vector3(0, 0.5, 0), 44.0],
				kend]
		"S02":
			# continue from S01's last frame; ease in over the column as it halts and Tango raises his fist (seen from
			# behind and above: his face is never shown); on "two militant camps" crane up and over to both launch
			# pads with the posts above (K02)
			var d1: float = f.BEATS["S01"]["len"]
			var post: Vector3 = posts[0]
			var hs := _s02_head(f, 10.0)
			var tango := path_at(hs - 3.0)
			var td := path_dir(hs - 3.0)
			var tside := Vector3(-td.z, 0, td.x)
			var tc: float = f.t_word("two militant")
			var mid: Vector3 = (pads[0] as Vector3).lerp(pads[1], 0.5)
			return [
				_follow(s_head0 + speed * d1, 12.0, 6.0, post, 0.06).duplicate(),
				[tc - 0.3, tango - td * 9.0 + tside * 3.5 + Vector3(0, 5.0, 0), tango + Vector3(0, 1.4, 0) + td * 2.0, 40.0],
				[tc + 4.5, tango - td * 22.0 + Vector3(0, 45.0, 0), mid.lerp(tango, 0.5) + Vector3(0, 8.0, 0), 46.0],
				# the aerial over both camps keeps the map's orientation: looking west along the line, so the Indian
				# side (-Z) is on the right of frame and the Pakistani ridge (+Z) on the left (decided 2026-11-20)
				[d, mid + AERIAL, mid + Vector3(0, 10.0, 10.0), 46.0]]
		"S03":
			# (review 2026-11-23: slower everywhere) from S02's aerial, a slow tilt up into an empty sky (no helicopters);
			# a gentle descent onto the halted team; then a full 360-degree orbit round them that passes their front and
			# ends behind them, looking out over the far peaks to the faint first light (the "background")
			var mid: Vector3 = (pads[0] as Vector3).lerp(pads[1], 0.5)
			var a0 := mid + AERIAL
			var tl: float = f.t_word("first light")
			var orb := _orbit(f)
			var c: Vector3 = orb[0]
			var ks: Array = [
				[0.0, a0, mid + Vector3(0, 10.0, 10.0), 46.0],
				[4.2, a0 + Vector3(0, 14.0, 0.0), a0 + Vector3(-260.0, 160.0, 0.0), 52.0],
				[6.6, c + Vector3(30.0, 46.0, -30.0), c + Vector3(0, 6.0, 0), 50.0]]
			var t0 := 8.0
			var t1 := minf(tl - 0.2, d - 1.6)
			for i in 9:
				var u := float(i) / 8.0
				ks.append([t0 + (t1 - t0) * u, _orbit_pos(orb, u), c + Vector3(0, 1.2, 0), 46.0])
			var east := Vector3(1.0, 0.0, 0.25).normalized()
			ks.append([d, _orbit_pos(orb, 1.0) + Vector3(0, 0.8, 0), c + east * 400.0 + Vector3(0, 120.0, 0), 46.0])
			return ks
		"S04":
			# a slow turn back to the team (the post above them), held into the first question; then a drone move over
			# them and out across the mountains, climbing until the sky fills the frame for the cut
			var orb2 := _orbit(f)
			var c2: Vector3 = orb2[0]
			var td: Vector3 = orb2[1]
			var sd := Vector3(-td.z, 0, td.x)
			var east2 := Vector3(1.0, 0.0, 0.25).normalized()
			var a: Array = _behind_team(f, 15.0, 25.0)
			var p_end := _orbit_pos(orb2, 1.0) + Vector3(0, 0.8, 0)
			return [
				[0.0, p_end, c2 + east2 * 400.0 + Vector3(0, 120.0, 0), 46.0],
				[4.5, a[0], a[1], 46.0],
				[7.5, (a[0] as Vector3) + td * 6.0 + Vector3(0, 5.0, 0), c2 + td * 30.0 + Vector3(0, 8.0, 0), 48.0],
				[11.0, c2 + td * 40.0 + sd * 12.0 + Vector3(0, 34.0, 0), c2 + td * 150.0 + Vector3(0, 40.0, 0), 50.0],
				[14.0, c2 + td * 80.0 + sd * 18.0 + Vector3(0, 70.0, 0), c2 + td * 220.0 + Vector3(0, 140.0, 0), 52.0],
				[d, c2 + td * 100.0 + sd * 20.0 + Vector3(0, 95.0, 0), c2 + td * 160.0 + Vector3(0, 420.0, 0), 54.0]]
		"S16":
			# down out of the map into the launch pad at dusk: militants by the fire, the post just above (K10)
			var c: Vector3 = pads[0]
			var post: Vector3 = posts[0]
			var look := c.lerp(post, 0.3)
			return [[0.0, c + Vector3(0, 70.0, 40.0), c, 46.0], [d * 0.55, c + Vector3(26.0, 26.0, -46.0), c + Vector3(0, 3.0, 0), 46.0],
				[d, c + Vector3(20.0, 19.0, -38.0), look.lerp(c, 0.5) + Vector3(0, 3.0, 0), 44.0]]
		"S22":
			# track with the column as it moves out and crosses the stream: seen from the +X side, so they move from
			# India (screen right) toward Pakistan (screen left); far ridges flicker with artillery
			var a := path_at(70.0)
			var b := path_at(96.0)
			return [[0.0, a + Vector3(22.0, 6.0, 2.0), a + Vector3(0, 3.0, 12.0), 46.0], [d, b + Vector3(22.0, 6.0, 4.0), b + Vector3(0, 4.0, 14.0), 46.0]]
		"S23":
			var a2 := path_at(212.0)
			var b2 := path_at(226.0)
			var dd := path_dir(220.0)
			var sd := Vector3(-dd.z, 0, dd.x)
			return [[0.0, a2 + sd * 7.0 + Vector3(0, 2.4, 0), a2 + dd * 6.0 + Vector3(0, 1.5, 0), 46.0],
				[d, b2 + sd * 7.0 + Vector3(0, 2.4, 0), b2 + dd * 4.0 + Vector3(0, 1.5, 0), 46.0]]
		"S24":
			var mid: Vector3 = (pads[0] as Vector3).lerp(pads[1], 0.5)
			var lo: Array = _behind_team(f, 16.0, 20.0)
			return [[0.0, lo[0], lo[1], 46.0], [d * 0.45, (lo[0] as Vector3) + Vector3(20.0, 40.0, -30.0), mid, 46.0],
				[d, mid + AERIAL * 0.85, mid + Vector3(0, 10.0, 10.0), 46.0]]
		"S25":
			var mid2: Vector3 = (pads[0] as Vector3).lerp(pads[1], 0.5)
			return [[0.0, mid2 + AERIAL * 0.85, mid2 + Vector3(0, 10.0, 10.0), 46.0], [d, mid2 + AERIAL * 0.72, mid2 + Vector3(0, 8.0, 10.0), 44.0]]
		"S26":
			# follow behind the team as they turn for home, tracer fire over their heads from the ridge behind
			var o0 := out_at(4.0)
			var o1 := out_at(4.0 + 3.0 * d)
			return [[0.0, o0 - out_dir(4.0) * 12.0 + Vector3(0, 5.0, 0), o0 + out_dir(4.0) * 8.0 + Vector3(0, 3.0, 0), 48.0],
				[d, o1 - out_dir(4.0 + 3.0 * d) * 12.0 + Vector3(0, 5.0, 0), o1 + out_dir(4.0 + 3.0 * d) * 8.0 + Vector3(0, 3.0, 0), 48.0]]
		"S27":
			var s0: float = 4.0 + 3.0 * float(f.BEATS["S26"]["len"])
			var p0 := out_at(s0)
			var p1 := out_at(s0 + 3.0 * d)
			var sd2 := Vector3(-out_dir(s0).z, 0, out_dir(s0).x)
			return [[0.0, p0 + sd2 * 8.0 + Vector3(0, 2.2, 0), p0 + Vector3(0, 1.2, 0), 46.0],
				[d, p1 + sd2 * 8.0 + Vector3(0, 2.2, 0), p1 + Vector3(0, 1.2, 0), 46.0]]
		"S28":
			var m3 := gp(MEADOW.x, MEADOW.y)
			var tm3 := out_at(4.0 + 3.0 * (float(f.BEATS["S26"]["len"]) + float(f.BEATS["S27"]["len"])) + 14.0)
			return [[0.0, tm3 + Vector3(26.0, 16.0, 6.0), tm3 + Vector3(0, 1.0, -4.0), 46.0], [d, tm3 + Vector3(22.0, 13.0, -6.0), tm3 + Vector3(0, 1.0, -14.0), 44.0]]
		"S29":
			var e := out_at(out_len() - 4.0)
			return [[0.0, e + Vector3(10.0, 3.0, -8.0), e + Vector3(0, 1.4, 0), 44.0], [d * 0.5, e + Vector3(12.0, 5.0, -10.0), e + Vector3(0, 1.6, 0), 44.0],
				[d, e + Vector3(14.0, 18.0, -16.0), e + Vector3(-200.0, 60.0, 160.0), 48.0]]
		"S34":
			var r0 := path_at(300.0)
			var r1 := path_at(300.0 - 1.1 * d)
			return [[0.0, r0 + Vector3(-5.0, 4.0, 7.0), r0 + Vector3(0, 1.2, -6.0), 44.0], [d, r1 + Vector3(-5.0, 4.0, 7.0), r1 + Vector3(0, 1.2, -6.0), 44.0]]
		"S37":
			var q2 := path_at(200.0)
			return [[0.0, q2 + Vector3(10.0, 6.0, -10.0), q2 + Vector3(0, 220.0, 120.0), 50.0], [d * 0.45, q2 + Vector3(10.0, 6.0, -10.0), q2 + Vector3(0, 160.0, 120.0), 50.0],
				[d, q2 + Vector3(6.0, 4.0, -6.0), q2, 44.0]]
		"S38":
			var mid3: Vector3 = (pads[0] as Vector3).lerp(pads[1], 0.5)
			return [[0.0, mid3 + AERIAL, mid3 + Vector3(0, 10.0, 10.0), 46.0], [d, mid3 + AERIAL + Vector3(0, 10.0, 80.0), mid3 + Vector3(0, 10.0, 10.0), 46.0]]
		"S39":
			var r2 := path_at(240.0)
			var mid4: Vector3 = (pads[0] as Vector3).lerp(pads[1], 0.5)
			return [[0.0, mid4 + AERIAL + Vector3(0, 10.0, 80.0), mid4 + Vector3(0, 10.0, 10.0), 46.0], [d, r2 + Vector3(26.0, 18.0, -26.0), r2 + Vector3(0, 0, 20.0), 46.0]]
		"S40":
			var mid5: Vector3 = (pads[0] as Vector3).lerp(pads[1], 0.5)
			var r3 := path_at(240.0)
			return [[0.0, r3 + Vector3(26.0, 18.0, -26.0), r3 + Vector3(0, 0, 20.0), 46.0], [d * 0.5, mid5 + Vector3(260.0, 150.0, -160.0), mid5, 46.0],
				[d, mid5 + Vector3(300.0, 170.0, 40.0), mid5, 46.0]]
		"S43":
			# echo of the hook: the column on the dark slope, first light growing behind the ridge; rise toward it
			var post2: Vector3 = posts[0]
			var tail := path_at(s_head0 - 20.0)
			var dir0 := path_dir(s_head0 - 20.0)
			var kend := _follow(s_head0 + speed * d, 14.0, 10.0, post2, 0.55)
			kend[0] = d
			return [[0.0, tail - dir0 * 4.0 + Vector3(0, 1.8, 0), path_at(s_head0 - 11.0) + Vector3(0, 1.4, 0), 46.0], kend]
	return [[0.0, Vector3(0, 300, -400), Vector3(0, 150, 200), 50.0], [d, Vector3(0, 300, -400), Vector3(0, 150, 200), 50.0]]


func update(f: Node, t: float) -> void:
	# never let a camera move dip into the hillside (spline overshoot between a high and a low key)
	var cp: Vector3 = f.cam.position
	var gmin := h(cp.x, cp.z) + 1.4
	if cp.y < gmin:
		f.cam.position.y = gmin
	if stars:
		stars.position = f.cam.position
	if dawn:
		dawn.position = f.cam.position
	match f.beat:
		"S03":
			_halted(f)
		"S22":
			_place_column(t, 70.0 + 26.0 * t / float(f.dur()) + 21.0, 1.0)
		"S23":
			var tm: float = f.t_word("steps on")
			var go := 212.0 + 21.0 + minf(t, tm) * 0.9 + maxf(0.0, t - tm - 4.0) * 0.5
			var gait := 1.0 if t < tm or t > tm + 4.0 else 0.0
			_place_column(t, go, gait)
			if t >= tm:
				Soldiers.kneel(column[5], 1.0 - smoothstep(tm + 3.5, tm + 4.5, t))
				if t < tm + 4.0:
					Soldiers.crouch(column[4], 0.6)
		"S24":
			_halted(f, 0.6, 0.0)
		"S25":
			_halted(f, 0.6, 0.0)
			var tb: float = f.t_word("turn for home")
			if t > tb:
				for i in column.size():
					var r: Node3D = (column[i] as Dictionary)["root"]
					r.rotation.y += PI
		"S26":
			_place_out(4.0 + 3.0 * t, 1.0)
		"S27":
			_place_out(4.0 + 3.0 * float(f.BEATS["S26"]["len"]) + 3.0 * t, 1.0)
		"S28":
			# pairs sprint across the open meadow while the rest crouch at the treeline
			var base: float = 4.0 + 3.0 * (float(f.BEATS["S26"]["len"]) + float(f.BEATS["S27"]["len"]))
			var c2 := _out_cum()
			for i in column.size():
				var fig: Dictionary = column[i]
				var pair := i / 2
				var t_go := 1.0 + pair * 2.6
				var sv: float = base + (5.5 * clampf(t - t_go, 0.0, 9.0) if t > t_go else 0.0) - (i % 2) * 0.8
				var p := out_at(sv)
				var dd := out_dir(sv)
				var sd := Vector3(-dd.z, 0, dd.x) * (1.0 if i % 2 else -1.0)
				(fig["root"] as Node3D).position = gp(p.x + sd.x, p.z + sd.z)
				(fig["root"] as Node3D).rotation.y = atan2(-dd.x, -dd.z)
				if t > t_go and t < t_go + 9.0:
					Soldiers.run(fig, sv * 3.0 + i)
				else:
					Soldiers.crouch(fig, 0.75)
		"S29":
			_place_out(out_len() - 3.0, 0.0)
			Soldiers.halt_signal(column[1], smoothstep(1.0, 2.0, t))
			for i in column.size():
				Soldiers.look_up(column[i], 0.1)
		"S34":
			for r2 in team_out:
				var fig2: Dictionary = r2["fig"]
				var sv2: float = float(r2["start"]) - float(r2["off"]) - 1.1 * t
				var p2 := path_at(sv2)
				var d2 := -path_dir(sv2)
				(fig2["root"] as Node3D).position = p2
				(fig2["root"] as Node3D).rotation.y = atan2(-d2.x, -d2.z)
				Soldiers.walk(fig2, sv2 * 4.4, 0.35, 0.05)
		"S43":
			_place_column(t)
			if dawn:
				dawn.transparency = 1.0 - smoothstep(0.0, float(f.dur()), t)
		"S04":
			_halted(f, smoothstep(1.0, 4.0, t), smoothstep(2.0, 5.0, t))
		"S01":
			_place_column(t)
		"S02":
			var gait := clampf(1.0 - t / 2.5, 0.0, 1.0)
			_place_column(t, _s02_head(f, t), gait)
			var tango: Dictionary = column[1]
			Soldiers.halt_signal(tango, smoothstep(1.2, 2.4, t))
			for i in column.size():
				if i != 1:
					var k := smoothstep(2.4 + i * 0.12, 3.4 + i * 0.12, t)
					if k > 0.0:
						Soldiers.crouch(column[i], k * 0.85)
						Soldiers.hold(column[i])
	_update_fx(f, t)


func _update_fx(f: Node, t: float) -> void:
	var g: float = f.gt(t)
	for e in fx:
		match String(e["k"]):
			"flash":
				var k := exp(-pow((t - float(e["t"])) * 5.0, 2.0))
				(e["l"] as OmniLight3D).light_energy = float(e["e"]) * k
				(e["m"] as MeshInstance3D).scale = Vector3.ONE * float(e["s"]) * k
			"streak":
				var mi: MeshInstance3D = e["m"]
				var tt := t - float(e["t"])
				if float(e["r"]) > 0.0 and tt > 0.0:
					tt = fposmod(tt, float(e["r"]))
				var u := tt / float(e["d"])
				mi.visible = u >= 0.0 and u <= 1.0
				if mi.visible:
					var a: Vector3 = e["a"]
					var b: Vector3 = e["b"]
					mi.position = a.lerp(b, u)
					mi.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.95 else Vector3.RIGHT)
			"flame":
				var k2 := smoothstep(float(e["t"]), float(e["t"]) + 1.5, t)
				var w := 1.0 + 0.18 * sin(g * 9.0 + float(e["ph"])) + 0.1 * sin(g * 14.3 + float(e["ph"]) * 2.0)
				(e["m"] as MeshInstance3D).scale = Vector3(1.0, w, 1.0) * float(e["s"]) * k2
				(e["l"] as OmniLight3D).light_energy = 6.0 * k2 * w
			"dust":
				var u2 := (t - float(e["t"])) / 0.9
				var mi2: MeshInstance3D = e["m"]
				mi2.visible = u2 > 0.0 and u2 < 1.0
				if mi2.visible:
					mi2.scale = Vector3.ONE * (0.3 + 0.9 * u2)
					(e["mat"] as StandardMaterial3D).albedo_color.a = 0.7 * (1.0 - u2)


# ============================================================ vertical Shorts (Shorts_Plan.md staging, Playbook 0a)
## Camera keys for the 1080x1920 Short segments staged on this set (V1a, V2a, V2b, V2c, V3a). The camera keeps height, so
## the vertical FOV here is wider than the long video's; subjects sit in the middle third, clear of the top 15% (hook text)
## and the bottom 25% (captions, YouTube buttons).
func short_keys(f: Node) -> Array:
	var d: float = f.dur()
	match f.short:
		"V1a":
			# N1: the column climbing up the frame toward the post's glow at the top; the camera climbs with them
			var post: Vector3 = posts[0]
			var tail := path_at(s_head0 - 22.0)
			var dir := path_dir(s_head0 - 22.0)
			var tail2 := path_at(s_head0 - 22.0 + speed * d)
			var head2 := path_at(s_head0 + speed * d)
			# aim along the column itself: the vertical frame is only ~39 degrees wide, so the post off to the side would
			# pull the men out of frame; the column stacks up the frame toward the ridge
			return _safe([[0.0, tail - dir * 7.0 + Vector3(0, 3.0, 0), path_at(s_head0 - 6.0) + Vector3(0, 2.5, 0), 64.0],
				[d, tail2 - dir * 9.0 + Vector3(0, 5.0, 0), path_at(s_head0 + speed * d + 4.0) + Vector3(0, 6.0, 0), 62.0]], 1.2)
		"V2a":
			# N2: the post at the top firing tracer, the burning shelters below it, the team running out at the bottom
			var c: Vector3 = pads[0]
			var post2: Vector3 = posts[0]
			var look := c.lerp(post2, 0.45) + Vector3(0, 4.0, 0)
			return _safe([[0.0, out_at(30.0) + Vector3(0, 22.0, 0), look, 62.0], [d, out_at(24.0) + Vector3(0, 21.0, 0), look, 60.0]], 2.0)
		"V2b":
			# S28: behind the pairs, high, looking down the slope: they sprint up the frame toward the treeline
			var base: float = 4.0 + 3.0 * (float(f.BEATS["S26"]["len"]) + float(f.BEATS["S27"]["len"]))
			return _safe([[0.0, out_at(base - 5.0) + Vector3(0, 6.0, 0), out_at(base + 16.0), 60.0],
				[d, out_at(base + 22.0) + Vector3(0, 6.5, 0), out_at(base + 44.0), 60.0]], 2.0)
		"V2c":
			# S29: close on the team among the trees, the leader counting; on "comes home" rise into the dawn
			var e := out_at(out_len() - 3.0)
			return _safe([[0.0, e + Vector3(5.0, 2.2, -4.0), e + Vector3(0, 1.3, 0), 58.0], [d * 0.55, e + Vector3(4.0, 3.4, -4.0), e + Vector3(0, 1.5, 0), 58.0],
				[d, e + Vector3(3.0, 26.0, -3.0), e + Vector3(300.0, 130.0, 60.0), 62.0]], 1.2)
		"V3a":
			# N3: flashes among the shelters at night, then one rise straight up over them (the map follows in V3b)
			var c3: Vector3 = pads[0]
			return _safe([[0.0, c3 + Vector3(12.0, 5.0, -26.0), c3 + Vector3(0, 2.0, 0), 60.0], [4.0, c3 + Vector3(10.0, 8.0, -22.0), c3 + Vector3(0, 2.0, 0), 60.0],
				[d, c3 + Vector3(0, 150.0, -36.0), c3, 62.0]], 2.0)
	return keys(f)
