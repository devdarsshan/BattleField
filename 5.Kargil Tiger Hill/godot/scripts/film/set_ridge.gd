extends "res://scripts/film/set_tiger.gd"
## Sets E, F, G: the other heights near Drass, staged on the long western ridge of the same world (no Tiger Hill face
## in frame). E Tololing (S16-S19: night attacks up a rocky ridge under artillery bursts, K08; dawn on the top with an
## officer on the radio, face away, K09), F Point 5140 (S20: first light on a rocky top, soldiers, an officer with a
## radio raising a fist, K10), G Point 4875 (S37: a high ridge by day, smoke drifting, a rifle and a helmet resting on
## a rock, quiet, K20). Faces stay soft and generic, always turned away (Batra and the others are not likenesses).

const TX := -560.0           # Tololing's top (x on the western ridge)
const PX := -860.0           # Point 5140
const GX := -330.0           # Point 4875

var col: Array = []          # the attacking file, climbing (S16-S18)
var top_men: Array = []
var officer: Dictionary


func crest_z(x: float) -> float:
	return 40.0 * sin(x / 260.0)


## The highest ground across the ridge near x (the crest point), searched on the ridge line.
func crest(x: float) -> Vector3:
	var best := Vector3(x, -1e9, crest_z(x))
	var z := crest_z(x) - 40.0
	while z < crest_z(x) + 40.0:
		var y := h(x, z)
		if y > best.y:
			best = Vector3(x, y, z)
		z += 2.0
	return best


## The line of attack: from the slope below (south, -Z) up to Tololing's crest.
func climb_at(s: float) -> Vector3:
	var top := crest(TX)
	var a := Vector2(TX + 20.0, top.z - 150.0)
	var b := Vector2(TX, top.z - 6.0)
	var q := a.lerp(b, clampf(s, 0.0, 1.0))
	return gp(q.x, q.y)


func _crest_posts(f: Node, x: float) -> Array:
	var out: Array = []
	var top := crest(x)
	for k in 2:
		var p := gp(top.x - 10.0 + k * 20.0, top.z + 2.0, -0.25)
		f.mi(f.world, broken_sangar() if broken else Mtn.sangar(), p, PI, 1.35)
		out.append(p + Basis(Vector3.UP, PI) * (Vector3(1.75, 1.35, -1.9) * 1.35))
	return out


func _attack_file(f: Node, n: int, kind := "inf99") -> void:
	for i in n:
		col.append(Soldiers.make(f.world, kind if i % 4 != 2 else "radio99", climb_at(0.0), PI, i))


func _place_file(head: float, t: float, gap := 0.012, stop := -1.0) -> void:
	for i in col.size():
		var s := head - i * gap
		var p := climb_at(s) + Vector3(1.6 * sin(i * 2.1), 0, 0)
		p.y = mesh_h(p.x, p.z)
		var fig: Dictionary = col[i]
		(fig["root"] as Node3D).position = p
		var dir := climb_at(s + 0.01) - climb_at(s)
		(fig["root"] as Node3D).rotation.y = atan2(-dir.x, -dir.z)
		if stop >= 0.0 and t > stop:
			Soldiers.crouch(fig, smoothstep(stop, stop + 1.0, t) * 0.9, 0.5)
		else:
			Soldiers.walk(fig, t * 3.0 + i * 0.8, 0.35, 0.3, 0.9)


func _bombard(f: Node, x: float, every: float, seed: int, e := 420.0) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var top := crest(x)
	var t := rng.randf_range(0.2, 1.0)
	while t < float(f.dur()) - 0.2:
		var p := gp(top.x + rng.randf_range(-60.0, 60.0), top.z + rng.randf_range(-25.0, 35.0), 2.0)
		fx.flash(f, p, t, e, 7.0, Color(1.0, 0.6, 0.28), 180.0, 0.32)
		fx.smoke(f, p + Vector3(0, 4.0, 0), t + 0.1, 9.0, 9.0, Color(0.3, 0.29, 0.32), 0.4)
		t += every * rng.randf_range(0.5, 1.4)


func _men_on_top(f: Node, x: float, n: int, with_officer: bool) -> void:
	var top := crest(x)
	var spots := [Vector2(-3, -2), Vector2(2, -4), Vector2(-6, 1), Vector2(5, 0), Vector2(0, 3), Vector2(-2, -7)]
	for i in n:
		var q: Vector2 = spots[i % spots.size()]
		var fig := Soldiers.make(f.world, "inf99", gp(top.x + q.x, top.z + q.y), PI * 0.5 + 0.4 * sin(i * 1.3), i)
		if i % 2 == 1:
			Soldiers.crouch(fig, 0.7, 0.2)
		top_men.append(fig)
	if with_officer:
		officer = Soldiers.make(f.world, "radio99", gp(top.x + 1.0, top.z + 6.0), PI * 0.5, 7)


## The radio handset at the officer's ear (right arm up, forearm folded).
func _radio_pose(fig: Dictionary, fist := 0.0) -> void:
	(fig["armR"] as Node3D).rotation = Vector3(1.2, 0, -0.5)
	(fig["foreR"] as Node3D).rotation.x = 2.3
	if fist > 0.0:
		(fig["armL"] as Node3D).rotation = Vector3(lerpf(0.75, 3.0, fist), 0, lerpf(-0.45, -0.15, fist))
		(fig["foreL"] as Node3D).rotation.x = lerpf(1.05, 0.25, fist)


func _stage_flats(f: Node) -> void:
	match f.beat:
		"S19":
			var c := crest(TX)
			add_flat(c.x, c.z, 13.0, -2.5)
		"S20":
			var c2 := crest(PX)
			add_flat(c2.x, c2.z, 13.0, -2.5)
		"S37":
			var c3 := crest(GX)
			add_flat(c3.x, c3.z - 4.0, 10.0, 0.0)


func build(f: Node) -> void:
	# fine ground where the close shots are (Tololing's climb and top, Point 5140, Point 4875)
	patches = [[TX - 90.0, TX + 90.0, -320.0, 60.0], [PX - 70.0, PX + 70.0, -70.0, 80.0], [GX - 70.0, GX + 70.0, -110.0, 30.0]]
	super.build(f)
	match f.beat:
		"S16", "S17", "S18":
			_night(f)
			# the moon from the south-west here, so the slope the attack climbs (south face) reads
			f.sun.basis = Basis.looking_at(Vector3(0.35, -0.5, 0.8).normalized(), Vector3.UP)
			f.sun.light_energy = 0.75
			var lips := _crest_posts(f, TX)
			_attack_file(f, 14)
			_bombard(f, TX, 1.4 if f.beat == "S18" else 2.6, int(f.beat.substr(1)), 520.0 if f.beat == "S18" else 380.0)
			var t_fire: float = 0.5 if f.beat != "S16" else 3.0
			for sl in lips:
				fx.burst_fire(f, (sl as Vector3) + Vector3(0, 0, -0.6), t_fire, f.dur(), 0.16, 9.0)
				var tt := t_fire
				var i := 0
				while tt < f.dur():
					fx.streak(f, sl, climb_at(0.55 + 0.05 * (i % 4)) + Vector3(2.0 * sin(i), 1.0, 0), tt, 0.5, Color(1.0, 0.55, 0.2), 0.08, 3.0)
					tt += 0.45 + 0.15 * (i % 3)
					i += 1
		"S19":
			_dawn(f, 0.6)
			broken = true
			_crest_posts(f, TX)
			_men_on_top(f, TX, 5, true)
		"S20":
			_dawn(f, 0.95)
			_crest_posts(f, PX)
			_men_on_top(f, PX, 5, true)
		"S37":
			_day(f)
			# a higher sun here: the low side sun of the other day beats leaves this crest in the ridge's shadow
			f.sun.basis = Basis.looking_at(Vector3(-0.3, -0.85, 0.42).normalized(), Vector3.UP)
			var top := crest(GX)
			for i in 7:
				fx.smoke(f, gp(top.x - 30.0 + i * 9.0, top.z + 6.0, 2.0), -8.0 + i * 3.0, 14.0, 30.0, Color(0.62, 0.62, 0.64), 0.3, Vector3(2.4, 0.6, 0.8))
			# K20: a flat-topped rock seated in the ground, a helmet on it and a rifle lying across it, loose stones round it
			var rock := gp(top.x + 2.0, top.z - 4.0)
			f.mi(f.world, _slab(), gm(rock.x, rock.z, -0.15), 0.4)
			var gm := MB.new()
			var tp := rock + Vector3(0, 0.62, 0)
			gm.ico(tp + Vector3(-0.35, 0.16, 0.1), 0.34, Color(0.33, 0.38, 0.17), Vector3(1.0, 0.62, 1.08), 0.03)   # helmet dome
			gm.box(Vector3.ZERO, Vector3(0.74, 0.05, 0.78), Color(0.3, 0.34, 0.15), Transform3D(Basis(), tp + Vector3(-0.35, 0.04, 0.1)))   # rim
			var rb := Basis(Vector3.UP, -0.5)
			var rp := tp + Vector3(0.35, 0.06, -0.15)
			gm.box(Vector3.ZERO, Vector3(0.62, 0.11, 0.09), Color(0.36, 0.2, 0.1), Transform3D(rb, rp + rb * Vector3(-0.45, 0, 0)))   # wooden stock
			gm.box(Vector3.ZERO, Vector3(0.5, 0.08, 0.07), Color(0.36, 0.2, 0.1), Transform3D(rb, rp + rb * Vector3(0.1, 0, 0)))     # fore-end
			gm.box(Vector3.ZERO, Vector3(0.34, 0.09, 0.08), Color(0.12, 0.12, 0.13), Transform3D(rb, rp + rb * Vector3(-0.12, 0.04, 0)))   # receiver
			gm.box(Vector3.ZERO, Vector3(0.55, 0.035, 0.035), Color(0.12, 0.12, 0.13), Transform3D(rb, rp + rb * Vector3(0.6, 0.02, 0)))   # barrel
			var rng := RandomNumberGenerator.new()
			rng.seed = 37
			for k in 9:
				var a := rng.randf() * TAU
				var r := rng.randf_range(1.9, 3.6)
				var q := gp(rock.x + cos(a) * r, rock.z + sin(a) * r, 0.05)
				gm.ico(q, rng.randf_range(0.12, 0.3), Color(0.38, 0.35, 0.31), Vector3(1.2, 0.7, 1.0), 0.2)
			f.mi(f.world, gm.commit())


func keys(f: Node) -> Array:
	var d: float = f.dur()
	var top := crest(TX)
	match f.beat:
		"S16":
			# low behind the climbers, bursts on the crest above (K08)
			var p := climb_at(0.12)
			return _safe([[0.0, p + Vector3(-5.0, 3.0, -12.0), climb_at(0.13) + Vector3(0, 1.0, 0), 50.0],
				[d, climb_at(0.2) + Vector3(-7.0, 6.0, -15.0), top + Vector3(0, -10.0, 0), 48.0]])
		"S17":
			# rise above the company close under the crest as the fire comes down; they go to ground
			var p := climb_at(0.62)
			return _safe([[0.0, p + Vector3(-12.0, 6.0, -18.0), p + Vector3(0, 2.0, 10.0), 50.0],
				[d, p + Vector3(-16.0, 22.0, -26.0), top + Vector3(0, -6.0, 0), 50.0]])
		"S18":
			# track with the fresh battalion's advance under heavy bursts
			var tk: float = f.t_word("killed leading")
			return _safe([[0.0, climb_at(0.35) + Vector3(-14.0, 5.0, -8.0), climb_at(0.5) + Vector3(0, 2.0, 0), 48.0],
				[tk, climb_at(0.52) + Vector3(-14.0, 5.0, -6.0), climb_at(0.62) + Vector3(0, 2.0, 0), 46.0],
				[d, climb_at(0.6) + Vector3(-16.0, 9.0, -10.0), top + Vector3(0, -4.0, 0), 48.0]])
		"S19":
			# dawn on the top: push in to the officer at the radio (face away), then rise and look west along the ridges
			var tw: float = f.t_word("again and again")
			var o: Vector3 = (officer["root"] as Node3D).position
			return _safe([[0.0, o + Vector3(-9.0, 3.0, 8.0), o + Vector3(0, 1.4, 0), 46.0],
				[tw - 2.0, o + Vector3(-5.0, 2.4, 5.0), o + Vector3(0, 1.5, 0), 44.0],
				[d, o + Vector3(6.0, 30.0, 10.0), crest(-1100.0) + Vector3(0, 40.0, 0), 50.0]])
		"S20":
			# a slow orbit round the men on Point 5140 at first light; the officer raises his fist
			var c := crest(PX)
			var k: Array = []
			for i in 5:
				var a := -0.6 + 1.2 * i / 4.0
				k.append([d * i / 4.0, c + Vector3(cos(a) * 22.0, 5.0, -sin(a) * 6.0 - 20.0), c + Vector3(0, 1.4, -2.0), 44.0])
			return _safe(k)
		"S37":
			# a slow push in to the rifle and helmet on the rock, smoke drifting over the empty ridge
			var g := crest(GX)
			var rock := gp(g.x + 2.0, g.z - 4.0, 0.6)
			# K20: three-quarter view from a little above the rock, a slow push in; the ridge and the smoke beyond
			return _safe([[0.0, rock + Vector3(4.6, 2.6, -4.2), rock + Vector3(-1.0, 0.0, 1.0), 44.0],
				[d, rock + Vector3(3.0, 1.9, -2.8), rock + Vector3(-0.4, 0.0, 0.4), 40.0]], 1.2)
	return super.keys(f)


func _safe(ks: Array, clear := 2.0) -> Array:
	for k in ks:
		var p: Vector3 = k[1]
		k[1] = Vector3(p.x, maxf(p.y, h(p.x, p.z) + clear), p.z)
	return ks


func update(f: Node, t: float) -> void:
	super.update(f, t)
	match f.beat:
		"S16":
			_place_file(0.1 + 0.006 * t, t)
		"S17":
			_place_file(0.62, t, 0.012, f.t_word("the attack stalls") - 2.0)
		"S18":
			_place_file(0.48 + 0.006 * t, t)
			var tk: float = f.t_word("killed leading")
			if t > tk:
				var lead: Dictionary = col[0]
				Soldiers.crouch(lead, smoothstep(tk, tk + 0.8, t), 0.9)
		"S19":
			_radio_pose(officer)
		"S20":
			_radio_pose(officer, smoothstep(f.t_word("Yeh dil") - 0.5, f.t_word("Yeh dil") + 0.5, t))


## Vertical camera keys for Short 3 (Tololing); the other Shorts fall through to Tiger Hill's.
func short_keys(f: Node) -> Array:
	var d: float = f.dur()
	var top := crest(TX)
	match f.short:
		"V3a":
			# N3: the crest high in the frame under the bursts, the dark slope below with men pinned; a slow push up
			# from below the file: the men stacked up the slope in the frame, the crest and its bursts at the top
			return _safe([[0.0, climb_at(0.40) + Vector3(-5.0, 4.0, -8.0), climb_at(0.62) + Vector3(0, 1.5, 0), 58.0],
				[d, climb_at(0.44) + Vector3(-4.0, 4.5, -6.0), climb_at(0.7) + Vector3(0, 3.0, 0), 56.0]])
		"V3b":
			# S18: behind the column, rising with it straight up the frame
			return _safe([[0.0, climb_at(0.35) + Vector3(-4.0, 4.0, -12.0), climb_at(0.5) + Vector3(0, 3.0, 0), 60.0],
				[d, climb_at(0.55) + Vector3(-4.0, 6.0, -12.0), top + Vector3(0, -4.0, 0), 58.0]])
		"V3c":
			# S19: push in to the radio (face away, waist up), then rise above him to the ridges
			var o: Vector3 = (officer["root"] as Node3D).position
			return _safe([[0.0, o + Vector3(-6.0, 2.0, 5.0), o + Vector3(0, 1.3, 0), 50.0],
				[d * 0.6, o + Vector3(-3.5, 1.9, 3.0), o + Vector3(0, 1.5, 0), 46.0],
				[d, o + Vector3(4.0, 26.0, 8.0), crest(-1100.0) + Vector3(0, 40.0, 0), 56.0]])
	return super(f)


## K20's rock: a low, flat-topped, many-sided slab (seated in the ground by the caller).
func _slab() -> ArrayMesh:
	var m := MB.new()
	m.jit = 0.0
	var n := 9
	var top: Array = []
	var bot: Array = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	for i in n:
		var a := TAU * i / n
		var r := 1.55 + rng.randf_range(-0.2, 0.15)
		top.append(Vector3(cos(a) * r * 1.15, 0.72 + rng.randf_range(-0.05, 0.05), sin(a) * r * 0.85))
		bot.append(Vector3(cos(a) * r * 1.35, -0.3, sin(a) * r * 1.05))
	var col := Color(0.36, 0.33, 0.29)
	var c := Vector3(0, 0.78, 0)
	for i in n:
		var j := (i + 1) % n
		m.tri(c, top[j], top[i], col.lightened(0.04 * float(i % 3)))
		m.tri(c, top[i], top[j], col.lightened(0.04 * float(i % 3)))   # both sides: the winding is not checked here
		m.quad(top[i], top[j], bot[j], bot[i], col.darkened(0.08 + 0.05 * float(i % 2)))
	return m.commit()
