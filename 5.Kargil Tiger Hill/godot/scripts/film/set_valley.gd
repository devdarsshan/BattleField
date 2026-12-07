extends "res://scripts/film/set_tiger.gd"
## Set C: the Drass valley and the Srinagar-Leh road below Tiger Hill (the same world as set A, seen from the valley).
## Beats S07 (the highway by day, a convoy rolling east to Ladakh; K03), S13 (from the valley floor up the long slope
## to the bunkers on the skyline, men starting the climb), S25 (dusk: Mirage jets over, then the guns open fire from the
## valley and the peak lights up with bursts; K13). No trees on the slopes; guns and trucks plain olive, no markings.

const AIR := preload("res://scripts/film/air.gd")

var guns: Array = []          # {"root", "barrel", "muzzle", "shots": [t...]}
var jets: Array = []
var climbers_up: Array = []
var _tj := 0.0


func _dusk(f: Node) -> void:
	# K13: violet-blue sky with a last orange band in the west, the peak catching the last light
	f.look("dusk")
	f._sky(Color(0.1, 0.12, 0.36), Color(0.98, 0.56, 0.32), Color(0.16, 0.14, 0.22))
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	f.env.ambient_light_color = Color(0.44, 0.42, 0.6)
	f.env.ambient_light_energy = 0.75
	f.env.fog_density = 0.00016
	f.env.fog_light_color = Color(0.6, 0.45, 0.55)
	f.sun.light_color = Color(1.0, 0.6, 0.36)
	f.sun.light_energy = 1.3
	f.sun.basis = Basis.looking_at(Vector3(0.9, -0.16, 0.35).normalized(), Vector3.UP)
	f.sm.sun_angle_max = 0.6
	f.sun.directional_shadow_max_distance = 1400.0


## The southern spur below the summit: x of its crest at z.
func spur_x(z: float) -> float:
	return -60.0 - 0.1 * z


func _spur_posts(f: Node) -> void:
	for z in [-240.0, -310.0, -380.0]:
		var p := gp(spur_x(z), z, -0.25)
		f.mi(f.world, Mtn.sangar(), p, PI, 1.35)
		for k in 2:
			var d := Soldiers.make(f.world, "nli", p + Vector3(-2.5 + k * 5.0, 0.2, -4.5), PI, k)
			Soldiers.look_up(d, -0.3)


func _guns(f: Node) -> void:
	var carriage := AIR.gun_carriage()
	var barrel := AIR.barrel_mesh()
	for i in 6:
		var x := -300.0 + i * 42.0
		var z := road_z(x) + 30.0 + 6.0 * sin(i * 1.7)
		var root := Node3D.new()
		root.position = gp(x, z, 0.0)
		root.rotation.y = PI + 0.05 * sin(i * 2.3)
		root.scale = Vector3.ONE * 1.3
		f.world.add_child(root)
		f.mi(root, carriage)
		var b := Node3D.new()
		b.position = Vector3(0, 1.25, -0.4)
		b.rotation.x = deg_to_rad(36.0 + 3.0 * sin(i))
		root.add_child(b)
		f.mi(b, barrel)
		var muzzle := root.position + root.basis * (b.position + b.basis * Vector3(0, 0, -5.4))
		# crew of three beside each gun
		for k in 3:
			var c := Soldiers.make(f.world, "inf99", root.position + Vector3(-2.2 + k * 2.2, 0.0, -3.0 - (k % 2) * 1.2), PI + 0.4 * (k - 1), k + i)
			if k == 1:
				Soldiers.crouch(c, 0.5, 0.2)
		guns.append({"root": root, "barrel": b, "muzzle": muzzle, "shots": []})
	# two rocket-launcher trucks further west
	for k in 2:
		var x2 := -400.0 - k * 26.0
		var tr: MeshInstance3D = f.mi(f.world, AIR.rocket_truck(), gp(x2, road_z(x2) + 26.0, 0.0), PI + 0.1, 1.25)
		tr.set_meta("launch", tr.position + Vector3(0, 3.6, 3.0))
		guns.append({"truck": tr})


func _fire_plan(f: Node) -> void:
	var t0: float = f.t_word("quarter past five") - 0.4
	var d: float = f.dur()
	var rng := RandomNumberGenerator.new()
	rng.seed = 25
	for g in guns:
		if g.has("truck"):
			# a ripple of rockets toward the peak
			var lp: Vector3 = (g["truck"] as Node3D).get_meta("launch")
			var tr0: float = f.t_word("twenty-two batteries") + rng.randf_range(0.0, 0.6)
			for k in 10:
				var tgt := gp(rng.randf_range(-90.0, 90.0), rng.randf_range(-90.0, 90.0), 3.0)
				var ts := tr0 + k * 0.22
				fx.streak(f, lp, tgt, ts, 2.6, Color(1.0, 0.75, 0.4), 0.6, 9.0)
				fx.flash(f, tgt, ts + 2.6, 300.0, 9.0, Color(1.0, 0.6, 0.3), 220.0, 0.35)
			continue
		var t := t0 + rng.randf_range(0.0, 1.2)
		while t < d - 0.3:
			(g["shots"] as Array).append(t)
			var mz: Vector3 = g["muzzle"]
			fx.flash(f, mz, t, 60.0, 1.8, Color(1.0, 0.78, 0.45), 45.0, 0.12)
			fx.smoke(f, mz + Vector3(0, 1.0, 0), t + 0.05, 3.2, 6.0, Color(0.42, 0.4, 0.42), 0.26, Vector3(0.8, 1.5, 0.5))
			var hit := gp(rng.randf_range(-110.0, 110.0), rng.randf_range(-110.0, 110.0), 3.0)
			fx.flash(f, hit, t + 1.6, 380.0, 9.0, Color(1.0, 0.6, 0.28), 240.0, 0.35)
			fx.smoke(f, hit + Vector3(0, 4.0, 0), t + 1.7, 12.0, 10.0, Color(0.3, 0.29, 0.32), 0.35)
			t += rng.randf_range(1.8, 2.8)


func _jets(f: Node) -> void:
	_tj = f.t_word("Mirage") - 1.0
	for k in 2:
		var j: MeshInstance3D = f.mi(f.world, AIR.mirage(), Vector3(0, -500, 0), 0.0, 3.0)
		jets.append(j)
	# laser-guided bombs on the command bunkers on the top, a few seconds after they pass
	for k in 3:
		var sp: Vector3 = sangars[k]
		fx.flash(f, sp + Vector3(0, 2, 0), _tj + 4.2 + k * 0.5, 600.0, 10.0, Color(1.0, 0.65, 0.3), 260.0, 0.4)
		fx.smoke(f, sp + Vector3(0, 6, 0), _tj + 4.3 + k * 0.5, 16.0, 14.0, Color(0.3, 0.3, 0.33), 0.55)


func _jet_pos(k: int, t: float) -> Vector3:
	var u := (t - _tj - k * 0.6) / 7.0
	var a := Vector3(-2200.0, 1000.0 + k * 40.0, -900.0 + k * 60.0)
	var b := Vector3(2200.0, 1080.0 + k * 40.0, 500.0 + k * 60.0)
	return a.lerp(b, u)


func _climb_party(f: Node) -> void:
	for i in 9:
		var z := -700.0 + i * 3.2
		var fig := Soldiers.make(f.world, "inf99", gp(spur_x(z) + 1.5 * sin(i * 1.9), z), PI, i)
		climbers_up.append(fig)


func build(f: Node) -> void:
	if f.beat == "S13":
		patches = [[-60.0, 80.0, -760.0, -560.0]]
	super.build(f)
	match f.beat:
		"S07":
			_convoy(f, 10, false)
		"S13":
			_spur_posts(f)
			_climb_party(f)
		"S25":
			_dusk(f)
			_guns(f)
			_jets(f)
			_fire_plan(f)


## Camera keys never closer than `clear` m above the ground under them.
func _safe(ks: Array, clear := 2.0) -> Array:
	for k in ks:
		var p: Vector3 = k[1]
		k[1] = Vector3(p.x, maxf(p.y, h(p.x, p.z) + clear), p.z)
	return ks


## The lead truck of the S07 convoy is truck 0; the camera tracks truck 4.
func _truck_x(i: int, g: float) -> float:
	return -900.0 + i * 38.0 + 9.0 * g


func keys(f: Node) -> Array:
	var d: float = f.dur()
	var top := Vector3(0, summit_y(), 0)
	match f.beat:
		"S07":
			# track alongside the convoy from the south side of the road; Tiger Hill's massif above it
			var k: Array = []
			for i in 4:
				var t := d * i / 3.0
				var x := _truck_x(4, f.gt(t))
				var z := road_z(x)
				var y := h(x, z)
				k.append([t, Vector3(x + 26.0 - i * 6.0, y + 12.0 + i * 2.0, z - 48.0), Vector3(x - 4.0, y + 6.0 + i * 10.0, z + 20.0), 50.0])
			return k
		"S13":
			# low behind the men starting up the spur; tilt up the long slope to the posts on the skyline
			var post := gp(spur_x(-310.0), -310.0, 2.0)
			var men := gp(spur_x(-680.0), -680.0, 1.0)
			return _safe([[0.0, men + Vector3(-10.0, 2.5, -22.0), men + Vector3(0, 1.5, 0), 46.0],
				[d * 0.45, men + Vector3(-12.0, 3.0, -24.0), men.lerp(post, 0.35), 46.0],
				[d, men + Vector3(-14.0, 3.5, -26.0), post + Vector3(0, 6.0, 0), 40.0]])
		"S25":
			# looking up as the jets streak over; then down behind the guns, and up to the peak as they fire
			var gpos: Vector3 = (guns[2]["root"] as Node3D).position
			var t0: float = f.t_word("quarter past five")
			return [[0.0, gpos + Vector3(30.0, 30.0, -90.0), Vector3(0.0, 1000.0, -200.0), 56.0],
				[_tj + 5.0, gpos + Vector3(30.0, 28.0, -86.0), top + Vector3(0, 60.0, 0), 50.0],
				[t0 - 1.0, gpos + Vector3(10.0, 8.0, -34.0), gpos + Vector3(0, 6.0, 40.0), 50.0],
				[d, gpos + Vector3(14.0, 10.0, -40.0), top + Vector3(0.0, -60.0, 0.0), 48.0]]
	return super.keys(f)


func update(f: Node, t: float) -> void:
	super.update(f, t)
	for i in climbers_up.size():
		var fig: Dictionary = climbers_up[i]
		var z := -700.0 + i * 3.2 + 0.5 * t
		(fig["root"] as Node3D).position = gp(spur_x(z) + 1.5 * sin(i * 1.9), z)
		(fig["root"] as Node3D).rotation.y = PI
		Soldiers.walk(fig, t * 3.4 + i, 0.35, 0.25, 0.8)
	for k in jets.size():
		var j: MeshInstance3D = jets[k]
		var p := _jet_pos(k, t)
		j.visible = t > _tj - 0.5 and t < _tj + 8.0
		j.position = p
		j.look_at(_jet_pos(k, t + 0.1), Vector3.UP)
	for g in guns:
		if g.has("shots"):
			var rec := 0.0
			for s in g["shots"]:
				var u := t - float(s)
				if u >= 0.0 and u < 1.0:
					rec = maxf(rec, exp(-u * 5.0))
			(g["barrel"] as Node3D).position.z = -0.4 + 0.7 * rec
