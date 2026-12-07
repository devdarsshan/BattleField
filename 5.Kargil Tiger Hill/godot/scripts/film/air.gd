extends RefCounted
## Aircraft and guns for Kargil, built in code with MB (no class_name: load with preload()).
##   mirage()     delta-wing fighter (Mirage 2000 type, K07): grey, single fin, no markings
##   helicopter() a small helicopter seen far off (S15: trailing smoke; never a crash close-up)
##   field_gun()  towed field howitzer (Bofors FH-77 type, K13): split trail, two wheels, shield, long barrel;
##                the barrel is a child node "barrel" so it can be elevated and recoil
##   rocket_truck()  a truck with a box of launch tubes on its bed (K13: rippling fire)
## Local axes: nose / muzzle toward -Z, +Y up.

const GREY := Color(0.55, 0.58, 0.62)
const OLIVE := Color(0.27, 0.32, 0.17)
const DARK := Color(0.12, 0.12, 0.13)


static func mirage() -> ArrayMesh:
	var m := MB.new()
	m._h = 2000
	m.jit = 0.03
	m.cyl(Vector3(0, 0, -7.5), Vector3(0, 0, 6.0), 0.15, 0.75, 8, GREY, false, true)      # fuselage
	m.cyl(Vector3(0, 0, 6.0), Vector3(0, 0, 7.2), 0.75, 0.55, 8, GREY.darkened(0.2), false, true)
	m.box(Vector3(0, 0.55, -3.0), Vector3(0.6, 0.45, 2.6), Color(0.2, 0.26, 0.32))        # canopy
	# delta wing: two big triangles, swept back to the tail
	for s in [-1.0, 1.0]:
		m.tri(Vector3(0.5 * s, -0.1, -2.5), Vector3(4.6 * s, -0.15, 5.6), Vector3(0.6 * s, -0.1, 6.4), GREY.darkened(0.08))
		m.tri(Vector3(0.5 * s, 0.0, -2.5), Vector3(0.6 * s, 0.0, 6.4), Vector3(4.6 * s, -0.05, 5.6), GREY)
	m.tri(Vector3(0, 0.5, 2.8), Vector3(0, 3.2, 6.6), Vector3(0, 0.6, 6.8), GREY.darkened(0.05))   # fin
	return m.commit()


static func helicopter() -> ArrayMesh:
	var m := MB.new()
	m._h = 2001
	m.jit = 0.03
	m.ico(Vector3(0, 0, 0), 1.3, OLIVE, Vector3(1.0, 1.0, 1.7), 0.05)                       # cabin
	m.cyl(Vector3(0, 0.2, 1.8), Vector3(0, 0.6, 7.0), 0.4, 0.18, 6, OLIVE.darkened(0.1), false, true)   # tail boom
	m.box(Vector3(0, 1.4, 0), Vector3(0.2, 0.3, 0.2), DARK)
	m.box(Vector3(0, 1.6, 0), Vector3(12.0, 0.06, 0.4), DARK)                               # rotor (static, blurred by speed)
	m.box(Vector3(0, 1.6, 0), Vector3(0.4, 0.06, 12.0), DARK)
	return m.commit()


## The gun's carriage (trail, wheels, shield); the barrel is barrel_mesh(), hung on a "barrel" node at (0, 1.25, -0.4).
static func gun_carriage() -> ArrayMesh:
	var m := MB.new()
	m._h = 2002
	m.jit = 0.03
	for s in [-1.0, 1.0]:
		m.cyl(Vector3(1.05 * s, 0.62, 0), Vector3(1.3 * s, 0.62, 0), 0.62, 0.62, 10, DARK, true, true)   # wheels
		m.box(Vector3(0.55 * s, 0.35, 2.6), Vector3(0.22, 0.22, 4.2), OLIVE, Transform3D(Basis(Vector3.UP, 0.22 * s), Vector3.ZERO))   # split trail
		m.box(Vector3(1.0 * s, 0.25, 4.6), Vector3(0.5, 0.15, 0.5), OLIVE.darkened(0.15))     # spade
	m.box(Vector3(0, 0.75, 0), Vector3(2.0, 0.3, 0.9), OLIVE)                                  # axle and cradle base
	m.box(Vector3(0, 1.15, -0.3), Vector3(0.7, 0.5, 1.4), OLIVE.darkened(0.08))               # cradle
	m.box(Vector3(0, 1.4, -1.05), Vector3(2.0, 0.9, 0.08), OLIVE.lightened(0.05))             # shield
	return m.commit()


static func barrel_mesh() -> ArrayMesh:
	var m := MB.new()
	m._h = 2003
	m.jit = 0.02
	m.cyl(Vector3(0, 0, 1.2), Vector3(0, 0, -5.0), 0.16, 0.12, 8, OLIVE.darkened(0.05), true, true)
	m.box(Vector3(0, 0, -5.1), Vector3(0.34, 0.3, 0.4), OLIVE.darkened(0.15))                 # muzzle brake
	m.box(Vector3(0, -0.05, 0.6), Vector3(0.42, 0.42, 1.4), OLIVE)                            # breech and recuperator
	return m.commit()


static func rocket_truck() -> ArrayMesh:
	var m := MB.new()
	m._h = 2004
	m.jit = 0.03
	m.box(Vector3(0, 0.9, 0), Vector3(2.2, 0.25, 7.0), DARK)                                   # chassis (nose to -Z)
	m.box(Vector3(0, 1.75, -2.7), Vector3(2.3, 1.5, 1.6), OLIVE)                               # cab
	m.box(Vector3(0, 2.1, -3.45), Vector3(2.32, 0.6, 0.1), Color(0.16, 0.2, 0.24))             # windscreen
	for z in [-2.6, 0.6, 2.4]:
		for s in [-1.0, 1.0]:
			m.cyl(Vector3(1.05 * s, 0.5, z), Vector3(1.3 * s, 0.5, z), 0.5, 0.5, 8, Color(0.08, 0.08, 0.08), true, true)
	# the launcher box, raised at about 35 degrees toward the front, 4 x 5 tube mouths
	var t := Transform3D(Basis(Vector3.RIGHT, deg_to_rad(35)), Vector3(0, 2.4, 1.0))
	m.box(Vector3(0, 0, 0), Vector3(2.1, 1.2, 3.2), OLIVE.darkened(0.05), t)
	for i in 4:
		for j in 5:
			m.box(Vector3(-0.8 + j * 0.4, -0.42 + i * 0.28, -1.62), Vector3(0.26, 0.2, 0.04), DARK, t)
	return m.commit()
