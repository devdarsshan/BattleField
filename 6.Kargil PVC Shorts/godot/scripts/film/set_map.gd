extends RefCounted
## Set B (Kargil): the parchment map of Kashmir and Ladakh, north up, India blue (east) and Pakistan green (west), as in
## the approved Flow still K05 (textures/kargil_map.jpg). No text: names, dates and number cards go in the edit.
## K05's geography is a sketch: the line, the towns and the road below are placed on it by eye, as on Uri's map
## (approved there 2026-11-20). No outline of the whole country is drawn anywhere.
## Beats: S06 (the line draws itself, the colours, Drass and Kargil rise as two small towns), S08 (the heights; green
## markers creep across the line onto them), S12 (the bus route to Lahore; a faint ring in each country for the 1998
## tests), S14 (the line glows; blue arrows stop dead at it), S36 (the green markers draw back behind the line), S38 (the
## last markers vanish), S39 (still map under the casualty cards), S40 (Tiger Hill and Tololing: guns, then arrows from
## several sides), S41 (the line glows, pressure arrows from outside toward Pakistan, then the winter wash).
## Helpers (line, pins, rings, arrows, washes, tokens, jets, cards) are Uri's set_map.gd, unchanged.

const MAP_W := 176.0
const MAP_H := 98.23
const GOLD := Color(1.0, 0.78, 0.25)
const BLUE := Color(0.05, 0.25, 0.85)
const RED := Color(0.85, 0.12, 0.08)
const GREEN := Color(0.12, 0.62, 0.18)
## The Line of Control on K05: the boundary between the green and the blue washes, north-east to south-west
const LOC := [Vector2(905, 200), Vector2(880, 232), Vector2(845, 262), Vector2(800, 300), Vector2(752, 326), Vector2(700, 345),
	Vector2(650, 362), Vector2(610, 378), Vector2(585, 410), Vector2(590, 455), Vector2(610, 500), Vector2(640, 540),
	Vector2(670, 580), Vector2(690, 630), Vector2(700, 680), Vector2(705, 730)]
const DRASS := Vector2(718, 374)
const KARGIL := Vector2(800, 340)
const SRINAGAR := Vector2(640, 472)
const LEH := Vector2(1010, 452)
const ROAD := [Vector2(640, 472), Vector2(668, 425), Vector2(695, 392), Vector2(718, 374), Vector2(760, 354), Vector2(800, 340),
	Vector2(860, 352), Vector2(930, 395), Vector2(1010, 452)]
const TIGER := Vector2(712, 352)
const TOLOLING := Vector2(694, 362)
const LAHORE := Vector2(330, 700)
const AMRITSAR := Vector2(820, 742)
const ISLAMABAD := Vector2(300, 460)
const DELHI := Vector2(1180, 760)

var line_segs: Array = []
var pins: Array = []
var rings: Array = []
var arrows: Array = []
var marks: Array = []
var washes: Array = []
var pops: Array = []
var walkers: Array = []
var flyers: Array = []
var movers: Array = []
var cards: Array = []
var creepers: Array = []          # green markers: {"mi", "a", "b", "t0", "t1", "gone"}
var glow_k := 0.0
var line_t0 := -1.0
var line_dur := 4.0
var india := false

func px(p: Vector2, y := 0.0) -> Vector3:
	return Vector3((p.x / 1376.0 - 0.5) * MAP_W, y, (p.y / 768.0 - 0.5) * MAP_H)


func _sheet(f: Node, tex_path: String) -> void:
	var pm := PlaneMesh.new()
	pm.size = Vector2(MAP_W, MAP_H)
	var mi := MeshInstance3D.new()
	mi.mesh = pm
	var mat := StandardMaterial3D.new()
	if ResourceLoader.exists(tex_path):
		mat.albedo_texture = load(tex_path)
	else:
		mat.albedo_texture = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(tex_path)))
	mat.roughness = 0.95
	mi.material_override = mat
	f.world.add_child(mi)
	var m := MB.new()
	m._h = 61
	m.box(Vector3(0, -0.8, 0), Vector3(MAP_W * 2.6, 1.4, MAP_H * 3.0), Color(0.2, 0.13, 0.08))
	f.mi(f.world, m.commit())


func _emit(col: Color, e := 3.0) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	mat.emission_enabled = true
	mat.emission = col
	mat.emission_energy_multiplier = e
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	return mat


# ============================================================ line, pins, rings, arrows, marks
func _line(f: Node) -> void:
	var mat := _emit(GOLD, 2.5)
	for i in LOC.size() - 1:
		var a := px(LOC[i], 0.12)
		var b := px(LOC[i + 1], 0.12)
		var m := MB.new()
		m.jit = 0.0
		var d := (b - a)
		var side := Vector3(-d.z, 0, d.x).normalized() * 0.5
		m.quad(a - side, b - side, b + side, a + side, GOLD)
		m.ico(a, 0.5, GOLD, Vector3(1, 0.2, 1))
		var mi: MeshInstance3D = f.mi(f.world, m.commit())
		mi.material_override = mat
		mi.visible = false
		line_segs.append(mi)


func _pin(f: Node, p: Vector2, col: Color, t: float, size := 1.0) -> void:
	var n := Node3D.new()
	n.position = px(p)
	f.world.add_child(n)
	var m := MB.new()
	m.cyl(Vector3.ZERO, Vector3(0, 2.4, 0), 0.12, 0.12, 6, Color(0.25, 0.2, 0.15))
	m.ico(Vector3(0, 2.6, 0), 0.7, col, Vector3.ONE, 0.05)
	f.mi(n, m.commit())
	n.scale = Vector3.ZERO
	pins.append({"n": n, "t": t, "s": size})


func _ring(f: Node, p: Vector2, col: Color, t: float, size := 6.0, dur := 2.0) -> void:
	var m := MB.new()
	m.jit = 0.0
	for k in 32:
		var a0 := TAU * k / 32.0
		var a1 := TAU * (k + 1) / 32.0
		m.quad(Vector3(cos(a0), 0, sin(a0)) * 0.86, Vector3(cos(a1), 0, sin(a1)) * 0.86, Vector3(cos(a1), 0, sin(a1)), Vector3(cos(a0), 0, sin(a0)), col)
	var mi: MeshInstance3D = f.mi(f.world, m.commit(), px(p, 0.2))
	mi.material_override = _emit(col, 3.0)
	mi.visible = false
	rings.append({"mi": mi, "t": t, "s": size, "d": dur})


func _arc_pts(a: Vector2, b: Vector2, bow: float, steps: int, y := 0.25) -> Array:
	var pa := px(a, y)
	var pb := px(b, y)
	var dd := pb - pa
	var sd := Vector3(-dd.z, 0, dd.x).normalized()
	var pts: Array = []
	for i in steps + 1:
		var u := float(i) / steps
		pts.append(pa.lerp(pb, u) + sd * bow * sin(PI * u))
	return pts


## A flat arrow from a to b (texture pixels) that draws itself from tail to tip between t0 and t1.
func _arrow(f: Node, a: Vector2, b: Vector2, col: Color, t0: float, t1: float, bow := 0.0, width := 0.85) -> void:
	var pts := _arc_pts(a, b, bow, 20)
	var segs: Array = []
	var mat := _emit(col.darkened(0.15), 0.9)
	for i in pts.size() - 3:
		var p0: Vector3 = pts[i]
		var p1: Vector3 = pts[i + 1]
		var s0 := Vector3(-(p1 - p0).z, 0, (p1 - p0).x).normalized() * width
		var m := MB.new()
		m.jit = 0.0
		m.quad(p0 - s0, p1 - s0, p1 + s0, p0 + s0, col)
		var mi: MeshInstance3D = f.mi(f.world, m.commit())
		mi.material_override = mat
		mi.visible = false
		segs.append(mi)
	var tip: Vector3 = pts[pts.size() - 1]
	var base: Vector3 = pts[pts.size() - 3]
	var s1 := Vector3(-(tip - base).z, 0, (tip - base).x).normalized() * width * 2.6
	var hm := MB.new()
	hm.jit = 0.0
	hm.tri(base - s1, tip, base + s1, col)
	var head: MeshInstance3D = f.mi(f.world, hm.commit())
	head.material_override = mat
	head.visible = false
	arrows.append({"segs": segs, "head": head, "t0": t0, "t1": t1})


func _mark(f: Node, p: Vector2, col: Color, t: float, size := 1.0) -> void:
	var m := MB.new()
	m.ico(Vector3.ZERO, 0.8, col, Vector3(1, 0.5, 1), 0.05)
	var mi: MeshInstance3D = f.mi(f.world, m.commit(), px(p, 0.3))
	mi.material_override = _emit(col, 4.0)
	mi.visible = false
	marks.append({"mi": mi, "t": t, "s": size})


## A translucent colour wash over one side of the line (India east, or Pakistan west), pulsing between t0 and t1.
func _wash(f: Node, east: bool, col: Color, t0: float, t1: float, peak := 0.45) -> void:
	var poly: Array = [Vector2(LOC[0].x, 0.0)]
	poly.append_array(LOC)
	poly.append(Vector2(LOC[LOC.size() - 1].x, 768.0))
	if east:
		poly.append_array([Vector2(1376, 768), Vector2(1376, 0)])
	else:
		poly.append_array([Vector2(0, 768), Vector2(0, 0)])
	var p2 := PackedVector2Array()
	for q in poly:
		p2.append(q)
	var idx := Geometry2D.triangulate_polygon(p2)
	var m := MB.new()
	m.jit = 0.0
	for i in range(0, idx.size(), 3):
		m.tri(px(poly[idx[i]], 0.1), px(poly[idx[i + 1]], 0.1), px(poly[idx[i + 2]], 0.1), col)
	var mi: MeshInstance3D = f.mi(f.world, m.commit())
	mi.material_override = _emit(col, 0.6)
	mi.visible = false
	washes.append({"mi": mi, "t0": t0, "t1": t1, "a": peak})


# ============================================================ 3D tokens
## A token that rises out of the parchment at time t (scale pops from 0 with a small overshoot).
func _pop(f: Node, mesh: Mesh, p: Vector2, t: float, size: float, yaw := 0.0) -> Node3D:
	var n := Node3D.new()
	n.position = px(p)
	n.rotation.y = yaw
	f.world.add_child(n)
	f.mi(n, mesh)
	n.scale = Vector3.ZERO
	pops.append({"n": n, "t": t, "s": size})
	return n


func _uri_camp_mesh() -> ArrayMesh:
	# the camp at map scale, built from the same tent and barrack models as set C (so it matches the ground beats)
	var m := MB.new()
	m._h = 7
	m.box(Vector3(0, 0.03, 0), Vector3(15.0, 0.06, 11.0), Color(0.42, 0.39, 0.29))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 6:
		st.append_from(Camp.tent(i), 0, Transform3D(Basis(), Vector3(-4.5 + (i % 3) * 4.5, 0.06, -2.2 + (i / 3) * 4.0)).scaled_local(Vector3.ONE * 0.62))
	st.append_from(Camp.barrack(), 0, Transform3D(Basis().scaled(Vector3.ONE * 0.5), Vector3(0, 0.06, 4.0)))
	st.append_from(m.commit(), 0, Transform3D.IDENTITY)
	var out := st.commit()
	out.surface_set_material(0, MB.material())
	return out


func _airbase_mesh() -> ArrayMesh:
	var m := MB.new()
	m._h = 9
	m.box(Vector3(0, 0.05, 0), Vector3(22.0, 0.1, 3.0), Color(0.3, 0.31, 0.33))         # runway
	for i in 5:
		m.box(Vector3(-8.0 + i * 4.0, 0.12, 0), Vector3(1.6, 0.04, 0.25), Color(0.9, 0.9, 0.85))
	for i in 2:
		m.box(Vector3(-5.0 + i * 8.0, 1.4, 4.5), Vector3(5.0, 2.8, 4.0), Color(0.45, 0.47, 0.5))   # hangars
	m.box(Vector3(8.0, 2.0, -3.5), Vector3(1.6, 4.0, 1.6), Color(0.6, 0.58, 0.52))     # tower
	return m.commit()


func _jet_mesh() -> ArrayMesh:
	var m := MB.new()
	m._h = 3
	var g := Color(0.45, 0.5, 0.58)
	m.box(Vector3(0, 0, 0), Vector3(0.7, 0.6, 4.6), g)                                     # fuselage, nose at -Z
	m.cone(Vector3(0, 0, -2.3), Vector3(0, 0, -3.3), 0.35, 6, g.darkened(0.1))
	m.tri(Vector3(0, 0, -1.2), Vector3(-2.6, 0, 1.6), Vector3(2.6, 0, 1.6), g.darkened(0.05))    # delta wing
	m.tri(Vector3(0, 0, 1.4), Vector3(0, 1.6, 2.3), Vector3(0, 0, 2.3), g.darkened(0.1))        # fin
	return m.commit()


## A commando team (three small figures) walking along a path of map points between t0 and t1.
func _team(f: Node, path: Array, t0: float, t1: float) -> void:
	var figs: Array = []
	for i in 3:
		figs.append(Soldiers.make(f.world, ["para", "tango", "gunner"][i], Vector3.ZERO, 0.0, i, 1.1))
	walkers.append({"figs": figs, "pts": path, "t0": t0, "t1": t1})


func _convoy(f: Node, path: Array, t0: float, t1: float) -> void:
	var n := Node3D.new()
	f.world.add_child(n)
	for i in 3:
		f.mi(n, Camp.truck(), Vector3(i * 2.6, 0, 0), 0.0, 0.32)
	movers.append({"n": n, "pts": path, "t0": t0, "t1": t1})


func _jet(f: Node, a: Vector2, b: Vector2, bow: float, t0: float, t1: float, offset: Vector3) -> void:
	var n := Node3D.new()
	f.world.add_child(n)
	f.mi(n, _jet_mesh(), Vector3.ZERO, 0.0, 0.9)
	var trail: Array = []
	var tm := _emit(Color(0.92, 0.94, 1.0), 1.2)
	for i in 14:
		var tmi: MeshInstance3D = f.mi(f.world, Camp.puff(i, Color(0.95, 0.96, 1.0)))
		tmi.material_override = tm.duplicate()
		tmi.visible = false
		trail.append(tmi)
	var pts := _arc_pts(a, b, bow, 40, 7.0)
	for i in pts.size():
		pts[i] = (pts[i] as Vector3) + offset
	flyers.append({"n": n, "pts": pts, "t0": t0, "t1": t1, "trail": trail})


## A claim card (S35-S36): a paper slip with a number scale from 0 to 50 (ticks every 10), a thick red bar to the lower
## figure and a light red bar on to the upper one (a range); none = an empty card with only the zero mark. The source
## and the figures are written beside it in the edit (claims panel).
func _card(f: Node, home: Vector3, lo: float, hi: float, t: float) -> void:
	var n := Node3D.new()
	n.position = home
	f.world.add_child(n)
	var m := MB.new()
	m._h = int(home.z * 10.0)
	m.jit = 0.0
	m.box(Vector3(0, 0.15, 0), Vector3(36.0, 0.3, 8.0), Color(0.95, 0.91, 0.8))
	m.box(Vector3(0, 0.08, 0.25), Vector3(36.6, 0.16, 8.5), Color(0.55, 0.45, 0.3))
	var x0 := -15.0
	var full := 28.0                 # scale length for 50
	m.box(Vector3(x0 + full * 0.5, 0.33, 2.6), Vector3(full, 0.06, 0.18), Color(0.25, 0.2, 0.15))     # scale line
	for k in 6:
		m.box(Vector3(x0 + full * k / 5.0, 0.36, 2.25), Vector3(0.22, 0.08, 0.9 if k % 5 == 0 else 0.6), Color(0.25, 0.2, 0.15))
	if lo > 0.0:
		m.box(Vector3(x0 + full * lo / 50.0 * 0.5, 0.5, 0.2), Vector3(full * lo / 50.0, 0.5, 3.0), RED)
	if hi > lo:
		m.box(Vector3(x0 + full * (lo + hi) / 100.0, 0.45, 0.2), Vector3(full * (hi - lo) / 50.0, 0.4, 3.0), Color(0.96, 0.6, 0.55))
	if hi <= 0.0:
		m.box(Vector3(x0 + 0.4, 0.5, 0.2), Vector3(0.8, 0.5, 3.0), Color(0.3, 0.3, 0.3))
	f.mi(n, m.commit())
	n.visible = false
	cards.append({"n": n, "t": t, "home": home})


# ============================================================ Kargil tokens
## A small town of flat-roofed houses at map scale (Drass, Kargil).
func _town_mesh(seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = 300 + seed
	m.jit = 0.05
	m.box(Vector3(0, 0.03, 0), Vector3(5.0, 0.06, 3.6), Color(0.5, 0.45, 0.34))
	for i in 9:
		var x := -1.8 + (i % 3) * 1.8 + (m.rnd() - 0.5) * 0.5
		var z := -1.1 + (i / 3) * 1.1 + (m.rnd() - 0.5) * 0.3
		var hh := 0.5 + m.rnd() * 0.4
		m.box(Vector3(x, hh * 0.5, z), Vector3(0.9, hh, 0.7), Color(0.78, 0.72, 0.6).darkened(m.rnd() * 0.2))
		m.box(Vector3(x, hh + 0.04, z), Vector3(1.0, 0.08, 0.8), Color(0.45, 0.35, 0.25))
	return m.commit()


## A green post marker (an intruders' position): a small glowing green dome.
func _creeper(f: Node, a: Vector2, b: Vector2, t0: float, t1: float, gone := 1e9) -> void:
	var m := MB.new()
	m.ico(Vector3(0, 0.5, 0), 1.15, GREEN, Vector3(1, 0.7, 1), 0.05)
	var mi: MeshInstance3D = f.mi(f.world, m.commit(), px(a))
	mi.material_override = _emit(GREEN.lightened(0.15), 2.2)
	creepers.append({"mi": mi, "a": a, "b": b, "t0": t0, "t1": t1, "gone": gone})


## Intruders' posts along the north-eastern stretch of the line (Batalik to Drass): n of them, each with a start point
## behind the line (green side) and a post on the heights in front of it (blue side).
func _posts(n: int, seed: int) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var out: Array = []
	for k in n:
		var i := rng.randi_range(0, 6)
		var a: Vector2 = LOC[i]
		var b: Vector2 = LOC[i + 1]
		var q := a.lerp(b, rng.randf())
		var d := (b - a).normalized()
		var nn := Vector2(-d.y, d.x)
		if nn.x + nn.y < 0.0:
			nn = -nn                                   # toward India (east and south)
		out.append([q - nn * rng.randf_range(16.0, 34.0), q + nn * rng.randf_range(8.0, 30.0)])
	return out


## A translucent white wash over the heights along the north-eastern stretch of the line (winter, S08/S41).
func _winter(f: Node, t0: float, t1: float) -> void:
	var poly := PackedVector2Array([Vector2(930, 170), Vector2(980, 250), Vector2(880, 330), Vector2(780, 380), Vector2(660, 410),
		Vector2(560, 420), Vector2(540, 360), Vector2(640, 320), Vector2(760, 270), Vector2(860, 200)])
	var idx := Geometry2D.triangulate_polygon(poly)
	var m := MB.new()
	m.jit = 0.0
	for i in range(0, idx.size(), 3):
		m.tri(px(poly[idx[i]], 0.15), px(poly[idx[i + 1]], 0.15), px(poly[idx[i + 2]], 0.15), Color(0.95, 0.97, 1.0))
	var mi: MeshInstance3D = f.mi(f.world, m.commit())
	mi.material_override = _emit(Color(0.92, 0.95, 1.0), 0.8)
	mi.visible = false
	washes.append({"mi": mi, "t0": t0, "t1": t1, "a": 0.26})


# ============================================================ build
func build(f: Node) -> void:
	f.look("map")
	f.env.adjustment_saturation = 1.2
	f.env.tonemap_exposure = 0.72
	f.sun.light_energy = 1.1
	if f.beat == "S35":
		_globe(f)
		arc_t0 = f.t_word("Nawaz Sharif") - 0.2
		arc_t1 = f.t_word("Washington") + 0.6
		return
	_sheet(f, "res://textures/kargil_map.jpg")
	var rng := RandomNumberGenerator.new()
	rng.seed = 1999
	_line(f)
	var b: String = f.beat
	var d: float = f.dur()
	match b:
		"S06":
			line_t0 = f.t_word("Line of Control") - 0.3
			line_dur = 4.0
			var tb: float = f.t_word("India is blue")
			var tg: float = f.t_word("Pakistan is green")
			_wash(f, true, BLUE, tb, tb + 3.0, 0.4)
			_wash(f, false, GREEN, tg, tg + 3.0, 0.4)
			var tt: float = f.t_word("Drass and Kargil")
			_pop(f, _town_mesh(1), DRASS, tt, 0.55)
			_pop(f, _town_mesh(2), KARGIL, tt + 0.6, 0.55)
			_ring(f, DRASS, BLUE, tt + 0.1, 5.0)
			_ring(f, KARGIL, BLUE, tt + 0.7, 5.0)
		"S08":
			line_t0 = -10.0
			_pop(f, _town_mesh(1), DRASS, -1.0, 0.55)
			_pop(f, _town_mesh(2), KARGIL, -1.0, 0.55)
			var tw: float = f.t_word("minus forty-eight")
			_winter(f, tw - 0.3, d + 1.0)
			var tm: float = f.t_word("Pakistani troops move")
			for p in _posts(26, 8):
				var s := tm + rng.randf_range(0.0, 2.5)
				_creeper(f, p[0], p[1], s, s + 3.0)
		"S12":
			line_t0 = -10.0
			var tl: float = f.t_word("Lahore")
			_pin(f, LAHORE, GREEN, tl - 0.3, 1.3)
			_arrow(f, AMRITSAR, LAHORE, BLUE, tl - 0.8, tl + 1.6, 30.0, 0.7)
			var tn: float = f.t_word("nuclear")
			_ring(f, Vector2(1020, 640), BLUE, tn, 14.0, 3.0)
			_ring(f, Vector2(220, 420), GREEN, tn + 0.5, 14.0, 3.0)
			_ring(f, Vector2(1020, 640), BLUE, tn + 1.6, 14.0, 3.0)
			_ring(f, Vector2(220, 420), GREEN, tn + 2.1, 14.0, 3.0)
		"S14":
			line_t0 = -10.0
			var to: float = f.t_word("orders")
			glow_k = 1.0
			var ta: float = f.t_word("Every height")
			for k in 3:
				var a2: Vector2 = [Vector2(940, 470), Vector2(880, 520), Vector2(1000, 400)][k]
				var b2: Vector2 = [Vector2(735, 360), Vector2(660, 410), Vector2(815, 322)][k]
				_arrow(f, a2, b2, BLUE, to + k * 0.5, to + 1.5 + k * 0.5, 0.0, 0.8)
				_mark(f, b2, RED, to + 1.7 + k * 0.5, 0.9)
			_pin(f, TIGER, BLUE, ta, 0.8)
			_pin(f, TOLOLING, BLUE, ta + 0.3, 0.8)
		"S36":
			line_t0 = -10.0
			_pop(f, _town_mesh(1), DRASS, -1.0, 0.55)
			_pop(f, _town_mesh(2), KARGIL, -1.0, 0.55)
			var tc: float = f.t_word("crossed the line")
			_wash(f, false, GREEN, tc - 0.2, tc + 2.5, 0.35)
			var ts: float = f.t_word("stayed on its own side")
			_wash(f, true, BLUE, ts - 0.2, ts + 2.5, 0.35)
			var tbk: float = f.t_word("back behind the line")
			for p in _posts(26, 8):
				var s2 := tbk - 0.5 + rng.randf_range(0.0, 2.0)
				_creeper(f, p[1], p[0], s2, s2 + 3.0)
		"S38":
			line_t0 = -10.0
			_pop(f, _town_mesh(1), DRASS, -1.0, 0.55)
			_pop(f, _town_mesh(2), KARGIL, -1.0, 0.55)
			var tc2: float = f.t_word("last positions")
			for p in _posts(5, 38):
				_creeper(f, p[1], p[1], -1.0, -0.5, tc2 + rng.randf_range(0.0, 1.5))
			_ring(f, DRASS, BLUE, f.t_word("Vijay Diwas"), 9.0, 2.5)
		"S39":
			line_t0 = -10.0
			_pop(f, _town_mesh(1), DRASS, -1.0, 0.55)
			_pop(f, _town_mesh(2), KARGIL, -1.0, 0.55)
		"S40":
			line_t0 = -10.0
			_pop(f, _town_mesh(1), DRASS, -1.0, 0.55)
			var tg2: float = f.t_word("Massed artillery")
			var gun_mesh: ArrayMesh = (load("res://scripts/film/air.gd") as GDScript).gun_carriage()
			for k in 3:
				_pop(f, gun_mesh, DRASS + Vector2(-30.0 + k * 22.0, 34.0), tg2 - 0.4 + k * 0.2, 0.32, PI)
			for k in 6:
				_mark(f, TIGER + Vector2(rng.randf_range(-10, 10), rng.randf_range(-8, 8)), Color(1.0, 0.55, 0.2), tg2 + 0.8 + k * 0.45, 1.0)
				_mark(f, TOLOLING + Vector2(rng.randf_range(-8, 8), rng.randf_range(-6, 6)), Color(1.0, 0.55, 0.2), tg2 + 1.0 + k * 0.45, 0.9)
			var ti: float = f.t_word("infantry climbs")
			_arrow(f, TIGER + Vector2(-70, 6), TIGER + Vector2(-8, 1), BLUE, ti, ti + 1.6, 0.0, 0.6)
			_arrow(f, TIGER + Vector2(60, 28), TIGER + Vector2(8, 4), BLUE, ti + 0.6, ti + 2.2, 0.0, 0.6)
			_arrow(f, TIGER + Vector2(40, -40), TIGER + Vector2(5, -5), BLUE, f.t_word("hardest faces") - 0.6, f.t_word("hardest faces") + 1.0, 0.0, 0.6)
		"S41":
			line_t0 = -10.0
			glow_k = 1.0
			var tp: float = f.t_word("world's pressure")
			for k in 3:
				var a3: Vector2 = [Vector2(40, 120), Vector2(60, 720), Vector2(560, 30)][k]
				var b3: Vector2 = [Vector2(250, 380), Vector2(260, 540), Vector2(380, 340)][k]
				_arrow(f, a3, b3, Color(0.92, 0.92, 0.96), tp - 0.4 + k * 0.4, tp + 1.4 + k * 0.4, 10.0, 1.1)
			_ring(f, ISLAMABAD, GREEN, tp + 1.8, 10.0, 2.5)
			_winter(f, f.t_word("whole winter") - 0.3, d + 1.0)


func _creep_step(t: float) -> void:
	for c in creepers:
		var mi: MeshInstance3D = c["mi"]
		var u := smoothstep(float(c["t0"]), float(c["t1"]), t)
		var p := (c["a"] as Vector2).lerp(c["b"], u)
		mi.position = px(p, 0.2)
		var gone := smoothstep(float(c["gone"]), float(c["gone"]) + 0.6, t)
		mi.visible = t >= float(c["t0"]) - 0.3 and gone < 0.99
		mi.scale = Vector3.ONE * (1.0 - gone) * (1.0 + 0.15 * sin(t * 4.0 + p.x))


# ============================================================ camera
## A three-quarter view: the camera sits south of its target (+Z) so the relief reads; north stays up.
func _tq(c: Vector3, h: float, tilt := 0.45) -> Vector3:
	return c + Vector3(0, h, h * tilt)


func keys(f: Node) -> Array:
	var d: float = f.dur()
	var ne := px(Vector2(760, 345))
	if f.beat == "S35":
		return _globe_keys(f)
	match f.beat:
		"S06":
			# the whole map, then track up the line as it draws, settling on Drass and Kargil
			var tl: float = f.t_word("Line of Control")
			var tt: float = f.t_word("Drass and Kargil")
			return [[0.0, _tq(Vector3.ZERO, 118.0, 0.28), Vector3.ZERO, 46.0],
				[tl, _tq(px(Vector2(640, 520)), 64.0, 0.35), px(Vector2(640, 520)), 46.0],
				[tt - 0.5, _tq(ne, 48.0, 0.45), ne, 46.0],
				[d, _tq(ne, 40.0, 0.55), ne, 44.0]]
		"S08":
			return [[0.0, _tq(ne, 40.0, 0.55), ne, 44.0], [f.t_word("Pakistani troops move") - 0.5, _tq(ne, 52.0, 0.5), ne, 44.0],
				[d, _tq(ne + Vector3(-4.0, 0, 2.0), 58.0, 0.5), ne + Vector3(-4.0, 0, 2.0), 44.0]]
		"S12":
			var mid := px(Vector2(560, 600))
			return [[0.0, _tq(ne, 60.0, 0.4), ne, 46.0], [f.t_word("Lahore") - 1.0, _tq(mid, 82.0, 0.35), mid, 46.0],
				[d, _tq(Vector3(0, 0, 4.0), 124.0, 0.28), Vector3(0, 0, 4.0), 46.0]]
		"S14":
			return [[0.0, _tq(Vector3(10.0, 0, 0), 104.0, 0.3), Vector3(10.0, 0, 0), 46.0],
				[f.t_word("orders"), _tq(ne + Vector3(8.0, 0, 6.0), 60.0, 0.4), ne + Vector3(8.0, 0, 6.0), 46.0],
				[d, _tq(ne, 50.0, 0.45), ne, 46.0]]
		"S36":
			return [[0.0, _tq(Vector3(0, 0, 0), 118.0, 0.28), Vector3.ZERO, 46.0],
				[f.t_word("back behind the line") - 1.2, _tq(ne, 54.0, 0.45), ne, 46.0],
				[d, _tq(ne + Vector3(-3.0, 0, 0), 50.0, 0.5), ne + Vector3(-3.0, 0, 0), 44.0]]
		"S38":
			return [[0.0, _tq(ne, 46.0, 0.5), ne, 44.0], [d, _tq(ne * 0.5, 96.0, 0.32), ne * 0.5, 46.0]]
		"S39":
			return [[0.0, _tq(ne * 0.5, 96.0, 0.32), ne * 0.5, 46.0], [d, _tq(ne * 0.5 + Vector3(2.0, 0, 1.0), 92.0, 0.32), ne * 0.5 + Vector3(2.0, 0, 1.0), 46.0]]
		"S40":
			var tgp := px(TIGER)
			var tlp := px(TOLOLING)
			return [[0.0, _tq(tgp.lerp(tlp, 0.5), 40.0, 0.5), tgp.lerp(tlp, 0.5), 44.0],
				[f.t_word("infantry climbs"), _tq(tgp, 30.0, 0.6), tgp, 42.0], [d, _tq(tgp, 26.0, 0.65), tgp, 42.0]]
		"S41":
			return [[0.0, _tq(ne, 56.0, 0.45), ne, 46.0], [f.t_word("world's pressure") - 0.6, _tq(Vector3(-10.0, 0, 0), 120.0, 0.28), Vector3(-10.0, 0, 0), 46.0],
				[f.t_word("whole winter") - 0.5, _tq(Vector3(-4.0, 0, 0), 122.0, 0.28), Vector3(-4.0, 0, 0), 46.0],
				[d, _tq(ne, 62.0, 0.4), ne, 46.0]]
	return [[0.0, _tq(Vector3.ZERO, 118.0, 0.3), Vector3.ZERO, 46.0], [d, _tq(Vector3.ZERO, 118.0, 0.3), Vector3.ZERO, 46.0]]

# ============================================================ update
func _along(pts: Array, u: float) -> Vector3:
	var n := pts.size() - 1
	var x := clampf(u, 0.0, 1.0) * n
	var i := mini(int(x), n - 1)
	return (pts[i] as Vector3).lerp(pts[i + 1], x - i)


func update(f: Node, t: float) -> void:
	var g: float = f.gt(t)
	_arc_step(t)
	var n := line_segs.size()
	for i in n:
		var mi: MeshInstance3D = line_segs[i]
		var on := line_t0 <= -5.0 or t >= line_t0 + line_dur * float(i) / n
		mi.visible = on
		var a := 0.55 + 0.35 * glow_k * (0.5 + 0.5 * sin(g * 3.0 - i * 0.4))
		(mi.material_override as StandardMaterial3D).albedo_color.a = a
	for w in washes:
		var k := smoothstep(float(w["t0"]), float(w["t0"]) + 0.6, t) * (1.0 - smoothstep(float(w["t1"]) - 0.8, float(w["t1"]), t))
		(w["mi"] as MeshInstance3D).visible = k > 0.01
		((w["mi"] as MeshInstance3D).material_override as StandardMaterial3D).albedo_color.a = float(w["a"]) * k * (0.8 + 0.2 * sin(g * 4.0))
	for p in pins:
		var k2 := smoothstep(float(p["t"]) - 0.2, float(p["t"]) + 0.4, t)
		(p["n"] as Node3D).scale = Vector3.ONE * float(p["s"]) * k2 * (1.0 + 0.25 * (1.0 - k2))
	for p2 in pops:
		var k3 := smoothstep(float(p2["t"]), float(p2["t"]) + 0.7, t)
		var over := 1.0 + 0.3 * sin(PI * k3)
		(p2["n"] as Node3D).scale = Vector3.ONE * float(p2["s"]) * k3 * over
	for r in rings:
		var u := (t - float(r["t"])) / float(r["d"])
		var mi2: MeshInstance3D = r["mi"]
		mi2.visible = u > 0.0 and u < 1.0
		if mi2.visible:
			mi2.scale = Vector3.ONE * float(r["s"]) * (0.15 + u)
			(mi2.material_override as StandardMaterial3D).albedo_color.a = 1.0 - u
	for ar in arrows:
		var k4 := smoothstep(float(ar["t0"]), float(ar["t1"]), t)
		var segs: Array = ar["segs"]
		for i in segs.size():
			(segs[i] as MeshInstance3D).visible = k4 > float(i) / segs.size()
		(ar["head"] as MeshInstance3D).visible = k4 >= 0.98
	for mk in marks:
		var e := exp(-pow((t - float(mk["t"])) * 2.2, 2.0))
		var mi4: MeshInstance3D = mk["mi"]
		mi4.visible = t > float(mk["t"]) - 0.4
		mi4.scale = Vector3.ONE * float(mk["s"]) * (0.6 + 1.4 * e)
	for wk in walkers:
		var figs: Array = wk["figs"]
		var u2 := clampf((t - float(wk["t0"])) / (float(wk["t1"]) - float(wk["t0"])), 0.0, 1.0)
		for i in figs.size():
			var fig: Dictionary = figs[i]
			var uu := clampf(u2 - i * 0.05, 0.0, 1.0)
			var p3 := _along(wk["pts"], uu)
			var p4 := _along(wk["pts"], minf(uu + 0.02, 1.0))
			var dir := (p4 - p3)
			(fig["root"] as Node3D).position = p3
			(fig["root"] as Node3D).visible = t >= float(wk["t0"])
			if dir.length() > 0.001:
				(fig["root"] as Node3D).rotation.y = atan2(-dir.x, -dir.z)
			if uu > 0.0 and uu < 1.0:
				Soldiers.walk(fig, t * 7.0 + i, 0.45, 0.12)
			else:
				Soldiers.crouch(fig, 0.7)
	for mv in movers:
		var u3 := clampf((t - float(mv["t0"])) / (float(mv["t1"]) - float(mv["t0"])), 0.0, 1.0)
		var q := _along(mv["pts"], u3)
		var q2 := _along(mv["pts"], minf(u3 + 0.05, 1.0))
		(mv["n"] as Node3D).position = q
		(mv["n"] as Node3D).visible = t >= float(mv["t0"]) - 1.0
		if (q2 - q).length() > 0.01:
			(mv["n"] as Node3D).rotation.y = atan2(-(q2 - q).z, (q2 - q).x) + PI
	for fl in flyers:
		var u4 := (t - float(fl["t0"])) / (float(fl["t1"]) - float(fl["t0"]))
		var nn: Node3D = fl["n"]
		nn.visible = u4 > 0.0 and u4 < 1.15
		var pts: Array = fl["pts"]
		var p5 := _along(pts, u4)
		var p6 := _along(pts, minf(u4 + 0.02, 1.0))
		nn.position = p5
		if (p6 - p5).length() > 0.001:
			nn.look_at(p6 + (p6 - p5) * 3.0, Vector3.UP)
		var trail: Array = fl["trail"]
		for i in trail.size():
			var tu := u4 - (i + 1) * 0.025
			var tmi: MeshInstance3D = trail[i]
			tmi.visible = tu > 0.0 and tu < 1.0 and u4 < 1.6
			if tmi.visible:
				tmi.position = _along(pts, tu)
				tmi.scale = Vector3.ONE * (0.4 + i * 0.08)
				(tmi.material_override as StandardMaterial3D).albedo_color.a = 0.55 * (1.0 - float(i) / trail.size())
	for c in cards:
		var k5 := smoothstep(float(c["t"]) - 0.1, float(c["t"]) + 0.8, t)
		var nd: Node3D = c["n"]
		nd.visible = k5 > 0.0
		var home: Vector3 = c["home"]
		nd.position = home + Vector3(-40.0 * (1.0 - k5), 6.0 * (1.0 - k5), 0)
		nd.rotation.z = 0.4 * (1.0 - k5)
	_creep_step(t)


# ============================================================ S35: world inset (K19)
## A small low-poly globe on a dark ground: ocean blue, land in parchment, and a glowing great-circle arc
## that draws itself from Islamabad to Washington. Coastlines are rough hand-traced outlines (lon, lat); no text.
const GLOBE_R := 10.0
const ISB_LL := Vector2(73.0, 33.7)
const WAS_LL := Vector2(-77.0, 38.9)
const LANDS := [
	# North America
	[Vector2(-168, 66), Vector2(-160, 71), Vector2(-140, 70), Vector2(-120, 74), Vector2(-95, 72), Vector2(-80, 73), Vector2(-62, 67),
	Vector2(-56, 52), Vector2(-66, 45), Vector2(-70, 42), Vector2(-76, 35), Vector2(-81, 30), Vector2(-80, 25), Vector2(-82, 29),
	Vector2(-90, 29), Vector2(-97, 26), Vector2(-97, 21), Vector2(-90, 21), Vector2(-87, 15), Vector2(-83, 9), Vector2(-78, 8),
	Vector2(-85, 12), Vector2(-92, 15), Vector2(-105, 20), Vector2(-110, 23), Vector2(-117, 32), Vector2(-124, 40), Vector2(-124, 48),
	Vector2(-135, 58), Vector2(-152, 58), Vector2(-165, 62)],
	# Greenland
	[Vector2(-73, 78), Vector2(-60, 82), Vector2(-30, 83), Vector2(-20, 75), Vector2(-40, 65), Vector2(-50, 62), Vector2(-55, 68), Vector2(-68, 76)],
	# South America
	[Vector2(-78, 8), Vector2(-72, 12), Vector2(-62, 10), Vector2(-50, 1), Vector2(-35, -6), Vector2(-38, -13), Vector2(-48, -26),
	Vector2(-58, -38), Vector2(-65, -45), Vector2(-68, -55), Vector2(-74, -50), Vector2(-73, -38), Vector2(-71, -18), Vector2(-81, -5), Vector2(-80, 1)],
	# Eurasia
	[Vector2(-10, 36), Vector2(-9, 43), Vector2(-2, 44), Vector2(-5, 48), Vector2(2, 51), Vector2(8, 54), Vector2(12, 57), Vector2(5, 62),
	Vector2(15, 69), Vector2(28, 71), Vector2(40, 67), Vector2(60, 69), Vector2(80, 73), Vector2(105, 78), Vector2(140, 72), Vector2(170, 70),
	Vector2(180, 66), Vector2(170, 60), Vector2(160, 58), Vector2(142, 50), Vector2(140, 40), Vector2(130, 35), Vector2(122, 30),
	Vector2(122, 22), Vector2(108, 21), Vector2(106, 10), Vector2(100, 13), Vector2(104, 1), Vector2(98, 8), Vector2(98, 16), Vector2(92, 22),
	Vector2(87, 21), Vector2(80, 15), Vector2(77, 8), Vector2(73, 20), Vector2(67, 25), Vector2(57, 25), Vector2(52, 29), Vector2(48, 30),
	Vector2(56, 24), Vector2(59, 22), Vector2(52, 16), Vector2(43, 13), Vector2(35, 28), Vector2(34, 31), Vector2(36, 36), Vector2(28, 37),
	Vector2(26, 40), Vector2(24, 38), Vector2(22, 37), Vector2(20, 40), Vector2(15, 40), Vector2(12, 44), Vector2(8, 44), Vector2(3, 43),
	Vector2(0, 39), Vector2(-6, 36)],
	# Africa
	[Vector2(-17, 21), Vector2(-17, 14), Vector2(-12, 7), Vector2(-8, 4), Vector2(5, 5), Vector2(9, 4), Vector2(10, -2), Vector2(13, -12),
	Vector2(12, -18), Vector2(18, -34), Vector2(26, -34), Vector2(33, -26), Vector2(40, -15), Vector2(40, -5), Vector2(51, 11), Vector2(43, 12),
	Vector2(32, 30), Vector2(20, 32), Vector2(10, 37), Vector2(-1, 36), Vector2(-10, 30)],
	# Australia
	[Vector2(114, -22), Vector2(122, -18), Vector2(130, -12), Vector2(137, -12), Vector2(142, -11), Vector2(146, -19), Vector2(153, -26),
	Vector2(150, -37), Vector2(141, -38), Vector2(131, -31), Vector2(115, -34)],
	# Britain, Japan, Madagascar, Borneo, Sumatra
	[Vector2(-5, 50), Vector2(1, 51), Vector2(-2, 57), Vector2(-5, 58), Vector2(-6, 55)],
	[Vector2(130, 31), Vector2(136, 34), Vector2(141, 38), Vector2(142, 44), Vector2(140, 41), Vector2(133, 35)],
	[Vector2(44, -25), Vector2(50, -15), Vector2(49, -12), Vector2(44, -17)],
	[Vector2(109, 1), Vector2(116, 7), Vector2(119, 1), Vector2(116, -4), Vector2(110, -3)],
	[Vector2(95, 5), Vector2(104, -2), Vector2(106, -6), Vector2(101, -3)],
]
var arc_segs: Array = []
var arc_t0 := 0.0
var arc_t1 := 1.0


func ll_dir(ll: Vector2) -> Vector3:
	var lo := deg_to_rad(ll.x)
	var la := deg_to_rad(ll.y)
	return Vector3(cos(la) * sin(lo), sin(la), cos(la) * cos(lo))


func _is_land(d: Vector3) -> bool:
	var la := rad_to_deg(asin(clampf(d.y, -1.0, 1.0)))
	if la < -68.0:
		return true
	var ll := Vector2(rad_to_deg(atan2(d.x, d.z)), la)
	for poly in LANDS:
		if Geometry2D.is_point_in_polygon(ll, PackedVector2Array(poly)):
			return true
	return false


func _globe(f: Node) -> void:
	# icosphere, 4 subdivisions
	var t := (1.0 + sqrt(5.0)) / 2.0
	var vs: Array = [Vector3(-1, t, 0), Vector3(1, t, 0), Vector3(-1, -t, 0), Vector3(1, -t, 0), Vector3(0, -1, t), Vector3(0, 1, t),
		Vector3(0, -1, -t), Vector3(0, 1, -t), Vector3(t, 0, -1), Vector3(t, 0, 1), Vector3(-t, 0, -1), Vector3(-t, 0, 1)]
	var fs: Array = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
		[3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
	var tris: Array = []
	for fc in fs:
		tris.append([(vs[fc[0]] as Vector3).normalized(), (vs[fc[1]] as Vector3).normalized(), (vs[fc[2]] as Vector3).normalized()])
	for _s in 4:
		var nt: Array = []
		for tr in tris:
			var a: Vector3 = tr[0]
			var b: Vector3 = tr[1]
			var c: Vector3 = tr[2]
			var ab := (a + b).normalized()
			var bc := (b + c).normalized()
			var ca := (c + a).normalized()
			nt.append_array([[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]])
		tris = nt
	var m := MB.new()
	m.jit = 0.0
	var rng := RandomNumberGenerator.new()
	rng.seed = 35
	for tr in tris:
		var a2: Vector3 = tr[0]
		var b2: Vector3 = tr[1]
		var c2: Vector3 = tr[2]
		var cen := (a2 + b2 + c2).normalized()
		var land := _is_land(cen)
		var r := GLOBE_R * (1.012 if land else 1.0)
		var col: Color
		if land:
			col = Color(0.74, 0.6, 0.34).darkened(rng.randf_range(0.0, 0.16))
			if absf(cen.y) > 0.93:
				col = Color(0.92, 0.94, 0.97)
		else:
			col = Color(0.05, 0.13, 0.33).lightened(rng.randf_range(0.0, 0.06))
		var p0 := a2 * r
		var p1 := b2 * r
		var p2 := c2 * r
		if (p1 - p0).cross(p2 - p0).dot(cen) < 0.0:
			m.tri(p0, p2, p1, col)
		else:
			m.tri(p0, p1, p2, col)
		if land:
			# a low cliff where land meets sea, so the coast reads as a raised plate
			for e in [[a2, b2], [b2, c2], [c2, a2]]:
				var mid := ((e[0] as Vector3) + (e[1] as Vector3)).normalized()
				if not _is_land((mid * 2.0 - cen).normalized()):
					var q0: Vector3 = (e[0] as Vector3) * GLOBE_R
					var q1: Vector3 = (e[1] as Vector3) * GLOBE_R
					var u0: Vector3 = (e[0] as Vector3) * r
					var u1: Vector3 = (e[1] as Vector3) * r
					m.quad(q0, q1, u1, u0, col.darkened(0.3))
	f.mi(f.world, m.commit())
	# the arc: a great circle lifted off the surface, in short glowing pieces revealed in order
	var da := ll_dir(ISB_LL)
	var dw := ll_dir(WAS_LL)
	var n := 60
	var mat := _emit(GOLD, 4.0)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_DISABLED
	for i in n:
		var u0 := float(i) / n
		var u1 := float(i + 1) / n
		var p0 := da.slerp(dw, u0) * GLOBE_R * (1.02 + 0.16 * sin(PI * u0))
		var p1 := da.slerp(dw, u1) * GLOBE_R * (1.02 + 0.16 * sin(PI * u1))
		var cm := CylinderMesh.new()
		cm.top_radius = 0.1
		cm.bottom_radius = 0.1
		cm.height = p0.distance_to(p1) + 0.05
		cm.radial_segments = 6
		var mi := MeshInstance3D.new()
		mi.mesh = cm
		mi.material_override = mat
		f.world.add_child(mi)
		var mid := (p0 + p1) * 0.5
		var ax := (p1 - p0).normalized()
		var side := ax.cross(mid.normalized()).normalized()
		mi.transform = Transform3D(Basis(side, ax, side.cross(ax)), mid)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		arc_segs.append(mi)
	# a glowing dot at each end
	for dd in [da, dw]:
		var sm := SphereMesh.new()
		sm.radius = 0.16
		sm.height = 0.32
		var dot := MeshInstance3D.new()
		dot.mesh = sm
		dot.material_override = mat
		dot.position = (dd as Vector3) * GLOBE_R * 1.02
		f.world.add_child(dot)
	if f.sun:
		f.sun.light_energy = 1.0
		f.sun.rotation = Vector3(deg_to_rad(-30.0), deg_to_rad(20.0), 0.0)
	f.env.background_mode = Environment.BG_COLOR
	f.env.background_color = Color(0.05, 0.07, 0.12)
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	f.env.ambient_light_color = Color(0.45, 0.5, 0.62)
	f.env.ambient_light_energy = 0.35
	f.env.fog_enabled = false


func _arc_step(t: float) -> void:
	var n := arc_segs.size()
	for i in n:
		(arc_segs[i] as MeshInstance3D).visible = t >= lerpf(arc_t0, arc_t1, float(i) / n)


func _globe_keys(f: Node) -> Array:
	var d: float = f.dur()
	var tn: float = f.t_word("Nawaz Sharif")
	var tw: float = f.t_word("Washington")
	return [[0.0, ll_dir(Vector2(72.0, 26.0)) * 30.0, Vector3.ZERO, 40.0],
		[tn, ll_dir(Vector2(48.0, 34.0)) * 34.0, Vector3.ZERO, 42.0],
		[tw + 0.5, ll_dir(Vector2(-6.0, 42.0)) * 40.0, Vector3.ZERO, 44.0],
		[d, ll_dir(Vector2(-24.0, 46.0)) * 38.0, Vector3.ZERO, 44.0]]
