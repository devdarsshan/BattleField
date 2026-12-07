extends RefCounted
## Set E: the village and the leopard (S20, S21), matched to the approved Flow stills K12 and K13: a few Kashmiri
## stone-and-timber houses with tin roofs on a forested slope at night, one lit window; a dog in the lane lifts its head
## as dark figures pass in single file on the path beyond, then lies back down (S20). S21: a leopard on the rocks above;
## the dogs below keep their distance; the camera rises into the dark.

var _n: FastNoiseLite
var dogs: Array = []
var walkers: Array = []
var leopard: Dictionary
const PATH_Z := 34.0


func h(x: float, z: float) -> float:
	return 0.32 * z + 2.2 * _n.get_noise_2d(x, z) + 30.0 * smoothstep(60.0, 160.0, z) + 40.0 * smoothstep(120.0, 300.0, absf(x))


func gp(x: float, z: float, lift := 0.0) -> Vector3:
	return Vector3(x, h(x, z) + lift, z)


func build(f: Node) -> void:
	_n = FastNoiseLite.new()
	_n.seed = 2020
	_n.frequency = 0.03
	# night, as on the line (deep blue, stars, cool moonlight, warm windows)
	f.look("night")
	f._sky(Color(0.01, 0.025, 0.1), Color(0.07, 0.12, 0.3), Color(0.03, 0.05, 0.1))
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	f.env.ambient_light_color = Color(0.3, 0.36, 0.55)
	f.env.ambient_light_energy = 0.8
	f.env.fog_density = 0.0012
	f.sun.light_energy = 0.8
	f.sun.light_color = Color(0.7, 0.78, 0.96)
	f.sun.basis = Basis.looking_at(Vector3(0.72, -0.5, 0.3).normalized(), Vector3.UP)
	f.sm.sun_angle_max = 0.6
	# ground
	var m := MB.new()
	m._h = 20
	m.jit = 0.05
	var step := 4.0
	var x := -240.0
	while x < 240.0:
		var z := -120.0
		while z < 260.0:
			var a := gp(x, z)
			var b := gp(x + step, z)
			var c := gp(x + step, z + step)
			var d := gp(x, z + step)
			var col := Color(0.14, 0.18, 0.09).lerp(Color(0.22, 0.19, 0.12), 0.5 + 0.5 * _n.get_noise_2d(x * 2.0, z * 2.0))
			if absf(z + 2.0) < 3.0 or absf(z - PATH_Z) < 1.6:
				col = Color(0.26, 0.2, 0.14)                                     # the lane and the footpath beyond
			m.quad(a, b, c, d, col)
			z += step
		x += step
	f.mi(f.world, m.commit())
	# houses along the lane, terraced up the slope, one lit window (K12)
	var win := StandardMaterial3D.new()
	win.vertex_color_use_as_albedo = true
	win.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var hp := [Vector2(-22, 8), Vector2(-8, 12), Vector2(7, 9), Vector2(21, 13), Vector2(-15, 22)]
	for i in hp.size():
		var q: Vector2 = hp[i]
		f.mi(f.world, Mtn.house(i), gp(q.x, q.y, -0.3), 0.08 * (i % 3 - 1))
		if i == 2:
			var w: MeshInstance3D = f.mi(f.world, Mtn.house_window(), gp(q.x, q.y, -0.3), 0.0)
			w.material_override = win
			var ol := OmniLight3D.new()
			ol.position = gp(q.x + 1.2, q.y - 4.0, 3.0)
			ol.light_color = Color(1.0, 0.7, 0.4)
			ol.light_energy = 2.5
			ol.omni_range = 12.0
			f.world.add_child(ol)
	# pines and rocks round the village; the leopard's rocks above (K13)
	var rng := RandomNumberGenerator.new()
	rng.seed = 21
	var trees: Array = [[], [], [], []]
	for i in 1400:
		var px := rng.randf_range(-230.0, 230.0)
		var pz := rng.randf_range(-110.0, 250.0)
		if absf(pz + 2.0) < 6.0 or absf(pz - PATH_Z) < 5.0 or (absf(px) < 48.0 and pz > -30.0 and pz < 30.0):
			continue
		if Vector2(px, pz).distance_to(Vector2(-6, 58)) < 16.0:
			continue
		trees[i % 4].append(River.xf(gp(px, pz, -0.3), rng.randf_range(0.8, 1.3), rng.randf() * TAU))
	for i in 4:
		River.mm(f.world, Mtn.pine(i), trees[i], 0.1)
	for i in 6:
		# small rocks round the foot of the leopard's rock (they must stay lower than it, or they hide the leopard)
		var a := TAU * i / 6.0
		f.mi(f.world, Mtn.boulder(i % 3), gp(-6.0 + cos(a) * 4.2, 57.5 + sin(a) * 3.6, -0.5), i * 0.7, 0.8)
	# dogs in the lane; dark figures in single file on the footpath beyond
	for i in 3:
		dogs.append(Mtn.animal(f.world, "dog", gp(-2.0 + i * 4.5, -1.0 + i * 0.6), 0.6 - i * 0.5))
	for i in 7:
		walkers.append(Soldiers.make(f.world, "para", Vector3.ZERO, 0.0, i))
	# the leopard stands on one big rock placed right under it: its feet go on that rock's measured top (the highest point
	# of the mesh), sunk a little so the paws touch, not float (reviews 2026-11-23 and 2026-11-24)
	var rock_pos := gp(-6.0, 57.5, -0.6)
	var rock_mesh := Mtn.boulder(1)
	f.mi(f.world, rock_mesh, rock_pos, 0.4, 1.6)
	var top := rock_pos.y + rock_mesh.get_aabb().end.y * 1.6 - 0.25
	leopard = Mtn.animal(f.world, "leopard", Vector3(rock_pos.x, top, rock_pos.z), PI * 1.05)


func keys(f: Node) -> Array:
	var d: float = f.dur()
	if f.beat == "S20":
		# slow drift past the houses; the dog lifts its head as the figures pass beyond
		return [[0.0, gp(-18.0, -13.0, 4.5), gp(0.0, 4.0, 2.0), 46.0], [d, gp(8.0, -14.0, 5.0), gp(2.0, 14.0, 4.0), 46.0]]
	# S21: tilt up to the leopard on the rocks, then rise into the dark
	var lp: Vector3 = (leopard["root"] as Node3D).position
	return [[0.0, gp(8.0, -14.0, 5.0), gp(2.0, 14.0, 4.0), 46.0], [d * 0.55, lp + Vector3(5.0, 1.5, -9.0), lp + Vector3(0, 1.0, 0), 44.0],
		[d, gp(6.0, 26.0, 26.0), lp + Vector3(0, 20.0, 40.0), 46.0]]


func update(f: Node, t: float) -> void:
	var d: float = f.dur()
	if f.beat == "S20":
		# the figures cross from left to right on the footpath; the dog lifts its head, then lies back down
		var t0 := 3.0
		for i in walkers.size():
			var fig: Dictionary = walkers[i]
			var x := -60.0 + (t - t0) * 2.4 - i * 2.8
			(fig["root"] as Node3D).position = gp(x, PATH_Z)
			(fig["root"] as Node3D).rotation.y = -PI / 2.0
			Soldiers.walk(fig, x * 2.2, 0.4, 0.12)
		var up := smoothstep(t0 + 4.0, t0 + 5.5, t) * (1.0 - smoothstep(d - 3.5, d - 1.5, t))
		var hd: Node3D = (dogs[0] as Dictionary)["head"]
		hd.rotation.x = 0.55 * up - 0.35 * (1.0 - up)
		hd.rotation.y = -0.5 * up
	else:
		for w in walkers:
			((w as Dictionary)["root"] as Node3D).visible = false
		# the leopard looks down the slope; the dogs back off toward the houses
		((leopard["head"] as Node3D)).rotation.x = -0.25 + 0.1 * sin(t * 0.8)
		for i in dogs.size():
			var r: Node3D = (dogs[i] as Dictionary)["root"]
			var b := gp(-2.0 + i * 4.5, -1.0 + i * 0.6)
			r.position = b + Vector3(0, 0, -3.0 * smoothstep(1.0, 6.0, t))
			r.rotation.y = PI + 0.3 * (i - 1)
			((dogs[i] as Dictionary)["head"] as Node3D).rotation.x = 0.35


# ============================================================ vertical Shorts (Shorts_Plan.md staging, Playbook 0a)
func short_keys(f: Node) -> Array:
	var d: float = f.dur()
	if f.short == "V1b":
		# S20: one dog in the middle third, the footpath above it where the figures pass; slow push to the dog
		var dog: Vector3 = ((dogs[0] as Dictionary)["root"] as Node3D).position
		return [[0.0, dog + Vector3(1.5, 2.2, -8.0), dog + Vector3(0, 1.0, 10.0), 60.0], [d, dog + Vector3(1.0, 1.7, -5.0), dog + Vector3(0, 1.2, 10.0), 56.0]]
	# V1c (S21): the leopard large on the rocks, then a rise past it into the dark using the full height
	var lp: Vector3 = (leopard["root"] as Node3D).position
	return [[0.0, lp + Vector3(3.0, 0.4, -9.0), lp + Vector3(0, 1.0, 0), 58.0], [d * 0.6, lp + Vector3(2.0, 1.2, -6.5), lp + Vector3(0, 1.2, 0), 56.0],
		[d, lp + Vector3(2.0, 16.0, -5.0), lp + Vector3(0, 45.0, 30.0), 62.0]]
