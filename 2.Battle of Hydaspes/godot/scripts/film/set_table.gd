extends RefCounted
## Set J: the map table (S37). The wide map lies on a wooden table by candle-light with two closed old books beside it
## (blank covers: the legends written centuries later). Wraps the map set.

var map: RefCounted
var cover: Node3D
var lights: Array = []


func build(f: Node) -> void:
	f.info["set"] = "map1"
	map = (load("res://scripts/film/set_map.gd") as GDScript).new()
	map.call("build", f)
	f.look("candle")
	f.env.tonemap_exposure = 1.25
	f.env.ambient_light_energy = 0.42
	var m := MB.new()
	m._h = 370
	m.jit = 0.04
	var wood := Color(0.3, 0.18, 0.09)
	m.box(Vector3(0, -1.6, 0), Vector3(330.0, 2.2, 220.0), wood)
	for i in 11:
		m.box(Vector3(-150.0 + i * 30.0, -0.47, 0), Vector3(0.4, 0.08, 220.0), wood.darkened(0.35))
	# a wooden frame round the map (K24)
	var fr := Color(0.5, 0.33, 0.17)
	for sz in [[Vector3(0, -0.1, -50.5), Vector3(182.0, 1.4, 3.0)], [Vector3(0, -0.1, 50.5), Vector3(182.0, 1.4, 3.0)], [Vector3(-89.5, -0.1, 0), Vector3(3.0, 1.4, 104.0)], [Vector3(89.5, -0.1, 0), Vector3(3.0, 1.4, 104.0)]]:
		m.box(sz[0], sz[1], fr)
	m.box(Vector3(0, -0.6, 0), Vector3(182.0, 0.6, 104.0), fr.darkened(0.2))
	# two old leather books side by side beside the map, blank covers
	var rb := Basis(Vector3.UP, 0.12)
	# red book: leather back board and spine, cream page block on top (shows when the cover lifts)
	m.box(Vector3(108.0, -0.2, 28.0), Vector3(30.0, 0.5, 40.0), Color(0.42, 0.13, 0.09), Transform3D(rb, Vector3.ZERO))
	m.box(Vector3(108.0, 1.4, 28.0) + rb * Vector3(-14.8, 0, 0), Vector3(0.6, 3.6, 40.0), Color(0.42, 0.13, 0.09), Transform3D(rb, Vector3.ZERO))
	m.box(Vector3(108.0, 1.5, 28.0), Vector3(28.6, 2.8, 38.8), Color(0.9, 0.83, 0.66), Transform3D(rb, Vector3.ZERO))
	# blue book, closed: leather all round, a thin edge of pages on the side
	var bb := Basis(Vector3.UP, -0.08)
	m.box(Vector3(142.0, 1.0, 22.0), Vector3(28.0, 2.6, 38.0), Color(0.16, 0.28, 0.62), Transform3D(bb, Vector3.ZERO))
	m.box(Vector3(142.0, 1.0, 22.0) + bb * Vector3(0.6, 0, 0), Vector3(27.2, 1.8, 38.4), Color(0.9, 0.83, 0.66), Transform3D(bb, Vector3.ZERO))
	f.mi(f.world, m.commit())
	# the red book's front cover, hinged at the spine, lifts open on "legends" (blank pages, no writing)
	cover = Node3D.new()
	cover.position = Vector3(108.0, 3.15, 28.0) + rb * Vector3(-15.0, 0, 0)
	cover.rotation.y = 0.12
	f.world.add_child(cover)
	var cv := MB.new()
	cv._h = 371
	cv.box(Vector3(15.0, 0.0, 0.0), Vector3(30.0, 0.45, 40.0), Color(0.42, 0.13, 0.09))
	f.mi(cover, cv.commit())
	# three candles in brass holders, clustered past the map's top-right corner
	for c in [[Vector3(104.0, 0, -40.0), 20.0], [Vector3(122.0, 0, -30.0), 26.0], [Vector3(138.0, 0, -14.0), 18.0]]:
		var cp: Vector3 = c[0]
		var hgt: float = c[1]
		var cm := MB.new()
		var brass := Color(0.78, 0.58, 0.24)
		cm.cyl(Vector3(0, -0.4, 0), Vector3(0, 0.6, 0), 5.0, 4.4, 12, brass)
		cm.cyl(Vector3(0, 0.6, 0), Vector3(0, 6.0, 0), 1.0, 0.8, 8, brass)
		cm.cyl(Vector3(0, 6.0, 0), Vector3(0, 7.0, 0), 2.6, 2.6, 10, brass)
		cm.cyl(Vector3(0, 7.0, 0), Vector3(0, 7.0 + hgt, 0), 1.5, 1.45, 8, Color(0.95, 0.9, 0.78))
		f.mi(f.world, cm.commit(), cp)
		var fl: MeshInstance3D = f.mi(f.world, Troops.flame(), cp + Vector3(0, 7.0 + hgt, 0), 0.0, 7.0)
		fl.material_override = f.flame_mat()
		f.flames.append({"mi": fl, "ph": cp.x, "s": 7.0})
		var ol := OmniLight3D.new()
		ol.position = cp + Vector3(0, 10.0 + hgt, 0)
		ol.light_color = Color(1.0, 0.68, 0.34)
		ol.light_energy = 45.0
		ol.omni_range = 300.0
		ol.shadow_enabled = true
		f.world.add_child(ol)
		lights.append({"l": ol, "ph": cp.x * 0.37})


func keys(f: Node) -> Array:
	# close over the drawn campaign, pull back to the whole table, then in toward the books
	var d: float = f.dur()
	var tl: float = f.t_word("legends") - 2.0
	return [
		[0.0, Vector3(52.0, 24.0, 26.0), Vector3(58.0, 0.0, 2.0), 42.0],
		[maxf(tl, 6.0), Vector3(10.0, 82.0, 120.0), Vector3(14.0, 0.0, 6.0), 45.0],
		[d, Vector3(60.0, 46.0, 120.0), Vector3(112.0, 6.0, 4.0), 40.0],
	]


func update(f: Node, t: float) -> void:
	var tl: float = f.t_word("legends")
	cover.rotation.z = 2.7 * smoothstep(tl - 0.5, tl + 1.8, t)
	for li in lights:
		var ol: OmniLight3D = li["l"]
		var ph: float = li["ph"]
		ol.light_energy = 45.0 * (1.0 + 0.08 * sin(t * 11.0 + ph) + 0.05 * sin(t * 17.3 + ph * 2.0))
