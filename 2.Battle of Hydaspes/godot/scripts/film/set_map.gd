extends RefCounted
## Set B: the parchment maps, north up (north = -Z). No text: labels are added in the edit.
##   map1 (S05, S36): Greece to India. x = (lon - 50) * 2.6, z = -(lat - 28) * 2.6
##   map2 (S07, S08, S32, S39, S40): Punjab's five rivers. x = (lon - 74) * 18, z = -(lat - 32.2) * 18
## Colours (shot list): Porus gold, Alexander blue, Taxila pale tan, the Mauryas purple.
## Coastlines and rivers are hand-entered approximations: good for a story map, not for measuring.

const GOLD := Color(1.0, 0.72, 0.1)
const BLUE := Color(0.1, 0.3, 0.85)
const PURPLE := Color(0.5, 0.18, 0.62)
const SEA := Color(0.1, 0.42, 0.74)
const RIVER := Color(0.06, 0.36, 0.86)

var flat_mat: StandardMaterial3D

var wide := true
var washes := {}
var route_pts: Array = []
var route_mi: MeshInstance3D
var route2_mi: MeshInstance3D
var route2_pts: Array = []
var tokens := {}
var f_ref: Node


func g(lon: float, lat: float, y := 0.0) -> Vector3:
	if wide:
		# fitted to the Flow relief texture (world_relief.jpg) from coastline landmarks: px = 43.7*lon - 761, py = 2147 - 43.7*lat
		return px(43.7 * lon - 761.0, 2147.0 - 43.7 * lat, y)
	# Punjab close-up: (lon, lat) here are fractions (u, v) across punjab_relief.jpg, a detailed redraw of the Punjab
	# section of the world map (u 0..1 left to right, v 0..1 top to bottom)
	return Vector3((lon - 0.5) * MAP_W, y, (lat - 0.5) * MAP_H)


const MAP_W := 176.0
const MAP_H := 98.27


## A point on the world relief texture, in its own pixels (2576 x 1438 reference frame), to world space.
func px(x: float, y: float, h := 0.0) -> Vector3:
	return Vector3((x / 2576.0 - 0.5) * MAP_W, h, (y / 1438.0 - 0.5) * MAP_H)


func _dots_mesh(pts: Array, upto: float, col: Color) -> ArrayMesh:
	# a dotted route: round dots every 1.1 units, drawn up to a fraction of the length
	var m := MB.new()
	m.jit = 0.0
	var total := 0.0
	for i in pts.size() - 1:
		total += (pts[i + 1] - pts[i]).length()
	var n := int(total * upto / 1.1)
	for k in n + 1:
		var c := _point_at(pts, minf(k * 1.1 / total, upto))
		m.cyl(c, c + Vector3(0, 0.12, 0), 0.34, 0.34, 8, col, false, true)
	if n < 0:
		m.cyl(Vector3.ZERO, Vector3(0, 0.01, 0), 0.01, 0.01, 3, col)
	return m.commit()


func _pts(a: Array, y := 0.0) -> Array:
	var out: Array = []
	for q in a:
		out.append(g(q[0], q[1], y))
	return out


func _poly(f: Node, a: Array, col: Color, y: float, alpha := 1.0) -> Dictionary:
	var p2 := PackedVector2Array()
	var p3 := _pts(a, y)
	for v in p3:
		p2.append(Vector2(v.x, v.z))
	var idx := Geometry2D.triangulate_polygon(p2)
	var m := MB.new()
	m.jit = 0.03
	for i in range(0, idx.size(), 3):
		m.tri(p3[idx[i]], p3[idx[i + 1]], p3[idx[i + 2]], Color(col.r, col.g, col.b))
	var mi: MeshInstance3D = f.mi(f.world, m.commit())
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(1, 1, 1, alpha)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return {"mi": mi, "mat": mat}


func _ribbon_mesh(pts: Array, w: float, col: Color, upto := 1.0) -> ArrayMesh:
	# a flat band along a polyline, drawn up to a fraction of its length (for a line that grows)
	var m := MB.new()
	m.jit = 0.0
	var total := 0.0
	for i in pts.size() - 1:
		total += (pts[i + 1] - pts[i]).length()
	var remain := total * upto
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var seg := (b - a).length()
		if remain <= 0.0:
			break
		if seg > remain:
			b = a + (b - a) * (remain / seg)
		remain -= seg
		var d := (b - a).normalized()
		var n := Vector3(-d.z, 0, d.x) * w * 0.5
		m.quad(a - n, a + n, b + n, b - n, col)
		m.tri(a - n, a + n, a - d * w * 0.5, col)
		m.tri(b - n, b + n, b + d * w * 0.5, col)
	return m.commit()


func _point_at(pts: Array, u: float) -> Vector3:
	var total := 0.0
	for i in pts.size() - 1:
		total += (pts[i + 1] - pts[i]).length()
	var remain := total * clampf(u, 0.0, 1.0)
	for i in pts.size() - 1:
		var seg: float = (pts[i + 1] - pts[i]).length()
		if seg >= remain:
			return pts[i] + (pts[i + 1] - pts[i]) * (remain / maxf(seg, 0.001))
		remain -= seg
	return pts[pts.size() - 1]


func _river(f: Node, a: Array, w: float) -> void:
	var mi: MeshInstance3D = f.mi(f.world, _ribbon_mesh(_pts(a, 0.06), w, RIVER))
	mi.material_override = flat_mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _mountains(f: Node, boxes: Array, size: float, seed: int) -> void:
	var m := MB.new()
	m._h = seed
	m.jit = 0.05
	for bx in boxes:
		var n: int = bx[4]
		for i in n:
			var lon: float = lerpf(bx[0], bx[1], m.rnd())
			var lat: float = lerpf(bx[2], bx[3], m.rnd())
			var c := g(lon, lat)
			var h := size * (0.7 + m.rnd() * 0.8)
			var r := h * (0.55 + m.rnd() * 0.25)
			m.cone(c, c + Vector3(0, h, 0), r, 6, Color(0.42, 0.27, 0.15))
			m.cone(c + Vector3(0, h * 0.62, 0), c + Vector3(0, h * 1.01, 0), r * 0.4, 6, Color(0.96, 0.96, 0.94))
	f.mi(f.world, m.commit())


func _city(f: Node, lon: float, lat: float, kind := 0, size := 1.0) -> void:
	var m := MB.new()
	m._h = 900 + kind
	var st := Color(0.86, 0.7, 0.46)
	if kind == 1:      # Babylon: a stepped tower with a blue gate
		for i in 4:
			m.box(Vector3(0, 0.5 + i * 1.0, 0), Vector3(4.2 - i * 0.9, 1.0, 4.2 - i * 0.9), st.darkened(0.04 * i))
		m.box(Vector3(0, 0.9, 2.6), Vector3(1.6, 1.8, 0.6), Color(0.12, 0.3, 0.75))
		m.box(Vector3(0, 0.25, 0), Vector3(7.0, 0.5, 7.0), st.darkened(0.15))
	else:
		m.box(Vector3(0, 0.3, 0), Vector3(2.6, 0.6, 2.6), st.darkened(0.1))
		m.box(Vector3(-0.5, 0.9, -0.3), Vector3(0.9, 1.2, 0.9), st)
		m.box(Vector3(0.6, 0.75, 0.4), Vector3(0.8, 0.9, 0.8), st.lightened(0.05))
		m.cone(Vector3(-0.5, 1.5, -0.3), Vector3(-0.5, 2.2, -0.3), 0.65, 4, Color(0.7, 0.28, 0.14))
	f.mi(f.world, m.commit(), g(lon, lat), 0.0, size)


func _block(col: Color, cav := false) -> ArrayMesh:
	var m := MB.new()
	m._h = 950
	m.jit = 0.04
	m.box(Vector3(0, 0.12, 0), Vector3(4.6, 0.24, 2.6), col.darkened(0.25))
	for i in 15:
		var x := -1.8 + (i % 5) * 0.9
		var z := -0.8 + (i / 5) * 0.8
		m.box(Vector3(x, 0.62, z), Vector3(0.36, 0.76, 0.3), col)
		m.ico(Vector3(x, 1.14, z), 0.17, Color(0.85, 0.68, 0.5) if not cav else col.lightened(0.3))
	return m.commit()


func _token(f: Node, key: String, mesh: Mesh, pos: Vector3, size := 1.0) -> Node3D:
	var n := Node3D.new()
	n.position = pos
	f.world.add_child(n)
	f.mi(n, mesh, Vector3.ZERO, 0.0, size)
	tokens[key] = n
	return n


func build(f: Node) -> void:
	f_ref = f
	wide = String(f.info["set"]) == "map1"
	f.look("map")
	f.env.tonemap_exposure = 0.98
	f.env.adjustment_saturation = 1.25
	f.env.adjustment_contrast = 1.2
	flat_mat = StandardMaterial3D.new()
	flat_mat.vertex_color_use_as_albedo = true
	flat_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	flat_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	f.sun.directional_shadow_max_distance = 300.0
	# table and paper
	var tbl := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(900, 700)
	tbl.mesh = pl
	var tm := StandardMaterial3D.new()
	tm.albedo_color = Color(0.2, 0.14, 0.09)
	tm.roughness = 1.0
	tbl.material_override = tm
	tbl.position.y = -0.4
	f.world.add_child(tbl)
	var paper := MeshInstance3D.new()
	var pp := PlaneMesh.new()
	pp.size = Vector2(176.0, 99.0)
	paper.mesh = pp
	var pm := StandardMaterial3D.new()
	if wide:
		pp.size = Vector2(MAP_W, MAP_H)
		pm.albedo_texture = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path("res://textures/world_relief.jpg")))
		pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	else:
		pp.size = Vector2(MAP_W, MAP_H)
		pm.albedo_texture = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path("res://textures/punjab_relief.jpg")))
		pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pm.roughness = 1.0
	paper.material_override = pm
	f.world.add_child(paper)
	if wide:
		_build_wide(f)
	else:
		_build_punjab(f)


func _build_wide(f: Node) -> void:
	# The geography is the Flow relief texture (real coastlines, rivers, mountains). On top: city markers and the route.
	# Route points are read off the texture in its own pixels, through the real places of the campaign.
	_city_at(f, px(280, 445), 0, 0.9)       # Pella
	_city_at(f, px(560, 800), 0, 0.8)       # Memphis
	_city_at(f, px(1180, 715), 1, 0.6)      # Babylon
	_city_at(f, px(1551, 840), 0, 0.8)      # Persepolis
	_city_at(f, px(2420, 674), 0, 0.9)      # Taxila
	var out := [px(280, 445), px(430, 460), px(620, 470), px(800, 590), px(770, 680), px(720, 760), px(560, 800),
		px(720, 760), px(770, 680), px(830, 600), px(1000, 560), px(1180, 715), px(1290, 720), px(1551, 840),
		px(1358, 626), px(1490, 591), px(1800, 560), px(2120, 520), px(2200, 600), px(2263, 639), px(2420, 674), px(2455, 709)]
	var back := [px(2455, 709), px(2400, 780), px(2330, 880), px(2250, 990), px(2200, 1075), px(2050, 1050), px(1861, 1030),
		px(1730, 906), px(1551, 840), px(1290, 720), px(1180, 715)]
	route_pts = []
	for q in (out if f.beat == "S05" else back):
		route_pts.append((q as Vector3) + Vector3(0, 0.1, 0))
	route_mi = f.mi(f.world, _dots_mesh(route_pts, 0.0, BLUE))
	route_mi.material_override = flat_mat
	if f.beat == "S36" or f.beat == "S37":
		var faded: Array = []
		for q in out:
			faded.append((q as Vector3) + Vector3(0, 0.08, 0))
		var fm: MeshInstance3D = f.mi(f.world, _dots_mesh(faded, 1.0, BLUE.lerp(Color(0.85, 0.85, 0.85), 0.5)))
		fm.material_override = flat_mat
	var tk := MB.new()
	tk.cyl(Vector3.ZERO, Vector3(0, 0.5, 0), 0.9, 0.9, 10, BLUE.darkened(0.2), true, true)
	tk.box(Vector3(0, 1.3, 0), Vector3(0.6, 1.4, 0.5), BLUE)
	tk.ico(Vector3(0, 2.3, 0), 0.34, Kit.SKIN_M)
	tk.ico(Vector3(0, 2.5, 0), 0.37, Kit.BRONZE, Vector3(1, 0.8, 1))
	_token(f, "alex", tk.commit(), route_pts[0], 1.1)
	if f.beat == "S37":      # the whole campaign drawn: out (faded) and back (full), Alexander at Babylon
		route_mi.mesh = _dots_mesh(route_pts, 1.0, BLUE)
		(tokens["alex"] as Node3D).position = route_pts[route_pts.size() - 1]


func _city_at(f: Node, p: Vector3, kind := 0, size := 1.0) -> void:
	var m := MB.new()
	m._h = 900 + kind
	var st := Color(0.86, 0.7, 0.46)
	if kind == 1:
		for i in 4:
			m.box(Vector3(0, 0.5 + i * 1.0, 0), Vector3(4.2 - i * 0.9, 1.0, 4.2 - i * 0.9), st.darkened(0.04 * i))
		m.box(Vector3(0, 0.9, 2.6), Vector3(1.6, 1.8, 0.6), Color(0.12, 0.3, 0.75))
		m.box(Vector3(0, 0.25, 0), Vector3(7.0, 0.5, 7.0), st.darkened(0.15))
	else:
		m.box(Vector3(0, 0.3, 0), Vector3(2.6, 0.6, 2.6), st.darkened(0.1))
		m.box(Vector3(-0.5, 0.9, -0.3), Vector3(0.9, 1.2, 0.9), st)
		m.box(Vector3(0.6, 0.75, 0.4), Vector3(0.8, 0.9, 0.8), st.lightened(0.05))
		m.cone(Vector3(-0.5, 1.5, -0.3), Vector3(-0.5, 2.2, -0.3), 0.65, 4, Color(0.7, 0.28, 0.14))
	f.mi(f.world, m.commit(), p, 0.0, size)


func _wash(f: Node, tex: String, y: float) -> Dictionary:
	var mi := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(MAP_W, MAP_H)
	mi.mesh = pl
	mi.position.y = y
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path("res://textures/%s.png" % tex)))
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(1, 1, 1, 0.0)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	f.world.add_child(mi)
	return {"mi": mi, "mat": mat}


func _build_punjab(f: Node) -> void:
	# Rivers, hills and plains are in the texture. Read off it: Indus at u 0.18; the Jhelum (Hydaspes) comes down from
	# (0.45, 0.12) to join at (0.28, 0.6); the Chenab from (0.57, 0.2) to (0.22, 0.9); the Beas at the right (u 0.8).
	_city(f, 0.22, 0.2, 0, 1.4)                   # Taxila
	# territory washes: painted to the river lines of the texture (tools: wash_*.png), faded in and out by alpha
	washes["purple"] = _wash(f, "wash_purple", 0.055)
	washes["gold2"] = _wash(f, "wash_gold2", 0.05)
	washes["blue"] = _wash(f, "wash_blue", 0.04)
	washes["gold"] = _wash(f, "wash_gold", 0.045)
	# Porus on his elephant, standing in his land
	var holder := Node3D.new()
	holder.position = g(0.31, 0.32)
	holder.rotation.y = deg_to_rad(155.0)
	f.world.add_child(holder)
	var e := Beasts.elephant(holder, 3, 3, 3.0)
	f.mi(e["neck"], Troops.figure("mahout", 0))
	var fig: Node3D = f.hero(e["seat"], "Porus", Vector3(0, -0.9 * f.KING + 0.06, 0.05), 0.0, f.KING)
	f.astride(fig)
	tokens["porus"] = holder
	tokens["porus_e"] = e
	_token(f, "blueblock", _block(BLUE), g(0.211, 0.39), 1.5)
	_token(f, "goldblock", _block(GOLD), g(0.3, 0.4), 1.5)
	var east := [[0.3, 0.42], [0.45, 0.5], [0.62, 0.55], [0.79, 0.57]]
	route_pts = _pts(east, 0.16)
	route_mi = f.mi(f.world, _dots_mesh(route_pts, 0.0, BLUE))
	route_mi.material_override = flat_mat
	route2_pts = _pts([[0.79, 0.57], [0.6, 0.52], [0.45, 0.45], [0.3, 0.38], [0.22, 0.22]], 0.2)
	route2_mi = f.mi(f.world, _dots_mesh(route2_pts, 0.0, BLUE.lightened(0.25)))
	route2_mi.material_override = flat_mat
	for k in ["blueblock", "goldblock"]:
		(tokens[k] as Node3D).visible = false
	if f.beat == "S39" or f.beat == "S40":
		(washes["gold"]["mat"] as StandardMaterial3D).albedo_color.a = 0.52
		(washes["blue"]["mat"] as StandardMaterial3D).albedo_color.a = 0.42
	if f.beat == "S32":
		(washes["gold"]["mat"] as StandardMaterial3D).albedo_color.a = 0.52
		(washes["blue"]["mat"] as StandardMaterial3D).albedo_color.a = 0.42
		(tokens["porus"] as Node3D).visible = false
	if f.beat == "S40":
		(washes["gold2"]["mat"] as StandardMaterial3D).albedo_color.a = 0.52


func _top(c: Vector3, h: float, fov := 45.0, t := 0.0) -> Array:
	return [t, c + Vector3(0, h, h * 0.42), c, fov]


func keys(f: Node) -> Array:
	var d: float = f.dur()
	match f.beat:
		"S05":
			return [_top(px(610, 540), 44.0, 45.0, 0.0), _top(px(820, 620), 58.0, 45.0, 5.0), _top(px(1400, 700), 70.0, 45.0, 11.5), _top(px(2240, 700), 38.0, 45.0, d)]
		"S36":     # starts on the Hydaspes inside the map's edge, follows the dotted route home west
			return [_top(px(2130, 830), 30.0, 45.0, 0.0), _top(g(62, 27), 46.0, 45.0, 6.5), _top(g(50, 31), 50.0, 45.0, 13.0), _top(g(44.4, 32.4), 30.0, 45.0, d)]
		"S07":     # top-down push from the whole Punjab into the land between the Jhelum and the Chenab, drifting east
			return [_top(g(0.5, 0.5), 92.0, 45.0, 0.0), _top(g(0.4, 0.4), 64.0, 45.0, 6.0), _top(g(0.31, 0.34), 34.0, 45.0, d)]
		"S08":
			var pp: Vector3 = (tokens["porus"] as Node3D).position
			return [_top(g(0.31, 0.34), 34.0, 45.0, 0.0), [5.0, pp + Vector3(-6.0, 28.0, 13.0), pp + Vector3(0, 5.0, 1.0), 38.0], [10.5, pp + Vector3(-9.0, 32.0, 15.0), pp + Vector3(0, 4.0, 2.0), 38.0], _top(g(0.36, 0.48), 78.0, 45.0, d)]
		"S32":
			return [_top(g(0.32, 0.44), 58.0, 45.0, 0.0), _top(g(0.55, 0.52), 60.0, 45.0, 9.0), _top(g(0.76, 0.56), 44.0, 45.0, d)]
		"S39":
			return [_top(g(0.45, 0.45), 86.0, 45.0, 0.0), _top(g(0.52, 0.45), 76.0, 45.0, d)]
		"S40":
			return [_top(g(0.52, 0.45), 76.0, 45.0, 0.0), _top(g(0.47, 0.47), 98.0, 45.0, d)]
	return [_top(Vector3.ZERO, 100.0), _top(Vector3.ZERO, 100.0, 45.0, 100.0)]


func _a(key: String, a: float) -> void:
	(washes[key]["mat"] as StandardMaterial3D).albedo_color.a = a


func _pop(n: Node3D, t: float, t0: float, dur := 0.6) -> void:
	var u := clampf((t - t0) / dur, 0.0, 1.0)
	var c1 := 1.70158
	var s := 0.0 if u <= 0.0 else 1.0 + (c1 + 1.0) * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)
	n.scale = Vector3.ONE * s
	n.visible = u > 0.0


func update(f: Node, t: float) -> void:
	var d: float = f.dur()
	match f.beat:
		"S05":
			var t0: float = f.t_word("eight years") - 0.4
			var u := smoothstep(t0, d - 1.0, t)
			route_mi.mesh = _dots_mesh(route_pts, u, BLUE)
			(tokens["alex"] as Node3D).position = _point_at(route_pts, u)
		"S36":
			var t1: float = f.t_word("nearly killed") - 1.0
			var u2 := smoothstep(t1, d - 2.0, t)
			route_mi.mesh = _dots_mesh(route_pts, u2, BLUE)
			(tokens["alex"] as Node3D).position = _point_at(route_pts, u2)
		"S07":
			var tp: float = f.t_word("Meet Porus")
			_pop(tokens["porus"], t, tp, 0.7)
			_a("gold", 0.52 * smoothstep(tp + 0.8, tp + 2.6, t))
			Beasts.idle(tokens["porus_e"], t)
		"S08":
			_a("gold", 0.52)
			_a("blue", 0.42 * smoothstep(f.t_word("blue") - 1.4, f.t_word("blue") + 0.4, t))
			Beasts.idle(tokens["porus_e"], t + 19.0)
		"S32":
			var u3 := smoothstep(1.0, f.t_word("the Hyphasis") + 0.5, t)
			route_mi.mesh = _dots_mesh(route_pts, u3, BLUE)
			var p := _point_at(route_pts, u3)
			for k in ["blueblock", "goldblock"]:
				var n: Node3D = tokens[k]
				n.visible = true
				n.scale = Vector3.ONE
				n.position = p + (Vector3(-2.6, 0.2, -1.6) if k == "blueblock" else Vector3(2.4, 0.2, 2.2))
				n.rotation.y = deg_to_rad(-38.0)
		"S39":
			var tg: float = f.t_word("kept his crown")
			_a("gold2", 0.52 * smoothstep(tg, tg + 3.0, t))
			var tw: float = f.t_word("The man who won")
			var u4 := smoothstep(tw, tw + 3.0, t)
			route_mi.mesh = _dots_mesh(route_pts, u4, BLUE)
			var tb: float = f.t_word("turned him around") - 0.8
			route2_mi.mesh = _dots_mesh(route2_pts, smoothstep(tb, tb + 2.2, t), BLUE.lightened(0.25))
			Beasts.idle(tokens["porus_e"], t)
		"S40":
			var tm: float = f.t_word("murders")
			var fd := 1.0 - smoothstep(tm, tm + 2.5, t)
			_a("gold2", 0.52 * fd)
			_a("gold", 0.52 * fd)
			(tokens["porus"] as Node3D).scale = Vector3.ONE * maxf(fd, 0.001)
			var tc: float = f.t_word("Chandragupta")
			var k2 := smoothstep(tc - 0.5, tc + 3.0, t)
			_a("purple", 0.5 * k2)
			_a("blue", 0.42 * (1.0 - k2))
