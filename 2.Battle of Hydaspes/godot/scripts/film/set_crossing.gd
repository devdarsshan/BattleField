extends RefCounted
## Set E/H: the crossing place, about 17 miles upstream. Beats S14-S16 (night storm, then first light) and S31
## (the same bank in daylight: Bucephalus, and the two new towns being marked out).
## River along X, 150 m wide here. -Z bank: the wooded headland (Alexander). Mid-river: a big wooded island and,
## beyond it, the second island they landed on by mistake. +Z bank: Porus's side.

const HW := 75.0

var _n: FastNoiseLite
var boats: Array = []
var waders: Node3D
var horses: Node3D
var flash := 0.0
var A := Vector3.ZERO


func _isl(x: float, z: float, cx: float, cz: float, rx: float, rz: float) -> float:
	var e := pow((x - cx) / rx, 2.0) + pow((z - cz) / rz, 2.0)
	return maxf(0.0, 1.0 - e)


func h(x: float, z: float) -> float:
	var d := absf(z) - HW
	var hh := 0.0
	if d < 0.0:
		hh = lerpf(0.25, -3.5, smoothstep(0.0, 22.0, -d))
		var i1 := _isl(x, z, 0.0, -14.0, 150.0, 26.0)
		var i2 := _isl(x, z, 60.0, 34.0, 95.0, 15.0)
		hh = maxf(hh, -3.5 + 6.2 * smoothstep(0.0, 0.5, maxf(i1, i2)))
	else:
		hh = 0.25 + 2.6 * smoothstep(0.0, 24.0, d) + 0.7 * _n.get_noise_2d(x, z) * smoothstep(10.0, 60.0, d)
	return hh


func gp(x: float, z: float, lift := 0.0) -> Vector3:
	return Vector3(x, h(x, z) + lift, z)


func _terrain(f: Node) -> void:
	_n = FastNoiseLite.new()
	_n.seed = 14
	_n.frequency = 0.008
	var m := MB.new()
	m._h = 141
	m.jit = 0.05
	var step := 6.0
	var x := -480.0
	while x < 480.0:
		var z := -420.0
		while z < 420.0:
			var c := gp(x + 3.0, z + 3.0)
			var col := Color(0.11, 0.38, 0.08).lerp(Color(0.24, 0.48, 0.1), 0.5 + 0.5 * _n.get_noise_2d(x * 3.0, z * 3.0))
			if c.y < 0.9:
				col = Color(0.2, 0.13, 0.08)
			if c.y < -0.2:
				col = Color(0.26, 0.2, 0.13)
			m.quad(gp(x, z), gp(x + step, z), gp(x + step, z + step), gp(x, z + step), col)
			z += step
		x += step
	f.mi(f.world, m.commit())
	var w: MeshInstance3D = River.water(f.world)
	w.scale.z = 0.72
	var rng := RandomNumberGenerator.new()
	rng.seed = 1414
	var trees: Array = [[], [], [], []]
	var grass: Array = [[], []]
	for i in 2600:
		var px := rng.randf_range(-470.0, 470.0)
		var pz := rng.randf_range(-410.0, 410.0)
		var y := h(px, pz)
		if y < 1.2:
			continue
		var bank := absf(pz) > HW
		if bank and pz < 0.0 and absf(px) < 75.0 and pz > -HW - 72.0:
			continue                                   # the clearing where the boats are put together
		if bank and pz > 0.0 and rng.randf() < 0.55:
			continue                                       # the far bank is more open
		if rng.randf() < 0.25:
			grass[i % 2].append(River.xf(Vector3(px, y - 0.1, pz), rng.randf_range(1.0, 2.0), rng.randf() * TAU))
		else:
			trees[i % 4].append(River.xf(Vector3(px, y - 0.2, pz), rng.randf_range(1.0, 1.9), rng.randf() * TAU))
	for i in 4:
		River.mm(f.world, Flora.tree(i), trees[i], 0.12)
	for i in 2:
		River.mm(f.world, Flora.grass(i), grass[i], 0.16, false)


func build(f: Node) -> void:
	var b: String = f.beat
	_terrain(f)
	match b:
		"S14":
			f.look("night")
			f.add_rain(5200)
			_boatyard(f)
		"S15":
			f.look("dusk")
			f.env.tonemap_exposure = 1.3
			f.add_rain(2600)
			_fleet(f)
		"S16":
			f.look("rain")
			f.add_rain(2600)
			_wading(f)
		"S31":
			f.look("day")
			_horse_grave(f)


func _boatyard(f: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 140
	for i in 9:
		var p := gp(-40.0 + i * 10.0 + rng.randf_range(-2.0, 2.0), -HW - 8.0 - (i % 3) * 9.0)
		f.mi(f.world, Kit.boat(), p + Vector3(0, 0.1, 0), rng.randf_range(-0.4, 0.4))
		for j in 5:
			f.mi(f.world, Troops.figure("mac" if j % 2 == 0 else "mac_cloak", j % 2), p + Vector3(rng.randf_range(-5.0, 5.0), -0.1, rng.randf_range(-2.6, 2.6)), rng.randf() * TAU)
	for i in 5:
		f.fire(f.world, gp(-36.0 + i * 18.0, -HW - 30.0), 1.6, 9.0, 22.0)
	for i in 30:
		var q := gp(rng.randf_range(-60.0, 60.0), -HW - rng.randf_range(34.0, 60.0))
		f.mi(f.world, Kit.cavalry("companion", 0, i), q, rng.randf() * TAU)


func _fleet(f: Node) -> void:
	for i in 16:
		var n := Node3D.new()
		f.world.add_child(n)
		f.mi(n, Kit.boat())
		for j in 5:
			f.mi(n, Troops.figure("mac", j % 2), Vector3(-3.0 + j * 1.5, 0.35, (j % 2) * 0.5 - 0.25), PI / 2.0, 0.9)
		boats.append({"n": n, "x": -70.0 + i * 9.5, "lag": (i * 7 % 5) * 0.9, "ph": i * 1.3})
	for i in 40:
		var q := gp(-60.0 + (i % 20) * 6.0, -HW - 6.0 - (i / 20) * 5.0)
		f.mi(f.world, Troops.figure("mac", i % 2), q, PI)


func _wading(f: Node) -> void:
	# chest-deep across the last channel, from the second island to the far bank; only the horses' heads show
	waders = Node3D.new()
	f.world.add_child(waders)
	var men: Array = [[], []]
	var rng := RandomNumberGenerator.new()
	rng.seed = 160
	for i in 260:
		var x := -10.0 + (i % 26) * 5.2 + rng.randf_range(-1.2, 1.2)
		var z := 51.0 + (i / 26) * 1.5 + rng.randf_range(-0.5, 0.5)
		men[i % 2].append(River.xf(Vector3(x, -1.18, z), 1.0, PI + rng.randf_range(-0.2, 0.2)))
	River.mm(waders, Troops.figure("mac", 0), men[0], 0.06)
	River.mm(waders, Troops.figure("mac", 1), men[1], 0.06)
	horses = Node3D.new()
	f.world.add_child(horses)
	var hs: Array = [[], []]
	for i in 40:
		var x2 := 0.0 + (i % 20) * 6.4 + rng.randf_range(-1.0, 1.0)
		var z2 := 50.0 + (i / 20) * 3.0
		hs[i % 2].append(River.xf(Vector3(x2, -1.72, z2), 1.0, PI + rng.randf_range(-0.15, 0.15)))
	River.mm(horses, Beasts.horse_mesh(Color(0.42, 0.27, 0.16)), hs[0], 0.08)
	River.mm(horses, Beasts.horse_mesh(Color(0.2, 0.15, 0.12)), hs[1], 0.08)


func _horse_grave(f: Node) -> void:
	A = gp(-10.0, -HW - 14.0)
	var hm: MeshInstance3D = f.mi(f.world, Beasts.horse_mesh(Color(0.09, 0.08, 0.09), true), A + Vector3(0, 0.42, 0), 0.8)
	hm.rotation.z = PI / 2.0
	var fig: Node3D = f.hero(f.world, "Alexander", A + Vector3(-1.5, -0.4, 1.9), 2.3, 1.0, Kit.hero_gear(false, Kit.BLUE))
	for s in ["L", "R"]:
		(fig.get_node("leg" + s) as Node3D).rotation.x = 0.1
		(fig.get_node("leg" + s + "/leg" + s + "_lo") as Node3D).rotation.x = -1.5
	(fig.get_node("body") as Node3D).rotation.x = 0.25
	for i in 4:
		f.mi(f.world, Troops.figure("mac_cloak", i % 2), A + Vector3(5.0 + i * 1.6, 0, -4.0 - (i % 2)), -1.0)
	# the town being marked out: stakes, a first course of wall, builders
	var rng := RandomNumberGenerator.new()
	rng.seed = 310
	var st := MB.new()
	st._h = 311
	for i in 44:
		var a := i / 44.0 * TAU
		st.cyl(Vector3(cos(a) * 34.0, 0, sin(a) * 24.0), Vector3(cos(a) * 34.0, 1.3, sin(a) * 24.0), 0.07, 0.06, 4, Kit.WOOD)
	var site := gp(70.0, -HW - 62.0)
	f.mi(f.world, st.commit(), site)
	for i in 5:
		f.mi(f.world, Kit.wall(30.0), site + Vector3(-28.0 + i * 13.0, 0, 23.0), 0.0, 0.22)
	for i in 34:
		f.mi(f.world, Troops.figure("mac" if i % 3 else "mac_cloak", i % 2), site + Vector3(rng.randf_range(-32.0, 32.0), 0, rng.randf_range(-22.0, 24.0)), rng.randf() * TAU)
	for i in 4:
		f.mi(f.world, Kit.cart(), site + Vector3(-20.0 + i * 14.0, 0, -10.0 + (i % 2) * 8.0), rng.randf() * TAU)


func keys(f: Node) -> Array:
	var d: float = f.dur()
	match f.beat:
		"S14":
			return [[0.0, Vector3(-60.0, 46.0, -HW - 110.0), Vector3(0.0, 2.0, -HW - 10.0), 46.0], [9.0, Vector3(-26.0, 9.0, -HW - 46.0), Vector3(4.0, 1.5, -HW - 12.0), 44.0], [d, Vector3(-8.0, 3.2, -HW - 30.0), Vector3(40.0, 2.0, -20.0), 44.0]]
		"S15":
			return [[0.0, Vector3(-40.0, 5.0, -HW - 4.0), Vector3(10.0, 1.0, -44.0), 44.0], [d, Vector3(-10.0, 7.0, -46.0), Vector3(60.0, 2.0, 30.0), 44.0]]
		"S16":
			return [[0.0, Vector3(-28.0, 1.5, 61.0), Vector3(30.0, 0.7, 60.0), 44.0], [d, Vector3(0.0, 2.1, 64.0), Vector3(70.0, 0.9, 68.0), 44.0]]
		"S31":
			return [[0.0, A + Vector3(-9.0, 3.4, 10.0), A + Vector3(0, 0.8, 0), 38.0], [9.0, A + Vector3(-5.0, 2.2, 6.0), A + Vector3(0, 0.8, 0.4), 36.0], [d, Vector3(20.0, 30.0, -HW - 10.0), Vector3(70.0, 0.0, -HW - 62.0), 44.0]]
	return []


func update(f: Node, t: float) -> void:
	var g: float = f.gt(t)
	match f.beat:
		"S14":
			# lightning: three flashes over the river
			var fl := 0.0
			for t0 in [3.2, 8.6, 9.0, 15.4]:
				fl = maxf(fl, exp(-pow((t - t0) * 7.0, 2.0)))
			f.sun.light_energy = 0.95 + 2.6 * fl
			f.env.ambient_light_energy = 1.5 + 1.4 * fl
			f.env.tonemap_exposure = 1.25 + 0.12 * fl
		"S15":
			for bt in boats:
				var u := smoothstep(float(bt["lag"]), 13.0 + float(bt["lag"]), t)
				var z := lerpf(-HW + 4.0, -41.0, u)
				var n: Node3D = bt["n"]
				n.position = Vector3(float(bt["x"]) + u * 8.0, 0.1 + sin(g * 1.3 + bt["ph"]) * 0.08, z)
				n.rotation = Vector3(sin(g + bt["ph"]) * 0.03, PI / 2.0 + 0.15, sin(g * 1.4 + bt["ph"]) * 0.04)
		"S16":
			waders.position = Vector3(1.0 * t, sin(g * 2.0) * 0.03, 0.5 * t)
			horses.position = Vector3(1.0 * t, sin(g * 1.6) * 0.05, 0.5 * t)
