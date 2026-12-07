extends RefCounted
## Set A: the flooded Hydaspes at the camps. Beats S01-S04, S09-S13, S41.
## +Z bank: Porus, the elephant line and the Indian army. -Z bank: Alexander's camp.

const N_ELE := 41
const ELE_GAP := 13.0
const LINE_OFF := 6.0

var elephants: Array = []
var smokes: Array = []
var P := Vector3.ZERO          # Porus's head, world space
var LZ := 0.0                  # z of the elephant line at x = 0
var A := Vector3.ZERO          # Alexander's place on the west bank (S04)
var KT := Vector3.ZERO         # the king's tent
var shy: Array = []
var messenger: Node3D
var m_run: MeshInstance3D
var m_stand: MeshInstance3D
var torchmen: Array = []
var column: Node3D
var E3 := [Vector3(-150.0, 60.0, -10.0), Vector3(40.0, 0.0, 20.0)]


func build(f: Node) -> void:
	var b: String = f.beat
	match b:
		"S12": f.look("night")
		"S13": f.look("dusk")
		"S41": f.look("evening")
		_: f.look("rain")
	River.init_noise()
	f.mi(f.world, River.terrain_mesh())
	River.water(f.world)
	River.vegetation(f.world, f.density)
	_elephant_line(f)
	_indian_army(f)
	_camp(f)
	if b != "S41":
		f.add_rain(4200 if b != "S12" and b != "S13" else 2200)
	A = Vector3(-20.0, 0.0, River.west(-20.0) - 2.5)
	A.y = River.height(A.x, A.z)
	match b:
		"S04": _alexander(f)
		"S09": _messenger(f)
		"S11": _grain(f)
		"S12": _torch_riders(f)
		"S13": _double(f)


# ------------------------------------------------------------------ the standing cast
func _line_z(x: float) -> float:
	return River.east(x) + LINE_OFF


func mount(f: Node, e: Dictionary, king: bool, seed: int) -> void:
	f.mi(e["neck"], Troops.figure("mahout", seed))
	var seat: Node3D = e["seat"]
	if king:
		var fig: Node3D = f.hero(seat, "Porus", Vector3(0, -0.9 * f.KING + 0.06, 0.05), 0.0, f.KING)
		f.astride(fig)
		e["king"] = fig
	else:
		f.mi(seat, Troops.figure("rider_bow", seed), Vector3(0, 0.02, -0.1))
		if seed % 3 != 0:
			f.mi(seat, Troops.figure("rider_jav", seed + 1), Vector3(0, -0.03, 0.75))


func _elephant_line(f: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 326
	var mid := N_ELE / 2
	for i in N_ELE:
		var x := (i - mid) * ELE_GAP
		var king := i == mid
		var z := _line_z(x) + (0.0 if king else rng.randf_range(-1.2, 1.2)) - (2.5 if king else 0.0)
		var cloth: int = 3 if king else [0, 1, 0, 2, 1][i % 5]
		var e := Beasts.elephant(f.world, i, cloth, 1.2 if king else rng.randf_range(0.92, 1.04))
		var r: Node3D = e["root"]
		r.position = Vector3(x, River.height(x, z) - 0.05, z)
		r.rotation.y = 0.0 if king else deg_to_rad(rng.randf_range(-7.0, 7.0))
		e["yaw"] = r.rotation.y
		mount(f, e, king, i)
		elephants.append(e)
		if king:
			LZ = z
	var kf: Node3D = elephants[mid]["king"]
	P = kf.global_position + Vector3(0, 1.72 * f.KING * 1.2, 0)


func _indian_army(f: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1326
	var kinds := ["archer", "archer", "sword", "javelin"]
	var lists := {}
	for k in ["archer", "sword", "javelin"]:
		for v in 3:
			lists["%s%d" % [k, v]] = []
	var mid := N_ELE / 2
	for i in N_ELE - 1:
		var x0 := (i - mid) * ELE_GAP + ELE_GAP * 0.5
		for j in 5:
			var x := x0 + rng.randf_range(-2.6, 2.6)
			var z := _line_z(x) + rng.randf_range(0.5, 5.5)
			var key := "%s%d" % [kinds[rng.randi() % 4], rng.randi() % 3]
			(lists[key] as Array).append(River.xf(Vector3(x, River.height(x, z) - 0.03, z), rng.randf_range(0.95, 1.06), rng.randf_range(-0.25, 0.25)))
	var bx := -420.0
	while bx < 420.0:
		var bw := rng.randf_range(34.0, 52.0)
		var rows := 7 + rng.randi() % 3
		var main: String = kinds[rng.randi() % 4]
		for r in rows:
			var x := bx
			while x < bx + bw:
				var px := x + rng.randf_range(-0.35, 0.35)
				var pz := _line_z(px) + 11.0 + r * 1.9 + rng.randf_range(-0.4, 0.4)
				x += rng.randf_range(1.25, 1.6)
				var k: String = main if rng.randf() < 0.82 else kinds[rng.randi() % 4]
				(lists["%s%d" % [k, rng.randi() % 3]] as Array).append(River.xf(Vector3(px, River.height(px, pz) - 0.03, pz), rng.randf_range(0.95, 1.06), rng.randf_range(-0.2, 0.2)))
		bx += bw + rng.randf_range(5.0, 9.0)
	for key in lists:
		var k2: String = key
		River.mm(f.world, Troops.figure(k2.substr(0, k2.length() - 1), int(k2.substr(k2.length() - 1))), lists[key], 0.08)
	var stds: Array = [[], []]
	var sx := -400.0
	while sx < 400.0:
		var z := _line_z(sx) + rng.randf_range(8.0, 12.0)
		if absf(sx) < 18.0:
			sx += 20.0
			continue
		stds[rng.randi() % 2].append(River.xf(Vector3(sx, River.height(sx, z), z), rng.randf_range(0.95, 1.15), rng.randf_range(-0.4, 0.4)))
		sx += rng.randf_range(22.0, 34.0)
	River.mm(f.world, Troops.standard(0), stds[0], 0.05)
	River.mm(f.world, Troops.standard(1), stds[1], 0.05)
	if f.beat == "S12" or f.beat == "S13":
		for i in 9:
			var fx := -200.0 + i * 50.0
			var fz := _line_z(fx) + 34.0
			f.fire(f.world, Vector3(fx, River.height(fx, fz), fz), 2.6, 10.0 if i % 2 == 0 else 0.0)


func _camp(f: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 2326
	var tents: Array = [[], []]
	var men: Array = [[], [], [], []]
	var horses: Array = [[], []]
	var sacks: Array = []
	var smat: StandardMaterial3D = f.smoke_mat(0.36)
	var smb := MB.new()
	smb._h = 71
	for k in 8:
		smb.ico(Vector3(k * 0.3 + smb.rnd() * 0.6, 1.5 + k * 2.6, smb.rnd() * 0.8), 0.55 + k * 0.28, Color(0.5, 0.5, 0.52), Vector3(1.0, 1.25, 1.0), 0.2)
	var smoke_mesh := smb.commit()
	var dark: bool = f.beat == "S12" or f.beat == "S13"
	var x := -330.0
	var fi := 0
	while x < 330.0:
		for row in 5:
			var px := x + rng.randf_range(-3.0, 3.0)
			var pz := River.west(px) - 26.0 - row * 21.0 + rng.randf_range(-3.0, 3.0)
			if absf(px + 20.0) < 16.0 and row == 1:
				continue
			tents[rng.randi() % 2].append(River.xf(Vector3(px, River.height(px, pz) - 0.05, pz), rng.randf_range(1.3, 1.7), rng.randf_range(-0.25, 0.25)))
		var fx := x + 7.0
		var fz := River.west(fx) - rng.randf_range(10.0, 17.0) - (30.0 if fi % 3 == 2 else 0.0)
		var fp := Vector3(fx, River.height(fx, fz), fz)
		f.fire(f.world, fp, rng.randf_range(2.6, 3.6), (22.0 if dark else 14.0) if fi % 2 == 0 else 0.0)
		if fi % 2 == 0:
			var smi: MeshInstance3D = f.mi(f.world, smoke_mesh, fp + Vector3(0, 1.0, 0), 0.0, rng.randf_range(1.0, 1.5))
			smi.material_override = smat
			smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			smokes.append({"mi": smi, "ph": rng.randf() * TAU})
		for j in 7:
			var an := rng.randf() * TAU
			var mp := fp + Vector3(cos(an), 0, sin(an)) * rng.randf_range(2.2, 5.5)
			men[rng.randi() % 4].append(River.xf(Vector3(mp.x, River.height(mp.x, mp.z) - 0.03, mp.z), 1.0, atan2(fp.x - mp.x, fp.z - mp.z) + PI))
		for j in 4:
			var hx := fx + rng.randf_range(-9.0, 9.0)
			var hz := River.west(hx) - rng.randf_range(4.0, 9.0)
			if absf(hx + 20.0) < 12.0:
				continue                                     # the water's edge by the king's tent stays clear (S04)
			men[rng.randi() % 4].append(River.xf(Vector3(hx, River.height(hx, hz) - 0.03, hz), 1.0, PI + rng.randf_range(-0.4, 0.4)))
		for j in 3:
			var hx2 := x + rng.randf_range(-8.0, 8.0)
			var hz2 := River.west(hx2) - 38.0 - rng.randf_range(0.0, 60.0)
			horses[rng.randi() % 2].append(River.xf(Vector3(hx2, River.height(hx2, hz2) - 0.03, hz2), 1.0, rng.randf() * TAU))
		if fi % 4 == 1:
			var sz := River.west(x) - 20.0
			sacks.append(River.xf(Vector3(x - 6.0, River.height(x - 6.0, sz), sz), 1.4, rng.randf() * TAU))
		fi += 1
		x += rng.randf_range(15.0, 21.0)
	River.mm(f.world, Troops.tent(0), tents[0], 0.07)
	River.mm(f.world, Troops.tent(1), tents[1], 0.07)
	var kz := River.west(-20.0) - 48.0
	KT = Vector3(-20.0, River.height(-20.0, kz) - 0.05, kz)
	f.mi(f.world, Troops.tent(2), KT, PI / 2.0)
	River.mm(f.world, Troops.figure("mac", 0), men[0], 0.06)
	River.mm(f.world, Troops.figure("mac", 1), men[1], 0.06)
	River.mm(f.world, Troops.figure("mac_cloak", 0), men[2], 0.06)
	River.mm(f.world, Troops.figure("mac_cloak", 1), men[3], 0.06)
	River.mm(f.world, Beasts.horse_mesh(Color(0.42, 0.27, 0.16)), horses[0], 0.1)
	River.mm(f.world, Beasts.horse_mesh(Color(0.2, 0.15, 0.12)), horses[1], 0.1)
	River.mm(f.world, Troops.sacks(), sacks, 0.06)


# ------------------------------------------------------------------ beat extras
func _alexander(f: Node) -> void:
	# S04: Alexander on Bucephalus at the water's edge, looking across; cavalry horses shy at the elephants' smell
	f.rider(f.world, "Alexander", Color(0.09, 0.08, 0.09), A, PI, true, Kit.hero_gear(false, Kit.BLUE))
	var rng := RandomNumberGenerator.new()
	rng.seed = 404
	for i in 6:
		var x := A.x + (-16.0 + i * 5.5 if i < 3 else 7.0 + (i - 3) * 5.5)
		var z := River.west(x) - rng.randf_range(4.5, 7.5)
		var root := Node3D.new()
		root.position = Vector3(x, River.height(x, z), z)
		root.rotation.y = PI + rng.randf_range(-0.5, 0.5)
		f.world.add_child(root)
		f.mi(root, Beasts.horse_mesh([Color(0.42, 0.27, 0.16), Color(0.62, 0.5, 0.36), Color(0.3, 0.2, 0.14)][i % 3], false, 0, Kit.BLUE if i % 2 == 0 else Color(0, 0, 0, 0)))
		f.mi(f.world, Troops.figure("mac_cloak", i % 2), root.position + Vector3(1.3, 0, 0.6), PI + 0.6)
		shy.append({"root": root, "ph": rng.randf() * TAU, "yaw": root.rotation.y})
	for i in 5:
		var gx := A.x - 5.0 + i * 2.6
		f.mi(f.world, Troops.figure("mac", i % 2), Vector3(gx, River.height(gx, A.z - 6.0), A.z - 6.0 - (i % 2) * 1.2), PI)


func _messenger(f: Node) -> void:
	# S09: a rider reaches the bank and calls across
	messenger = Node3D.new()
	f.world.add_child(messenger)
	m_run = f.mi(messenger, Kit.cavalry("companion", 1, 1))
	m_stand = f.mi(messenger, Kit.cavalry("companion", 0, 1))
	var fm := MB.new()
	fm.cyl(Vector3(-0.3, 1.9, 0.2), Vector3(-0.3, 4.3, 0.2), 0.025, 0.025, 4, Kit.WOOD, false, false)
	fm.quad(Vector3(-0.3, 4.3, 0.2), Vector3(-0.3, 3.5, 0.2), Vector3(-0.3, 3.55, 1.5), Vector3(-0.3, 4.25, 1.4), Color(0.96, 0.95, 0.9))
	f.mi(messenger, fm.commit())


var grain_caps: Array = []     # S11: top layers that land on the stacks one after another
var grain_carts: Array = []
var grain_porters: Array = []


func _sack_layers(m: MB, nx: int, nz: int, tiers: int, y0: float, hide: bool) -> void:
	# neat stepped stack of individual sacks (about 1.0 x 0.5 x 0.7 m each), optional hide over the top
	var y := y0
	for k in tiers:
		var cx := nx - k
		var cz := maxi(nz - k / 2, 1)
		for i in cx:
			for j in cz:
				var c := Color(0.72, 0.52, 0.28).darkened(m.rnd() * 0.18)
				m.box(Vector3((i - (cx - 1) * 0.5) * 1.02, y + 0.26, (j - (cz - 1) * 0.5) * 0.74), Vector3(0.96, 0.5, 0.68), c)
		y += 0.5
	if hide:
		var w := (nx - tiers + 1) * 1.02 + 0.5
		m.box(Vector3(0, y + 0.05, 0), Vector3(w, 0.12, nz * 0.74 + 0.4), Color(0.46, 0.3, 0.18))


func _grain(f: Node) -> void:
	# S11: grain carted in from every side, stacked in neat piles higher than the tents where the far bank can see it.
	# Stacks stand in the open ground between the bank and the first tent row; carts and porters keep bringing more.
	var rng := RandomNumberGenerator.new()
	rng.seed = 1111
	var base := MB.new()
	base._h = 1112
	_sack_layers(base, 9, 5, 5, 0.0, false)
	var base_mesh := base.commit()
	var cap := MB.new()
	cap._h = 1113
	_sack_layers(cap, 4, 3, 3, 0.0, true)
	var cap_mesh := cap.commit()
	var i := 0
	var x := -120.0
	while x < 40.0:
		for row in 2:
			var px := x + rng.randf_range(-1.5, 1.5) + row * 12.0
			var pz := River.west(px) - 12.0 - row * 13.0
			var p := Vector3(px, River.height(px, pz) - 0.05, pz)
			var yaw := rng.randf_range(-0.12, 0.12)
			f.mi(f.world, base_mesh, p, yaw, 2.3)
			var cn := Node3D.new()
			f.world.add_child(cn)
			f.mi(cn, cap_mesh, Vector3.ZERO, 0.0, 2.3)
			cn.rotation.y = yaw
			grain_caps.append({"n": cn, "p": p + Vector3(0, 5 * 0.5 * 2.3, 0), "t0": 1.0 + rng.randf() * 12.0})
		i += 1
		x += rng.randf_range(24.0, 30.0)
	# ox carts rolling in along the lane behind the stacks
	for k in 9:
		var cnode := Node3D.new()
		f.world.add_child(cnode)
		f.mi(cnode, Kit.cart(), Vector3.ZERO, PI / 2.0, 1.3)
		f.mi(cnode, Troops.sacks(), Vector3(0, 1.0, 0), PI / 2.0, 0.8)
		grain_carts.append({"n": cnode, "x0": -170.0 + k * 24.0 + rng.randf_range(-4.0, 4.0), "lane": -30.0 - (k % 2) * 3.0})
	# porters with a sack on the shoulder, shuttling from the carts to the stacks
	var sack := MB.new()
	sack._h = 1114
	sack.ico(Vector3(0.0, 1.95, 0.0), 0.36, Color(0.78, 0.66, 0.44), Vector3(1.3, 0.75, 0.9), 0.1)
	var sack_mesh := sack.commit()
	for k in 46:
		var pn := Node3D.new()
		f.world.add_child(pn)
		f.mi(pn, Troops.figure("mac" if k % 3 else "mac_cloak", k % 2))
		f.mi(pn, sack_mesh)
		grain_porters.append({"n": pn, "x": -115.0 + rng.randf() * 150.0, "ph": rng.randf() * TAU, "sp": rng.randf_range(0.18, 0.26)})


func _grain_update(t: float) -> void:
	for c in grain_caps:
		var n: Node3D = c["n"]
		var u := smoothstep(c["t0"], c["t0"] + 0.9, t)
		n.visible = u > 0.0
		n.position = c["p"] + Vector3(0, 6.0 * (1.0 - u), 0)
	for c in grain_carts:
		var n2: Node3D = c["n"]
		var cx: float = c["x0"] + t * 3.2
		var cz: float = River.west(cx) + c["lane"]
		n2.position = Vector3(cx, River.height(cx, cz) + absf(sin(t * 4.0 + c["x0"])) * 0.05, cz)
	for p in grain_porters:
		var pn: Node3D = p["n"]
		var s: float = sin(t * p["sp"] * TAU + p["ph"])                 # -1 at the carts, +1 at the stacks
		var px: float = p["x"] + t * 0.4
		var pz: float = River.west(px) - 22.0 + s * 7.0
		pn.position = Vector3(px, River.height(px, pz) + absf(sin(t * 8.0 + p["ph"])) * 0.08, pz)
		pn.rotation.y = 0.0 if cos(t * p["sp"] * TAU + p["ph"]) > 0.0 else PI


func _torch_riders(f: Node) -> void:
	# S12: horsemen gallop along the bank at night with torches, shouting, as if about to cross
	for i in 10:
		var r := Node3D.new()
		f.world.add_child(r)
		f.mi(r, Kit.cavalry("companion", 1, i))
		f.torch(r, Vector3(-0.45, 3.3, -0.2), 7.0 if i % 2 == 0 else 0.0)
		torchmen.append({"root": r, "lag": i * 6.5 + (i % 3) * 1.5, "zoff": -6.0 - (i % 3) * 2.2, "ph": i * 1.3})


func _double(f: Node) -> void:
	# S13: Attalus in the king's robes stays by the royal tent; the real column slips away upstream in the dusk
	var at := KT + Vector3(0, 0.05, 9.5)
	f.hero(f.world, "Attalus", at, PI, 1.05, Kit.hero_gear(false, Color(0.42, 0.12, 0.5), false))
	f.fire(f.world, KT + Vector3(8.0, 0, 12.0), 2.4, 16.0, 26.0)
	for i in 4:
		f.mi(f.world, Troops.figure("mac", i % 2), KT + Vector3(-6.0 + i * 4.0, 0, 7.0 + (i % 2)), PI)
	column = Node3D.new()
	f.world.add_child(column)
	var foot: Array = [[], []]
	var horse: Array = [[], []]
	var rng := RandomNumberGenerator.new()
	rng.seed = 1313
	for i in 260:
		var cx := -150.0 + (i / 4) * 2.1 + rng.randf_range(-0.4, 0.4)
		var cz := River.west(0.0) - 150.0 - (i % 4) * 1.5 + rng.randf_range(-0.3, 0.3)
		foot[i % 2].append(River.xf(Vector3(cx, River.height(cx, cz), cz), 1.0, PI / 2.0))
	for i in 60:
		var cx2 := 0.0 + (i / 3) * 4.2
		var cz2 := River.west(0.0) - 151.0 - (i % 3) * 2.4
		horse[i % 2].append(River.xf(Vector3(cx2, River.height(cx2, cz2), cz2), 1.0, PI / 2.0))
	River.mm(column, Troops.figure("mac", 0), foot[0], 0.05)
	River.mm(column, Troops.figure("mac", 1), foot[1], 0.05)
	River.mm(column, Kit.cavalry("companion", 0, 0), horse[0], 0.05)
	River.mm(column, Kit.cavalry("companion", 0, 1), horse[1], 0.05)


# ------------------------------------------------------------------ cameras
func keys(f: Node) -> Array:
	var camp := Vector3(-20.0, 6.0, River.west(-20.0) - 20.0)
	var w0 := River.west(0.0)
	var k: Array = []
	match f.beat:
		"S01":
			k = [
				[0.0, Vector3(-23.0, 2.5, LZ - 13.0), Vector3(2.0, 3.6, LZ + 1.0), 46.0],
				[4.6, Vector3(-19.0, 2.9, LZ - 12.5), P + Vector3(0.0, -2.5, 0.0), 42.0],
				[8.4, Vector3(-12.0, 4.8, LZ - 11.0), P + Vector3(0.0, -1.2, 0.0), 40.0],
				[10.6, Vector3(-14.0, 7.5, LZ + 3.0), P + Vector3(0.0, -1.5, -4.0), 40.0],
				[12.6, Vector3(-10.0, 9.0, LZ + 12.0), Vector3(-4.0, 3.0, LZ - 50.0), 40.0],
				[15.3, Vector3(-7.0, 10.5, LZ + 22.0), camp + Vector3(6.0, -14.0, 60.0), 40.0],
			]
		"S02":
			k = [
				[0.0, Vector3(-7.0, 10.5, LZ + 22.0), camp + Vector3(6.0, -14.0, 60.0), 40.0],
				[4.0, Vector3(44.0, 5.0, LZ - 12.0), Vector3(28.0, 3.6, LZ + 1.0), 42.0],
				[9.2, Vector3(18.0, 4.2, LZ - 11.0), Vector3(4.0, 4.8, LZ), 40.0],
				[12.4, P + Vector3(6.5, -0.4, -9.5), P + Vector3(0.0, -0.3, 0.0), 34.0],
				[19.3, P + Vector3(4.2, 0.0, -7.2), P + Vector3(0.0, -0.1, 0.0), 32.0],
			]
		"S03":      # crane up and back: both banks and the river between
			k = [
				[0.0, P + Vector3(4.2, 0.0, -7.2), P + Vector3(0.0, -0.1, 0.0), 32.0],
				[5.0, P + Vector3(8.0, 7.0, -26.0), P + Vector3(0.0, -2.5, 0.0), 40.0],
				[12.5, Vector3(-95.0, 44.0, 8.0), Vector3(20.0, 0.0, 30.0), 46.0],
				[21.1, E3[0], E3[1], 46.0],
			]
		"S04":      # down to Alexander at the water's edge
			var ah := A + Vector3(0, 2.75, 0)
			k = [
				[0.0, E3[0], E3[1], 46.0],
				[6.0, A + Vector3(-12.0, 6.0, 30.0), ah, 40.0],
				[12.0, A + Vector3(-6.0, 2.6, 12.5), ah + Vector3(0, -0.4, 0), 36.0],
				[20.1, A + Vector3(-3.6, 2.5, 8.0), ah, 32.0],
			]
		"S09":      # the rider gallops to the bank; then across to the answer
			var ta: float = f.t_word("Armed")
			k = [
				[0.0, Vector3(-74.0, 2.8, w0 + 9.0), Vector3(-82.0, 2.0, w0 - 5.0), 42.0],
				[6.5, Vector3(-36.0, 2.8, w0 + 10.0), Vector3(-24.0, 2.0, w0 - 5.0), 42.0],
				[ta - 1.2, Vector3(-30.0, 3.4, w0 + 4.0), Vector3(-10.0, 3.0, LZ), 30.0],
				[f.dur(), Vector3(-26.0, 4.2, w0 + 14.0), Vector3(0.0, 4.5, LZ), 15.0],
			]
		"S10":      # the river itself, wide and fast
			k = [
				[0.0, Vector3(-270.0, 32.0, -30.0), Vector3(-80.0, 0.0, 30.0), 46.0],
				[f.dur(), Vector3(-110.0, 15.0, -6.0), Vector3(110.0, 2.0, 70.0), 46.0],
			]
		"S11":      # high tilted glide over the grain depot (never through the camp), ending on the far bank watching
			k = [
				[0.0, Vector3(-175.0, 46.0, w0 - 72.0), Vector3(-95.0, 0.0, w0 - 2.0), 44.0],
				[8.0, Vector3(-105.0, 44.0, w0 - 74.0), Vector3(-25.0, 0.0, w0 + 6.0), 44.0],
				[f.dur(), Vector3(-45.0, 42.0, w0 - 72.0), Vector3(35.0, 0.0, (w0 + LZ) * 0.5), 44.0],
			]
		"S12":      # night: with the torch riders, then across to the elephants that stop answering
			var te: float = f.t_word("Each time")
			var xe := -150.0 + 12.0 * te
			k = [
				[0.0, Vector3(-150.0, 2.8, w0 + 9.0), Vector3(-134.0, 2.2, w0 - 7.0), 44.0],
				[te, Vector3(xe, 3.0, w0 + 9.0), Vector3(xe + 16.0, 2.2, w0 - 7.0), 44.0],
				[te + 3.0, Vector3(xe + 14.0, 7.0, w0 + 22.0), Vector3(xe + 34.0, 3.5, LZ), 26.0],
				[f.dur(), Vector3(xe + 20.0, 8.0, w0 + 34.0), Vector3(xe + 38.0, 4.0, LZ), 15.0],
			]
		"S13":      # dusk: the double by the tent, then the column leaving
			var at := KT + Vector3(0, 0.05, 9.5)
			var tl: float = f.t_word("about to leave")
			k = [
				[0.0, at + Vector3(3.2, 1.9, 6.5), at + Vector3(0, 1.5, 0), 34.0],
				[8.0, at + Vector3(-5.0, 2.2, 5.5), at + Vector3(0, 1.5, 0), 36.0],
				[tl, at + Vector3(-12.0, 9.0, 4.0), Vector3(-10.0, 1.0, w0 - 150.0), 40.0],
				[f.dur(), Vector3(-30.0, 18.0, w0 - 110.0), Vector3(40.0, 0.0, w0 - 156.0), 44.0],
			]
		"S41":      # the echo of the hook, in evening light; rise and glide east
			k = [
				[0.0, Vector3(-23.0, 2.5, LZ - 13.0), Vector3(2.0, 3.6, LZ + 1.0), 46.0],
				[6.5, Vector3(-16.0, 10.0, LZ - 24.0), Vector3(6.0, 3.0, LZ + 20.0), 46.0],
				[f.dur() + 3.0, Vector3(0.0, 62.0, LZ - 10.0), Vector3(40.0, 0.0, LZ + 420.0), 50.0],
			]
	return k


# ------------------------------------------------------------------ motion
func update(f: Node, t: float) -> void:
	var g: float = f.gt(t)
	var b: String = f.beat
	for e in elephants:
		Beasts.idle(e, g)
	var kf: Node3D = elephants[N_ELE / 2]["king"]
	kf.get_node("body").rotation.y = sin(g * 0.3) * 0.08
	for s in smokes:
		var smi: MeshInstance3D = s["mi"]
		smi.rotation.y = sin(g * 0.2 + s["ph"]) * 0.3
		smi.scale.y = smi.scale.x * (1.0 + 0.08 * sin(g * 0.5 + s["ph"]))
	match b:
		"S11":
			_grain_update(t)
		"S04":
			var ts: float = f.t_word("horses will not")
			var k := smoothstep(ts - 0.6, ts + 0.6, t)
			for h in shy:
				var r: Node3D = h["root"]
				var w := sin(t * 5.0 + h["ph"])
				r.rotation.x = -maxf(0.0, w) * 0.4 * k
				r.rotation.y = h["yaw"] + sin(t * 1.7 + h["ph"]) * 0.25 * k
		"S09":
			var w0 := River.west(0.0)
			var u := smoothstep(0.0, 6.8, t)
			var x := lerpf(-84.0, -24.0, u)
			var z := w0 - 5.0 + (River.cz(x) - River.cz(0.0))
			var moving := t < 6.6
			messenger.position = Vector3(x, River.height(x, z) + (absf(sin(t * 9.0)) * 0.12 if moving else 0.0), z)
			messenger.rotation.y = -PI / 2.0 if moving else lerp_angle(-PI / 2.0, PI, smoothstep(6.6, 7.6, t))
			m_run.visible = moving
			m_stand.visible = not moving
			var ta: float = f.t_word("Armed")
			var up := smoothstep(ta - 0.2, ta + 0.9, t)
			for e in elephants:
				Beasts.trunk_up(e, up)
		"S12":
			var w1 := River.west(0.0)
			for tm in torchmen:
				var r2: Node3D = tm["root"]
				var x2: float = -134.0 + 12.0 * t - float(tm["lag"])
				var z2: float = w1 + float(tm["zoff"]) + (River.cz(x2) - River.cz(0.0))
				r2.position = Vector3(x2, River.height(x2, z2) + absf(sin(t * 9.0 + tm["ph"])) * 0.14, z2)
				r2.rotation.y = -PI / 2.0
			var te: float = f.t_word("Each time")
			var tq: float = f.t_word("After a while")
			var stir := smoothstep(te - 1.0, te + 0.5, t) * (1.0 - smoothstep(tq, tq + 1.5, t))
			for e in elephants:
				var er: Node3D = e["root"]
				er.rotation.y = float(e["yaw"]) + sin(g * 0.9 + e["ph"]) * 0.35 * stir
				if stir > 0.05:
					Beasts.walk(e, g, 0.7, 0.2 * stir)
		"S13":
			column.position.x = 2.4 * t
