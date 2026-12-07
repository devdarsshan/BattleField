extends RefCounted
## Asset sheet: godot res://film.tscn -- --test=kit --stills=0 --out=DIR

var elephants: Array = []


func build(f: Node) -> void:
	f.look("day")
	var gm := MB.new()
	gm.quad(Vector3(-80, 0, -80), Vector3(80, 0, -80), Vector3(80, 0, 80), Vector3(-80, 0, 80), Color(0.3, 0.5, 0.16))
	f.mi(f.world, gm.commit())
	var e := Beasts.elephant(f.world, 3, 3, 1.2)
	(e["root"] as Node3D).position = Vector3(-11, 0, 2)
	(e["root"] as Node3D).rotation.y = deg_to_rad(-25)
	elephants.append(e)
	f.rider(f.world, "Alexander", Color(0.09, 0.08, 0.09), Vector3(-4.5, 0, -3), deg_to_rad(-30), true, Kit.hero_gear(false, Kit.BLUE))
	f.rider(f.world, "Coenus", Color(0.42, 0.27, 0.16), Vector3(-1.5, 0, -3), deg_to_rad(-30), false, Kit.hero_gear(true, Kit.BLUE))
	f.hero(f.world, "Taxiles", Vector3(1.0, 0, -4), deg_to_rad(-15))
	f.hero(f.world, "Meroes", Vector3(2.2, 0, -4), deg_to_rad(-15))
	f.hero(f.world, "Attalus", Vector3(3.4, 0, -4), deg_to_rad(-15))
	f.hero(f.world, "PorusSon", Vector3(4.6, 0, -4), deg_to_rad(-15))
	f.hero(f.world, "Porus", Vector3(6.0, 0, -4), deg_to_rad(-15), 1.2)
	f.mi(f.world, Kit.cavalry("companion", 1, 0), Vector3(-3, 0, 3), deg_to_rad(-40))
	f.mi(f.world, Kit.cavalry("indian", 0, 1), Vector3(0.5, 0, 3), deg_to_rad(-40))
	f.mi(f.world, Kit.chariot(0), Vector3(6, 0, 4), deg_to_rad(-40))
	for i in 5:
		f.mi(f.world, Kit.phalangite_low(i), Vector3(10.0 + i * 0.9, 0, -2), deg_to_rad(-30))
		f.mi(f.world, Troops.figure("mac", i % 2), Vector3(10.0 + i * 0.9, 0, -0.5), deg_to_rad(-30))
	f.mi(f.world, Kit.cart(), Vector3(13, 0, 5), 0.5)
	f.mi(f.world, Kit.boat(), Vector3(-4, 0, 9), 0.3)
	f.mi(f.world, Kit.altar(), Vector3(22, 0, 14))
	f.mi(f.world, Kit.gate(), Vector3(-26, 0, 22), PI)


func keys(_f: Node) -> Array:
	return [[0.0, Vector3(1.5, 3.6, -15.0), Vector3(1.5, 1.6, 0), 44.0], [100.0, Vector3(1.5, 3.6, -15.0), Vector3(1.5, 1.6, 0), 44.0]]


func update(_f: Node, t: float) -> void:
	for e in elephants:
		Beasts.idle(e, t)
