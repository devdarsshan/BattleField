extends RefCounted
## Set F: the kit tent (S17, S19), matched to the approved Flow still K11: inside a lamplit olive canvas tent at night,
## rifles, grenades, Carl Gustaf tubes and packs laid out on a dark groundsheet; commandos kneeling at the edges.
## S17: two groups (4 Para and 9 Para, labels in the edit). S19: a gunner stands and lifts the Carl Gustaf onto his
## shoulder; the others stand and swing their packs on.

var crew: Array = []
var gunner: Dictionary
var lamp: OmniLight3D


func build(f: Node) -> void:
	f.look("candle")
	f.env.ambient_light_color = Color(0.5, 0.42, 0.34)
	f.env.ambient_light_energy = 0.55
	f.env.tonemap_exposure = 1.05
	var m := MB.new()
	m._h = 1717
	m.jit = 0.05
	var cv := Camp.CANVAS
	# tent shell: floor, two long walls, sloped roof, back wall; open toward -Z (the camera side)
	m.box(Vector3(0, -0.05, 0), Vector3(12.0, 0.1, 9.0), Color(0.3, 0.25, 0.18))
	for sd in [-1.0, 1.0]:
		m.quad(Vector3(6.0 * sd, 0, -4.5), Vector3(6.0 * sd, 0, 4.5), Vector3(6.0 * sd, 1.8, 4.5), Vector3(6.0 * sd, 1.8, -4.5), cv.darkened(0.15))
		m.quad(Vector3(6.0 * sd, 1.8, -4.5), Vector3(6.0 * sd, 1.8, 4.5), Vector3(0, 3.8, 4.5), Vector3(0, 3.8, -4.5), cv)
	m.quad(Vector3(-6.0, 0, 4.5), Vector3(6.0, 0, 4.5), Vector3(6.0, 1.8, 4.5), Vector3(-6.0, 1.8, 4.5), cv.darkened(0.2))
	m.tri(Vector3(-6.0, 1.8, 4.5), Vector3(6.0, 1.8, 4.5), Vector3(0, 3.8, 4.5), cv.darkened(0.2))
	m.cyl(Vector3(0, 0, 0), Vector3(0, 3.8, 0), 0.07, 0.06, 6, Color(0.35, 0.25, 0.15))      # centre pole
	m.box(Vector3(0, 0.02, 0.4), Vector3(7.0, 0.04, 4.0), Color(0.13, 0.15, 0.1))           # groundsheet
	f.mi(f.world, m.commit())
	# the gear, in neat rows (K11)
	var rifle := Soldiers._mesh("para", "rifle", 0)
	var tube := Soldiers._mesh("gunner", "tube", 0)
	for i in 8:
		var r: MeshInstance3D = f.mi(f.world, rifle, Vector3(-2.6 + (i % 4) * 1.7, 0.08, -0.6 + (i / 4) * 0.7))
		r.rotation = Vector3(PI / 2.0, 0.08 * (i % 3), 0)
	for i in 2:
		var tb: MeshInstance3D = f.mi(f.world, tube, Vector3(-1.5 + i * 3.0, 0.12, 1.7))
		tb.rotation.y = PI / 2.0
	var g := MB.new()
	g._h = 3
	for i in 12:
		g.ico(Vector3(-2.4 + (i % 6) * 0.35, 0.09, 0.9 + (i / 6) * 0.3), 0.09, Color(0.25, 0.3, 0.17), Vector3(1, 1.25, 1), 0.05)   # grenades
	for i in 5:
		g.box(Vector3(0.6 + (i % 3) * 0.8, 0.22, 0.95 + (i / 3) * 0.7), Vector3(0.6, 0.4, 0.4), Color(0.26, 0.3, 0.16))         # packs
		g.box(Vector3(2.8, 0.1, -0.6 + i * 0.35), Vector3(0.4, 0.14, 0.24), Color(0.17, 0.19, 0.1))                               # pouches
	f.mi(f.world, g.commit())
	# the hanging lantern
	var ln := MB.new()
	ln.cyl(Vector3(0, 2.6, 0.0), Vector3(0, 3.0, 0.0), 0.12, 0.12, 6, Color(0.2, 0.18, 0.15))
	f.mi(f.world, ln.commit())
	var fl: MeshInstance3D = f.mi(f.world, Troops.flame(), Vector3(0, 2.62, 0), 0.0, 0.5)
	fl.material_override = f.flame_mat()
	lamp = OmniLight3D.new()
	lamp.position = Vector3(0, 2.5, 0.2)
	lamp.light_color = Color(1.0, 0.68, 0.36)
	lamp.light_energy = 3.2
	lamp.omni_range = 14.0
	lamp.shadow_enabled = true
	f.world.add_child(lamp)
	# two groups kneeling at the edges of the groundsheet: 4 Para on the left, 9 Para on the right
	for i in 8:
		var left := i < 4
		var x := (-4.2 if left else 4.2) + (0.0 if i % 2 else (0.7 if left else -0.7))
		var z := -1.2 + float(i % 4) * 0.95
		var kind := "gunner" if i == 5 else ("tango" if i == 1 else "para")
		var fig := Soldiers.make(f.world, kind, Vector3(x, 0, z), (-PI / 2.0 if left else PI / 2.0), i)
		Soldiers.kneel(fig, 1.0)
		crew.append(fig)
		if i == 5:
			gunner = fig


func keys(f: Node) -> Array:
	var d: float = f.dur()
	if f.beat == "S17":
		# high angle, slow glide across the gear (K11)
		# low, inside the open end of the tent (review 2026-11-23: show the men, not the roof), wider than S19
		return [[0.0, Vector3(-4.6, 1.7, -5.6), Vector3(-0.6, 0.5, 0.8), 52.0], [d, Vector3(3.6, 1.7, -5.8), Vector3(0.4, 0.5, 0.8), 52.0]]
	# S19: close along the groundsheet, then up to the gunner shouldering the tube
	var gp: Vector3 = (gunner["root"] as Node3D).position
	return [[0.0, Vector3(-3.2, 1.3, -2.8), Vector3(-0.6, 0.15, 0.8), 46.0], [d * 0.45, Vector3(0.2, 1.4, -3.0), Vector3(1.2, 0.3, 1.2), 46.0],
		[d, gp + Vector3(-2.6, 1.9, -3.2), gp + Vector3(0, 1.5, 0), 44.0]]


func update(f: Node, t: float) -> void:
	lamp.light_energy = 3.2 * (1.0 + 0.06 * sin(t * 9.0) + 0.04 * sin(t * 15.0))
	if f.beat != "S19":
		return
	var tc: float = f.t_word("Carl Gustaf")
	var tb: float = f.t_word("on their backs")
	var k := smoothstep(tc - 0.5, tc + 1.5, t)
	Soldiers.kneel(gunner, 1.0 - k)
	Soldiers.hold(gunner)
	(gunner["root"] as Node3D).rotation.y = lerpf(PI / 2.0, PI, k)
	for i in crew.size():
		if i == 5:
			continue
		var k2 := smoothstep(tb + i * 0.15, tb + 1.2 + i * 0.15, t)
		Soldiers.kneel(crew[i], 1.0 - k2)
