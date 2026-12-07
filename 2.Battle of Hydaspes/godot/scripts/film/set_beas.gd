extends RefCounted
## Set I: the camp on the Hyphasis (Beas). Beats S33-S35: seventy days of rain, worn-out men, the closed royal tent,
## then twelve altars on the bank and the army turning back west. Uses the river terrain; the far bank (+Z) is empty.

var KT := Vector3.ZERO
var army: Node3D
var coenus: Node3D


func build(f: Node) -> void:
	f.look("rain")
	f.env.fog_density = 0.0022
	River.init_noise()
	f.mi(f.world, River.terrain_mesh())
	River.water(f.world)
	River.vegetation(f.world, f.density)
	f.add_rain(5200 if f.beat != "S35" else 3000)
	var w0 := River.west(0.0)
	var rng := RandomNumberGenerator.new()
	rng.seed = 3300
	var tents: Array = [[], []]
	var men: Array = [[], [], [], []]
	var x := -260.0
	var i := 0
	while x < 260.0:
		for row in 4:
			var px := x + rng.randf_range(-4.0, 4.0)
			var pz := River.west(px) - 30.0 - row * 22.0 + rng.randf_range(-4.0, 4.0)
			if absf(px) < 22.0 and row < 2:
				continue
			# ragged: tents lean and sag
			var bs := Basis(Vector3.UP, rng.randf_range(-0.5, 0.5)) * Basis(Vector3.BACK, rng.randf_range(-0.16, 0.16))
			tents[rng.randi() % 2].append(Transform3D(bs.scaled(Vector3(1.4, rng.randf_range(0.8, 1.2), 1.4)), Vector3(px, River.height(px, pz) - 0.1, pz)))
			for j in 5:
				var mp := Vector3(px + rng.randf_range(-6.0, 6.0), 0, pz + rng.randf_range(5.0, 12.0))
				men[rng.randi() % 4].append(River.xf(Vector3(mp.x, River.height(mp.x, mp.z) - 0.03, mp.z), 1.0, rng.randf() * TAU))
		if i % 3 == 0:
			var fz := River.west(x) - 18.0
			f.fire(f.world, Vector3(x + 8.0, River.height(x + 8.0, fz), fz), 1.5, 7.0, 18.0)
		x += rng.randf_range(16.0, 22.0)
		i += 1
	River.mm(f.world, Troops.tent(0), tents[0], 0.1)
	River.mm(f.world, Troops.tent(1), tents[1], 0.1)
	River.mm(f.world, Troops.figure("mac", 0), men[0], 0.06)
	River.mm(f.world, Troops.figure("mac", 1), men[1], 0.06)
	River.mm(f.world, Troops.figure("mac_cloak", 0), men[2], 0.06)
	River.mm(f.world, Troops.figure("mac_cloak", 1), men[3], 0.06)
	KT = Vector3(0.0, River.height(0.0, w0 - 46.0) - 0.05, w0 - 46.0)
	f.mi(f.world, Troops.tent(2), KT, PI / 2.0)
	match f.beat:
		"S34":
			# Coenus speaks for the men, in front of the king and his officers
			f.hero(f.world, "Alexander", KT + Vector3(0, 0.05, 10.0), PI, 1.0, Kit.hero_gear(false, Kit.BLUE))
			coenus = f.hero(f.world, "Coenus", KT + Vector3(1.5, 0.05, 17.0), 0.0, 1.0, Kit.hero_gear(false, Kit.BLUE))
			var ring: Array = [[], []]
			for k in 150:
				var an := deg_to_rad(-70.0 + (k % 50) * 2.8)
				var rr := 12.0 + (k / 50) * 1.8
				var c := KT + Vector3(1.5 + sin(an) * rr, 0.0, 17.0 + cos(an) * rr)
				ring[k % 2].append(River.xf(Vector3(c.x, River.height(c.x, c.z), c.z), 1.0, an))
			River.mm(f.world, Troops.figure("mac", 0), ring[0], 0.06)
			River.mm(f.world, Troops.figure("mac_cloak", 1), ring[1], 0.06)
		"S35":
			# twelve tall altars on the bank; the army turns back west
			for k in 12:
				var ax := -110.0 + k * 20.0
				var az := River.west(ax) - 12.0
				f.mi(f.world, Kit.altar(), Vector3(ax, River.height(ax, az) - 0.2, az), 0.0, 0.9)
			army = Node3D.new()
			f.world.add_child(army)
			var foot: Array = [[], []]
			var cav: Array = [[], []]
			for k in 700:
				var cx := -200.0 + (k % 70) * 5.6 + rng.randf_range(-0.6, 0.6)
				var cz := w0 - 150.0 - (k / 70) * 2.4 + rng.randf_range(-0.4, 0.4)
				foot[k % 2].append(River.xf(Vector3(cx, River.height(cx, cz), cz), 1.0, 0.0))
			for k in 80:
				var cx2 := -190.0 + (k % 40) * 9.6
				var cz2 := w0 - 182.0 - (k / 40) * 5.0
				cav[k % 2].append(River.xf(Vector3(cx2, River.height(cx2, cz2), cz2), 1.0, 0.0))
			River.mm(army, Troops.figure("mac", 0), foot[0], 0.05)
			River.mm(army, Troops.figure("mac", 1), foot[1], 0.05)
			River.mm(army, Kit.cavalry("companion", 0, 0), cav[0], 0.05)
			River.mm(army, Kit.cavalry("companion", 0, 1), cav[1], 0.05)


func keys(f: Node) -> Array:
	var d: float = f.dur()
	var w0 := River.west(0.0)
	match f.beat:
		"S33":
			return [[0.0, Vector3(-150.0, 4.0, w0 - 8.0), Vector3(-100.0, 2.0, w0 - 52.0), 44.0], [d, Vector3(-44.0, 5.0, w0 - 10.0), Vector3(8.0, 2.4, w0 - 54.0), 44.0]]
		"S34":
			var tc: float = f.t_word("shuts himself")
			return [[0.0, KT + Vector3(12.0, 3.0, 26.0), KT + Vector3(1.0, 1.6, 14.0), 40.0], [tc, KT + Vector3(5.0, 2.6, 22.0), KT + Vector3(0.5, 1.6, 12.0), 38.0], [tc + 4.5, KT + Vector3(0.0, 3.0, 16.0), KT + Vector3(0.0, 2.6, 0.0), 34.0], [d, KT + Vector3(-18.0, 16.0, 46.0), KT + Vector3(0.0, 1.0, 6.0), 44.0]]
		"S35":
			return [[0.0, Vector3(-150.0, 5.0, w0 + 14.0), Vector3(-90.0, 8.0, w0 - 12.0), 44.0], [9.0, Vector3(-40.0, 22.0, w0 + 30.0), Vector3(10.0, 8.0, w0 - 14.0), 44.0], [d, Vector3(20.0, 60.0, w0 + 40.0), Vector3(0.0, 0.0, w0 - 190.0), 46.0]]
	return []


func update(f: Node, t: float) -> void:
	match f.beat:
		"S34":
			var g: float = f.gt(t)
			(coenus.get_node("body/armR") as Node3D).rotation.x = 0.9 + 0.5 * sin(g * 1.3)
			(coenus.get_node("body") as Node3D).rotation.y = sin(g * 0.7) * 0.2
		"S35":
			army.position.z = -2.2 * t
