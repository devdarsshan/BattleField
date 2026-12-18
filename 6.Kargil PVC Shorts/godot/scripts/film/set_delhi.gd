extends RefCounted
## P3a (Sanjay Kumar), vertical: "He used to drive a taxi in Delhi, and the Army turned him away more than once."
## A Delhi street at night: a black-and-yellow taxi driving toward the camera and past it, low shops with lit
## shutters, street lights, a few parked cars. No text, no signs with words, no brands. The edit dissolves to the ridge.

const ROAD_W := 9.0
const SPEED := 7.5            # m/s

var taxi: Node3D
var wheels: Array = []
var lamp_mat: StandardMaterial3D
var win_mat: StandardMaterial3D


func build(f: Node) -> void:
	f.look("night")
	f.env.fog_density = 0.006
	f.env.fog_light_color = Color(0.3, 0.26, 0.36)
	f.env.ambient_light_energy *= 0.8
	f._sky(Color(0.03, 0.05, 0.18), Color(0.3, 0.2, 0.3), Color(0.05, 0.05, 0.08))
	f.sun.light_energy = 0.35
	lamp_mat = _glow(Color(1.0, 0.78, 0.45), 7.0)
	win_mat = _glow(Color(1.0, 0.72, 0.4), 2.2)
	_ground(f)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	for side in [-1.0, 1.0]:
		var z := -160.0
		while z < 40.0:
			var w := rng.randf_range(6.0, 11.0)
			var hgt := rng.randf_range(5.0, 13.0)
			_shop(f, Vector3(side * (ROAD_W * 0.5 + 3.5 + 4.0), 0, z + w * 0.5), w, hgt, side, rng)
			z += w + rng.randf_range(0.2, 1.2)
		var zl := -150.0
		while zl < 40.0:
			_street_light(f, Vector3(side * (ROAD_W * 0.5 + 0.8), 0, zl), side)
			zl += 22.0
	for p in [Vector3(3.2, 0, -12.0), Vector3(-3.2, 0, -85.0), Vector3(3.2, 0, -110.0)]:
		var car := Node3D.new()
		car.position = p
		f.world.add_child(car)
		_car(f, car, Color(0.5, 0.52, 0.55) if p.x < 0 else Color(0.55, 0.12, 0.1), Color(0.5, 0.52, 0.55) if p.x < 0 else Color(0.55, 0.12, 0.1), false)
	taxi = Node3D.new()
	f.world.add_child(taxi)
	_car(f, taxi, Color(0.06, 0.06, 0.07), Color(0.95, 0.74, 0.08), true)


func _glow(c: Color, e: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = c
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = e
	return m


func _ground(f: Node) -> void:
	var m := MB.new()
	m.jit = 0.0
	m.box(Vector3(0, -0.1, -60.0), Vector3(ROAD_W, 0.2, 240.0), Color(0.16, 0.16, 0.18))                 # road
	for s in [-1.0, 1.0]:
		m.box(Vector3(s * (ROAD_W * 0.5 + 1.8), 0.0, -60.0), Vector3(3.6, 0.3, 240.0), Color(0.34, 0.31, 0.28))   # pavement
		m.box(Vector3(s * (ROAD_W * 0.5 + 0.08), 0.02, -60.0), Vector3(0.16, 0.32, 240.0), Color(0.6, 0.58, 0.52))   # kerb
		m.box(Vector3(s * 40.0, -0.12, -60.0), Vector3(60.0, 0.2, 240.0), Color(0.2, 0.18, 0.17))
	var z := -175.0
	while z < 55.0:
		m.box(Vector3(0, 0.01, z), Vector3(0.18, 0.02, 2.6), Color(0.85, 0.82, 0.7))       # centre dashes
		z += 6.0
	f.mi(f.world, m.commit())


## A low shop-house: shop front at street level (lit shutter or open front), one or two floors above, flat roof.
func _shop(f: Node, base: Vector3, w: float, hgt: float, side: float, rng: RandomNumberGenerator) -> void:
	var m := MB.new()
	m.jit = 0.0
	var walls := [Color(0.62, 0.5, 0.38), Color(0.55, 0.45, 0.42), Color(0.7, 0.62, 0.46), Color(0.48, 0.46, 0.5), Color(0.62, 0.4, 0.3)]
	var wc: Color = walls[rng.randi() % walls.size()]
	var d := 8.0
	var front := base.x - side * d * 0.5
	m.box(base + Vector3(0, hgt * 0.5, 0), Vector3(d, hgt, w - 0.3), wc)
	m.box(base + Vector3(0, hgt + 0.25, 0), Vector3(d + 0.2, 0.5, w - 0.1), wc.darkened(0.2))                            # parapet
	m.box(Vector3(front - side * 0.6, 3.1, base.z), Vector3(1.4, 0.15, w - 0.5), Color(0.25, 0.22, 0.2))               # awning
	m.box(Vector3(front - side * 0.02, 1.45, base.z), Vector3(0.1, 2.7, w - 1.0), Color(0.3, 0.28, 0.27))             # shop frame
	f.mi(f.world, m.commit())
	var lit := MB.new()
	lit.jit = 0.0
	if rng.randf() < 0.7:
		lit.box(Vector3(front - side * 0.08, 1.35, base.z), Vector3(0.06, 2.3, w - 1.6), Color(1.0, 0.75, 0.42))       # lit shop front
	var floors := int(hgt / 3.2)
	for fl in range(1, floors):
		var n := int((w - 1.0) / 2.2)
		for i in n:
			if rng.randf() < 0.45:
				var zz := base.z - (w - 1.0) * 0.5 + 1.1 + i * 2.2
				lit.box(Vector3(front - side * 0.05, fl * 3.2 + 1.5, zz), Vector3(0.06, 1.2, 0.9), Color(1.0, 0.72, 0.4))
	var mi: MeshInstance3D = f.mi(f.world, lit.commit())
	mi.material_override = win_mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var ol := OmniLight3D.new()
	ol.position = Vector3(front - side * 2.0, 2.2, base.z)
	ol.light_color = Color(1.0, 0.7, 0.4)
	ol.light_energy = 1.6
	ol.omni_range = 7.0
	f.world.add_child(ol)


func _street_light(f: Node, p: Vector3, side: float) -> void:
	var m := MB.new()
	m.jit = 0.0
	m.cyl(p, p + Vector3(0, 7.5, 0), 0.1, 0.08, 6, Color(0.3, 0.3, 0.32))
	m.box(p + Vector3(-side * 1.0, 7.5, 0), Vector3(2.2, 0.12, 0.12), Color(0.3, 0.3, 0.32))
	f.mi(f.world, m.commit())
	var g := MB.new()
	g.jit = 0.0
	g.box(p + Vector3(-side * 1.9, 7.35, 0), Vector3(0.6, 0.2, 0.35), Color.WHITE)
	var gl: MeshInstance3D = f.mi(f.world, g.commit())
	gl.material_override = lamp_mat
	gl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sl := OmniLight3D.new()
	sl.position = p + Vector3(-side * 1.9, 6.9, 0)
	sl.light_color = Color(1.0, 0.76, 0.45)
	sl.light_energy = 3.2
	sl.omni_range = 16.0
	sl.shadow_enabled = false
	f.world.add_child(sl)


## A rounded 1960s Indian sedan (the classic Delhi taxi shape, no badges): a hull lofted through cross-sections from
## the nose (-Z) to the tail. body: paint; roof: the roof colour (the taxi's yellow).
func _car(f: Node, root: Node3D, body: Color, roof: Color, lights: bool) -> void:
	var m := MB.new()
	m.jit = 0.0
	var glass := Color(0.1, 0.14, 0.2)
	var chrome := Color(0.78, 0.78, 0.8)
	# [z, half width at the belt, bottom y, belt y, top y, half width at the top, cabin (glass above the belt)]
	var S := [[-2.3, 0.66, 0.36, 0.72, 0.8, 0.5, false], [-2.12, 0.8, 0.3, 0.84, 0.92, 0.66, false],
		[-1.5, 0.86, 0.28, 0.9, 1.0, 0.74, false], [-0.55, 0.88, 0.28, 0.94, 1.04, 0.78, false],
		[-0.05, 0.88, 0.28, 0.96, 1.56, 0.64, true], [1.05, 0.88, 0.28, 0.96, 1.58, 0.66, true],
		[1.65, 0.87, 0.28, 0.95, 1.02, 0.76, false], [2.2, 0.82, 0.32, 0.9, 0.98, 0.7, false],
		[2.34, 0.7, 0.38, 0.78, 0.84, 0.56, false]]
	var rings := []
	for s in S:
		var z: float = s[0]
		var hw: float = s[1]
		var bt: float = s[2]
		var bl: float = s[3]
		var tp: float = s[4]
		var tw: float = s[5]
		var sw := (bl - bt) * 0.45
		rings.append([Vector3(-hw + 0.08, bt, z), Vector3(hw - 0.08, bt, z), Vector3(hw, bt + sw, z), Vector3(hw, bl, z),
			Vector3(tw, tp, z), Vector3(-tw, tp, z), Vector3(-hw, bl, z), Vector3(-hw, bt + sw, z)])
	for i in rings.size() - 1:
		var r0: Array = rings[i]
		var r1: Array = rings[i + 1]
		var cab: bool = S[i][6] or S[i + 1][6]
		var both_cab: bool = S[i][6] and S[i + 1][6]
		for k in 8:
			var k2 := (k + 1) % 8
			var c := body
			if k == 4:
				c = roof if both_cab else (glass if cab else body.lightened(0.06))   # top: roof / screens / bonnet
			elif k == 3 or k == 5:
				c = glass if cab else body                                         # side windows
			elif k == 0:
				c = Color(0.05, 0.05, 0.05)
			m.quad(r0[k], r0[k2], r1[k2], r1[k], c)
			m.quad(r0[k], r1[k], r1[k2], r0[k2], c)
	for e in [0, rings.size() - 1]:
		var r: Array = rings[e]
		for k in range(1, 7):
			m.tri(r[0], r[k], r[k + 1], body)
			m.tri(r[0], r[k + 1], r[k], body)
	m.box(Vector3(0, 0.56, -2.3), Vector3(1.1, 0.26, 0.06), chrome)                  # grille
	m.box(Vector3(0, 0.36, -2.36), Vector3(1.7, 0.12, 0.14), chrome)                 # bumpers
	m.box(Vector3(0, 0.4, 2.4), Vector3(1.7, 0.12, 0.14), chrome)
	f.mi(root, m.commit())
	for s in [-1.0, 1.0]:
		for zz in [-1.35, 1.35]:
			var wm := MB.new()
			wm.jit = 0.0
			wm.cyl(Vector3(-0.12, 0, 0), Vector3(0.12, 0, 0), 0.34, 0.34, 10, Color(0.08, 0.08, 0.08), true, true)
			var wh: MeshInstance3D = f.mi(root, wm.commit(), Vector3(s * 0.78, 0.34, zz))
			if lights:
				wheels.append(wh)
	if lights:
		var hb := MB.new()
		hb.jit = 0.0
		for s in [-1.0, 1.0]:
			hb.ico(Vector3(s * 0.56, 0.64, -2.3), 0.13, Color.WHITE)
		var hm: MeshInstance3D = f.mi(root, hb.commit())
		hm.material_override = _glow(Color(1.0, 0.95, 0.8), 9.0)
		var tb := MB.new()
		tb.jit = 0.0
		for s in [-1.0, 1.0]:
			tb.box(Vector3(s * 0.6, 0.7, 2.17), Vector3(0.25, 0.14, 0.04), Color.WHITE)
		var tm: MeshInstance3D = f.mi(root, tb.commit())
		tm.material_override = _glow(Color(1.0, 0.1, 0.06), 5.0)
		var sp := SpotLight3D.new()
		sp.position = Vector3(0, 0.7, -2.4)
		sp.rotation.x = -0.12
		sp.light_color = Color(1.0, 0.92, 0.75)
		sp.light_energy = 9.0
		sp.spot_range = 40.0
		sp.spot_angle = 32.0
		root.add_child(sp)
		# the driver: a dark shape behind the windscreen, no face
		var dm := MB.new()
		dm.jit = 0.0
		dm.box(Vector3(0.36, 0.98, 0.35), Vector3(0.4, 0.46, 0.3), Color(0.85, 0.82, 0.72))   # white shirt
		dm.ico(Vector3(0.36, 1.3, 0.35), 0.13, Color(0.12, 0.09, 0.07))
		f.mi(root, dm.commit())


func taxi_z(t: float) -> float:
	return -40.0 + SPEED * t


func keys(f: Node) -> Array:
	var d: float = f.dur()
	# backing up the street ahead of the taxi as it comes on under the lights: it grows from mid-frame to a close
	# front three-quarter view, the shop fronts and lamps stacked above it in the tall frame
	var x := -ROAD_W * 0.22
	return [[0.0, Vector3(x + 1.2, 2.2, taxi_z(0.0) + 15.0), Vector3(x, 2.4, taxi_z(0.0) - 8.0), 50.0],
		[d * 0.6, Vector3(x + 2.2, 2.1, taxi_z(d * 0.6) + 9.0), Vector3(x, 1.6, taxi_z(d * 0.6) - 4.0), 48.0],
		[d, Vector3(x + 3.0, 2.3, taxi_z(d) + 5.2), Vector3(x - 0.3, 0.9, taxi_z(d) - 1.2), 48.0]]


func update(f: Node, t: float) -> void:
	taxi.position = Vector3(-ROAD_W * 0.22, 0, taxi_z(t))
	taxi.rotation.y = PI     # front (-Z) turned to face +Z, toward the camera
	for w in wheels:
		(w as MeshInstance3D).rotation.x = -t * SPEED / 0.34
