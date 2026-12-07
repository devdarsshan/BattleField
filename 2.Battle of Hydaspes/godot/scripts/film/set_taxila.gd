extends RefCounted
## Set C: the gate of Taxila (S06). The king hands over his kingdom without a fight: gifts led out, thirty elephants
## and horsemen. The gate opens toward -Z; Alexander waits in front of it.

var elephants: Array = []
var gifts: Node3D
var tax: Node3D


func gp(x: float, z: float) -> Vector3:
	return Vector3(x, 0.0, z)


const BRICK := Color(0.66, 0.36, 0.22)
const TIMBER := Color(0.42, 0.25, 0.13)
const SAFFRON := Color(0.98, 0.55, 0.08)
const LEAF := Color(0.16, 0.52, 0.22)


func _wall_mesh(length: float, seed: int) -> ArrayMesh:
	# brick curtain wall with merlons, a carved timber balcony and a hanging banner every 15 m
	var m := MB.new()
	m._h = seed
	m.jit = 0.03
	m.box(Vector3(0, 4.5, 0), Vector3(length, 9.0, 3.4), BRICK)
	m.box(Vector3(0, 0.6, -0.1), Vector3(length, 1.2, 3.6), BRICK.darkened(0.18))
	for i in int(length / 2.4):
		m.box(Vector3(-length * 0.5 + 1.2 + i * 2.4, 9.5, -1.3), Vector3(1.3, 1.0, 0.7), BRICK.lightened(0.06))
	var k := 0
	var x := -length * 0.5 + 7.5
	while x < length * 0.5 - 3.0:
		if k % 2 == 0:
			m.box(Vector3(x, 6.0, -2.2), Vector3(3.4, 2.4, 1.2), TIMBER)                    # balcony box
			m.box(Vector3(x, 7.45, -2.4), Vector3(4.0, 0.3, 1.6), TIMBER.darkened(0.2))     # its little roof
			for j in 3:
				m.box(Vector3(x - 1.0 + j * 1.0, 6.1, -2.85), Vector3(0.5, 1.4, 0.1), Color(0.18, 0.1, 0.06))   # lattice openings
		else:
			var col := SAFFRON if k % 4 == 1 else LEAF
			m.box(Vector3(x, 5.6, -1.78), Vector3(1.8, 5.2, 0.12), col)                      # hanging banner
		x += 15.0
		k += 1
	return m.commit()


func _gate_mesh() -> ArrayMesh:
	# Indian city gate: two brick towers with timber balconies, a timber gateway with a flat beamed roof and a small pavilion
	var m := MB.new()
	m._h = 6060
	m.jit = 0.03
	for sd in [-1.0, 1.0]:
		m.box(Vector3(8.0 * sd, 7.5, 0), Vector3(7.0, 15.0, 7.0), BRICK)
		m.box(Vector3(8.0 * sd, 15.4, 0), Vector3(8.0, 0.8, 8.0), BRICK.lightened(0.05))
		for kk in 3:
			m.box(Vector3(8.0 * sd + (kk - 1) * 2.6, 16.3, -3.4), Vector3(1.4, 1.0, 0.8), BRICK.lightened(0.06))
		m.box(Vector3(8.0 * sd, 10.0, -4.0), Vector3(4.4, 3.0, 1.4), TIMBER)
		m.box(Vector3(8.0 * sd, 11.7, -4.2), Vector3(5.0, 0.35, 2.0), TIMBER.darkened(0.2))
		m.box(Vector3(8.0 * sd + 2.6 * sd, 6.0, -3.6), Vector3(1.8, 6.0, 0.12), SAFFRON)
		m.box(Vector3(4.4 * sd, 4.5, -3.4), Vector3(0.35, 9.0, 3.6), TIMBER.darkened(0.1))      # open door leaf
	for sd in [-1.0, 1.0]:
		m.box(Vector3(4.2 * sd, 6.0, -3.6), Vector3(0.8, 12.0, 0.8), TIMBER)                    # gateway posts
	m.box(Vector3(0, 12.4, -3.6), Vector3(10.0, 1.0, 1.4), TIMBER)                              # lintel beam
	m.box(Vector3(0, 13.3, -1.0), Vector3(9.0, 1.0, 6.0), TIMBER.darkened(0.08))
	m.box(Vector3(0, 13.95, -1.0), Vector3(11.0, 0.3, 7.4), TIMBER.darkened(0.25))              # flat roof with eaves
	for sd in [-1.0, 1.0]:
		m.box(Vector3(3.5 * sd, 15.2, -1.0), Vector3(0.4, 2.2, 0.4), TIMBER)
	m.box(Vector3(0, 16.5, -1.0), Vector3(8.4, 0.35, 4.4), BRICK.darkened(0.1))
	m.sphere(Vector3(0, 17.4, -1.0), 1.6, Color(0.95, 0.9, 0.8), Vector3(1, 0.7, 1), 5, 8)     # small dome
	m.box(Vector3(0, 12.4, -4.35), Vector3(5.0, 0.4, 0.1), Kit.GOLD)
	return m.commit()


func build(f: Node) -> void:
	f.look("day")
	f.env.fog_density = 0.00018
	f.env.tonemap_exposure *= 0.82
	f.sun.light_energy = 1.75
	var m := MB.new()
	m._h = 61
	m.jit = 0.05
	var n := FastNoiseLite.new()
	n.seed = 6
	n.frequency = 0.01
	var x := -600.0
	while x < 600.0:
		var z := -600.0
		while z < 600.0:
			var k := 0.5 + 0.5 * n.get_noise_2d(x, z)
			var col := Color(0.2, 0.44, 0.1).lerp(Color(0.36, 0.5, 0.14), k)
			if z > 14.0:
				col = Color(0.6, 0.42, 0.26).lerp(Color(0.52, 0.36, 0.22), k)                 # town ground
			if absf(x) < 8.0 and z < 14.0:
				col = Color(0.72, 0.56, 0.36)                                                     # the road to the gate
			m.quad(Vector3(x, 0, z), Vector3(x + 12.0, 0, z), Vector3(x + 12.0, 0, z + 12.0), Vector3(x, 0, z + 12.0), col)
			z += 12.0
		x += 12.0
	f.mi(f.world, m.commit())
	f.mi(f.world, _gate_mesh(), Vector3(0, 0, 14.0))
	var wm := _wall_mesh(30.0, 6061)
	for s in [-1.0, 1.0]:
		for i in 9:
			f.mi(f.world, wm, Vector3(s * (26.5 + i * 30.0), 0, 14.0))
	var rng := RandomNumberGenerator.new()
	rng.seed = 66
	var town := MB.new()
	town._h = 67
	for i in 140:
		var bx := rng.randf_range(-260.0, 260.0)
		var bz := rng.randf_range(30.0, 220.0)
		if absf(bx) < 9.0:
			continue                                                                              # the street through the gate
		var hh := rng.randf_range(4.0, 10.0)
		var bw := rng.randf_range(6.0, 12.0)
		var bd := rng.randf_range(6.0, 12.0)
		var wall_col: Color = [Color(0.74, 0.52, 0.32), Color(0.66, 0.38, 0.24), Color(0.82, 0.68, 0.46), Color(0.58, 0.32, 0.2)][i % 4]
		town.box(Vector3(bx, hh * 0.5, bz), Vector3(bw, hh, bd), wall_col.darkened(rng.randf() * 0.1))
		town.box(Vector3(bx, hh + 0.2, bz), Vector3(bw + 0.6, 0.4, bd + 0.6), wall_col.darkened(0.25))     # flat roof slab
		if i % 3 == 0:
			town.box(Vector3(bx, hh * 0.6, bz - bd * 0.5 - 0.5), Vector3(bw * 0.4, 1.8, 1.0), TIMBER)       # balcony
		if i % 9 == 0:
			town.sphere(Vector3(bx, hh + 2.5, bz), 3.6, Color(0.96, 0.93, 0.86), Vector3(1, 0.8, 1), 5, 8)  # stupa dome
		if i % 7 == 0:
			town.box(Vector3(bx + bw * 0.3, hh + 2.0, bz), Vector3(0.15, 4.0, 0.15), TIMBER)
			town.box(Vector3(bx + bw * 0.3 + 0.9, hh + 3.4, bz), Vector3(1.8, 1.0, 0.08), SAFFRON if i % 2 else LEAF)
	f.mi(f.world, town.commit())
	var trees: Array = [[], [], [], []]
	for i in 260:
		var tx := rng.randf_range(-560.0, 560.0)
		var tz := rng.randf_range(-560.0, -40.0) if i < 200 else rng.randf_range(30.0, 220.0)
		if absf(tx) < 30.0 and tz < 14.0:
			continue
		trees[i % 4].append(River.xf(Vector3(tx, -0.2, tz), rng.randf_range(1.1, 2.0), rng.randf() * TAU))
	for i in 4:
		River.mm(f.world, Flora.tree(i), trees[i], 0.12)
	# the two kings
	tax = f.hero(f.world, "Taxiles", gp(0.0, -6.0), 0.0, 1.1)
	for i in 6:
		f.hero(f.world, "Meroes" if i % 2 == 0 else "PorusSon", gp(-5.0 + i * 2.0, -1.5 + (i % 2)), 0.0, 1.0)
	f.rider(f.world, "Alexander", Color(0.09, 0.08, 0.09), gp(0.0, -14.5), PI, true, Kit.hero_gear(false, Kit.BLUE))
	for i in 10:
		f.mi(f.world, Kit.cavalry("companion", 0, i), gp(-14.0 + i * 3.2, -24.0 - (i % 2) * 3.5), PI)
	var foot: Array = [[], []]
	for i in 160:
		foot[i % 2].append(River.xf(gp(-30.0 + (i % 40) * 1.5, -34.0 - (i / 40) * 1.6), 1.0, PI))
	River.mm(f.world, Troops.figure("mac", 0), foot[0], 0.05)
	River.mm(f.world, Troops.figure("mac", 1), foot[1], 0.05)
	# the gifts: elephants and horsemen led out along the wall
	gifts = Node3D.new()
	f.world.add_child(gifts)
	for i in 12:
		var e := Beasts.elephant(gifts, i, [1, 0, 2][i % 3], 0.95)
		(e["root"] as Node3D).position = gp(34.0 + i * 9.0, -4.0 - (i % 2) * 5.0)
		(e["root"] as Node3D).rotation.y = PI / 2.0
		f.mi(e["neck"], Troops.figure("mahout", i))
		elephants.append(e)
	var hs: Array = [[], [], []]
	for i in 36:
		hs[i % 3].append(River.xf(gp(40.0 + (i % 18) * 5.0, -16.0 - (i / 18) * 4.0), 1.0, PI / 2.0))
	for i in 3:
		River.mm(gifts, Kit.cavalry("indian", 0, i), hs[i], 0.06)


func keys(f: Node) -> Array:
	var d: float = f.dur()
	var te: float = f.t_word("He also has an enemy") - 0.5
	return [
		[0.0, Vector3(-60.0, 54.0, -120.0), Vector3(0.0, 6.0, 0.0), 44.0],
		[4.5, Vector3(-28.0, 16.0, -58.0), Vector3(0.0, 4.0, -4.0), 42.0],
		[7.0, Vector3(-16.0, 9.0, -22.0), Vector3(0.0, 2.4, -6.0), 40.0],
		[9.0, Vector3(-12.0, 7.5, -19.0), Vector3(0.0, 2.2, -6.0), 40.0],
		[te, Vector3(10.0, 6.5, -16.0), Vector3(0.0, 2.0, -6.0), 38.0],
		[d, Vector3(-12.0, 16.0, -30.0), Vector3(140.0, 4.0, -10.0), 44.0],
	]


func update(f: Node, t: float) -> void:
	var g: float = f.gt(t)
	var bow := smoothstep(6.0, 8.0, t) * (1.0 - smoothstep(13.0, 15.0, t))
	(tax.get_node("body") as Node3D).rotation.x = 0.5 * bow
	gifts.position.x = -3.0 * t
	for e in elephants:
		Beasts.walk(e, g, 0.8, 0.3)
