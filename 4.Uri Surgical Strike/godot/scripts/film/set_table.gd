extends RefCounted
## Set I: the planning table (S13, S15), matched to the approved Flow still K09: the Kashmir map lying on a dark
## wooden table in a dim operations room, a brass desk lamp pooling warm light, two pencils and a ruler, no papers with
## writing. S13: flashes along the line on "shelling", a larger glow on "air strike". S15: red markers stand up on the
## green (Pakistani) side just across the line on "launch pads". Wraps set_map.gd (the same map texture and helpers).

var map: RefCounted
var markers: Array = []
var glow: OmniLight3D
var t_air := 99.0


func build(f: Node) -> void:
	map = (load("res://scripts/film/set_map.gd") as GDScript).new()
	map.call("build", f)
	f.look("candle")
	f.env.ambient_light_energy = 0.32
	f.env.tonemap_exposure = 1.2
	var m := MB.new()
	m._h = 909
	m.jit = 0.04
	var wood := Color(0.22, 0.13, 0.07)
	m.box(Vector3(0, -1.6, 0), Vector3(320.0, 2.0, 220.0), wood)
	for i in 10:
		m.box(Vector3(-144.0 + i * 32.0, -0.57, 0), Vector3(0.4, 0.06, 220.0), wood.darkened(0.35))
	# pencils and a ruler beside the map (K09)
	m.cyl(Vector3(96.0, 0.6, 20.0), Vector3(122.0, 0.6, 40.0), 0.55, 0.55, 6, Color(0.75, 0.55, 0.2))
	m.cone(Vector3(122.0, 0.6, 40.0), Vector3(124.5, 0.6, 42.0), 0.55, 6, Color(0.85, 0.75, 0.6))
	m.cyl(Vector3(100.0, 0.6, 14.0), Vector3(126.0, 0.6, 30.0), 0.55, 0.55, 6, Color(0.2, 0.25, 0.45))
	m.box(Vector3(112.0, 0.35, -6.0), Vector3(8.0, 0.5, 46.0), Color(0.62, 0.5, 0.32), Transform3D(Basis(Vector3.UP, -0.45), Vector3.ZERO))
	f.mi(f.world, m.commit())
	# the brass desk lamp at the top right, its shade pooling warm light on the map
	var lm := MB.new()
	var brass := Color(0.78, 0.58, 0.24)
	var lp := Vector3(105.0, 0, -52.0)
	lm.cyl(lp, lp + Vector3(0, 1.5, 0), 9.0, 8.0, 14, brass)
	lm.cyl(lp + Vector3(0, 1.5, 0), lp + Vector3(-4.0, 34.0, 4.0), 0.9, 0.9, 8, brass)
	lm.cyl(lp + Vector3(-4.0, 34.0, 4.0), lp + Vector3(-22.0, 40.0, 16.0), 0.9, 0.9, 8, brass)
	lm.cyl(lp + Vector3(-22.0, 40.0, 16.0), lp + Vector3(-28.0, 31.0, 21.0), 11.0, 4.0, 14, brass.darkened(0.15), true, true)
	f.mi(f.world, lm.commit())
	var bulb := OmniLight3D.new()
	bulb.position = lp + Vector3(-28.0, 28.0, 21.0)
	bulb.light_color = Color(1.0, 0.78, 0.5)
	bulb.light_energy = 40.0
	bulb.omni_range = 230.0
	bulb.shadow_enabled = true
	f.world.add_child(bulb)
	var LOC: Array = map.LOC
	match f.beat:
		"S13":
			var ts: float = f.t_word("Shelling")
			for i in range(0, LOC.size(), 2):
				map.call("_mark", f, (LOC[i] as Vector2) + Vector2(-14, 0), Color(1.0, 0.7, 0.3), ts + i * 0.15)
			t_air = f.t_word("air strike")
			glow = OmniLight3D.new()
			glow.position = map.call("px", Vector2(640, 330), 6.0)
			glow.light_color = Color(1.0, 0.55, 0.25)
			glow.omni_range = 60.0
			glow.light_energy = 0.0
			f.world.add_child(glow)
			map.call("_ring", f, Vector2(640, 330), Color(1.0, 0.5, 0.2), t_air, 40.0)
		"S15":
			var tl: float = f.t_word("launch pads")
			for i in 6:
				var q: Vector2 = (LOC[2 + i * 2] as Vector2) + Vector2(-34, 0)
				var n := Node3D.new()
				n.position = map.call("px", q)
				f.world.add_child(n)
				var mk := MB.new()
				mk.cyl(Vector3.ZERO, Vector3(0, 1.6, 0), 1.0, 1.0, 10, Color(0.8, 0.1, 0.08))
				mk.cyl(Vector3(0, 1.6, 0), Vector3(0, 2.0, 0), 0.6, 0.6, 10, Color(0.6, 0.06, 0.05))
				f.mi(n, mk.commit())
				n.scale = Vector3.ZERO
				markers.append({"n": n, "t": tl + i * 0.25})


func keys(f: Node) -> Array:
	var d: float = f.dur()
	match f.beat:
		"S13":
			# high angle over the table, slow orbit (K09)
			return [[0.0, Vector3(-28.0, 110.0, 120.0), Vector3(0, 0, 4.0), 44.0], [d * 0.5, Vector3(0.0, 105.0, 128.0), Vector3(2.0, 0, 4.0), 44.0],
				[d, Vector3(28.0, 100.0, 118.0), Vector3(4.0, 0, 2.0), 44.0]]
		"S15":
			# push in on the markers just across the line
			var c: Vector3 = map.call("px", Vector2(700, 400))
			# push in on the markers, ending close over one launch pad (S16 opens on the ground at that pad, at dusk)
			return [[0.0, Vector3(10.0, 112.0, 118.0), Vector3(2.0, 0, 2.0), 44.0], [d - 3.0, c + Vector3(-6.0, 48.0, 44.0), c, 42.0],
				[d, c + Vector3(-2.0, 12.0, 10.0), c, 40.0]]
	return [[0.0, Vector3(0, 110, 120), Vector3.ZERO, 44.0], [d, Vector3(0, 110, 120), Vector3.ZERO, 44.0]]


func update(f: Node, t: float) -> void:
	map.call("update", f, t)
	if glow:
		glow.light_energy = 30.0 * smoothstep(t_air - 0.2, t_air + 0.6, t) * (1.0 - smoothstep(t_air + 2.0, t_air + 4.0, t))
	for mk in markers:
		var k := smoothstep(float(mk["t"]), float(mk["t"]) + 0.4, t)
		(mk["n"] as Node3D).scale = Vector3.ONE * k * (1.0 + 0.3 * (1.0 - k))
