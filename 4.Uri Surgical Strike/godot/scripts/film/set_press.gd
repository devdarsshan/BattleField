extends RefCounted
## Set G: the Delhi press room (S30, S31), matched to the approved Flow still K20: a plain room, a cloth-covered table
## with a cluster of microphones, the national flag on a pole, rows of seated reporters and TV cameras at the back.
## The DGMO is never shown as a likeness: he is only ever seen from behind, over his shoulder (shot list).
## S30: he walks in to the table. S31: he reads a short statement, and on "no questions" turns and walks out.

var gen: Dictionary
var paper: MeshInstance3D
const TABLE_Z := -5.0


func build(f: Node) -> void:
	f.look("day")
	f.env.background_mode = Environment.BG_COLOR
	f.env.background_color = Color(0.2, 0.2, 0.2)
	f.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	f.env.ambient_light_color = Color(0.85, 0.88, 0.9)
	f.env.ambient_light_energy = 0.55
	f.env.fog_enabled = false
	f.sun.light_energy = 0.0
	var m := MB.new()
	m._h = 30
	m.jit = 0.02
	var wall := Color(0.86, 0.82, 0.7)
	m.box(Vector3(0, -0.05, 2.0), Vector3(20.0, 0.1, 22.0), Color(0.55, 0.52, 0.48))       # floor
	m.box(Vector3(0, 0.0, 3.0), Vector3(15.0, 0.02, 15.0), Color(0.35, 0.18, 0.16))        # carpet
	for wz in [-8.88, 12.88]:
		m.box(Vector3(0, 0.55, wz), Vector3(20.0, 1.1, 0.06), Color(0.42, 0.3, 0.2))        # wood wainscot
	for wx in [-9.88, 9.88]:
		m.box(Vector3(wx, 0.55, 2.0), Vector3(0.06, 1.1, 22.0), Color(0.42, 0.3, 0.2))
	m.box(Vector3(0, 2.6, -8.86), Vector3(7.0, 3.2, 0.05), Color(0.16, 0.22, 0.38))       # plain backdrop behind the table
	m.box(Vector3(0, 2.6, -8.83), Vector3(6.6, 2.8, 0.05), Color(0.2, 0.27, 0.45))
	for i in 3:
		m.box(Vector3(-9.86, 2.6, -2.0 + i * 5.0), Vector3(0.05, 2.0, 2.6), Color(0.92, 0.92, 0.88))   # window blinds
		for k in 8:
			m.box(Vector3(-9.82, 1.7 + k * 0.25, -2.0 + i * 5.0), Vector3(0.05, 0.03, 2.6), Color(0.75, 0.75, 0.7))
	for i in 6:
		m.box(Vector3(-6.0 + (i % 3) * 6.0, 4.93, -5.0 + (i / 3) * 9.0), Vector3(2.4, 0.04, 0.6), Color(1.0, 1.0, 0.98))   # light panels
	m.box(Vector3(0, 5.0, 2.0), Vector3(20.0, 0.1, 22.0), Color(0.9, 0.9, 0.88))           # ceiling
	m.box(Vector3(0, 2.5, -9.0), Vector3(20.0, 5.0, 0.2), wall)
	m.box(Vector3(0, 2.5, 13.0), Vector3(20.0, 5.0, 0.2), wall)
	m.box(Vector3(-10.0, 2.5, 2.0), Vector3(0.2, 5.0, 22.0), wall.darkened(0.05))
	m.box(Vector3(10.0, 2.5, 2.0), Vector3(0.2, 5.0, 22.0), wall.darkened(0.05))
	m.box(Vector3(8.4, 1.1, -8.88), Vector3(1.4, 2.2, 0.06), Color(0.42, 0.3, 0.2))        # door
	# the table, its cloth and the microphones
	m.box(Vector3(0, 0.75, TABLE_Z), Vector3(5.0, 0.08, 1.2), Color(0.16, 0.22, 0.38))
	m.box(Vector3(0, 0.38, TABLE_Z + 0.58), Vector3(5.0, 0.75, 0.04), Color(0.2, 0.27, 0.45))      # table skirt
	for lx in [-2.3, 2.3]:
		m.box(Vector3(lx, 0.37, TABLE_Z - 0.4), Vector3(0.08, 0.74, 0.08), Color(0.3, 0.3, 0.3))
	var micc := [Color(0.1, 0.1, 0.1), Color(0.75, 0.15, 0.12), Color(0.15, 0.3, 0.6), Color(0.2, 0.2, 0.22)]
	for i in 9:
		var mp := Vector3(-0.6 + (i % 5) * 0.3, 0.79, TABLE_Z - 0.2 + (i / 5) * 0.15)
		m.cyl(mp, mp + Vector3(0, 0.32, 0.12), 0.012, 0.012, 4, Color(0.15, 0.15, 0.15))
		m.ico(mp + Vector3(0, 0.36, 0.14), 0.045, micc[i % 4], Vector3(1, 1.3, 1), 0.02)
	# the flag on its pole beside the table: saffron, white and green, with the navy wheel as a plain disc
	var fx := 3.6
	m.cyl(Vector3(fx, 0, TABLE_Z - 0.6), Vector3(fx, 2.9, TABLE_Z - 0.6), 0.03, 0.03, 6, Color(0.8, 0.7, 0.4))
	var cols := [Color(1.0, 0.55, 0.15), Color(0.97, 0.97, 0.95), Color(0.1, 0.5, 0.2)]
	for k in 3:
		m.box(Vector3(fx + 0.55, 2.6 - k * 0.24, TABLE_Z - 0.6), Vector3(1.05, 0.24, 0.02), cols[k])
	m.cyl(Vector3(fx + 0.55, 2.36, TABLE_Z - 0.62), Vector3(fx + 0.55, 2.36, TABLE_Z - 0.58), 0.08, 0.08, 12, Color(0.1, 0.12, 0.45), true, true)
	# reporters' chairs; TV cameras on tripods at the back
	for r in 3:
		for c in 8:
			var cp := Vector3(-5.6 + c * 1.6, 0, -1.0 + r * 1.8)
			var ch := Color(0.16, 0.2, 0.32)
			m.box(cp + Vector3(0, 0.46, 0), Vector3(0.52, 0.08, 0.5), ch)                     # seat
			m.box(cp + Vector3(0, 0.82, 0.24), Vector3(0.52, 0.62, 0.06), ch)                 # back
			for lx in [-0.22, 0.22]:
				for lz in [-0.21, 0.21]:
					m.cyl(cp + Vector3(lx, 0, lz), cp + Vector3(lx, 0.44, lz), 0.025, 0.025, 4, Color(0.55, 0.56, 0.58))   # legs
	for i in 4:
		var tp := Vector3(-4.5 + i * 3.0, 0, 6.5)
		for k in 3:
			var a := TAU * k / 3.0
			m.cyl(tp + Vector3(cos(a) * 0.4, 0, sin(a) * 0.4), tp + Vector3(0, 1.4, 0), 0.02, 0.02, 4, Color(0.1, 0.1, 0.1))
		m.box(tp + Vector3(0, 1.6, 0), Vector3(0.3, 0.3, 0.6), Color(0.12, 0.12, 0.13))
	f.mi(f.world, m.commit())
	for i in 6:
		var lt := OmniLight3D.new()
		lt.position = Vector3(-6.0 + (i % 3) * 6.0, 4.7, -5.0 + (i / 3) * 9.0)
		lt.light_color = Color(0.95, 0.97, 1.0)
		lt.light_energy = 1.4
		lt.omni_range = 11.0
		f.world.add_child(lt)
	# reporters, seated, facing the table (-Z)
	for r in 3:
		for c in 8:
			if (r * 8 + c) % 5 == 3:
				continue
			var fig := Soldiers.make(f.world, "reporter", Vector3(-5.6 + c * 1.6, 0, -1.0 + r * 1.8), 0.0, r * 8 + c)
			for sfx in ["L", "R"]:
				(fig["leg" + sfx] as Node3D).rotation.x = 1.55
				(fig["shin" + sfx] as Node3D).rotation.x = -1.5
			(fig["hips"] as Node3D).position.y = 0.52
	# the general: he enters by the door behind the table and stands facing the reporters
	gen = Soldiers.make(f.world, "general", Vector3(8.4, 0, -8.2), 0.0, 0)
	var pm := MB.new()
	pm.box(Vector3.ZERO, Vector3(0.22, 0.01, 0.3), Color(0.97, 0.97, 0.95))
	paper = f.mi(f.world, pm.commit())
	paper.visible = false


## Where the general is at time t: walking in (S30) or out (S31), else standing at the table.
func _gen_at(f: Node, t: float) -> Array:
	var spot := Vector3(0, 0, TABLE_Z - 0.9)
	var door := Vector3(8.4, 0, -8.2)
	if f.beat == "S30":
		var k := smoothstep(1.0, 9.0, t)
		var p := door.lerp(spot + Vector3(1.5, 0, -0.6), k)
		if t > 9.0:
			p = (spot + Vector3(1.5, 0, -0.6)).lerp(spot, smoothstep(9.0, 11.0, t))
		return [p, k < 1.0 or t < 11.0]
	var tq: float = f.t_word("no questions")
	var k2 := smoothstep(tq + 0.5, tq + 6.0, t)
	return [spot.lerp(door, k2), k2 > 0.0 and k2 < 1.0]


func keys(f: Node) -> Array:
	var d: float = f.dur()
	if f.beat == "S30":
		# from the back corner behind the table, push in to over his shoulder as he takes his place
		return [[0.0, Vector3(-6.5, 2.6, -8.3), Vector3(2.0, 1.4, -3.0), 50.0], [d, Vector3(-1.2, 2.25, TABLE_Z - 3.4), Vector3(0.2, 1.2, 1.5), 46.0]]
	return [[0.0, Vector3(-1.2, 2.25, TABLE_Z - 3.4), Vector3(0.2, 1.2, 1.5), 46.0], [d, Vector3(-0.9, 2.2, TABLE_Z - 3.0), Vector3(0.6, 1.3, 1.5), 44.0]]


func update(f: Node, t: float) -> void:
	var r: Array = _gen_at(f, t)
	var p: Vector3 = r[0]
	var walking: bool = r[1]
	var root: Node3D = gen["root"]
	var prev: Vector3 = root.position
	root.position = p
	if walking and (p - prev).length() > 0.0005:
		var dv := p - prev
		root.rotation.y = atan2(-dv.x, -dv.z)
		Soldiers.walk(gen, t * 5.5, 0.35, 0.03)
	else:
		root.rotation.y = PI                          # facing the reporters (+Z), his back to the camera
		Soldiers.walk(gen, 0.0, 0.0, 0.0)
	var reading: bool = f.beat == "S31" and t < f.t_word("no questions") + 0.3
	paper.visible = reading
	if reading:
		(gen["armL"] as Node3D).rotation = Vector3(0.9, 0, -0.2)
		(gen["armR"] as Node3D).rotation = Vector3(0.9, 0, 0.2)
		(gen["foreL"] as Node3D).rotation.x = 0.8
		(gen["foreR"] as Node3D).rotation.x = 0.8
		paper.position = root.position + Vector3(0, 1.22, 0.42)
		paper.rotation.x = -0.6
	else:
		Soldiers.hold(gen)
