extends "res://scripts/film/set_tiger.gd"
## P3 (Sanjay Kumar) on Point 4875's Flat Top, vertical 1080x1920. The Tiger Hill world from the Kargil kit, staged
## on the western ridge at x = GX (Point 4875 in set_ridge.gd). Segments from beats.json (one voice take, 1.2x):
##   P3b  "Kargil, the fourth of July ... Flat Top, on Point 4875": wide on the ridge, then down behind the column
##   P3c  "A Pakistani bunker pins them down. He crawls toward it, charges ...": pinned behind rocks, the crawl, the charge
##   P3d  "He is hit ... next bunker. Its men run and leave a machine gun ... He turns it on them": the second bunker
##   P3e  "Three days later ... the one who lived": the empty mountain at dusk, rising to the top
## Faces generic and turned away, no gore: the charge cuts on the flash, nobody is seen hit.

const GX := -330.0
const ZE := -50.0            # Flat Top's southern edge (the bunker line is just north of it)
const Y0 := 425.0            # Flat Top's height

var col: Array = []          # the column; col[0] is the lead scout (Sanjay Kumar)
var lead: Dictionary
var runners: Array = []      # the second bunker's men, running off over the crest (P3d)
var b1: Vector3              # first bunker (ground point under its centre)
var b2: Vector3              # second bunker
var lmg_p: Vector3           # the machine gun left on the sandbags beside b2
var rocks_z := 0.0
var top: Vector3


## The kit's mountain, reshaped round Flat Top: a level shoulder north of ZE (the bunkers) and a steady 27-degree
## slope below it (the climb), blended into the kit terrain 70-110 m out. The kit's slope here is a cliff.
func _raw(x: float, z: float) -> float:
	var k := super._raw(x, z)
	var dn := Vector2((x - GX) / 75.0, (z + 75.0) / 85.0).length()
	var w := 1.0 - smoothstep(0.75, 1.25, dn)
	if w <= 0.0:
		return k
	var u := 1.4 * _n2.get_noise_2d(x * 3.0, z * 3.0)
	var d := Y0 + 0.06 * (z - ZE) + u if z > ZE else Y0 - 0.5 * (ZE - z) + 1.6 * u
	return lerpf(k, d, w)


func crest_z(x: float) -> float:
	return 40.0 * sin(x / 260.0)


func crest(x: float) -> Vector3:
	var best := Vector3(x, -1e9, crest_z(x))
	var z := crest_z(x) - 40.0
	while z < crest_z(x) + 40.0:
		var y := h(x, z)
		if y > best.y:
			best = Vector3(x, y, z)
		z += 2.0
	return best


## The line of the attack, from the slope below (south, -Z) to the first bunker.
func climb_at(s: float) -> Vector3:
	var a := Vector2(GX - 12.0, ZE - 75.0)
	var b := Vector2(GX - 6.0, ZE - 2.0)
	var q := a.lerp(b, clampf(s, -1.0, 1.0))
	return gm(q.x, q.y)


## Flat Top's ground: old snow lying in patches, dark rock and ochre scree in streaks, so the slope reads in the
## close vertical shots (the kit's colour there is one even grey-beige).
func _land_color(p: Vector3, ny: float) -> Color:
	var base := super._land_color(p, ny)
	if absf(p.x - GX) > 140.0 or p.z < -320.0 or p.z > 120.0:
		return base
	var a := _n2.get_noise_2d(p.x * 3.5 + 40.0, p.z * 3.5)
	var b := _n.get_noise_2d(p.x * 14.0, p.z * 14.0 - 90.0)
	if a > 0.42 and ny > 0.6:
		return SNOW.darkened(0.05 + 0.06 * b)
	if b < -0.18:
		return Color(0.3, 0.27, 0.25).darkened(0.1 * a)
	if b > 0.22:
		return Color(0.43, 0.37, 0.3).darkened(0.06 * a)
	return base.darkened(0.08)


func _stage_flats(_f: Node) -> void:
	_init_noise()
	top = Vector3(GX, Y0, ZE + 6.0)
	add_flat(GX - 6.0, ZE + 6.0, 6.0, -0.4)     # first bunker
	add_flat(GX + 14.0, ZE + 12.0, 7.0, -0.4)    # second bunker


func build(f: Node) -> void:
	_init_noise()
	top = Vector3(GX, Y0, ZE + 6.0)
	patches = [[GX - 90.0, GX + 90.0, -230.0, 70.0]]
	super.build(f)
	b1 = gm(GX - 6.0, ZE + 6.0)
	b2 = gm(GX + 14.0, ZE + 12.0)
	top = gm(GX, ZE + 30.0)
	var broken_now: bool = f.beat == "P3e"
	f.mi(f.world, broken_sangar() if broken_now else Mtn.sangar(), b1 + Vector3(0, -0.25, 0), 0.0, 1.25)
	f.mi(f.world, broken_sangar() if broken_now else Mtn.sangar(), b2 + Vector3(0, -0.25, 0), -0.25, 1.25)
	# the machine gun on a low sandbag wall at the second bunker's east end, pointing north over the crest
	lmg_p = gm(b2.x + 8.5, b2.z + 3.0)
	f.mi(f.world, _sandbags(), lmg_p, 0.0)
	f.mi(f.world, _lmg(), lmg_p + Vector3(0, 0.78, 0), PI, 1.0)
	# boulders where the column is pinned, and loose rock over Flat Top
	rocks_z = climb_at(0.74).z
	var rng := RandomNumberGenerator.new()
	rng.seed = 4875
	for i in 9:
		var x := GX - 14.0 + i * 3.2 + rng.randf_range(-0.8, 0.8)
		var z := rocks_z + 2.5 + rng.randf_range(-1.2, 1.2)
		f.mi(f.world, Mtn.boulder(i), gm(x, z, -0.35), rng.randf() * TAU, rng.randf_range(0.55, 0.8))
	for i in 70:
		var s := rng.randf_range(-0.6, 1.0)
		var q := climb_at(s) + Vector3(rng.randf_range(-30.0, 30.0), 0, rng.randf_range(-4.0, 4.0))
		if absf(q.x - climb_at(s).x) < 2.5 or (absf(q.z - rocks_z) < 10.0 and absf(q.x - GX) < 26.0) or q.z > ZE - 3.0:
			continue
		f.mi(f.world, Mtn.boulder(i + 60), gm(q.x, q.z, -0.2), rng.randf() * TAU, rng.randf_range(0.3, 1.3))
	var snow := MB.new()
	for i in 40:
		var x := GX + rng.randf_range(-60.0, 60.0)
		var z := top.z + rng.randf_range(-110.0, 10.0)
		snow.ico(gm(x, z, -0.35), rng.randf_range(1.2, 3.5), Color(0.9, 0.93, 0.98), Vector3(1.6, 0.18, 1.0), 0.15)
	f.mi(f.world, snow.commit())
	for i in 26:
		var x := GX + rng.randf_range(-45.0, 45.0)
		var z := top.z + rng.randf_range(-90.0, 20.0)
		if Vector2(x - b1.x, z - b1.z).length() < 7.0 or Vector2(x - b2.x, z - b2.z).length() < 9.0 or absf(z - rocks_z) < 8.0:
			continue
		f.mi(f.world, Mtn.boulder(i + 20), gm(x, z, -0.25), rng.randf() * TAU, rng.randf_range(0.4, 1.0))
	match f.beat:
		"P3b", "P3c", "P3d":
			_morning(f)
			for i in 10:
				var kind := "inf99" if i % 4 != 2 else "radio99"
				col.append(Soldiers.make(f.world, kind, climb_at(0.3), PI, i))
			lead = col[0]
			if f.beat == "P3b":
				_slit_fire(f, b1, f.dur() - 2.5, f.dur(), climb_at(0.6))
			if f.beat == "P3c":
				_slit_fire(f, b1, 0.0, 4.9, climb_at(0.74))
				var tc := 4.9
				var slit := _slit(b1, 0.0)
				fx.flash(f, slit + Vector3(0, 0, -0.4), tc, 90.0, 2.6, Color(1.0, 0.72, 0.38), 30.0, 0.25)
				fx.smoke(f, slit + Vector3(0, 0.8, -1.0), tc + 0.05, 5.0, 10.0, Color(0.5, 0.47, 0.42), 0.6, Vector3(0.5, 1.2, -0.6))
			if f.beat == "P3d":
				for i in 3:
					runners.append(Soldiers.make(f.world, "nli", b2 + Vector3(-1.5 + i * 1.4, 0, 3.5), 0.0, i))
				for i in 4:
					fx.smoke(f, _slit(b1, 0.0) + Vector3(0, 1.5, 0), -6.0 + i * 1.6, 1.8, 10.0, Color(0.42, 0.42, 0.44), 0.22, Vector3(0.8, 1.0, 0.3))
				var t0 := 6.2
				var muzzle := lmg_p + Vector3(0, 0.95, 1.6)
				fx.burst_fire(f, muzzle, t0, f.dur(), 0.12, 3.5)
				var i2 := 0
				var tt := t0
				while tt < f.dur():
					var r: Dictionary = runners[i2 % runners.size()]
					var tgt := _runner_pos(r, i2 % runners.size(), tt) + Vector3(1.5 * sin(i2 * 1.7), 0.6, 0)
					fx.streak(f, muzzle, tgt, tt, 0.35, Color(1.0, 0.6, 0.22), 0.07, 2.6)
					tt += 0.13 + 0.05 * (i2 % 3)
					i2 += 1
		"P3e":
			_dusk(f)
			for i in 6:
				fx.smoke(f, gm(top.x - 20.0 + i * 8.0, top.z - 6.0, 2.0), -10.0 + i * 3.0, 12.0, 30.0, Color(0.6, 0.52, 0.5), 0.25, Vector3(2.0, 0.6, 0.8))


func _morning(f: Node) -> void:
	_day(f)
	# a paler, deeper gradient: the tall frame looks up into a lot of sky
	f._sky(Color(0.16, 0.38, 0.8), Color(0.72, 0.84, 0.96), Color(0.5, 0.48, 0.44))
	f.sm.sky_curve = 0.6
	# a low morning sun from the south-west across the slope, so the facets split into light and shade
	f.sun.basis = Basis.looking_at(Vector3(0.62, -0.4, 0.66).normalized(), Vector3.UP)


func _dusk(f: Node) -> void:
	_night(f)
	_dawn_band(f, 1.0)
	_dawn_light(f, 0.8)
	f.sun.basis = Basis.looking_at(Vector3(0.9, -0.2, 0.4).normalized(), Vector3.UP)


## The slit of a bunker built at ground point p with yaw (slit centre, local (1.75, 1.35, -2.25), scale 1.25).
func _slit(p: Vector3, yaw: float) -> Vector3:
	return p + Vector3(0, -0.25, 0) + Basis(Vector3.UP, yaw) * (Vector3(1.75, 1.35, -2.4) * 1.25)


## Machine-gun fire from a bunker's slit down the slope at the column.
func _slit_fire(f: Node, p: Vector3, t0: float, t1: float, at: Vector3) -> void:
	var sl := _slit(p, 0.0)
	fx.burst_fire(f, sl + Vector3(0, 0, -0.5), t0, t1, 0.15, 9.0)
	var tt := t0
	var i := 0
	while tt < t1:
		fx.streak(f, sl, at + Vector3(-8.0 + 4.0 * (i % 5), 0.8, 2.0 * sin(i)), tt, 0.4, Color(1.0, 0.55, 0.2), 0.07, 3.0)
		tt += 0.2 + 0.08 * (i % 3)
		i += 1


## His position in P3d: from the first bunker's front, hunched and slow, to the gun beside the second (5.6 s).
func _lead_d(t: float) -> Vector3:
	var a := b1 + Vector3(-0.6, 0, -3.4)
	var g := lmg_p + Vector3(0, 0, -1.3)
	var m := b2 + Vector3(3.0, 0, -6.0)            # past the front of the second bunker, in view
	var u := smoothstep(0.0, 5.6, t)
	var q := a.lerp(m, u / 0.6) if u < 0.6 else m.lerp(g, (u - 0.6) / 0.4)
	return gm(q.x, q.z)


## The column head on the climb line during P3b (the file walks up from s 0.40 to 0.62).
func _head(t: float) -> float:
	return 0.3 + 0.0165 * t


func _runner_pos(_r: Dictionary, i: int, t: float) -> Vector3:
	# from behind the second bunker over the crest and down the north slope
	var u := maxf(0.0, t - 3.6 - 0.25 * i)
	var x := b2.x - 2.0 + i * 2.2 + 0.6 * u
	var z := b2.z + 4.0 + 4.6 * u
	return gm(x, z)


func keys(f: Node) -> Array:
	var d: float = f.dur()
	match f.beat:
		"P3b":
			# wide on the ridge in the morning, Flat Top's bunkers on the skyline; down to the file, then in close behind
			# its last man, the line of men climbing up the tall frame toward the bunker
			var tail0 := climb_at(_head(d * 0.45) - 0.45)
			var tail1 := climb_at(_head(d) - 0.45)
			var hd := climb_at(_head(d))
			return _vsafe([[0.0, top + Vector3(-70.0, 30.0, -150.0), top + Vector3(0, -12.0, 0), 58.0],
				[d * 0.45, tail0 + Vector3(-12.0, 9.0, -20.0), climb_at(_head(d * 0.45)) + Vector3(0, 4.0, 0), 56.0],
				[d, tail1 + Vector3(-2.0, 5.5, -6.0), b1 + Vector3(0, 0.5, 0), 56.0]], 1.5)
		"P3c":
			# low behind the rocks: the men pinned at the bottom of the frame, the bunker slit at the top; push in as he crawls
			var r := climb_at(0.74)
			return _vsafe([[0.0, r + Vector3(-1.5, 7.0, -11.0), r.lerp(b1, 0.3), 58.0],
				[d * 0.6, r + Vector3(-1.0, 6.4, -9.5), r.lerp(b1, 0.4), 56.0],
				[d, r + Vector3(-0.6, 6.0, -8.0), r.lerp(b1, 0.5), 54.0]], 1.5)
		"P3d":
			# follow him from the first bunker to the second, then low behind him at the gun, looking north downhill
			var g := lmg_p
			return _vsafe([[0.0, _lead_d(0.0) + Vector3(-5.0, 3.2, -7.0), _lead_d(0.0) + Vector3(1.5, 1.0, 0), 54.0],
				[1.8, _lead_d(1.8) + Vector3(-5.0, 3.4, -7.5), _lead_d(1.8) + Vector3(1.5, 1.0, 0), 54.0],
				[3.6, _lead_d(3.6) + Vector3(-1.0, 3.8, -8.5), _lead_d(3.6) + Vector3(1.0, 1.0, 1.0), 55.0],
				[6.0, g + Vector3(3.2, 3.4, -6.5), g + Vector3(-3.0, 0.6, 10.0), 56.0],
				[d, g + Vector3(2.8, 3.0, -5.6), g + Vector3(-3.5, 0.2, 14.0), 54.0]], 1.2)
		"P3e":
			# dusk on the empty Flat Top: the broken bunkers, then a slow rise until only the ridge and the sky remain
			return _vsafe([[0.0, b1 + Vector3(-8.0, 4.0, -14.0), b1.lerp(b2, 0.5) + Vector3(0, 1.0, 0), 56.0],
				[d * 0.5, b1 + Vector3(-12.0, 14.0, -26.0), top + Vector3(0, 2.0, 0), 56.0],
				[d, b1 + Vector3(-20.0, 44.0, -60.0), top + Vector3(30.0, 30.0, 40.0), 58.0]], 2.0)
	return super.keys(f)


func update(f: Node, t: float) -> void:
	super.update(f, t)
	match f.beat:
		"P3b":
			_place_col(_head(t), t, 0.0)
		"P3c":
			_place_col(0.74, t, 0.0, true)
			# the lead scout: crawls out from the rocks (2.8 s), gets up and charges (3.9 s), at the bunker by 4.9 s
			var rp := climb_at(0.74) + Vector3(2.0, 0, 0)
			var bp := b1 + Vector3(-0.6, 0, -3.4)
			var root: Node3D = lead["root"]
			if t < 2.8:
				root.position = gm(rp.x, rp.z)
				Soldiers.crouch(lead, 0.9, 0.5)
			elif t < 3.9:
				var u := (t - 2.8) / 1.1
				var q := rp.lerp(rp.lerp(bp, 0.45), u)
				root.position = gm(q.x, q.z)
				Soldiers.crouch(lead, 0.0)
				Soldiers.crawl(lead, t * 9.0)
			else:
				var u2 := clampf((t - 3.9) / 1.0, 0.0, 1.0)
				var q2 := rp.lerp(bp, 0.45).lerp(bp, u2)
				root.position = gm(q2.x, q2.z)
				Soldiers.crawl(lead, 0.0, 0.0)
				Soldiers.run(lead, t * 11.0)
			root.rotation.y = atan2(-(bp.x - rp.x), -(bp.z - rp.z))
		"P3d":
			# the column comes up behind; he goes, hunched and slow, from the first bunker to the gun, then fires it
			_place_col(0.84, t, 0.0, true, 1)
			var gp_ := lmg_p + Vector3(0, 0, -1.3)
			var root2: Node3D = lead["root"]
			if t < 5.6:
				root2.position = _lead_d(t)
				var dv := _lead_d(t + 0.1) - _lead_d(t)
				if dv.length() > 0.001:
					root2.rotation.y = atan2(-dv.x, -dv.z)
				Soldiers.walk(lead, t * 4.0, 0.3, 0.45)
			else:
				root2.position = gm(gp_.x, gp_.z)
				root2.rotation.y = PI          # facing north (+Z) over the gun
				Soldiers.kneel(lead, smoothstep(5.6, 6.1, t))
				Soldiers.aim(lead, smoothstep(5.6, 6.1, t))
			for i in runners.size():
				var r: Dictionary = runners[i]
				var p := _runner_pos(r, i, t)
				(r["root"] as Node3D).position = p
				(r["root"] as Node3D).rotation.y = PI + 0.15 * sin(i * 2.0)
				if t > 3.6 + 0.25 * i:
					Soldiers.run(r, t * 10.0 + i)
				else:
					Soldiers.aim(r, 1.0)


## The column on the line of attack; pinned = down behind the rocks. skip: the first `skip` men are placed elsewhere.
func _place_col(head: float, t: float, speed: float, pinned := false, skip := 1) -> void:
	for i in col.size():
		if i < skip and pinned:
			continue
		var fig: Dictionary = col[i]
		var p: Vector3
		var yaw: float
		if pinned:
			var k := i - skip
			p = climb_at(head - 0.02) + Vector3(-11.0 + k * 2.6 + 0.6 * sin(k * 2.1), 0, 0.6 * cos(k * 1.3))
			p = gm(p.x, p.z)
			yaw = PI + 0.1 * sin(k)      # PI faces +Z: up the slope toward the bunker
			Soldiers.crouch(fig, 0.95, 0.55)
		else:
			var s := head - i * 0.05
			p = climb_at(s) + Vector3(1.8 * sin(i * 2.1), 0, 0)
			p = gm(p.x, p.z)
			var dir := climb_at(s + 0.01) - climb_at(s)
			yaw = atan2(-dir.x, -dir.z)
			Soldiers.walk(fig, t * 3.0 + i * 0.8, 0.35, 0.3, 0.9)
		(fig["root"] as Node3D).position = p
		(fig["root"] as Node3D).rotation.y = yaw


## A short wall of sandbags (gun rest), 3 m long, facing north.
func _sandbags() -> ArrayMesh:
	var m := MB.new()
	m.jit = 0.03
	var tan_ := Color(0.6, 0.52, 0.36)
	for row in 3:
		for i in 5 - row:
			var x := -1.3 + i * 0.66 + row * 0.33
			m.box(Vector3(x, 0.14 + row * 0.25, 0.0), Vector3(0.62, 0.26, 0.42), tan_.darkened(0.06 * ((i + row) % 3)))
	return m.commit()


## A light machine gun on its bipod, barrel along -Z (turned by the caller).
func _lmg() -> ArrayMesh:
	var m := MB.new()
	m.jit = 0.0
	var g := Color(0.12, 0.12, 0.13)
	var w := Color(0.36, 0.22, 0.12)
	m.box(Vector3(0, 0.08, 0.15), Vector3(0.14, 0.16, 0.7), g)            # receiver
	m.box(Vector3(0, 0.06, 0.75), Vector3(0.1, 0.16, 0.5), w)             # stock
	m.box(Vector3(0, 0.22, 0.1), Vector3(0.1, 0.14, 0.24), g)             # top magazine
	m.cyl(Vector3(0, 0.1, -0.2), Vector3(0, 0.1, -1.0), 0.03, 0.025, 6, g)  # barrel
	m.cyl(Vector3(0, 0.1, -0.2), Vector3(0, 0.1, -0.5), 0.05, 0.05, 6, g)   # barrel jacket
	for s in [-1.0, 1.0]:
		m.cyl(Vector3(0.02 * s, 0.08, -0.75), Vector3(0.16 * s, -0.12, -0.8), 0.015, 0.015, 4, g)   # bipod
	return m.commit()
