extends "res://scripts/film/set_tiger.gd"
## Set D: the shepherds' slope (K04). A high spring pasture on the lower eastern slopes of the massif, May 1999: two
## Ladakhi shepherds and their flock, one pointing up at small armed figures on the eastern ridge line.
## Beats S05 (low by the flock, tilt up to the ridge) and S09 (push in past the shepherds toward the ridge; on
## "passes a thousand" more and more figures appear on the skyline). Before the war: no shelling, no Indian troops.

const M := Vector2(640.0, -500.0)        # the middle of the pasture
var flock: Array = []                     # {"root", "head", "ph"}
var shepherds: Array = []
var watchers: Array = []                  # the figures on the ridge, {"fig", "t"} (t: when it appears)


func _land_color(p: Vector3, ny: float) -> Color:
	var r := Vector2(p.x, p.z).distance_to(M)
	if r < 260.0 and ny > 0.7 and p.y < 420.0:
		var n := _n2.get_noise_2d(p.x * 1.7, p.z * 1.7)
		if _n.get_noise_2d(p.x * 3.0, p.z * 3.0) > 0.32 and r > 60.0:
			return SNOW.darkened(0.05 * n)                       # the last spring snow in patches (K04)
		var g := GRASS.lerp(Color(0.42, 0.4, 0.2), 0.45 + 0.35 * n)
		return g.lerp(SCREE, smoothstep(170.0, 260.0, r))
	return super._land_color(p, ny)


func ridge_z(x: float) -> float:
	return 0.18 * x - 30.0


static func _sheep(goat: bool, seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = 700 + seed
	m.jit = 0.06
	var wool: Color = Color(0.85, 0.83, 0.78) if not goat else [Color(0.32, 0.22, 0.14), Color(0.12, 0.11, 0.1), Color(0.55, 0.45, 0.32)][seed % 3]
	if not goat and seed % 4 == 3:
		wool = Color(0.4, 0.36, 0.32)
	m.ico(Vector3(0, 0.62, 0), 0.42, wool, Vector3(0.8, 0.75, 1.25), 0.08)       # body (faces -Z)
	for s in [-1.0, 1.0]:
		for z in [-0.3, 0.32]:
			m.box(Vector3(0.16 * s, 0.22, z), Vector3(0.08, 0.44, 0.08), Color(0.18, 0.15, 0.12))
	return m.commit()


static func _sheep_head(goat: bool, seed: int) -> ArrayMesh:
	var m := MB.new()
	m._h = 900 + seed
	var c: Color = Color(0.2, 0.17, 0.15) if not goat else [Color(0.32, 0.22, 0.14), Color(0.12, 0.11, 0.1), Color(0.55, 0.45, 0.32)][seed % 3]
	m.box(Vector3(0, 0, -0.14), Vector3(0.16, 0.18, 0.3), c)
	if goat:
		for s in [-1.0, 1.0]:
			m.box(Vector3(0.06 * s, 0.14, 0.0), Vector3(0.03, 0.2, 0.03), Color(0.3, 0.27, 0.22), Transform3D(Basis(Vector3.RIGHT, 0.5), Vector3.ZERO))
	return m.commit()


func _flock(f: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 503
	for i in 46:
		var a := rng.randf() * TAU
		var r := sqrt(rng.randf()) * 30.0
		var q := M + Vector2(cos(a) * r * 1.4, sin(a) * r) + Vector2(-20.0, 10.0)
		var goat := i % 3 == 0
		var root := Node3D.new()
		root.position = gp(q.x, q.y, 0.0)
		root.rotation.y = rng.randf() * TAU
		root.scale = Vector3.ONE * rng.randf_range(0.9, 1.1)
		f.world.add_child(root)
		f.mi(root, _sheep(goat, i))
		var hd := Node3D.new()
		hd.position = Vector3(0, 0.78, -0.5)
		root.add_child(hd)
		f.mi(hd, _sheep_head(goat, i))
		flock.append({"root": root, "head": hd, "ph": rng.randf() * TAU})


func _shepherds(f: Node) -> void:
	var tgt := gp(360.0, ridge_z(360.0))
	for k in 2:
		var q := M + Vector2(18.0 + k * 2.2, -14.0 + k * 1.4)
		var p := gp(q.x, q.y)
		var dir := tgt - p
		var fig := Soldiers.make(f.world, "shepherd", p, atan2(-dir.x, -dir.z) + (0.0 if k == 0 else 0.5), k)
		shepherds.append(fig)
	# a herding stick in the second shepherd's hand
	var sm := MB.new()
	sm.cyl(Vector3(0, 0, 0), Vector3(0, 1.5, 0), 0.025, 0.02, 4, Color(0.4, 0.3, 0.18), false, false)
	f.mi(shepherds[1]["foreR"], sm.commit(), Vector3(0, -0.35, -0.05))


func _watchers(f: Node) -> void:
	# armed men on the eastern ridge line; at first a few, then (S09, "passes a thousand") more and more
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	var t_more: float = f.t_word("passes a thousand") if f.beat == "S09" else 1e9
	for i in 22:
		var x := 300.0 + i * 9.0 + rng.randf_range(-3.0, 3.0)
		var z := ridge_z(x) + rng.randf_range(-3.0, 3.0)
		var fig := Soldiers.make(f.world, "nli", gp(x, z, 0.0), atan2(M.x - x, M.y - z) + PI, i, 1.8)
		var t_on := -1.0 if i % 5 == 0 else t_more - 3.0 + float(i) * 0.35
		watchers.append({"fig": fig, "t": t_on})


func build(f: Node) -> void:
	patches = [[M.x - 90.0, M.x + 90.0, M.y - 80.0, M.y + 80.0]]
	super.build(f)
	_day(f)
	f.sun.basis = Basis.looking_at(Vector3(0.3, -0.62, 0.7).normalized(), Vector3.UP)   # light on the shepherds' faces side
	_flock(f)
	_shepherds(f)
	_watchers(f)


func keys(f: Node) -> Array:
	var d: float = f.dur()
	var sp: Vector3 = (shepherds[0]["root"] as Node3D).position
	var ridge := gp(360.0, ridge_z(360.0), 2.0)
	var to_ridge := (ridge - sp)
	to_ridge.y = 0.0
	to_ridge = to_ridge.normalized()
	var side := Vector3(-to_ridge.z, 0, to_ridge.x)
	match f.beat:
		"S05":
			# low by the flock, then tilt up to the ridge line
			return [[0.0, sp - to_ridge * 14.0 + side * 9.0 + Vector3(0, 1.2, 0), sp + side * 2.0 + Vector3(0, 0.8, 0), 44.0],
				[d * 0.5, sp - to_ridge * 12.0 + side * 8.0 + Vector3(0, 1.4, 0), sp + Vector3(0, 2.0, 0), 42.0],
				[d, sp - to_ridge * 10.0 + side * 6.0 + Vector3(0, 1.6, 0), ridge + Vector3(0, 30.0, 0), 38.0]]
		"S09":
			# behind the pointing shepherd, then a push in (narrowing lens) to the figures on the ridge
			var tm: float = f.t_word("passes a thousand")
			return [[0.0, sp - to_ridge * 6.0 + side * 2.5 + Vector3(0, 1.9, 0), ridge + Vector3(0, 10.0, 0), 44.0],
				[tm - 3.0, sp - to_ridge * 3.0 + side * 1.5 + Vector3(0, 1.9, 0), ridge + Vector3(0, 4.0, 0), 22.0],
				[d, sp - to_ridge * 1.0 + side * 1.0 + Vector3(0, 2.0, 0), ridge + Vector3(0, 3.0, 0), 9.0]]
	return super.keys(f)


func update(f: Node, t: float) -> void:
	super.update(f, t)
	for a in flock:
		(a["head"] as Node3D).rotation.x = -0.55 + 0.4 * maxf(0.0, sin(t * 0.7 + float(a["ph"])))   # grazing
	# the first shepherd points up at the ridge, the second turns to look
	var p0: Dictionary = shepherds[0]
	var k := smoothstep(1.0, 2.5, t) if f.beat == "S05" else 1.0
	(p0["armR"] as Node3D).rotation = Vector3(lerpf(0.3, 2.35, k), 0, lerpf(-0.1, 0.15, k))
	(p0["foreR"] as Node3D).rotation.x = lerpf(0.9, 0.1, k)
	Soldiers.look_up(p0, 0.35 * k)
	Soldiers.look_up(shepherds[1], 0.3 * k)
	for w in watchers:
		(w["fig"]["root"] as Node3D).visible = t >= float(w["t"])
