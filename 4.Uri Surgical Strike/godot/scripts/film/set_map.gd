extends RefCounted
## Set B: the parchment maps, always north up with INDIA ON THE RIGHT (blue) and Pakistan on the left (green), so the
## viewer never has to re-orient (decided by the user 2026-11-20). No text: names, dates and number cards go in the edit.
##   Kashmir (S06-S07, S12, S18, S32-S33, S35-S36, S41-S42, and the planning table S13/S15): the approved Flow still K07
##   is the texture (textures/kashmir_map.jpg).
##   Manipur and Myanmar (S14): a close regional map, the approved K08 recoloured in Flow (textures/ne_map.jpg): India
##   washed blue west of the dashed border, Myanmar a distinct warm orange east of it, so it can never be read as Pakistan.
##   This is the one map where India is on the left (true geography). No outline of the whole country is drawn anywhere:
##   a free-drawn national outline could show Kashmir or Arunachal wrongly (decided by the user 2026-11-20).
## Points are given in each texture's own pixels (1376 x 768) and mapped onto a sheet MAP_W wide.
## Everything that happens is shown with something moving on the map, timed to the words (2026-11-20 review: "not just
## zooming into a map"): the line drawing itself, territory pulses, 3D tokens rising from the parchment (Uri camp, an
## airbase, convoys, commando teams walking, fighter jets), pulse rings, shockwaves, claim cards with range bars.
## Camera: three-quarter views (tilted no more than about 15 degrees off north) and tracking moves, not just zooms.

const MAP_W := 176.0
const MAP_H := 98.23
const GOLD := Color(1.0, 0.78, 0.25)
const BLUE := Color(0.05, 0.25, 0.85)
const RED := Color(0.85, 0.12, 0.08)
const GREEN := Color(0.12, 0.62, 0.18)
## The Line of Control as drawn in K07, north to south (traced from the dark pixels of the drawn line in the texture)
const LOC := [Vector2(810, 44), Vector2(818, 68), Vector2(808, 92), Vector2(796, 116), Vector2(804, 140), Vector2(817, 164), Vector2(830, 188), Vector2(838, 212), Vector2(823, 236), Vector2(788, 248), Vector2(784, 272), Vector2(739, 284), Vector2(707, 296), Vector2(693, 308), Vector2(704, 332), Vector2(721, 344), Vector2(727, 356), Vector2(711, 380), Vector2(696, 404), Vector2(706, 428), Vector2(720, 452), Vector2(722, 464), Vector2(756, 476), Vector2(780, 500), Vector2(801, 524), Vector2(784, 548), Vector2(760, 572), Vector2(724, 596), Vector2(729, 608), Vector2(700, 620), Vector2(692, 644), Vector2(682, 668), Vector2(670, 704)]
const URI := Vector2(792, 372)
const KUPWARA := Vector2(850, 232)
const POONCH := Vector2(808, 575)
const PATHANKOT := Vector2(905, 740)
const PULWAMA := Vector2(930, 470)
const BALAKOT := Vector2(430, 215)
const SRINAGAR := Vector2(900, 420)
const ISLAMABAD := Vector2(360, 520)
const DELHI := Vector2(1180, 762)        # off the sheet to the south-east: shown as a pin on the bottom margin
## The launch pads just across the line (on the green side), one beside each stretch of the line
const PADS := [Vector2(770, 120), Vector2(800, 200), Vector2(700, 270), Vector2(660, 330), Vector2(675, 420), Vector2(745, 520), Vector2(700, 590), Vector2(655, 660)]

## Manipur-Myanmar map (S14), texture pixels of K08: the road with the convoy, the ambush bend, the drawn arrow, the camps
const NE_ROAD := [Vector2(300, 372), Vector2(380, 364), Vector2(440, 376), Vector2(492, 408)]
const NE_AMBUSH := Vector2(500, 420)
const NE_ARROW_A := Vector2(520, 400)
const NE_ARROW_B := Vector2(890, 386)
const NE_CAMPS := Vector2(935, 402)

var line_segs: Array = []
var pins: Array = []
var rings: Array = []
var arrows: Array = []
var marks: Array = []
var washes: Array = []           # {"mi", "t0", "t1", "a"}
var pops: Array = []             # 3D tokens that rise out of the map {"n", "t", "s"}
var walkers: Array = []          # commando teams on the map {"figs", "pts", "t0", "t1"}
var flyers: Array = []           # jets {"n", "pts", "t0", "t1", "trail"}
var movers: Array = []           # convoys {"n", "pts", "t0", "t1"}
var cards: Array = []            # claim cards {"n", "t", "home"}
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
	mat.albedo_texture = load(tex_path)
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


# ============================================================ build
func build(f: Node) -> void:
	f.look("map")
	f.env.adjustment_saturation = 1.2
	f.env.tonemap_exposure = 0.72
	f.sun.light_energy = 1.1
	var b: String = f.beat
	if b == "S14":
		_india_beat(f)
		return
	_sheet(f, "res://textures/kashmir_map.jpg")
	_line(f)
	match b:
		"S06":
			line_t0 = f.t_word("crooked line") - 0.2
			line_dur = 5.5
			var td: float = f.t_word("divided")
			_wash(f, true, BLUE, td, td + 3.5, 0.35)
			_wash(f, false, GREEN, td + 0.6, td + 4.1, 0.35)
		"S07":
			line_t0 = -10.0
			var tb: float = f.t_word("blue")
			var tg: float = f.t_word("green")
			_wash(f, true, BLUE, tb - 0.2, tb + 2.6, 0.5)
			_wash(f, false, GREEN, tg - 0.2, tg + 2.6, 0.5)
			var tu: float = f.t_word("Uri")
			_pop(f, _uri_camp_mesh(), URI, tu, 0.3)
			_ring(f, URI, BLUE, tu, 8.0)
			_ring(f, URI, BLUE, tu + 1.0, 8.0)
		"S12":
			line_t0 = -10.0
			_pin(f, DELHI, BLUE, 0.6, 1.4)
			_ring(f, DELHI, BLUE, 0.8, 10.0)
			var tp: float = f.t_word("Pathankot")
			_pop(f, _airbase_mesh(), PATHANKOT + Vector2(-60, -20), tp - 0.2, 0.42)
			_ring(f, PATHANKOT + Vector2(-60, -20), RED, tp + 0.2, 9.0)
			_ring(f, PATHANKOT + Vector2(-60, -20), RED, tp + 1.2, 9.0)
			var tn: float = f.t_word("did not strike")
			_mark(f, PATHANKOT + Vector2(-60, -20), Color(0.6, 0.6, 0.6), tn, 1.5)
			glow_k = 0.0
		"S18":
			line_t0 = -10.0
			var t4: float = f.t_word("4 Para")
			var t9: float = f.t_word("9 Para")
			_arrow(f, KUPWARA + Vector2(90, 10), KUPWARA + Vector2(-80, 15), BLUE, t4, t4 + 2.0, 0.0, 1.0)
			_arrow(f, POONCH + Vector2(90, 0), POONCH + Vector2(-90, 0), BLUE, t9, t9 + 2.0, 0.0, 1.0)
			_team(f, _arc_pts(KUPWARA + Vector2(90, 10), KUPWARA + Vector2(-70, 15), 0.0, 8, 0.0), t4, t4 + 6.0)
			_team(f, _arc_pts(POONCH + Vector2(90, 0), POONCH + Vector2(-80, 0), 0.0, 8, 0.0), t9, t9 + 5.0)
			var ts: float = f.t_word("same moment")
			for q in PADS:
				_mark(f, q, RED, ts + 0.3, 1.8)
				_ring(f, q, Color(1.0, 0.6, 0.2), ts + 0.3, 7.0, 1.4)
		"S32":
			line_t0 = -10.0
			glow_k = 1.0
			var tm: float = f.t_word("a message")
			_pin(f, DELHI, BLUE, 0.5, 1.4)
			for i in 4:
				_ring(f, DELHI, BLUE, tm + i * 0.7, 150.0, 3.2)
			var ti: float = f.t_word("to Indians")
			_wash(f, true, BLUE, ti - 0.3, ti + 3.0, 0.45)
			var tpk: float = f.t_word("and to Pakistan")
			_arrow(f, SRINAGAR, ISLAMABAD, BLUE, tpk - 0.3, tpk + 1.6, 6.0, 0.9)
		"S33":
			line_t0 = -10.0
			var tf: float = f.t_word("Indian fire")
			for i in range(0, LOC.size(), 2):
				_mark(f, (LOC[i] as Vector2) + Vector2(-24, 0), Color(1.0, 0.75, 0.3), tf + i * 0.1)
				_mark(f, (LOC[i] as Vector2) + Vector2(24, 0), Color(1.0, 0.75, 0.3), tf + 0.5 + i * 0.1)
			_pin(f, ISLAMABAD, GREEN, f.t_word("prime minister") - 0.3, 1.4)
			var ta: float = f.t_word("naked aggression")
			_ring(f, ISLAMABAD, GREEN, ta - 0.5, 14.0)
			_ring(f, ISLAMABAD, GREEN, ta + 0.4, 14.0)
		"S35", "S36":
			line_t0 = -10.0
			_claims(f)
		"S41":
			line_t0 = -10.0
			var tp2: float = f.t_word("Pulwama")
			_pin(f, PULWAMA, RED, tp2, 1.2)
			_ring(f, PULWAMA, RED, tp2, 8.0)
			_ring(f, PULWAMA, RED, tp2 + 0.9, 8.0)
			var tb2: float = f.t_word("Balakot")
			_arrow(f, SRINAGAR, BALAKOT, BLUE, tb2 - 1.2, tb2 + 1.0, 9.0, 0.7)
			_jet(f, SRINAGAR, BALAKOT, 9.0, tb2 - 1.2, tb2 + 1.6, Vector3(0, 0, 0))
			_jet(f, SRINAGAR, BALAKOT, 9.0, tb2 - 1.0, tb2 + 1.8, Vector3(2.2, 0.4, 1.8))
			_ring(f, BALAKOT, Color(1.0, 0.6, 0.2), tb2 + 1.8, 9.0)
			var tc: float = f.t_word("clash")
			for i in 8:
				_mark(f, (LOC[2 + i * 2] as Vector2) + Vector2(-10 + 20 * (i % 2), 0), Color(1.0, 0.85, 0.4), tc + i * 0.18, 1.4)
		"S42":
			line_t0 = -10.0
			_recap(f)


## S35-S36: five sources, five cards. S35 lays the first two, S36 starts with them in place and lays three more.
func _claims(f: Node) -> void:
	var s35: bool = f.beat == "S35"
	var col_x := px(Vector2(260, 0)).x
	var rows: Array = []
	for i in 5:
		rows.append(Vector3(col_x, 0.0, px(Vector2(0, 120 + i * 120)).z))
	if s35:
		_card(f, rows[0], 35.0, 50.0, f.t_word("thirty-five"))
		_card(f, rows[1], 20.0, 20.0, f.t_word("about twenty"))
	else:
		_card(f, rows[0], 35.0, 50.0, -10.0)
		_card(f, rows[1], 20.0, 20.0, -10.0)
		_card(f, rows[2], 8.0, 10.0, f.t_word("eight to ten"))
		_card(f, rows[3], 0.0, 12.0, f.t_word("dozen"))
		_card(f, rows[4], 0.0, 0.0, f.t_word("none"))
		# the two sites the newspaper heard about flash on the green side
		_ring(f, PADS[3], RED, f.t_word("two sites"), 6.0)
		_ring(f, PADS[5], RED, f.t_word("two sites") + 0.3, 6.0)


## S42: a quick replay of the story as the camera pulls back. "The attacks went on": red pulses where India was hit;
## "The answer changed": blue arrows across the line (the 2016 raids, the 2019 jets); "say so in public": the line glows.
func _recap(f: Node) -> void:
	var ta: float = f.t_word("attacks went on")
	for q in [URI, PATHANKOT + Vector2(-60, -20), PULWAMA]:
		_ring(f, q, RED, ta + randf_range(0.0, 0.2) + (0.6 if q == PULWAMA else 0.0), 8.0)
		_mark(f, q, RED, ta, 1.2)
	var tc: float = f.t_word("answer changed")
	_arrow(f, KUPWARA + Vector2(90, 10), KUPWARA + Vector2(-80, 15), BLUE, tc, tc + 1.2, 0.0, 1.0)
	_arrow(f, POONCH + Vector2(90, 0), POONCH + Vector2(-90, 0), BLUE, tc + 0.3, tc + 1.5, 0.0, 1.0)
	_arrow(f, SRINAGAR, BALAKOT, BLUE, tc + 0.8, tc + 2.2, 9.0, 0.7)
	glow_k = 0.0


## S14 on the Manipur-Myanmar map: the convoy drives into the ambush bend, then five days later the commandos walk
## across the border along the drawn arrow and the camps flash.
func _india_beat(f: Node) -> void:
	india = true
	var path := "res://textures/ne_map.jpg"
	if not ResourceLoader.exists(path):
		path = "res://textures/myanmar_map.jpg"
	_sheet(f, path)
	# (the map already shows the convoy on the road; no 3D trucks on top of it: review 2026-11-23)
	var ta: float = f.t_word("ambushed")
	_ring(f, NE_AMBUSH, RED, ta + 0.6, 8.0)
	_ring(f, NE_AMBUSH, RED, ta + 1.4, 8.0)
	_mark(f, NE_AMBUSH, RED, ta + 0.6, 1.6)
	var t5: float = f.t_word("Five days")
	_arrow(f, NE_ARROW_A, NE_ARROW_B, BLUE, t5 + 0.5, t5 + 2.6, -6.4, 0.8)
	_team(f, _arc_pts(NE_ARROW_A, NE_ARROW_B, -6.4, 10, 0.0), t5 + 0.5, t5 + 5.5)
	var th: float = f.t_word("hit their camps")
	_ring(f, NE_CAMPS, Color(1.0, 0.6, 0.2), th, 8.0)
	_ring(f, NE_CAMPS, Color(1.0, 0.6, 0.2), th + 0.7, 8.0)
	_mark(f, NE_CAMPS, RED, th, 1.6)

# ============================================================ camera
## A three-quarter view: the camera sits south of its target (+Z) so the relief reads; north stays up.
func _tq(c: Vector3, h: float, tilt := 0.45) -> Vector3:
	return c + Vector3(0, h, h * tilt)


func keys(f: Node) -> Array:
	var d: float = f.dur()
	match f.beat:
		"S06":
			# track down the line as it draws, then settle on the whole map
			var l0 := px(LOC[0])
			var l1 := px(LOC[LOC.size() - 1])
			var tl: float = f.t_word("crooked line")
			return [[0.0, _tq(Vector3.ZERO, 120.0, 0.25), Vector3.ZERO, 46.0],
				[tl, _tq(l0 + Vector3(0, 0, 10.0), 52.0), l0 + Vector3(0, 0, 10.0), 46.0],
				[tl + 5.5, _tq(l1 - Vector3(0, 0, 10.0), 52.0), l1 - Vector3(0, 0, 10.0), 46.0],
				[d, _tq(Vector3(6.0, 0, 0), 108.0, 0.3), Vector3(6.0, 0, 0), 46.0]]
		"S07":
			# whole map for the colours, then glide to Uri and dive toward the camp (S08 picks up on the ground)
			var u := px(URI)
			var tu: float = f.t_word("Uri")
			return [[0.0, _tq(Vector3(6.0, 0, 0), 108.0, 0.3), Vector3(6.0, 0, 0), 46.0],
				[tu - 0.5, _tq(u, 46.0), u, 46.0],
				[d, _tq(u, 24.0, 0.75), u, 42.0]]
		"S12":
			var pk := px(PATHANKOT + Vector2(-60, -20))
			var dl := px(DELHI)
			var tp: float = f.t_word("Pathankot")
			var to: float = f.t_word("own choosing")
			return [[0.0, _tq(dl.lerp(Vector3.ZERO, 0.4), 80.0, 0.3), dl.lerp(Vector3.ZERO, 0.4), 46.0],
				[tp - 1.5, _tq(dl.lerp(pk, 0.6), 78.0, 0.3), dl.lerp(pk, 0.6), 46.0],
				[tp + 0.8, _tq(pk, 60.0, 0.3), pk, 46.0],
				[maxf(to - 1.0, tp + 3.0), _tq(px(URI), 70.0, 0.35), px(URI), 46.0],
				[d, _tq(px(URI), 64.0, 0.35), px(URI), 46.0]]
		"S14":
			if india:
				var mc := px(NE_AMBUSH)
				var tm: float = f.t_word("militants")
				var mid := px(NE_ARROW_A).lerp(px(NE_ARROW_B), 0.5)
				return [[0.0, _tq(Vector3.ZERO, 112.0, 0.3), Vector3.ZERO, 46.0],
					[tm - 1.0, _tq(mc, 50.0), mc, 46.0],
					[f.t_word("Five days"), _tq(mid, 62.0), mid, 46.0],
					[d, _tq(px(NE_CAMPS), 44.0), px(NE_CAMPS), 44.0]]
			return [[0.0, Vector3(0, 120.0, 0.01), Vector3(0, 0, 0), 46.0], [d, Vector3(0, 80.0, 30.0), Vector3(0, 0, 0), 46.0]]
		"S18":
			var kp := px(KUPWARA)
			var pc := px(POONCH)
			var t4: float = f.t_word("4 Para")
			var t9: float = f.t_word("9 Para")
			var ts: float = f.t_word("same moment")
			return [[0.0, _tq(Vector3(4.0, 0, 0), 104.0, 0.3), Vector3(4.0, 0, 0), 46.0],
				[t4 + 1.0, _tq(kp, 40.0), kp, 46.0],
				[t9 + 1.0, _tq(pc, 40.0), pc, 46.0],
				[ts, _tq(Vector3(2.0, 0, 0), 96.0, 0.3), Vector3(2.0, 0, 0), 46.0],
				[d, _tq(Vector3(2.0, 0, 0), 104.0, 0.3), Vector3(2.0, 0, 0), 46.0]]
		"S32":
			var dl2 := px(DELHI)
			return [[0.0, _tq(px(URI), 64.0, 0.35), px(URI), 46.0],
				[f.t_word("a message"), _tq(dl2.lerp(Vector3.ZERO, 0.5), 96.0, 0.35), dl2.lerp(Vector3.ZERO, 0.5), 46.0],
				[d, _tq(Vector3.ZERO, 124.0, 0.3), Vector3.ZERO, 46.0]]
		"S33":
			var isl := px(ISLAMABAD)
			return [[0.0, _tq(Vector3.ZERO, 124.0, 0.3), Vector3.ZERO, 46.0],
				[f.t_word("Indian fire") + 1.0, _tq(px(Vector2(740, 380)), 70.0), px(Vector2(740, 380)), 46.0],
				[d, _tq(isl, 54.0), isl, 46.0]]
		"S35", "S36":
			# low three-quarter view over the cards stacked on the left half of the map
			var cc := px(Vector2(300, 380))
			if f.beat == "S35":
				return [[0.0, _tq(Vector3.ZERO, 110.0, 0.3), Vector3.ZERO, 46.0], [3.0, _tq(cc, 72.0, 0.7), cc, 46.0],
					[d, _tq(cc, 66.0, 0.7), cc, 46.0]]
			return [[0.0, _tq(cc, 66.0, 0.7), cc, 46.0], [d, _tq(cc + Vector3(4.0, 0, 6.0), 74.0, 0.65), cc + Vector3(4.0, 0, 6.0), 46.0]]
		"S41":
			var pw := px(PULWAMA)
			var tb: float = f.t_word("Balakot")
			return [[0.0, _tq(pw, 52.0), pw, 46.0],
				[tb - 1.4, _tq(px(Vector2(700, 330)), 80.0, 0.35), px(Vector2(700, 330)), 46.0],
				[d, _tq(Vector3(0, 0, 0), 112.0, 0.3), Vector3.ZERO, 46.0]]
		"S42":
			return [[0.0, _tq(px(URI), 70.0, 0.35), px(URI), 46.0], [d, _tq(Vector3.ZERO, 138.0, 0.2), Vector3.ZERO, 46.0]]
	return [[0.0, _tq(Vector3.ZERO, 118.0, 0.3), Vector3.ZERO, 46.0], [d, _tq(Vector3.ZERO, 118.0, 0.3), Vector3.ZERO, 46.0]]


# ============================================================ update
func _along(pts: Array, u: float) -> Vector3:
	var n := pts.size() - 1
	var x := clampf(u, 0.0, 1.0) * n
	var i := mini(int(x), n - 1)
	return (pts[i] as Vector3).lerp(pts[i + 1], x - i)


func update(f: Node, t: float) -> void:
	var g: float = f.gt(t)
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


# ============================================================ vertical Shorts (Shorts_Plan.md staging, Playbook 0a)
## V3b/V3c: the map zoomed to the Line of Control between Kupwara and Poonch, north up, India on the right; the claim
## cards are vertical overlays (edit/make_vertical_shorts.py), so the 3D cards on the left half stay out of frame.
func short_keys(f: Node) -> Array:
	var d: float = f.dur()
	var c := px(Vector2(760, 400))
	if f.short == "V3b":
		return [[0.0, c + Vector3(0, 66.0, 0.01), c, 62.0], [d, c + Vector3(0, 63.0, 0.01), c, 62.0]]
	return [[0.0, c + Vector3(0, 63.0, 0.01), c, 62.0], [d, c + Vector3(0, 56.0, 0.01), c + Vector3(0, 0, 2.0), 62.0]]
