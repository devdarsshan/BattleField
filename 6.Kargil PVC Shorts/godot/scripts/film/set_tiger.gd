extends RefCounted
## Set A: the Tiger Hill massif above the Drass valley, built in code (Kargil_Shot_List.md; stills K01, K02, K03, K12,
## K14-K18). Beats S01-S04, S10, S11, S15, S21-S24, S26-S34, S42, S43 (night, dusk, dawn and day versions).
## Axes: the summit is at the origin (x, z) and +Y is up. The Drass valley with the river and the Srinagar-Leh road runs
## east-west (along X) to the south (-Z). The north-eastern face (+X, +Z) is a near-vertical wall of rock and snow,
## built as its own mesh (a height field cannot stand vertical); the long western ridge runs to -X, a lower eastern
## ridge to +X, the southern spur down to the valley. No trees anywhere above the valley floor (Drass is treeless).
## Diorama compression: the peak stands PEAK m above the valley (really about 1,800 m), the face is FACE_H m high
## (the script says about a thousand feet, ~300 m).

const PEAK := 640.0
const VZ := -900.0                  # the river's mean z
const FACE_D := 62.0                # the face's top edge, this far from the summit toward the north-east
const FACE_H := 300.0
const LEAN := 0.13                  # the face leans back: its foot is LEAN * FACE_H further out than its top
const FACE_W := 165.0               # half width of the full-height face (it fades into the slopes beyond)
const XMIN := -1500.0
const XMAX := 1500.0
const ZMIN := -1300.0
const ZMAX := 1300.0
const STEP := 12.0
const N := Vector3(0.70710678, 0.0, 0.70710678)     # the face's outward direction (north-east)
const U := Vector3(0.70710678, 0.0, -0.70710678)    # along the face (to the south-east)
## Where Yadav is on the face in the hook (metres below the top edge, wall coordinates)
const V_YADAV := -30.0

var _n: FastNoiseLite
var _n2: FastNoiseLite
var _nf: FastNoiseLite
var _nw: FastNoiseLite
var _nr: FastNoiseLite
var C0 := Vector3.ZERO              # the middle of the face's top edge (on the ground)
var TOP_Y := 0.0
var stars: MeshInstance3D
var fx := Fx.new()
var yadav: Dictionary
var climbers: Array = []
var defenders: Array = []
var trucks: Array = []
var sangars: Array = []              # ground positions of the summit sangars
var mood := "night"
var fine_rects: Array = []           # the 4 m ground grids [x0, x1, z0, z1] (mesh_h needs them)
var flats: Array = []                # level places for staging: [Vector2 centre, radius, height]
var patches: Array = []              # extra fine-ground patches [x0, x1, z0, z1] (sets fill it before build)
var broken := false                  # after the capture (S30 on): sangars broken, no defenders
var lip: Array = []                  # the two forward sangars on the lip: {"p", "yaw", "slit"}
var team: Array = []                 # the Ghatak platoon in the assault beats
var flare: OmniLight3D
var flare_ball: MeshInstance3D
var victors: Array = []


# ============================================================ terrain
func _init_noise() -> void:
	_n = FastNoiseLite.new()
	_n.seed = 1999
	_n.frequency = 0.004
	_n.fractal_octaves = 4
	_n2 = FastNoiseLite.new()
	_n2.seed = 703
	_n2.frequency = 0.025
	_nf = FastNoiseLite.new()
	_nf.seed = 5060
	_nf.frequency = 0.0009
	_nf.fractal_octaves = 3
	_nw = FastNoiseLite.new()
	_nw.seed = 44
	_nw.frequency = 0.045
	_nw.fractal_octaves = 3
	_nr = FastNoiseLite.new()
	_nr.seed = 326
	_nr.frequency = 0.0042
	_nr.fractal_type = FastNoiseLite.FRACTAL_RIDGED
	_nr.fractal_octaves = 4
	C0 = N * FACE_D
	TOP_Y = _raw(C0.x, C0.z)
	C0.y = TOP_Y


func river_z(x: float) -> float:
	return VZ + 45.0 * sin(x / 320.0) + 18.0 * sin(x / 97.0 + 1.3)


func road_z(x: float) -> float:
	return river_z(x) + 34.0 + 6.0 * sin(x / 150.0)


## The massif alone: the summit cone, the western and eastern ridges and the southern spur.
func _massif(x: float, z: float) -> float:
	var r := Vector2(x, z).length()
	var m := PEAK * exp(-pow(r / 300.0, 1.12))
	if x < 0.0:
		var s := -x
		var d := absf(z - 40.0 * sin(x / 260.0))
		m = maxf(m, (PEAK * 0.84 - 0.24 * s + 22.0 * sin(s / 85.0)) * exp(-pow(d / (95.0 + 0.07 * s), 2.0)))
	else:
		var d2 := absf(z + 30.0 - 0.18 * x)
		m = maxf(m, (PEAK * 0.72 - 0.36 * x + 15.0 * sin(x / 70.0)) * exp(-pow(d2 / 85.0, 2.0)))
	if z < 0.0:
		var d3 := absf(x + 60.0 + 0.1 * z)
		m = maxf(m, (PEAK * 0.62 + 0.42 * z) * exp(-pow(d3 / 160.0, 2.0)))
	return m


## The valley and the ranges around it, without the massif.
func _base(x: float, z: float) -> float:
	var d := z - river_z(x)
	var dd := signf(d) * maxf(0.0, absf(d) - 60.0)            # a flat green floor either side of the river
	var b := 0.0
	if dd < 0.0:
		b = (300.0 + 340.0 * (0.5 + 0.5 * _nr.get_noise_2d(x * 0.45, z * 0.45))) * (1.0 - exp(dd / 380.0))   # peaks south of the valley
	else:
		b = 230.0 * (1.0 - exp(-dd / 380.0))
	var far := smoothstep(1900.0, 3400.0, Vector2(x, z + 300.0).length())
	b += far * (200.0 + 300.0 * (0.5 + 0.5 * _nf.get_noise_2d(x, z)) + 380.0 * (0.5 + 0.5 * _nr.get_noise_2d(x * 0.35, z * 0.35)))   # the far ranges: ridged peaks
	return b


func _raw(x: float, z: float) -> float:
	var d := absf(z - river_z(x))
	var b := maxf(_massif(x, z), _base(x, z))
	var up := smoothstep(40.0, 200.0, d)
	b += 30.0 * _n.get_noise_2d(x, z) * up
	b += (70.0 * _nr.get_noise_2d(x, z) - 25.0) * up * smoothstep(60.0, 400.0, b)   # jagged ridges and spires up high
	b += 3.0 * _n2.get_noise_2d(x, z) * smoothstep(30.0, 90.0, d)
	var r := Vector2(x, z).length()
	b += (16.0 * _nr.get_noise_2d(x * 7.0, z * 7.0) - 6.0) * smoothstep(24.0, 50.0, r) * smoothstep(320.0, 140.0, r)   # broken rock round the top
	b = lerpf(b, PEAK - 28.0 + 2.0 * _n2.get_noise_2d(x * 3.0, z * 3.0), smoothstep(30.0, 19.0, r))   # the small summit plateau
	return b


## Wall coordinates: dn (out from the face's top edge, along N), du (along U).
func _wall_uv(x: float, z: float) -> Vector2:
	var q := Vector3(x, 0, z) - Vector3(C0.x, 0, C0.z)
	return Vector2(q.dot(N), q.dot(U))


func h(x: float, z: float) -> float:
	var b := _raw(x, z)
	if C0 == Vector3.ZERO:
		return b
	# a level shelf of snow behind the lip, where the two forward sangars stand (S28-S29)
	var sh := Vector2(C0.x, C0.z) - Vector2(N.x, N.z) * 16.0
	b = lerpf(b, TOP_Y + 0.6 + 0.4 * _n2.get_noise_2d(x * 4.0, z * 4.0), smoothstep(40.0, 24.0, Vector2(x, z).distance_to(sh)))
	for fl in flats:
		var dfl := Vector2(x, z).distance_to(fl[0])
		if dfl < float(fl[1]) + 16.0:
			b = lerpf(b, float(fl[2]) + 0.3 * _n2.get_noise_2d(x * 4.0, z * 4.0), smoothstep(float(fl[1]) + 16.0, float(fl[1]), dfl))
	var w := _wall_uv(x, z)
	var k := smoothstep(FACE_W + 80.0, FACE_W - 10.0, absf(w.y))
	if w.x > -12.0 and k > 0.0:
		# the hillside stays ~10 m inside the face, so the wall mesh (with its bulges and recesses) is always in front
		var dn := w.x + 10.0
		var prof := TOP_Y - maxf(dn, 0.0) / LEAN
		if prof < TOP_Y - FACE_H:
			prof = TOP_Y - FACE_H - 0.62 * (dn - LEAN * FACE_H)  # scree below the face
		prof = maxf(prof, _base(x, z))
		b = lerpf(b, minf(b, prof), k)
	return b


func gp(x: float, z: float, lift := 0.0) -> Vector3:
	return Vector3(x, h(x, z) + lift, z)


const SNOW := Color(0.88, 0.92, 0.97)
const ROCK := Color(0.29, 0.28, 0.27)
const ROCK_GREY := Color(0.16, 0.16, 0.19)
const SCREE := Color(0.34, 0.31, 0.27)
const GRASS := Color(0.17, 0.33, 0.09)


func _land_color(p: Vector3, ny: float) -> Color:
	var n := _n2.get_noise_2d(p.x * 1.7, p.z * 1.7)
	var big := _n.get_noise_2d(p.x * 1.9 + 300.0, p.z * 1.9)
	var d := absf(p.z - river_z(p.x))
	if Vector2(p.x, p.z).length() < 26.0 and p.y > PEAK - 45.0:
		return SNOW.lerp(Color(0.42, 0.38, 0.34), clampf(0.35 + 0.6 * n, 0.0, 0.9))   # trodden snow and rock on the top
	if d < 70.0 and p.y < 25.0:
		return GRASS.lerp(Color(0.32, 0.5, 0.16), 0.5 + 0.5 * n)          # green valley floor (K03)
	var snowline := (235.0 if mood == "day" else 270.0) + 110.0 * big
	var ochre := mood == "day" and _n.get_noise_2d(p.x * 0.45 - 700.0, p.z * 0.45) > 0.22   # warm ochre streaks in the rock (K12, K03)
	var far := Vector2(p.x, p.z + 300.0).length() > 1900.0
	if far and p.y > 420.0 + 120.0 * big and ny > 0.8:
		return SNOW.darkened(0.06 * n)
	if far:
		return ROCK_GREY.lerp(ROCK, 0.6).lightened(0.15).darkened(0.08 * n)
	if p.y > snowline and ny > 0.62:
		return SNOW.darkened(0.04 * n)                        # snowfields on the gentler ground up high
	if p.y > snowline + 160.0 and ny > 0.5:
		return SNOW.darkened(0.09)
	if ny < 0.7:
		if ochre:
			return Color(0.46, 0.37, 0.25).darkened(0.08 * n)
		return ROCK_GREY.lerp(ROCK, 0.5 + 0.5 * big).darkened(0.08 * n)   # rock faces
	if p.y < 120.0:
		return SCREE.lerp(Color(0.4, 0.35, 0.27), 0.5 + 0.5 * big).darkened(0.06 * n)   # tan scree low down
	if ochre:
		return Color(0.45, 0.37, 0.26).darkened(0.05 * n)
	return ROCK.lerp(SCREE, 0.5 + 0.5 * n).darkened(0.05 * n)


func _face(m: MB, a: Vector3, b: Vector3, c: Vector3) -> void:
	var nn := (b - a).cross(c - a).normalized()
	if nn.y < 0.0:
		nn = -nn
	m.tri(a, b, c, _land_color((a + b + c) / 3.0, nn.y))


func _grid(f: Node, x0: float, x1: float, z0: float, z1: float, step: float, hole: Array, sink: float) -> void:
	var nx := int((x1 - x0) / step)
	var nz := int((z1 - z0) / step)
	var hs := PackedFloat32Array()
	hs.resize((nx + 1) * (nz + 1))
	for ix in nx + 1:
		for iz in nz + 1:
			hs[ix * (nz + 1) + iz] = h(x0 + ix * step, z0 + iz * step) - sink
	var m := MB.new()
	m._h = 1999 + int(step)
	m.jit = 0.05
	for ix in nx:
		for iz in nz:
			var xa := x0 + ix * step
			var za := z0 + iz * step
			var skip := false
			for hl in (hole if hole.size() > 0 and hole[0] is Array else [hole]):
				if hl.size() == 4 and xa >= hl[0] and xa + step <= hl[1] and za >= hl[2] and za + step <= hl[3]:
					skip = true
			if skip:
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


# ============================================================ the north-eastern face
## A point on the face: u along it (metres, + toward the south-east), v height from its top edge (negative = below).
func wall_p(u: float, v: float, out := 0.0) -> Vector3:
	var depth := LEAN * (-v) + 5.0 * _nw.get_noise_2d(u, v) + 1.6 * _n2.get_noise_2d(u * 5.0, v * 5.0) + 0.35 * _n2.get_noise_2d(u * 14.0 + 9.0, v * 14.0)
	depth -= 46.0 * smoothstep(FACE_W - 25.0, FACE_W + 18.0, absf(u))   # the sides fold back into the mountain
	depth -= 10.0 * smoothstep(-14.0, 2.0, v)                           # the lip rolls over to meet the top
	return C0 + U * u + Vector3(0, v, 0) + N * (depth + out)


## The face's outward normal at (u, v), from neighbouring points.
## The face's large-scale outward normal (ledges and buttresses only, without the small facets): decides the snow.
func wall_ns(u: float, v: float) -> Vector3:
	var e := 2.0
	var dz := func(uu: float, vv: float) -> float: return LEAN * (-vv) + 5.0 * _nw.get_noise_2d(uu, vv)
	var du: float = (dz.call(u + e, v) - dz.call(u - e, v)) / (2.0 * e)
	var dv: float = (dz.call(u, v + e) - dz.call(u, v - e)) / (2.0 * e)
	# surface point P = C0 + U*u + UP*v + N*depth: tangents (U + N*du) and (UP + N*dv)
	var nn := (U + N * du).cross(Vector3.UP + N * dv).normalized()
	return nn if nn.dot(N) > 0.0 else -nn


func wall_n(u: float, v: float) -> Vector3:
	var a := wall_p(u - 1.0, v)
	var b := wall_p(u + 1.0, v)
	var c := wall_p(u, v - 1.0)
	var d := wall_p(u, v + 1.0)
	var nn := (b - a).cross(d - c).normalized()
	return nn if nn.dot(N) > 0.0 else -nn


func _wall_color(p: Vector3, nn: Vector3, u: float, v: float) -> Color:
	var n := _n2.get_noise_2d(u * 2.1, v * 2.1)
	nn = wall_ns(u, v)
	# snow lies in thin horizontal ledges (a band in v, wavering along u) and runs down a few narrow gullies (K01),
	# so from afar the face reads as dark rock striped with white, not as blotches
	var waver := 4.0 * _nw.get_noise_2d(u * 0.18, 7.0)
	var band := sin((v + waver) * 0.42 + 0.6 * _n2.get_noise_2d(u * 0.3, v * 0.1))
	if nn.y > 0.66 or (band > 0.82 and nn.y > 0.18):
		return SNOW.darkened(0.03 * n)                                 # snow on the ledges
	if nn.y > 0.1 and _nw.get_noise_2d(u * 1.1 + 50.0, v * 0.08) > 0.62:
		return SNOW.darkened(0.12 + 0.04 * n)                         # streaks of snow down the gullies
	return ROCK_GREY.lerp(Color(0.24, 0.22, 0.22), 0.5 + 0.5 * n).darkened(0.12 * absf(n))


func _wall(f: Node) -> void:
	var cell := 1.5
	var u0 := -(FACE_W + 24.0)
	var nu := int(2.0 * (FACE_W + 24.0) / cell)
	var v0 := -FACE_H - 8.0
	var nv := int((FACE_H + 12.0) / cell)
	var pts: Array = []
	for i in nu + 1:
		var row := PackedVector3Array()
		for j in nv + 1:
			row.append(wall_p(u0 + i * cell, v0 + j * cell))
		pts.append(row)
	var m := MB.new()
	m._h = 3071
	m.jit = 0.06
	for i in nu:
		for j in nv:
			var a: Vector3 = pts[i][j]
			var b: Vector3 = pts[i + 1][j]
			var c: Vector3 = pts[i + 1][j + 1]
			var d: Vector3 = pts[i][j + 1]
			var uu := u0 + (i + 0.5) * cell
			var vv := v0 + (j + 0.5) * cell
			for tr in ([[a, b, c], [a, c, d]] if (i + j) % 2 == 0 else [[a, b, d], [b, c, d]]):
				var p0: Vector3 = tr[0]
				var p1: Vector3 = tr[1]
				var p2: Vector3 = tr[2]
				var nn: Vector3 = (p1 - p0).cross(p2 - p0).normalized()
				if nn.dot(N) < 0.0:
					nn = -nn
				m.tri(p0, p1, p2, _wall_color((p0 + p1 + p2) / 3.0, nn, uu, vv))
	f.mi(f.world, m.commit())


## The climbing line: u on the face for a height v (the route wanders between the ledges).
func route_u(v: float) -> float:
	return 7.0 * sin(v / 37.0) + 3.0 * sin(v / 11.0)


## A climber at height v on the route, offset `side` metres along the face: [position, yaw]. Faces the rock.
func on_route(v: float, side := 0.0) -> Array:
	var u := route_u(v) + side
	var p := wall_p(u, v, 1.05)
	var nn := wall_n(u, v)
	return [p - Vector3(0, 0.9, 0), atan2(nn.x, nn.z)]


func _rope(f: Node, v_top: float, v_bot: float) -> void:
	var m := MB.new()
	m.jit = 0.0
	var prev := Vector3.ZERO
	var v := v_top
	var first := true
	while v >= v_bot:
		var p := wall_p(route_u(v) + 0.25, v, 0.95)
		if not first:
			m.cyl(prev, p, 0.035, 0.035, 4, Soldiers.ROPE, false, false)
		prev = p
		first = false
		v -= 1.0
	var mi: MeshInstance3D = f.mi(f.world, m.commit())
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# pitons where the rope is fixed, every ~12 m
	var pm := MB.new()
	v = v_top
	while v >= v_bot:
		pm.box(wall_p(route_u(v) + 0.25, v, 0.7), Vector3(0.12, 0.12, 0.12), Color(0.6, 0.6, 0.62))
		v -= 12.0
	f.mi(f.world, pm.commit())


# ============================================================ the summit
func summit_y() -> float:
	return h(0.0, 0.0)


## A sangar after the fight (K16, S30 on): walls knocked down to waist height, the roof gone, stones and timbers scattered.
static var _broken_cache: ArrayMesh


static func broken_sangar() -> ArrayMesh:
	if _broken_cache != null:
		return _broken_cache
	var m := MB.new()
	m._h = 778
	m.jit = 0.05
	var hw := 3.0
	var hd := 2.25
	Mtn._stone_wall(m, Vector3(-hw, 0, hd), Vector3(hw, 0, hd), 1.1, 0.6)
	Mtn._stone_wall(m, Vector3(-hw, 0, -hd), Vector3(-hw, 0, hd), 0.8, 0.6)
	Mtn._stone_wall(m, Vector3(hw, 0, -hd), Vector3(hw, 0, 0.4), 1.25, 0.6)
	Mtn._stone_wall(m, Vector3(-hw, 0, -hd), Vector3(-1.2, 0, -hd), 0.55, 0.6)
	Mtn._stone_wall(m, Vector3(1.1, 0, -hd), Vector3(hw, 0, -hd), 0.7, 0.6)
	for i in 22:
		var a := m.rnd() * TAU
		var r := 2.5 + m.rnd() * 3.5
		m.box(Vector3(cos(a) * r, 0.15, sin(a) * r), Vector3(0.4 + m.rnd() * 0.4, 0.25 + m.rnd() * 0.2, 0.35 + m.rnd() * 0.3), Mtn.STONE[i % 4], Transform3D(Basis(Vector3.UP, m.rnd() * 3.0), Vector3.ZERO))
	for i in 4:
		var a2 := m.rnd() * TAU
		m.box(Vector3(cos(a2) * 1.5, 0.25 + 0.3 * i, sin(a2) * 1.2), Vector3(2.6, 0.18, 0.22), Color(0.3, 0.24, 0.18), Transform3D(Basis(Vector3.UP, a2).rotated(Vector3.RIGHT, 0.3 * (i - 1.5)), Vector3.ZERO))
	m.box(Vector3(0, -0.05, 0), Vector3(2 * hw - 0.6, 0.1, 2 * hd - 0.6), Color(0.2, 0.17, 0.14))
	_broken_cache = m.commit()
	return _broken_cache


func _sangar_mesh() -> ArrayMesh:
	return broken_sangar() if broken else Mtn.sangar()


func _summit(f: Node) -> void:
	var gm := StandardMaterial3D.new()
	gm.vertex_color_use_as_albedo = true
	gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gm.emission_enabled = true
	gm.emission = Color(1.0, 0.55, 0.2)
	gm.emission_energy_multiplier = 4.0
	# four sangars on the plateau, slits toward the slopes (north-east face, east, south, west ridge) (K02)
	var spots := [[Vector2(9, 8), PI * 0.25 + PI], [Vector2(11, -7), PI * 0.6 + PI], [Vector2(-4, -11), PI],
		[Vector2(-12, 3), PI * 1.5 + PI]]
	for s in spots:
		var q: Vector2 = s[0]
		var yaw: float = s[1]
		var p := gp(q.x, q.y, -0.25)
		sangars.append(p)
		f.mi(f.world, _sangar_mesh(), p, yaw, 1.35)
		if (mood == "night" or mood == "dusk") and not broken:
			var g: MeshInstance3D = f.mi(f.world, Mtn.sangar_glow(), p, yaw, 1.35)
			g.material_override = gm
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var ol := OmniLight3D.new()
			ol.position = p + Vector3(0, 2.2, -4.0).rotated(Vector3.UP, yaw)
			ol.light_color = Color(1.0, 0.6, 0.28)
			ol.light_energy = 4.0
			ol.omni_range = 22.0
			f.world.add_child(ol)
	# two forward sangars on the lip of the north-east face, slits looking down it (K01; the bunkers of S28-S29)
	for du in [-16.0, 14.0]:
		var lp: Vector3 = C0 + U * float(du) - N * 17.0
		var p2 := gp(lp.x, lp.z, -0.3)
		var yaw2 := atan2(N.x, N.z) + PI
		sangars.append(p2)
		lip.append({"p": p2, "yaw": yaw2, "slit": p2 + Basis(Vector3.UP, yaw2) * (Vector3(1.75, 1.35, -1.9) * 1.35)})
		f.mi(f.world, _sangar_mesh(), p2, yaw2, 1.35)
		if (mood == "night" or mood == "dusk") and not broken:
			var g2: MeshInstance3D = f.mi(f.world, Mtn.sangar_glow(), p2, yaw2, 1.35)
			g2.material_override = gm
			g2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# rock teeth round the rim of the plateau (K02)
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var teeth: Array = [[], [], []]
	for i in 70:
		var a := rng.randf() * TAU
		var r := rng.randf_range(22.0, 48.0)
		var q := Vector2(cos(a), sin(a)) * r
		if Vector2(q.x, q.y).distance_to(Vector2(C0.x, C0.z) - Vector2(N.x, N.z) * 16.0) < 42.0:
			continue                                     # keep the lip above the climbing line clear
		if f.beat == "S30" and Vector2(q.x, q.y).distance_to(Vector2(24.0, 10.0)) < 14.0:
			continue                                     # S30's camera starts here
		teeth[i % 3].append(River.xf(gp(q.x, q.y, -1.0), rng.randf_range(1.0, 2.6), rng.randf() * TAU))
	for i in 3:
		River.mm(f.world, Mtn.boulder(i), teeth[i], 0.12)
	# low stone breastworks round the edge of the plateau (K02)
	var wm := MB.new()
	wm._h = 51
	wm.jit = 0.04
	var arcs := [[0.2, 1.3, 18.0], [1.9, 2.9, 17.0], [3.4, 4.3, 17.5], [4.8, 5.9, 18.5]]
	for a in arcs:
		var a0: float = a[0]
		var a1: float = a[1]
		var r: float = a[2]
		var n := 8
		for i in n:
			var t0 := lerpf(a0, a1, float(i) / n)
			var t1 := lerpf(a0, a1, float(i + 1) / n)
			var p0 := gp(cos(t0) * r, sin(t0) * r, -0.1)
			var p1 := gp(cos(t1) * r, sin(t1) * r, -0.1)
			Mtn._stone_wall(wm, p0, Vector3(p1.x, p0.y, p1.z), 1.1, 0.7)
	f.mi(f.world, wm.commit())
	# the defenders: NLI in khaki and grey behind the walls, two looking down the north-east face (K02)
	var at := [[Vector2(15, 9), 0.5, true], [Vector2(12, 14), 0.75, false], [Vector2(17, 1), 0.2, true],
		[Vector2(3, -16), -2.9, true], [Vector2(-14, -8), -2.0, false], [Vector2(-16, 6), -1.4, true],
		[Vector2(3, 3), 0.9, false], [Vector2(-3, 9), 1.4, false]]
	if broken:
		return
	for i in at.size():
		var q: Vector2 = at[i][0]
		var yaw := atan2(-q.x, -q.y) + PI          # facing outward
		var d := Soldiers.make(f.world, "nli", gp(q.x, q.y, -0.05), yaw, i)
		if at[i][2]:
			Soldiers.aim(d, 1.0)
			Soldiers.crouch(d, 0.25, 0.1)
		defenders.append(d)


# ============================================================ the valley
func _valley(f: Node) -> void:
	# river: a strip of faceted blue along the valley floor
	var m := MB.new()
	m.jit = 0.04
	var x := XMIN - 600.0
	var wcol := Color(0.24, 0.42, 0.56)
	while x < XMAX + 600.0:
		var x1 := x + 24.0
		var z0 := river_z(x)
		var z1 := river_z(x1)
		var y0 := h(x, z0) + 0.5
		var y1 := h(x1, z1) + 0.5
		m.quad(Vector3(x, y0, z0 - 9.0), Vector3(x1, y1, z1 - 9.0), Vector3(x1, y1, z1 + 9.0), Vector3(x, y0, z0 + 9.0), wcol)
		x = x1
	f.mi(f.world, m.commit())
	# the road
	var r := MB.new()
	r.jit = 0.02
	x = XMIN - 600.0
	while x < XMAX + 600.0:
		var x1 := x + 20.0
		var a := road_z(x)
		var b := road_z(x1)
		r.quad(Vector3(x, h(x, a) + 0.35, a - 3.5), Vector3(x1, h(x1, b) + 0.35, b - 3.5), Vector3(x1, h(x1, b) + 0.35, b + 3.5), Vector3(x, h(x, a) + 0.35, a + 3.5), Color(0.3, 0.29, 0.27))
		x = x1
	f.mi(f.world, r.commit())


## A convoy on the road (S03: its lights at night). Trucks drive east (+X); positions are set in update().
func _convoy(f: Node, n: int, lights: bool) -> void:
	var lm := StandardMaterial3D.new()
	lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	lm.albedo_color = Color(1.0, 0.92, 0.7)
	lm.emission_enabled = true
	lm.emission = Color(1.0, 0.9, 0.65)
	lm.emission_energy_multiplier = 8.0
	for i in n:
		var root := Node3D.new()
		f.world.add_child(root)
		var t: MeshInstance3D = f.mi(root, Camp.truck(), Vector3.ZERO, PI, 1.6)
		t.rotation.y = PI                       # truck fronts are at -X; turn to face +X
		if lights:
			var bm := MB.new()
			bm.jit = 0.0
			bm.ico(Vector3.ZERO, 2.2, Color.WHITE)
			for s in [-1.0, 1.0]:
				var g: MeshInstance3D = f.mi(root, bm.commit(), Vector3(5.8, 2.0, 1.2 * s))
				g.material_override = lm
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var sl := SpotLight3D.new()
			sl.position = Vector3(6.0, 2.2, 0)
			sl.rotation.y = -PI * 0.5
			sl.rotation.x = -0.12
			sl.light_color = Color(1.0, 0.9, 0.7)
			sl.light_energy = 12.0
			sl.spot_range = 70.0
			sl.spot_angle = 30.0
			root.add_child(sl)
		trucks.append(root)


func _place_convoy(t: float) -> void:
	for i in trucks.size():
		var x := -900.0 + i * 38.0 + 9.0 * t
		var z := road_z(x) - 1.5
		var x2 := x + 4.0
		var root: Node3D = trucks[i]
		root.position = gp(x, z, 0.0)
		root.rotation.y = -atan2(road_z(x2) - road_z(x), 4.0)


# ============================================================ sky and looks
func _stars(f: Node) -> void:
	var m := MB.new()
	m.jit = 0.0
	var rng := RandomNumberGenerator.new()
	rng.seed = 1999
	for i in 1100:
		var az := rng.randf() * TAU
		var el := asin(rng.randf_range(0.1, 0.98))
		var d := Vector3(cos(el) * cos(az), sin(el), cos(el) * sin(az))
		var c := d * 3800.0
		var s := rng.randf_range(2.2, 6.0)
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
	# K01/K02: deep blue-black sky with stars, cool moonlight from the north-east on the face, snow catching it
	f.look("night")
	f._sky(Color(0.01, 0.02, 0.09), Color(0.06, 0.1, 0.26), Color(0.03, 0.05, 0.1))
	f.env.fog_density = 0.00022
	f.env.fog_light_color = Color(0.1, 0.15, 0.34)
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	f.env.ambient_light_color = Color(0.3, 0.34, 0.48)
	f.env.ambient_light_energy = 0.5
	f.env.adjustment_saturation = 1.08
	f.sun.light_energy = 0.6
	f.env.adjustment_contrast = 1.26
	f.sun.light_color = Color(0.68, 0.78, 1.0)
	f.sun.basis = Basis.looking_at(Vector3(-0.55, -0.55, -0.62).normalized(), Vector3.UP)
	f.sm.sun_angle_max = 0.6
	f.sm.sun_curve = 0.02
	f.sun.directional_shadow_max_distance = 600.0
	_stars(f)


## Low mist banks below the face and over the valley (K01's lower left).
func _mist(f: Node, col := Color(0.42, 0.5, 0.7), alpha := 0.22) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	for i in 26:
		var a := rng.randf_range(-0.6, 2.4)
		var r := rng.randf_range(380.0, 900.0)
		var p := Vector3(cos(a) * r, 0, sin(a) * r)
		p.y = _base(p.x, p.z) + rng.randf_range(80.0, 200.0)
		var mi: MeshInstance3D = f.mi(f.world, Camp.puff(i, col), p)
		mi.scale = Vector3(rng.randf_range(70.0, 140.0), rng.randf_range(10.0, 22.0), rng.randf_range(60.0, 120.0))
		mi.material_override = f.smoke_mat(alpha)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## The Indian bombardment lighting the summit area in pulses (S01-S04 night of 3-4 July; S26-S27).
func _shelling(f: Node, every := 2.6, seed := 3) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var t := rng.randf_range(0.3, 1.5)
	while t < float(f.dur()) - 0.3:
		var a := rng.randf() * TAU
		var r := rng.randf_range(30.0, 150.0)
		var p := gp(cos(a) * r, sin(a) * r, 2.0)
		if Vector2(p.x, p.z).distance_to(Vector2(C0.x, C0.z)) < 50.0:
			p += Vector3(-30, 0, -30)
		fx.flash(f, p, t, 90.0, 6.0, Color(1.0, 0.6, 0.28), 140.0, 0.35)
		fx.smoke(f, p + Vector3(0, 4, 0), t + 0.1, 9.0, 9.0, Color(0.32, 0.32, 0.36), 0.45)
		t += every * rng.randf_range(0.5, 1.4)


# ============================================================ the climbers
func _climbers(f: Node, n_below: int) -> void:
	var r: Array = on_route(V_YADAV)
	yadav = Soldiers.make(f.world, "grenadier", r[0], r[1], 0)
	for i in n_below:
		var rv: Array = on_route(V_YADAV - 6.0 - i * 5.0, 0.0)
		climbers.append(Soldiers.make(f.world, "ghatak", rv[0], rv[1], i + 1))
	_rope(f, V_YADAV + 2.6, -FACE_H + 4.0)


func _climb_anim(t: float, speed := 0.1) -> void:
	var v := V_YADAV + speed * t
	var r: Array = on_route(v)
	(yadav["root"] as Node3D).position = r[0]
	(yadav["root"] as Node3D).rotation.y = r[1]
	Soldiers.climb(yadav, t * 1.4)
	for i in climbers.size():
		var vi := V_YADAV - 6.0 - i * 5.0 + speed * 1.3 * t
		var ri: Array = on_route(vi)
		(climbers[i]["root"] as Node3D).position = ri[0]
		(climbers[i]["root"] as Node3D).rotation.y = ri[1]
		Soldiers.climb(climbers[i], t * 1.7 + i * 1.3)


# ============================================================ looks for dawn and day
## A pale band of coming dawn low in the east (+X), following the camera like the stars.
var dawn: MeshInstance3D
var dawn_k := -1.0


func _dawn_band(f: Node, k: float) -> void:
	var m := MB.new()
	m.jit = 0.0
	var r := 3300.0
	var rows := [[0.04, Color(1.0, 0.66, 0.46, 0.85)], [0.12, Color(0.98, 0.72, 0.64, 0.6)],
		[0.24, Color(0.6, 0.62, 0.9, 0.25)], [0.38, Color(0.3, 0.4, 0.8, 0.0)]]
	var segs := 28
	for i in segs:
		var a0 := deg_to_rad(-60.0 + 120.0 * i / segs)
		var a1 := deg_to_rad(-60.0 + 120.0 * (i + 1) / segs)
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
	dawn = f.mi(f.world, m.commit())
	dawn.material_override = mat
	dawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	dawn.transparency = 1.0 - clampf(k, 0.0, 1.0)


## Night greying to dawn: k 0 = night, 1 = first sun on the peaks (K16: cold pink light on the snow).
func _dawn_light(f: Node, k: float) -> void:
	dawn_k = k
	f._sky(Color(0.01, 0.02, 0.09).lerp(Color(0.22, 0.32, 0.6), k), Color(0.06, 0.1, 0.26).lerp(Color(0.98, 0.72, 0.62), k), Color(0.03, 0.05, 0.1).lerp(Color(0.3, 0.3, 0.4), k))
	f.env.ambient_light_color = Color(0.3, 0.34, 0.48).lerp(Color(0.6, 0.6, 0.72), k)
	f.env.ambient_light_energy = 0.5 + 0.35 * k
	f.sun.light_color = Color(0.68, 0.78, 1.0).lerp(Color(1.0, 0.72, 0.62), k)
	f.sun.light_energy = 0.6 + 0.9 * k
	f.sun.basis = Basis.looking_at(Vector3(-0.55, -0.55, -0.62).lerp(Vector3(-0.92, -0.18, -0.25), k).normalized(), Vector3.UP)
	f.env.fog_light_color = Color(0.1, 0.15, 0.34).lerp(Color(0.7, 0.6, 0.7), k)
	if stars:
		stars.transparency = clampf(k * 1.4, 0.0, 1.0)
	if dawn:
		dawn.transparency = 1.0 - clampf(0.3 + k, 0.0, 1.0)


func _dawn(f: Node, k: float) -> void:
	_night(f)
	_dawn_band(f, 1.0)
	_dawn_light(f, k)


func _day(f: Node) -> void:
	# K12/K17: clear hard light in thin air, deep blue sky, long views
	f.look("day")
	f._sky(Color(0.06, 0.24, 0.7), Color(0.62, 0.76, 0.92), Color(0.5, 0.48, 0.44))
	f.env.fog_density = 0.00024
	f.env.fog_light_color = Color(0.66, 0.75, 0.9)
	f.env.fog_aerial_perspective = 0.35
	f.env.ambient_light_energy *= 0.7
	f.sun.light_energy = 1.75
	f.env.tonemap_exposure *= 0.74
	f.env.adjustment_saturation = 1.3
	f.env.adjustment_contrast = 1.16
	# a lower sun from the side, so the facets split into lit and shadowed planes as in K12 and K03
	f.sun.basis = Basis.looking_at(Vector3(-0.62, -0.42, 0.66).normalized(), Vector3.UP)
	f.sun.directional_shadow_max_distance = 1400.0


# ============================================================ the assault (S26-S29, S43)
## The platoon: the leader (Yadav) and n men on the rope below him.
func _team(f: Node, n: int, lead_kind := "grenadier") -> void:
	var r: Array = on_route(-FACE_H + 2.0)
	yadav = Soldiers.make(f.world, lead_kind, r[0], r[1], 0)
	for i in n:
		team.append(Soldiers.make(f.world, "ghatak", r[0], r[1], i + 1))


func _place_team(v_lead: float, gap: float, t: float, climbing := true) -> void:
	var r: Array = on_route(v_lead)
	(yadav["root"] as Node3D).position = r[0]
	(yadav["root"] as Node3D).rotation.y = r[1]
	if climbing:
		Soldiers.climb(yadav, t * 1.5)
	for i in team.size():
		var vi := v_lead - gap * (i + 1)
		var ri: Array = on_route(vi)
		(team[i]["root"] as Node3D).position = ri[0]
		(team[i]["root"] as Node3D).rotation.y = ri[1]
		Soldiers.climb(team[i], t * 1.7 + i * 1.3, 1.0 if climbing else 0.6)


## The platoon at the foot of the face (S26), a loose group on the scree, looking up.
func _foot_spots() -> Array:
	var out: Array = []
	var base := wall_p(route_u(-FACE_H + 4.0), -FACE_H + 4.0, 0.0)
	for i in 8:
		var q := base + N * (5.0 + (i % 3) * 2.6) + U * (-6.0 + i * 1.7)
		out.append(gp(q.x, q.z, 0.0))
	return out


func _flare(f: Node, t0: float) -> void:
	flare = OmniLight3D.new()
	flare.light_color = Color(1.0, 0.98, 0.9)
	flare.light_energy = 0.0
	flare.omni_range = 220.0
	f.world.add_child(flare)
	var m := MB.new()
	m.ico(Vector3.ZERO, 1.0, Color.WHITE)
	flare_ball = f.mi(f.world, m.commit())
	flare_ball.material_override = f.flame_mat()
	flare_ball.visible = false
	flare.set_meta("t0", t0)


func _flare_step(t: float) -> void:
	if flare == null:
		return
	var t0: float = flare.get_meta("t0")
	var u := t - t0
	var on := u > 0.0 and u < 9.0
	flare_ball.visible = on
	if on:
		var base: Vector3 = flare.get_meta("base", C0 + N * 40.0 + U * 10.0 + Vector3(0, 70.0, 0))
		var p := base + Vector3(0, -4.5 * u, 0)
		flare.position = p
		flare_ball.position = p
		flare_ball.scale = Vector3.ONE * 1.4
		flare.light_energy = 14.0 * smoothstep(0.0, 0.4, u) * (1.0 - smoothstep(7.0, 9.0, u)) * (1.0 + 0.1 * sin(u * 23.0))
	else:
		flare.light_energy = 0.0


## The lip bunkers firing down the face (S28-S29): muzzle flashes at the slits and tracers down toward the climbers.
func _lip_fire(f: Node, t0: float, t1: float, stop0 := 1e9) -> void:
	for k in lip.size():
		var sl: Vector3 = lip[k]["slit"]
		var end := minf(t1, stop0) if k == 0 else t1
		fx.burst_fire(f, sl + N * 0.6, t0, end, 0.13, 10.0)
		var tt := t0
		var i := 0
		while tt < end:
			var tgt := wall_p(route_u(-20.0 - 7.0 * (i % 5)) + (i % 3) * 3.0 - 3.0, -16.0 - 7.0 * (i % 5), 1.2)
			fx.streak(f, sl + N * 0.8, tgt, tt, 0.35, Color(1.0, 0.55, 0.2), 0.08, 3.5)
			tt += 0.28 + 0.1 * (i % 3)
			i += 1


func _victors(f: Node, n: int) -> void:
	var spots := [Vector2(6, 2), Vector2(9, 12), Vector2(-2, 8), Vector2(14, -3), Vector2(2, -6), Vector2(-8, 0), Vector2(12, 6)]
	for i in n:
		var q: Vector2 = spots[i % spots.size()]
		var kind := "grenadier" if i == 0 else "ghatak"
		var fig := Soldiers.make(f.world, kind, gp(q.x, q.y, -0.05), atan2(N.x, N.z) + PI + 0.6 * sin(i * 2.1), i)
		if i == 0:
			Soldiers.kneel(fig, 0.9)                       # Yadav, wounded, down on one knee
		elif i % 3 == 1:
			Soldiers.crouch(fig, 0.5, 0.2)
		victors.append(fig)


# ============================================================ build, camera, update
func build(f: Node) -> void:
	_init_noise()
	_stage_flats(f)
	match f.beat:
		"S10":
			# a trodden track along the crest: small level steps the footprints sit on
			var xt := 530.0
			while xt > 290.0:
				add_flat(xt, east_crest_z(xt), 3.5, -0.4)
				xt -= 5.0
		"S22", "S23":
			for k in 3:
				var zf := -470.0 - k * 26.0
				add_flat(spur_x(zf) + (k - 1) * 14.0, zf, 9.0)
		"S31", "S32", "S33":
			var cf := crest_at(-250.0, west_crest_z(-250.0))
			add_flat(cf.x, cf.z, 14.0, -3.0)
	if patches.is_empty():
		match f.beat:
			"S10":
				patches = [[240.0, 540.0, -20.0, 110.0]]
			"S22", "S23", "S34":
				patches = [[-70.0, 70.0, -760.0, -300.0]]
			"S31", "S32", "S33":
				patches = [[-500.0, -190.0, -250.0, 110.0]]
	match f.beat:
		"S01", "S02", "S03", "S04", "S26", "S27", "S28", "S29", "S43":
			mood = "night"
		"S30", "S42":
			mood = "dawn"
		_:
			mood = "day"
	broken = f.beat in ["S30", "S31", "S32", "S33", "S34", "S42"]
	var holes: Array = [[-120.0, 240.0, -120.0, 240.0]]
	for pt in patches:
		# snap each patch to the coarse grid so its hole lines up with whole cells
		var x0: float = XMIN + floor((float(pt[0]) - XMIN) / STEP) * STEP
		var x1: float = XMIN + ceil((float(pt[1]) - XMIN) / STEP) * STEP
		var z0: float = ZMIN + floor((float(pt[2]) - ZMIN) / STEP) * STEP
		var z1: float = ZMIN + ceil((float(pt[3]) - ZMIN) / STEP) * STEP
		holes.append([x0, x1, z0, z1])
	fine_rects = holes
	_grid(f, XMIN, XMAX, ZMIN, ZMAX, STEP, holes, 0.0)
	_grid(f, -120.0, 240.0, -120.0, 240.0, 4.0, [], 0.0)
	for hl in holes.slice(1):
		_grid(f, hl[0], hl[1], hl[2], hl[3], 4.0, [], 0.0)
	_grid(f, -7000.0, 7000.0, -6000.0, 7000.0, 140.0, [XMIN + 140.0, XMAX - 140.0, ZMIN + 140.0, ZMAX - 140.0], 2.0)
	_wall(f)
	_valley(f)
	_summit(f)
	match f.beat:
		"S01", "S02", "S03", "S04":
			_night(f)
			_climbers(f, 5)
			_convoy(f, 9, true)
			_shelling(f, 3.4, int(f.beat.substr(1)))
		"S26":
			_night(f)
			_team(f, 7)
			_rope(f, -FACE_H + 14.0, -FACE_H + 1.0)
			_shelling(f, 1.6, 26)
		"S27":
			_night(f)
			_team(f, 4)
			_rope(f, -138.0, -FACE_H + 1.0)
			_shelling(f, 2.2, 27)
			if f.short == "V1a":
				# Short 1's opener: a flare bursts over the climbers at frame 0 (motion in the first frame)
				_flare(f, 0.0)
				flare.set_meta("base", wall_p(route_u(-150.0), -150.0) + N * 30.0 + U * 6.0 + Vector3(0, 45.0, 0))
		"S28":
			_night(f)
			_team(f, 5)
			_rope(f, -8.0, -FACE_H + 1.0)
			_flare(f, f.t_word("spotted") - 0.3)
			_lip_fire(f, f.t_word("Machine guns"), f.dur())
			_shelling(f, 5.0, 28)
		"S29":
			_night(f)
			_team(f, 2)
			_rope(f, -1.0, -FACE_H + 1.0)
			var tg: float = f.t_word("throws a grenade")
			_lip_fire(f, 0.0, f.dur(), tg + 0.7)
			var l0: Vector3 = lip[0]["slit"]
			fx.streak(f, _crawl_pos(f, tg - 0.2) + Vector3(0, 0.6, 0), l0, tg, 0.6, Color(0.3, 0.32, 0.2), 0.12, 0.25)
			fx.flash(f, l0 - N * 1.5, tg + 0.75, 70.0, 2.2, Color(1.0, 0.7, 0.35), 30.0, 0.22)
			fx.smoke(f, l0 + Vector3(0, 1.5, 0), tg + 0.8, 4.5, 10.0, Color(0.3, 0.3, 0.32), 0.6, Vector3(0.6, 1.2, 0.3))
		"S30":
			_dawn(f, 0.75)
			_victors(f, 7)
			_rope(f, -1.0, -FACE_H + 1.0)
			for i in 6:
				fx.smoke(f, (sangars[i % sangars.size()] as Vector3) + Vector3(0, 1.5, 0), -4.0 + i * 1.5, 6.0, 26.0, Color(0.42, 0.42, 0.46), 0.35, Vector3(1.2, 1.0, 0.4))
		"S42":
			_dawn(f, 1.0)
			_rope(f, -1.0, -FACE_H + 1.0)
		"S43":
			_night(f)
			_dawn_band(f, 1.0)
			dawn.transparency = 1.0
			var r: Array = on_route(V_YADAV)
			yadav = Soldiers.make(f.world, "grenadier", r[0], r[1], 0)
			_rope(f, V_YADAV + 2.6, -FACE_H + 4.0)
			_victors(f, 5)
		_:
			_day_build(f)


## Yadav crawling over the snow at the top (S29): from the lip to the first bunker, then on toward the next.
func _crawl_pos(f: Node, t: float) -> Vector3:
	var a := wall_p(route_u(0.0), 0.0, 0.0) - N * 5.0
	var b: Vector3 = (lip[0]["p"] as Vector3) + N * 2.6 + U * 2.5
	var c: Vector3 = (lip[1]["p"] as Vector3) + N * 2.6 - U * 3.0
	var tg: float = f.t_word("throws a grenade")
	var tn: float = f.t_word("toward the next")
	var q := a.lerp(b, smoothstep(0.0, tg - 0.4, t))
	if t > tg + 1.5:
		q = b.lerp(c, 0.45 * smoothstep(tn - 2.0, f.dur(), t))
	return gp(q.x, q.z, 0.0)


func _s01_keys(f: Node) -> Array:
	var d: float = f.dur()
	var tm: float = f.t_word("the men below")
	var y := wall_p(route_u(V_YADAV), V_YADAV)
	var nn := wall_n(route_u(V_YADAV), V_YADAV)
	var low := wall_p(route_u(V_YADAV - 30.0), V_YADAV - 30.0)
	# K01: beside and a little below him, looking up along the face; then on "the men below him" tilt down the rope
	# to the line of climbers
	return [[0.0, y + nn * 8.0 + U * 8.0 + Vector3(0, -2.0, 0), y - U * 1.5 + Vector3(0, 1.6, 0), 42.0],
		[tm - 1.0, y + nn * 7.5 + U * 6.5 + Vector3(0, -1.6, 0), y - U * 1.5 + Vector3(0, 1.4, 0), 40.0],
		[tm + 3.0, y + nn * 22.0 - U * 10.0 + Vector3(0, 4.0, 0), low + Vector3(0, 10.0, 0), 44.0],
		[d, y + nn * 25.0 - U * 11.0 + Vector3(0, 3.0, 0), low + Vector3(0, 7.0, 0), 46.0]]


func _face_keys(v: float, out: float, side: float, up: float, look_up: float, fov: float, t: float) -> Array:
	var y := wall_p(route_u(v), v)
	var nn := wall_n(route_u(v), v)
	return [t, y + nn * out + U * side + Vector3(0, up, 0), y + Vector3(0, look_up, 0), fov]


func keys(f: Node) -> Array:
	var d: float = f.dur()
	var y := wall_p(route_u(V_YADAV), V_YADAV)
	var nn := wall_n(route_u(V_YADAV), V_YADAV)
	var top := Vector3(0, summit_y(), 0)
	match f.beat:
		"S01":
			return _s01_keys(f)
		"S02":
			# on him first ("He is Grenadier Yogendra Singh Yadav"), then crane up the face to the sangars (K02, from above)
			var low := wall_p(route_u(V_YADAV - 28.0), V_YADAV - 28.0)
			var ta: float = f.t_word("Above him")
			var tw: float = f.t_word("wait in stone")
			return [[0.0, y + nn * 11.0 + U * 4.0 + Vector3(0, -4.0, 0), low + Vector3(0, 1.0, 0), 52.0],
				[ta - 1.5, y + nn * 5.0 + U * -2.0 + Vector3(0, 0.5, 0), y + Vector3(0, 0.8, 0), 46.0],
				[tw, C0 + N * 70.0 + Vector3(0, -40.0, 0), C0 + Vector3(0, 10.0, 0), 50.0],
				[d - 3.0, top + N * 34.0 + Vector3(0, 22.0, 0), top + Vector3(3, 0, 3), 50.0],
				[d, top + N * 29.0 + Vector3(0, 21.0, 0), top + Vector3(2, 0, 2), 50.0]]
		"S03":
			# K03: over the summit to its southern edge, then down into the valley and along it to the west: the river,
			# the road and the convoy's lights
			return [[0.0, top + N * 29.0 + Vector3(0, 21.0, 0), top + Vector3(2, 0, 2), 50.0],
				[4.0, top + Vector3(8.0, 28.0, 4.0), top + Vector3(-40.0, -30.0, -120.0), 52.0],
				[8.5, top + Vector3(-12.0, 20.0, -48.0), Vector3(-520.0, 40.0, river_z(-520.0) + 40.0), 50.0],
				[d, top + Vector3(-18.0, 16.0, -66.0), Vector3(-700.0, 0.0, river_z(-700.0) + 20.0), 46.0]]
		"S04":
			# back round to the face and down to him, then a slow pull out until he is a speck on the wall
			var far := y + nn * 300.0 + U * -90.0 + Vector3(0, 30.0, 0)
			return [[0.0, top + Vector3(-18.0, 16.0, -66.0), Vector3(-700.0, 0.0, river_z(-700.0) + 20.0), 46.0],
				[3.0, top + Vector3(120.0, 40.0, -40.0), C0 + Vector3(0, -60.0, 0), 50.0],
				[6.0, y + nn * 14.0 + U * 6.0 + Vector3(0, 3.0, 0), y + Vector3(0, 0.6, 0), 46.0],
				[8.0, y + nn * 18.0 + U * 5.0 + Vector3(0, 2.0, 0), y + Vector3(0, 0.6, 0), 46.0],
				[d, far, y + Vector3(0, 40.0, 0), 50.0]]
		"S26":
			# K14: low at the foot of the face among the platoon, tilting up the wall to the bursts on the summit
			var foot: Array = _foot_spots()
			var c: Vector3 = foot[3]
			var tf: float = f.t_word("fixed ropes")
			return [[0.0, c + N * 9.0 - U * 4.0 + Vector3(0, 1.6, 0), c - N * 2.0 + Vector3(0, 2.0, 0), 50.0],
				[tf - 3.0, c + N * 30.0 - U * 16.0 + Vector3(0, 5.0, 0), wall_p(route_u(-FACE_H + 25.0), -FACE_H + 25.0), 54.0],
				[d, c + N * 60.0 - U * 28.0 + Vector3(0, 14.0, 0), wall_p(route_u(-FACE_H + 90.0), -FACE_H + 90.0), 56.0]]
		"S27":
			# climbing alongside him, close; the men following on the rope below
			return [_face_keys(-150.0, 6.5, 6.0, -1.0, 1.4, 44.0, 0.0), _face_keys(-146.0, 6.5, 4.5, -0.5, 1.2, 42.0, d * 0.55),
				_face_keys(-145.0, 9.0, -4.0, 1.0, -4.0, 46.0, d)]
		"S28":
			# near the top; on "spotted" the flare lights them; whip up to the bunker as it opens fire, then back
			var tm: float = f.t_word("Machine guns")
			var th: float = f.t_word("He is hit")
			var sl: Vector3 = lip[0]["slit"]
			return [_face_keys(-16.0, 9.0, 7.0, -3.0, 4.0, 46.0, 0.0), _face_keys(-15.0, 9.0, 6.0, -3.0, 6.0, 46.0, tm - 0.6),
				[tm + 0.4, wall_p(route_u(-14.0), -14.0) + N * 10.0 + U * 4.0, sl, 40.0],
				[th - 1.2, wall_p(route_u(-14.0), -14.0) + N * 10.0 + U * 4.5, sl + Vector3(0, -1.0, 0), 40.0],
				_face_keys(-12.0, 6.0, 4.0, -1.0, 1.0, 42.0, th + 0.4), _face_keys(-12.0, 6.5, 3.5, -1.0, 1.0, 42.0, d)]
		"S29":
			# from over the lip, looking back across the shelf: he crawls to the first bunker, its slit facing us; the
			# flash; then he turns toward the next (the camera drifts with him)
			var pa := _crawl_pos(f, 0.0)
			var pb: Vector3 = lip[0]["p"]
			var pc: Vector3 = lip[1]["p"]
			var m0 := pa.lerp(pb, 0.5)
			var tg: float = f.t_word("throws a grenade")
			return [[0.0, m0 + N * 12.0 + U * 6.0 + Vector3(0, 10.0, 0), m0 + Vector3(0, 0.5, 0), 48.0],
				[tg, m0 + N * 11.0 + U * 2.0 + Vector3(0, 9.5, 0), pb.lerp(pa, 0.3) + Vector3(0, 0.8, 0), 46.0],
				[d, pb.lerp(pc, 0.45) + N * 13.0 + Vector3(0, 10.0, 0), pb.lerp(pc, 0.45) + Vector3(0, 0.5, 0), 50.0]]
		"S30":
			# dawn on the summit among the broken sangars; rise into the light
			return [[0.0, top + Vector3(26.0, 8.0, 14.0), top + Vector3(4.0, 1.0, 2.0), 46.0],
				[d * 0.5, top + Vector3(30.0, 14.0, 4.0), top + Vector3(0.0, 2.0, 0.0), 48.0],
				[d, top + Vector3(44.0, 40.0, -10.0), top + Vector3(-60.0, 20.0, -30.0), 52.0]]
		"S42":
			# the summit at dawn, empty; drift along the lip, the ropes still hanging down the face
			var a := C0 + U * 40.0 + N * 30.0 + Vector3(0, 10.0, 0)
			var b := C0 - U * 30.0 + N * 34.0 + Vector3(0, 6.0, 0)
			return [[0.0, a, C0 + Vector3(0, -30.0, 0), 50.0], [d * 0.5, a.lerp(b, 0.5), C0 + Vector3(0, -40.0, 0), 50.0],
				[d, b, top + Vector3(0, 4.0, 0), 50.0]]
		"S43":
			# the hook's echo: the lone climber; light grows; a slow rise from him to the top, soldiers on it
			return [_face_keys(V_YADAV, 8.0, 8.0, -2.0, 1.6, 42.0, 0.0), _face_keys(V_YADAV, 10.0, 7.0, 2.0, 6.0, 44.0, d * 0.35),
				[d * 0.75, C0 + N * 40.0 + Vector3(0, 12.0, 0), top + Vector3(0, 2.0, 0), 46.0],
				[d, C0 + N * 34.0 + Vector3(0, 22.0, 0), top + Vector3(0, 3.0, 0), 46.0]]
	var dk := _day_keys(f)
	if dk.size() > 0:
		return dk
	return [[0.0, top + Vector3(900, 500, -900), top + Vector3(0, -150, 0), 50.0], [d, top + Vector3(980, 520, -800), top + Vector3(0, -150, 0), 50.0]]


func update(f: Node, t: float) -> void:
	var g: float = f.gt(t)
	match f.beat:
		"S01", "S02", "S03", "S04":
			_climb_anim(g - float(f.BEATS["S01"]["off"]))
		"S26":
			var tf: float = f.t_word("fixed ropes")
			var foot: Array = _foot_spots()
			var up := maxf(0.0, t - tf + 2.0) * 0.45
			_place_team(-FACE_H + 1.5 + up, 4.0, t, true)
			for i in team.size():
				var vi := -FACE_H + 1.5 + up - 4.0 * (i + 1)
				if vi < -FACE_H + 1.5:
					var q: Vector3 = foot[(i + 1) % foot.size()]
					(team[i]["root"] as Node3D).position = q
					(team[i]["root"] as Node3D).rotation.y = atan2(N.x, N.z) + 0.3 * sin(i * 1.3)
					Soldiers.hold(team[i])
					Soldiers.crouch(team[i], 0.3 + 0.4 * float(i % 2), 0.2)
					Soldiers.look_up(team[i], 0.6)
		"S27":
			_place_team(-150.0 + 0.32 * t, 5.0, t)
		"S28":
			var th: float = f.t_word("He is hit")
			_place_team(-14.0 + 0.18 * minf(t, th), 5.0, t)
			if t > th:
				(yadav["body"] as Node3D).rotation.z = 0.18 * exp(-(t - th) * 1.5) * sin((t - th) * 9.0)
			var tk: float = f.t_word("hit and killed")
			for i in team.size():
				if i in [1, 3] and t > tk:
					var k := smoothstep(tk, tk + 1.2, t)
					Soldiers.climb(team[i], 0.0, 1.0 - 0.7 * k)
					(team[i]["body"] as Node3D).rotation.x = -0.4 * k
		"S29":
			var p := _crawl_pos(f, t)
			var p2 := _crawl_pos(f, t + 0.5)
			var dir := p2 - p
			dir.y = 0.0
			(yadav["root"] as Node3D).position = p
			if dir.length() > 0.01:
				(yadav["root"] as Node3D).rotation.y = atan2(-dir.x, -dir.z)
			Soldiers.crawl(yadav, t * 2.2, 1.0)
			var tg: float = f.t_word("throws a grenade")
			if absf(t - tg) < 0.6:
				(yadav["armR"] as Node3D).rotation.x = 3.0
			for i in team.size():
				var q := wall_p(route_u(0.0) + (i * 2.5 - 1.5), -1.0, 0.0) - N * 4.0
				(team[i]["root"] as Node3D).position = gp(q.x, q.z, 0.0)
				(team[i]["root"] as Node3D).rotation.y = atan2(N.x, N.z) + PI
				Soldiers.crouch(team[i], 0.8)
		"S43":
			Soldiers.climb(yadav, t * 1.4)
			_dawn_light(f, smoothstep(f.t_word("And by morning") - 1.0, f.dur(), t) * 0.85)
	if trucks.size() > 0:
		_place_convoy(g)
	for i in defenders.size():
		(defenders[i]["head"] as Node3D).rotation.y = 0.25 * sin(g * 0.4 + i * 1.7)
	if stars:
		stars.position = f.cam.position
	if dawn:
		dawn.position = f.cam.position
	_flare_step(t)
	_walk_step(t)
	_stretcher_step(t)
	_fly_step(t)
	fx.step(f, t)


# ============================================================ day beats (S10, S11, S15, S21-S24, S31-S34)
const AIRK := preload("res://scripts/film/air.gd")
var walkers: Array = []               # {"fig", "path": [Vector3...], "t0", "speed", "kind"}
var flyers: Array = []                # {"n", "a", "b", "t0", "dur"}
var heli: MeshInstance3D
var stretcher: Node3D
var bearers: Array = []


func spur_x(z: float) -> float:
	return -60.0 - 0.1 * z


func east_crest_z(x: float) -> float:
	return 0.18 * x - 30.0


func west_crest_z(x: float) -> float:
	return 40.0 * sin(x / 260.0)


## Hook for the sets that extend this one: add their level places (add_flat) once the noise is ready.
func _stage_flats(_f: Node) -> void:
	pass


## A level place of radius r round (x, z), at the ground height there plus dy (set before the ground is built).
func add_flat(x: float, z: float, r: float, dy := 0.0) -> void:
	flats.append([Vector2(x, z), r, h(x, z) + dy])


## Highest ground across a ridge line near (x, z0 +- 40).
func crest_at(x: float, z0: float) -> Vector3:
	var best := Vector3(x, -1e9, z0)
	var z := z0 - 40.0
	while z < z0 + 40.0:
		var y := h(x, z)
		if y > best.y:
			best = Vector3(x, y, z)
		z += 2.0
	return best


## S10 (K06): a line of footprints in the snow along the eastern ridge, climbing into low cloud. No figures.
func _footprints(f: Node) -> void:
	var m := MB.new()
	m.jit = 0.0
	var x := 520.0
	var i := 0
	while x > 250.0:
		var c := gp(x, east_crest_z(x))
		var c2 := gp(x - 1.0, east_crest_z(x - 1.0))
		var d := (c2 - c)
		d.y = 0.0
		d = d.normalized()
		var side := Vector3(-d.z, 0, d.x) * ((0.24 if i % 2 == 0 else -0.24) + 0.08 * sin(i * 2.3))
		var p := gp(c.x + side.x + d.x * 0.1 * sin(i * 1.7), c.z + side.z + d.z * 0.1 * sin(i * 1.7), 0.05)
		# a strip of packed snow under the prints, so they always sit on white whatever the facet below
		# MB.box applies t to ctr + corner, so the rotation goes in t with its origin at the spot
		var rb := Basis(Vector3.UP, atan2(-d.x, -d.z) + 0.18 * sin(i * 3.1))
		m.box(Vector3.ZERO, Vector3(0.36, 0.08, 0.6), Color(0.5, 0.57, 0.74).darkened(0.1 * absf(sin(i * 0.9))), Transform3D(rb, p))
		x -= 0.85
		i += 1
	var mi: MeshInstance3D = f.mi(f.world, m.commit())
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# low cloud over the upper end of the track
	for k in 9:
		var cx := 250.0 + k * 9.0
		var cc := crest_at(cx, east_crest_z(cx))
		fx.smoke(f, cc + Vector3(0, 6.0 + 3.0 * sin(k), -6.0 + 4.0 * float(k % 3)), -30.0, 26.0, 200.0, Color(0.96, 0.97, 1.0), 0.75, Vector3(0.6, 0.1, 0.2))


func _drass(f: Node) -> void:
	# the town of Drass far down the valley to the west: flat roofs among green fields
	var rng := RandomNumberGenerator.new()
	rng.seed = 1971
	for i in 34:
		var x := rng.randf_range(-1300.0, -1050.0)
		var z := river_z(x) + rng.randf_range(-50.0, 60.0)
		f.mi(f.world, Mtn.house(i), gp(x, z, -0.1), rng.randf() * TAU, 2.4)


## Small Indian positions dug in among rocks on the southern spur (8 Sikh, K11): low stone walls, olive tents, men.
func _sikh_lines(f: Node, n: int) -> void:
	for k in 3:
		var z := -470.0 - k * 26.0
		var x := spur_x(z) + (k - 1) * 14.0
		var p := gp(x, z, -0.2)
		var wm := MB.new()
		wm._h = 90 + k
		Mtn._stone_wall(wm, p + Vector3(-5.0, 0, 3.0), p + Vector3(5.0, 0, 3.6), 0.9, 0.6)
		Mtn._stone_wall(wm, p + Vector3(-5.0, 0, 3.0), p + Vector3(-6.0, 0, -2.0), 0.8, 0.6)
		f.mi(f.world, wm.commit())
		f.mi(f.world, Camp.tent(k), gp(x + 8.0, z - 6.0, -0.1), 0.4 * k, 0.8)
	var spots := [Vector2(-3, 1), Vector2(0, 1.5), Vector2(3, 1.2), Vector2(-14, -26), Vector2(-10, -25), Vector2(12, -51),
		Vector2(16, -50), Vector2(6, -4), Vector2(-6, -30)]
	for i in n:
		var q: Vector2 = spots[i % spots.size()]
		var z2 := -470.0 + q.y
		var fig := Soldiers.make(f.world, "sikh99" if i % 3 != 2 else "inf99", gp(spur_x(z2) + q.x, z2), PI, i)
		if i % 2 == 0:
			Soldiers.kneel(fig, 1.0)
		else:
			Soldiers.crouch(fig, 0.6, 0.2)
		Soldiers.look_up(fig, 0.45)


## A file of men walking a path (S23: 18 Grenadiers coming up the spur; S31/S33: men on the western ridge).
func _file(f: Node, kind: String, n: int, path: Array, t0: float, speed: float, gap := 3.0) -> void:
	for i in n:
		var fig := Soldiers.make(f.world, kind, path[0], 0.0, i)
		walkers.append({"fig": fig, "path": path, "t0": t0, "speed": speed, "off": -i * gap, "i": i})


func _path_at(path: Array, s: float) -> Vector3:
	var acc := 0.0
	for i in path.size() - 1:
		var a: Vector3 = path[i]
		var b: Vector3 = path[i + 1]
		var l := a.distance_to(b)
		if s <= acc + l or i == path.size() - 2:
			var q := a.lerp(b, clampf((s - acc) / l, 0.0, 1.0))
			return gp(q.x, q.z)
		acc += l
	return path[0]


func _walk_step(t: float) -> void:
	for w in walkers:
		var s := maxf(0.0, (t - float(w["t0"])) * float(w["speed"]) + float(w["off"]))
		var p := _path_at(w["path"], s)
		var p2 := _path_at(w["path"], s + 1.0)
		var fig: Dictionary = w["fig"]
		var i: int = w["i"]
		var px := p.x + 0.8 * sin(i * 2.3)
		(fig["root"] as Node3D).position = gm(px, p.z)
		var dd := p2 - p
		dd.y = 0.0
		if dd.length() > 0.01:
			(fig["root"] as Node3D).rotation.y = atan2(-dd.x, -dd.z)
		Soldiers.walk(fig, t * 3.2 + i, 0.38, 0.25, 0.6)


func _ridge_path(x0: float, x1: float, n := 8) -> Array:
	var out: Array = []
	for k in n + 1:
		var x := lerpf(x0, x1, float(k) / n)
		out.append(crest_at(x, west_crest_z(x)))
	return out


## S32: Sikh soldiers huddled behind rocks on the western ridge, firing west; a wounded man under a jacket (K17).
func _ridge_hold(f: Node) -> void:
	var c: Vector3 = Vector3(flats[0][0].x, 0, flats[0][0].y)
	for k in 5:
		var p := gp(c.x - 9.0 + (k % 2) * 2.0, c.z - 8.0 + k * 4.0, -0.4)
		f.mi(f.world, Mtn.boulder(k % 3), p, k * 1.1, 1.3)
		var fig := Soldiers.make(f.world, "sikh99", p + Vector3(2.2, 0.4, 0), -PI * 0.5, k)
		Soldiers.kneel(fig, 1.0)
		Soldiers.aim(fig, 1.0)
		fx.burst_fire(f, p + Vector3(0.6, 1.5, 0), 0.5 + k * 0.7, float(f.dur()), 0.5 + 0.1 * k, 4.0)
	# the wounded man lying behind them, covered with a jacket (no blood, no face)
	var w := Soldiers.make(f.world, "sikh99", gp(c.x + 4.0, c.z + 2.0, 0.05), PI * 0.5, 9)
	(w["root"] as Node3D).rotation.z = 0.0
	Soldiers.crawl(w, 0.0, 1.0)
	(w["armL"] as Node3D).rotation.x = 0.2
	(w["armR"] as Node3D).rotation.x = 0.2
	var jm := MB.new()
	jm.box(Vector3(0, 0.32, 0), Vector3(0.9, 0.16, 1.4), Color(0.27, 0.33, 0.17))
	f.mi(f.world, jm.commit(), gp(c.x + 4.0, c.z + 1.4, 0.0), PI * 0.5)


## S34: a covered stretcher carried down the spur under a small white flag.
func _stretcher(f: Node) -> void:
	stretcher = Node3D.new()
	f.world.add_child(stretcher)
	var m := MB.new()
	m.box(Vector3(0, 0.95, 0), Vector3(0.7, 0.06, 2.1), Color(0.3, 0.26, 0.18))          # frame
	m.box(Vector3(0, 1.1, 0), Vector3(0.6, 0.22, 1.8), Color(0.3, 0.35, 0.22))           # the covered body under a blanket
	f.mi(stretcher, m.commit())
	for k in 4:
		var b := Soldiers.make(f.world, "inf99", Vector3.ZERO, 0.0, k)
		(b["armL"] as Node3D).rotation.x = 0.5
		(b["armR"] as Node3D).rotation.x = 0.5
		bearers.append(b)
	var flag := Soldiers.make(f.world, "inf99", Vector3.ZERO, 0.0, 5)
	var fm := MB.new()
	fm.cyl(Vector3(0, -0.3, 0), Vector3(0, 1.6, 0), 0.025, 0.02, 4, Color(0.4, 0.3, 0.18), false, false)
	fm.box(Vector3(0.3, 1.35, 0), Vector3(0.6, 0.4, 0.02), Color(0.96, 0.96, 0.94))
	f.mi(flag["foreR"], fm.commit(), Vector3(0, -0.3, -0.05))
	(flag["armR"] as Node3D).rotation.x = 1.2
	bearers.append(flag)


func _stretcher_step(t: float) -> void:
	if stretcher == null:
		return
	var z := -330.0 - 0.9 * t
	var p := gm(spur_x(z), z)
	var ahead := Vector3(spur_x(z - 1.0), 0, z - 1.0) - Vector3(p.x, 0, p.z)
	var face := atan2(-ahead.x, -ahead.z)
	stretcher.position = p
	stretcher.rotation.y = face
	for k in 4:
		var b: Dictionary = bearers[k]
		var q := Vector3((-0.55 if k % 2 == 0 else 0.55), 0, (-1.2 if k < 2 else 1.2))
		var qq := Basis(Vector3.UP, face) * q
		(b["root"] as Node3D).position = gm(p.x + qq.x, p.z + qq.z)
		(b["root"] as Node3D).rotation.y = face
		Soldiers.walk(b, t * 3.0 + k, 0.3, 0.1)
		(b["armL"] as Node3D).rotation.x = 0.5
		(b["armR"] as Node3D).rotation.x = 0.5
	var fl: Dictionary = bearers[4]
	var fq := Basis(Vector3.UP, face) * Vector3(0, 0, -4.0)
	(fl["root"] as Node3D).position = gm(p.x + fq.x, p.z + fq.z)
	(fl["root"] as Node3D).rotation.y = face
	Soldiers.walk(fl, t * 3.0 + 5.0, 0.3, 0.1)
	(fl["armR"] as Node3D).rotation.x = 1.2


func _air(f: Node) -> void:
	var j: MeshInstance3D = f.mi(f.world, AIRK.mirage(), Vector3(0, -900, 0), 0.0, 3.0)
	flyers.append({"n": j, "a": Vector3(-2600.0, 1250.0, -500.0), "b": Vector3(2600.0, 1350.0, 200.0), "t0": 0.5, "dur": 9.0})
	heli = f.mi(f.world, AIRK.helicopter(), Vector3(0, -900, 0), 0.0, 3.0)
	var th: float = f.t_word("a helicopter")
	flyers.append({"n": heli, "a": Vector3(1900.0, 900.0, 900.0), "b": Vector3(400.0, 760.0, 1500.0), "t0": th - 2.0, "dur": 22.0})
	var t := th - 2.0
	while t < float(f.dur()):
		var u := (t - (th - 2.0)) / 22.0
		var p := Vector3(1900.0, 900.0, 900.0).lerp(Vector3(400.0, 760.0, 1500.0), u)
		fx.smoke(f, p + Vector3(0, -2.0, 0), t, 10.0, 12.0, Color(0.25, 0.24, 0.26), 0.5, Vector3(3.0, 2.0, 0.0))
		t += 0.35


func _fly_step(t: float) -> void:
	for fl in flyers:
		var u := (t - float(fl["t0"])) / float(fl["dur"])
		var n: MeshInstance3D = fl["n"]
		n.visible = u > 0.0 and u < 1.0
		var a: Vector3 = fl["a"]
		var b: Vector3 = fl["b"]
		n.position = a.lerp(b, clampf(u, 0.0, 1.0))
		n.look_at(n.position + (b - a).normalized(), Vector3.UP)


func _day_build(f: Node) -> void:
	_day(f)
	match f.beat:
		"S10":
			_footprints(f)
		"S11":
			pass
		"S15":
			_air(f)
		"S21":
			_drass(f)
			var tda: float = f.t_word("direct artillery")
			for k in 8:
				var x := -700.0 + k * 110.0
				var p := gp(x, road_z(x) + 10.0 * sin(k), 2.0)
				fx.flash(f, p, tda + k * 0.35, 260.0, 6.0, Color(1.0, 0.65, 0.3), 160.0, 0.3)
				fx.smoke(f, p + Vector3(0, 4, 0), tda + k * 0.35 + 0.1, 14.0, 12.0, Color(0.55, 0.5, 0.45), 0.5)
		"S22":
			_sikh_lines(f, 9)
		"S23":
			_sikh_lines(f, 9)
			var path: Array = []
			for k in 8:
				var z := -720.0 + k * 30.0
				path.append(gp(spur_x(z) + 6.0 * sin(k * 0.9), z))
			_file(f, "inf99", 12, path, -30.0, 1.3)   # already strung out up the spur
		"S31":
			_file(f, "nli", 8, _ridge_path(-560.0, -330.0), -30.0, 1.1, 4.0)
			var climb: Array = []
			for k in 6:
				var z := -200.0 + k * 34.0
				var x := -250.0 + 6.0 * sin(k)
				climb.append(gp(x, z))
			climb.append(crest_at(-250.0, west_crest_z(-250.0)))
			_file(f, "sikh99", 10, climb, -22.0, 1.4, 3.0)   # already strung out up the slope
		"S32":
			_ridge_hold(f)
		"S33":
			_file(f, "nli", 10, _ridge_path(-470.0, -300.0), -40.0, 0.9, 3.5)   # already strung out along the crest
			var c := crest_at(-330.0, west_crest_z(-330.0))
			for k in 6:
				fx.burst_fire(f, c + Vector3(-20.0 + k * 3.0, 1.5, -4.0 + k * 1.5), 1.0 + k, float(f.dur()), 0.45, 4.0)
		"S34":
			_stretcher(f)


func _day_keys(f: Node) -> Array:
	var d: float = f.dur()
	var top := Vector3(0, summit_y(), 0)
	match f.beat:
		"S10":
			var a := gp(530.0, east_crest_z(530.0))
			var a2 := gp(470.0, east_crest_z(470.0))
			var b := gp(300.0, east_crest_z(300.0))
			# overhead down the track so the prints read against the snow, then rise toward the peak
			return [[0.0, a + Vector3(2.0, 14.0, -3.0), gp(505.0, east_crest_z(505.0)), 50.0],
				[d * 0.65, a2 + Vector3(2.0, 16.0, -3.0), gp(445.0, east_crest_z(445.0)), 50.0],
				[d, a2 + Vector3(6.0, 30.0, -8.0), b + Vector3(0, 20.0, 0), 46.0]]
		"S11":
			var c: Vector3 = sangars[2]
			var k: Array = []
			for i in 5:
				var an := -2.2 + 0.8 * i / 4.0
				k.append([d * i / 4.0, c + Vector3(cos(an) * 26.0, 17.0, sin(an) * 26.0), c + Vector3(0, 1.0, 0), 40.0])
			return k
		"S15":
			return [[0.0, Vector3(-600.0, 1250.0, -1600.0), Vector3(400.0, 900.0, 0.0), 50.0],
				[d, Vector3(-300.0, 1260.0, -1650.0), Vector3(900.0, 850.0, 600.0), 50.0]]
		"S21":
			return [[0.0, Vector3(1000.0, 900.0, -1250.0), top + Vector3(0, -260.0, -120.0), 46.0],
				[d, Vector3(1250.0, 860.0, -820.0), top + Vector3(0, -240.0, -60.0), 46.0]]
		"S22":
			var s := gp(spur_x(-470.0), -470.0)
			return [[0.0, s + Vector3(40.0, 70.0, -90.0), s, 46.0], [d * 0.6, s + Vector3(10.0, 6.0, -24.0), s + Vector3(0, 3.0, 0), 46.0],
				[d, s + Vector3(4.0, 3.0, -16.0), top + Vector3(0, -40.0, 0), 44.0]]
		"S23":
			var s2 := gp(spur_x(-640.0), -640.0)
			var tr: float = f.t_word("several directions")
			var s3 := gp(spur_x(-700.0), -700.0)
			var s4 := gp(spur_x(-660.0), -660.0)
			return [[0.0, s3 + Vector3(55.0, 30.0, -10.0), s3 + Vector3(0, 1.5, 0.0), 22.0],
				[tr - 1.0, s4 + Vector3(60.0, 36.0, 0.0), s4 + Vector3(0, 1.5, 10.0), 24.0],
				[d, s2 + Vector3(300.0, 460.0, -200.0), top + Vector3(0, -150.0, 0), 50.0]]
		"S24":
			var k2: Array = []
			for i in 5:
				var an2 := deg_to_rad(-90.0 + 135.0 * i / 4.0)
				k2.append([d * i / 4.0, Vector3(cos(an2) * 260.0, summit_y() + 900.0, sin(an2) * 260.0), Vector3(0, summit_y() - 120.0, 0), 46.0])
			return k2
		"S31":
			var m3 := gp(-250.0, -178.0)
			var m4 := gp(-250.0, -160.0)
			return [[0.0, m3 + Vector3(26.0, 14.0, -24.0), m3 + Vector3(0, 1.5, 6.0), 42.0],
				[d, m3 + Vector3(26.0, 16.0, -24.0), m4 + Vector3(0, 1.5, 8.0), 40.0]]   # hold the camera: moving it put a rib in the way
		"S32":
			var c4 := gp(flats[0][0].x, flats[0][0].y)
			return [[0.0, c4 + Vector3(9.0, 2.2, -9.0), c4 + Vector3(-6.0, 1.0, 0.0), 46.0],
				[d, c4 + Vector3(8.0, 2.0, 5.0), c4 + Vector3(-8.0, 1.0, 0.0), 44.0]]
		"S33":
			var rp := _ridge_path(-470.0, -300.0)
			var n5 := _path_at(rp, 20.0)
			var n6 := _path_at(rp, 20.0 + 0.9 * d)
			return [[0.0, n5 + Vector3(40.0, 30.0, -44.0), n5 + Vector3(0, 1.2, 0), 20.0],
				[d, n6 + Vector3(42.0, 30.0, -40.0), n6 + Vector3(0, 1.2, 0), 22.0]]
		"S34":
			var tt: float = f.t_word("the top and its ridges")
			var z0 := -330.0
			var p := gp(spur_x(z0), z0)
			return [[0.0, p + Vector3(9.0, 3.0, -16.0), p + Vector3(0, 1.0, -2.0), 44.0],
				[tt - 2.0, p + Vector3(9.0, 4.0, -30.0), gp(spur_x(z0 - 14.0), z0 - 14.0) + Vector3(0, 1.0, 0), 44.0],
				[d, Vector3(900.0, 1100.0, -1100.0), top + Vector3(0, -200.0, 0), 48.0]]
	return []


# ============================================================ vertical Shorts (Playbook 0a, Shorts_Plan.md tables)
## Keeps a camera key at least `clear` metres above the ground under it.
func _vsafe(ks: Array, clear := 2.0) -> Array:
	for k in ks:
		var p: Vector3 = k[1]
		var g := h(p.x, p.z) + clear
		if p.y < g:
			k[1] = Vector3(p.x, g, p.z)
	return ks


## Vertical camera keys for the Short segments staged on this set (f.short = "V1a" ...). The frame is 1080x1920 and
## fov is vertical, so the lenses are wider than the 16:9 ones and the subject sits in the middle third.
func short_keys(f: Node) -> Array:
	var d: float = f.dur()
	var top := Vector3(0, summit_y(), 0)
	match f.short:
		"V1a":
			# N1: low on the rope line, rising up the face to the lead climber (S27's climb stacked in one column)
			return [_face_keys(-190.0, 16.0, 0.0, -2.0, 14.0, 64.0, 0.0), _face_keys(-168.0, 13.0, 0.5, 0.0, 8.0, 60.0, d * 0.6),
				_face_keys(-154.0, 10.0, 1.0, 1.0, 3.0, 56.0, d)]
		"V1b":
			# S29: low behind him on the shelf, a slow push to the first slit; tilt on to the next bunker at the end
			var pa := _crawl_pos(f, 0.0)
			var pb: Vector3 = lip[0]["p"]
			var pc: Vector3 = lip[1]["p"]
			var q0 := _crawl_pos(f, 0.5)
			var q1 := _crawl_pos(f, d * 0.7)
			return _vsafe([[0.0, q0 + N * 7.0 + U * 1.5 + Vector3(0, 4.0, 0), q0 + Vector3(0, 0.3, 0) - N * 3.0, 58.0],
				[d * 0.7, q1 + N * 8.0 - U * 4.0 + Vector3(0, 7.0, 0), q1 + Vector3(0, 0.3, 0), 54.0],
				[d, pb + N * 7.0 + Vector3(0, 4.0, 0), pc + Vector3(0, 1.0, 0), 58.0]])
		"V1c":
			# S42 from its second sentence: the empty top at dawn, a drift down the ropes, then back up to the top
			var r1 := wall_p(route_u(-110.0), -110.0)
			var r2 := wall_p(route_u(-170.0), -170.0)
			return [[0.0, C0 + N * 22.0 + Vector3(0, 6.0, 0), C0 + Vector3(0, -12.0, 0), 60.0],
				[d * 0.45, r1 + N * 26.0, r2, 60.0],
				[d, C0 + N * 30.0 + Vector3(0, 12.0, 0), top + Vector3(0, 3.0, 0), 58.0]]
		"V2a":
			# N2: low on the western ridge, looking up the slope at the men climbing toward the crest
			var m := gp(-250.0, -205.0)
			return _vsafe([[0.0, m + Vector3(3.0, 2.0, -12.0), gp(-250.0, -180.0) + Vector3(0, 5.0, 0), 62.0],
				[d, m + Vector3(2.0, 2.2, -6.0), gp(-250.0, -175.0) + Vector3(0, 5.0, 0), 58.0]])
		"V2b":
			# S33: a slow push up the ridge to the counter-attacking group
			var rp := _ridge_path(-470.0, -300.0)
			var n5 := _path_at(rp, 22.0)
			var n6 := _path_at(rp, 22.0 + 0.9 * d)
			return _vsafe([[0.0, n5 + Vector3(24.0, 20.0, -26.0), n5 + Vector3(0, 1.2, 0), 22.0],
				[d, n6 + Vector3(20.0, 12.0, -22.0), n6 + Vector3(0, 1.2, 0), 20.0]], 3.0)
		"V2c":
			# S34: follow the stretcher down the track, then a vertical rise up the peak
			var p := gp(spur_x(-330.0), -330.0)
			return _vsafe([[0.0, p + Vector3(7.0, 3.0, -12.0), p + Vector3(0, 1.0, -2.0), 58.0],
				[d * 0.55, p + Vector3(7.0, 4.0, -24.0), gp(spur_x(-344.0), -344.0) + Vector3(0, 1.0, 0), 58.0],
				[d, p + Vector3(30.0, 110.0, -150.0), top + Vector3(0, -40.0, 0), 58.0]])
	return keys(f)


## The height of the drawn ground mesh at (x, z): the same cell and diagonal as _grid, so figures stand on the facets
## (h() is the smooth surface; on a sharp crest it sits above the flat triangles and walkers seem to float).
func mesh_h(x: float, z: float) -> float:
	var ox := XMIN
	var oz := ZMIN
	var st := STEP
	for r in fine_rects:
		if x >= float(r[0]) and x < float(r[1]) and z >= float(r[2]) and z < float(r[3]):
			ox = float(r[0])
			oz = float(r[2])
			st = 4.0
	var ix := int(floor((x - ox) / st))
	var iz := int(floor((z - oz) / st))
	var xa := ox + ix * st
	var za := oz + iz * st
	var fx := (x - xa) / st
	var fz := (z - za) / st
	var ha := h(xa, za)
	var hb := h(xa + st, za)
	var hc := h(xa + st, za + st)
	var hd := h(xa, za + st)
	if posmod(ix + iz, 2) == 0:
		if fx >= fz:
			return ha + fx * (hb - ha) + fz * (hc - hb)
		return ha + fz * (hd - ha) + fx * (hc - hd)
	if fx + fz <= 1.0:
		return ha + fx * (hb - ha) + fz * (hd - ha)
	return hc + (1.0 - fx) * (hd - hc) + (1.0 - fz) * (hb - hc)


func gm(x: float, z: float, lift := 0.0) -> Vector3:
	return Vector3(x, mesh_h(x, z) + lift, z)
