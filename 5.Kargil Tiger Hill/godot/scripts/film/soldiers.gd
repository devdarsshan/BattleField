class_name Soldiers
extends RefCounted
## Modern figures for Uri (2016), built in code with MB, matching the approved Flow portraits in ../refs/flow/cast/:
##   para    Para SF commando: flat olive/brown camouflage blocks, helmet, chest rig, small pack, rifle, painted face
##   gunner  the same with a Carl Gustaf (thick tube on the right shoulder)
##   radio   the same with a radio antenna on the pack
##   tango   Major Mike Tango: bandana instead of a helmet, antenna; face always painted and in shadow
##   uri     Uri soldier: plain olive uniform and cap, rifle slung, no rig
##   sentry  Pakistani sentry: plain khaki uniform and helmet, rifle
##   militant  long grey tunic, brown padded jacket, woollen cap, scarf over the face, pack, rifle slung
##   reporter  a civilian in a coloured jacket and dark trousers (variants change the jacket); used in S30-S31, S34
##   general   an Indian Army officer in plain olive with a peaked cap, always seen from behind (S30-S31; no likeness)
## Kargil (1999) kinds, matched to ../refs/flow/cast/ (added 2026-11-25):
##   grenadier  Young Grenadier (Yadav): plain olive, olive cap, rope coil over the shoulder, rifle slung, light load
##   ghatak     Ghatak climber: plain olive, olive steel helmet, harness, rope coil, light pack, rifle slung
##   inf99      Indian infantryman 1999: olive helmet, padded olive jacket, heavy pack with bedroll, rifle at the carry
##   sikh99     the same with a dark olive patka and a full beard
##   radio99    inf99 with a radio on the pack (officer; face always away)
##   nli        Pakistani NLI defender: khaki tunic to the knee, grey padded jacket, brown shawl, grey woollen cap, rifle
##   shepherd   Ladakhi herder: long maroon woollen coat with a sash, woollen cap with flaps
## No faces, badges, names or flags on anyone (shot list accuracy notes).
## Jointed so the sets can walk, climb, crouch and run them. Local axes: +Y up, faces -Z, feet at y 0.
## Nodes in the returned dictionary: root, hips (moves for bob/crouch), legL/legR (hip), shinL/shinR (knee),
## body (torso, pivot at the hips), armL/armR (shoulder), foreL/foreR (elbow), head (neck).
## Rotation sign: +x on a leg or arm swings it forward (-Z); +x on a shin bends it forward, so knees bend with -x.

const CAMO := [Color(0.22, 0.28, 0.11), Color(0.33, 0.23, 0.12), Color(0.44, 0.38, 0.23), Color(0.14, 0.18, 0.08)]
const OLIVE := [Color(0.24, 0.32, 0.14), Color(0.22, 0.30, 0.13), Color(0.26, 0.34, 0.15)]
const KHAKI := [Color(0.55, 0.47, 0.30), Color(0.51, 0.44, 0.28), Color(0.58, 0.50, 0.32)]
const RIG := Color(0.17, 0.19, 0.10)
const HELMET := Color(0.19, 0.24, 0.12)
const PAINT := Color(0.12, 0.2, 0.09)
const PAINT2 := Color(0.06, 0.07, 0.05)
const BOOT := Color(0.15, 0.11, 0.08)
const GUN := Color(0.14, 0.14, 0.15)
const SKIN := Color(0.55, 0.38, 0.26)

const HIP_Y := 0.92
const THIGH := 0.44
const SHIN := 0.40
const SHOULDER_Y := 0.58     # above the hips, in body space
const UPPER := 0.30
const FORE := 0.28

static var _cache := {}


static func _pal(kind: String) -> Array:
	match kind:
		"uri":
			return OLIVE
		"sentry":
			return KHAKI
		"militant":
			return [Color(0.30, 0.30, 0.32), Color(0.28, 0.28, 0.30)]
		"general":
			return [Color(0.27, 0.33, 0.18), Color(0.25, 0.31, 0.17)]
		"grenadier", "ghatak", "inf99", "sikh99", "radio99":
			return OLIVE
		"nli":
			return [Color(0.52, 0.46, 0.33), Color(0.47, 0.42, 0.30)]
		"shepherd":
			return [Color(0.45, 0.14, 0.16), Color(0.38, 0.11, 0.13)]
	return CAMO


const K99 := ["grenadier", "ghatak", "inf99", "sikh99", "radio99"]
const NLI_JACKET := Color(0.36, 0.37, 0.38)
const SHAWL := Color(0.4, 0.28, 0.18)
const ROPE := Color(0.7, 0.62, 0.44)


static func _k99(kind: String) -> bool:
	return kind in K99


## Long-coat figures (tunic or coat below the jacket): drawn with the militant's parts in their own colours.
static func _robe(kind: String) -> bool:
	return kind == "militant" or kind == "nli" or kind == "shepherd"


static func _sleeve(kind: String) -> Color:
	match kind:
		"nli":
			return NLI_JACKET
		"shepherd":
			return Color(0.45, 0.14, 0.16)
	return Color(0.42, 0.30, 0.20)


const JACKETS := [Color(0.55, 0.18, 0.15), Color(0.2, 0.3, 0.5), Color(0.62, 0.55, 0.42), Color(0.25, 0.4, 0.3), Color(0.42, 0.42, 0.45)]


static func _civ(kind: String) -> bool:
	return kind == "reporter" or kind == "general"


## A box split into n blocks along one axis, each its own tone: the flat camouflage blocks of the portraits.
static func _camo(m: MB, ctr: Vector3, sz: Vector3, pal: Array, n := 2, axis := 1) -> void:
	for i in n:
		var s := sz
		s[axis] = sz[axis] / n
		var c := ctr
		c[axis] = ctr[axis] - sz[axis] * 0.5 + s[axis] * (i + 0.5)
		m.box(c, s, pal[int(m.rnd() * 97.0) % pal.size()])


## Raised patches on a camouflaged part, so the blocks read even from the side.
static func _patches(m: MB, ctr: Vector3, sz: Vector3, pal: Array, count: int) -> void:
	if pal.size() < 3:
		return
	for i in count:
		var face := int(m.rnd() * 4.0)
		var p := ctr + Vector3((m.rnd() - 0.5) * sz.x * 0.7, (m.rnd() - 0.5) * sz.y * 0.8, (m.rnd() - 0.5) * sz.z * 0.7)
		var ps := Vector3(sz.x * 0.45, sz.y * (0.2 + m.rnd() * 0.25), sz.z * 0.45)
		if face < 2:
			p.z = ctr.z + (sz.z * 0.5 + 0.004) * (1.0 if face == 1 else -1.0)
			ps.z = 0.012
		else:
			p.x = ctr.x + (sz.x * 0.5 + 0.004) * (1.0 if face == 3 else -1.0)
			ps.x = 0.012
		m.box(p, ps, pal[int(m.rnd() * 97.0) % pal.size()])


static func _mesh(kind: String, part: String, variant: int) -> ArrayMesh:
	var key := "%s_%s_%d" % [kind, part, variant]
	if _cache.has(key):
		return _cache[key]
	var m := MB.new()
	m._h = 1000 + variant * 37 + (kind + part).hash() % 991
	m.jit = 0.03
	var pal := _pal(kind)
	if kind == "reporter":
		pal = [Color(0.16, 0.16, 0.2), JACKETS[variant % JACKETS.size()]]     # trousers, jacket
	var camo := pal.size() > 2 and kind != "uri" and kind != "sentry" and not _k99(kind)
	match part:
		"thigh":
			if _civ(kind):
				m.box(Vector3(0, -THIGH * 0.5, 0), Vector3(0.17, THIGH + 0.04, 0.19), pal[0])
			elif _robe(kind):
				m.box(Vector3(0, -THIGH * 0.5, 0), Vector3(0.18, THIGH + 0.04, 0.2), pal[0])
			else:
				_camo(m, Vector3(0, -THIGH * 0.5, 0), Vector3(0.17, THIGH + 0.04, 0.19), pal, 3)
				if camo:
					_patches(m, Vector3(0, -THIGH * 0.5, 0), Vector3(0.17, THIGH, 0.19), pal, 2)
					m.box(Vector3(0.0, -THIGH * 0.45, -0.1), Vector3(0.11, 0.12, 0.02), RIG)        # cargo pocket
		"shin":
			if _civ(kind):
				m.box(Vector3(0, -SHIN * 0.45, 0), Vector3(0.15, SHIN * 0.9, 0.17), pal[0])
				m.box(Vector3(0, -SHIN - 0.01, -0.05), Vector3(0.14, 0.1, 0.26), Color(0.12, 0.1, 0.08))
			elif kind == "nli" or kind == "shepherd":
				m.box(Vector3(0, -SHIN * 0.45, 0), Vector3(0.16, SHIN * 0.9, 0.18), pal[1])
				m.box(Vector3(0, -SHIN + 0.04, 0.0), Vector3(0.16, 0.16, 0.19), BOOT)
				m.box(Vector3(0, -SHIN - 0.01, -0.06), Vector3(0.15, 0.08, 0.27), BOOT)
			elif kind == "militant":
				m.box(Vector3(0, -SHIN * 0.5, 0), Vector3(0.16, SHIN, 0.18), pal[1])
				m.box(Vector3(0, -SHIN - 0.03, -0.04), Vector3(0.13, 0.05, 0.25), Color(0.36, 0.24, 0.14))   # sandal
				m.box(Vector3(0, -SHIN + 0.01, -0.04), Vector3(0.11, 0.05, 0.2), SKIN)
			else:
				_camo(m, Vector3(0, -SHIN * 0.42, 0), Vector3(0.15, SHIN * 0.84, 0.17), pal, 2)
				if camo:
					m.box(Vector3(0, -0.02, -0.09), Vector3(0.14, 0.12, 0.05), RIG)                  # knee pad
				m.box(Vector3(0, -SHIN + 0.04, 0.0), Vector3(0.16, 0.16, 0.19), BOOT)
				m.box(Vector3(0, -SHIN - 0.01, -0.06), Vector3(0.15, 0.08, 0.27), BOOT)
		"body":
			_body(m, kind, pal, camo)
		"upper":
			if _civ(kind):
				m.box(Vector3(0, -UPPER * 0.5, 0), Vector3(0.13, UPPER + 0.06, 0.14), pal[1])
			elif _robe(kind):
				m.box(Vector3(0, -UPPER * 0.5, 0), Vector3(0.14, UPPER + 0.06, 0.15), _sleeve(kind))
			else:
				_camo(m, Vector3(0, -UPPER * 0.5, 0), Vector3(0.13, UPPER + 0.06, 0.14), pal, 2)
		"fore":
			var hand := RIG if camo else SKIN
			if _civ(kind):
				m.box(Vector3(0, -FORE * 0.45, 0), Vector3(0.12, FORE * 0.9, 0.13), pal[1])
				hand = SKIN
			elif _robe(kind):
				m.box(Vector3(0, -FORE * 0.5, 0), Vector3(0.13, FORE, 0.14), _sleeve(kind))
				hand = SKIN
			else:
				_camo(m, Vector3(0, -FORE * 0.45, 0), Vector3(0.12, FORE * 0.9, 0.13), pal, 2)
			m.box(Vector3(0, -FORE - 0.04, 0), Vector3(0.1, 0.11, 0.12), hand)
		"head":
			_head(m, kind)
		"rifle":
			_rifle(m)
		"tube":
			m.cyl(Vector3(0, 0, 0.55), Vector3(0, 0, -0.55), 0.075, 0.075, 8, Color(0.22, 0.26, 0.15), true, true)
			m.cyl(Vector3(0, 0, 0.55), Vector3(0, 0, 0.66), 0.075, 0.1, 8, Color(0.17, 0.2, 0.12), false, false)   # venturi
			m.box(Vector3(0, -0.12, -0.08), Vector3(0.05, 0.16, 0.06), GUN)      # grip
			m.box(Vector3(0.09, 0.03, -0.2), Vector3(0.05, 0.08, 0.16), GUN)     # sight
	_cache[key] = m.commit()
	return _cache[key]


static func _body(m: MB, kind: String, pal: Array, camo: bool) -> void:
	if _civ(kind):
		m.box(Vector3(0, 0.02, 0), Vector3(0.36, 0.22, 0.22), pal[0])
		m.box(Vector3(0, 0.36, 0), Vector3(0.44, 0.52, 0.27), pal[1])
		m.box(Vector3(0, 0.12, 0), Vector3(0.38, 0.06, 0.24), Color(0.15, 0.12, 0.1))
		if kind == "general":
			m.box(Vector3(0, 0.62, 0), Vector3(0.18, 0.1, 0.18), pal[1].darkened(0.1))
			for sd in [-1.0, 1.0]:
				m.box(Vector3(0.18 * sd, 0.6, 0.0), Vector3(0.12, 0.03, 0.2), pal[1].darkened(0.15))
		else:
			m.cyl(Vector3(0.16, 0.6, -0.1), Vector3(-0.18, 0.1, -0.14), 0.015, 0.015, 3, Color(0.1, 0.1, 0.1), false, false)
			m.box(Vector3(-0.17, 0.12, -0.14), Vector3(0.14, 0.12, 0.1), Color(0.1, 0.1, 0.11))
		m.box(Vector3(0, 0.63, 0), Vector3(0.14, 0.08, 0.14), SKIN)
		return
	if kind == "nli" or kind == "shepherd":
		_body_robe(m, kind, pal)
		return
	if _k99(kind):
		_body99(m, kind, pal)
		return
	if kind == "militant":
		m.box(Vector3(0, 0.0, 0), Vector3(0.38, 0.22, 0.24), pal[0])                              # hips
		m.box(Vector3(0, -0.2, 0), Vector3(0.46, 0.34, 0.3), pal[0])                              # tunic below the jacket
		m.box(Vector3(0, -0.42, 0), Vector3(0.5, 0.12, 0.32), pal[1])                             # tunic hem at the knee
		m.box(Vector3(0, 0.36, 0), Vector3(0.48, 0.56, 0.3), Color(0.42, 0.30, 0.20))            # padded jacket
		m.box(Vector3(0, 0.2, -0.155), Vector3(0.1, 0.42, 0.02), Color(0.34, 0.24, 0.15))        # jacket opening
		m.box(Vector3(0, 0.66, -0.02), Vector3(0.3, 0.12, 0.26), Color(0.5, 0.46, 0.34))        # scarf at the neck
		m.box(Vector3(0, 0.36, 0.22), Vector3(0.32, 0.4, 0.18), Color(0.14, 0.14, 0.15))         # pack
		m.cyl(Vector3(-0.2, 0.62, -0.17), Vector3(0.22, 0.05, 0.2), 0.02, 0.02, 4, Color(0.4, 0.36, 0.28), false, false)   # rifle sling
		return
	m.box(Vector3(0, 0.02, 0), Vector3(0.36, 0.22, 0.22), pal[0])                                 # hips
	_camo(m, Vector3(0, 0.36, 0), Vector3(0.42, 0.5, 0.25), pal, 3)                              # torso
	if camo:
		_patches(m, Vector3(0, 0.36, 0), Vector3(0.42, 0.5, 0.25), pal, 4)
	m.box(Vector3(0, 0.12, 0), Vector3(0.38, 0.06, 0.24), RIG if camo else Color(0.2, 0.18, 0.14))   # belt
	match kind:
		"para", "gunner", "radio", "tango":
			m.box(Vector3(0, 0.36, -0.14), Vector3(0.4, 0.36, 0.06), RIG)                          # plate carrier front
			for i in 3:
				m.box(Vector3(-0.12 + i * 0.12, 0.28, -0.185), Vector3(0.1, 0.14, 0.05), RIG.darkened(0.15))   # magazine pouches
			m.box(Vector3(-0.1, 0.47, -0.18), Vector3(0.14, 0.09, 0.04), RIG.lightened(0.06))      # admin pouch
			for s in [-1.0, 1.0]:
				m.box(Vector3(0.13 * s, 0.56, 0.0), Vector3(0.08, 0.04, 0.3), RIG)                  # shoulder straps
			var pk := Color(0.27, 0.31, 0.17)
			m.box(Vector3(0, 0.38, 0.22), Vector3(0.34, 0.42, 0.2), pk)                            # small pack
			m.box(Vector3(0, 0.22, 0.33), Vector3(0.26, 0.14, 0.05), pk.darkened(0.15))
			if kind == "radio" or kind == "tango":
				m.box(Vector3(0.1, 0.62, 0.22), Vector3(0.1, 0.1, 0.1), GUN)
				m.cyl(Vector3(0.12, 0.66, 0.24), Vector3(0.13, 1.25, 0.28), 0.01, 0.006, 3, GUN, false, false)   # antenna
		"uri":
			m.box(Vector3(0, 0.4, -0.13), Vector3(0.06, 0.4, 0.02), pal[0].darkened(0.12))         # shirt front
			for s in [-1.0, 1.0]:
				m.box(Vector3(0.1 * s, 0.45, -0.13), Vector3(0.1, 0.08, 0.02), pal[0].darkened(0.08))   # pockets
			m.cyl(Vector3(0.18, 0.62, 0.12), Vector3(-0.2, -0.05, 0.16), 0.02, 0.02, 4, Color(0.22, 0.2, 0.14), false, false)   # sling
			_rifle_at(m, Transform3D(Basis(Vector3.BACK, deg_to_rad(62)), Vector3(0, 0.3, 0.17)))   # rifle slung on the back
		"sentry":
			m.box(Vector3(0, 0.12, -0.12), Vector3(0.12, 0.1, 0.05), pal[0].darkened(0.2))          # buckle pouch
			for s in [-1.0, 1.0]:
				m.box(Vector3(0.12 * s, 0.36, 0.0), Vector3(0.05, 0.52, 0.27), pal[0].darkened(0.12))   # webbing straps
	m.box(Vector3(0, 0.63, 0), Vector3(0.14, 0.08, 0.14), PAINT if camo else SKIN)                # neck


## Kargil 1999 Indian figures: plain olive dress (no camouflage), kit by kind.
static func _body99(m: MB, kind: String, pal: Array) -> void:
	m.box(Vector3(0, 0.02, 0), Vector3(0.36, 0.22, 0.22), pal[0])                                 # hips
	var padded := kind == "inf99" or kind == "sikh99" or kind == "radio99"
	if padded:
		var jk := Color(0.27, 0.33, 0.17)
		m.box(Vector3(0, 0.36, 0), Vector3(0.47, 0.54, 0.29), jk)                                 # padded jacket
		for i in 3:
			m.box(Vector3(0, 0.18 + i * 0.16, -0.147), Vector3(0.45, 0.025, 0.02), jk.darkened(0.18))   # quilting seams
		m.box(Vector3(0, 0.12, 0), Vector3(0.4, 0.06, 0.3), Color(0.2, 0.2, 0.12))                # belt
	else:
		_camo(m, Vector3(0, 0.36, 0), Vector3(0.42, 0.5, 0.25), pal, 3)                          # shirt
		m.box(Vector3(0, 0.12, 0), Vector3(0.38, 0.06, 0.24), Color(0.2, 0.2, 0.12))              # belt
		for s in [-1.0, 1.0]:
			m.box(Vector3(0.1 * s, 0.46, -0.13), Vector3(0.1, 0.09, 0.02), pal[0].darkened(0.1))    # pockets
	var pk := Color(0.25, 0.29, 0.15)
	match kind:
		"inf99", "sikh99", "radio99":
			m.box(Vector3(0, 0.36, 0.27), Vector3(0.4, 0.56, 0.26), pk)                          # heavy pack
			m.box(Vector3(0, 0.2, 0.42), Vector3(0.3, 0.18, 0.06), pk.darkened(0.15))
			m.cyl(Vector3(-0.24, 0.7, 0.27), Vector3(0.24, 0.7, 0.27), 0.09, 0.09, 7, Color(0.3, 0.3, 0.22), true, true)   # bedroll
			for s in [-1.0, 1.0]:
				m.box(Vector3(0.13 * s, 0.56, 0.0), Vector3(0.07, 0.04, 0.32), Color(0.2, 0.2, 0.12))   # straps
			if kind == "radio99":
				m.box(Vector3(0.1, 0.72, 0.3), Vector3(0.18, 0.16, 0.12), GUN)                    # radio set
				m.cyl(Vector3(0.14, 0.78, 0.32), Vector3(0.16, 1.5, 0.36), 0.012, 0.007, 3, GUN, false, false)   # antenna
		"grenadier", "ghatak":
			m.box(Vector3(0, 0.38, 0.2), Vector3(0.3, 0.36, 0.16), pk)                           # light pack
			m.cyl(Vector3(0.18, 0.62, 0.12), Vector3(-0.2, -0.05, 0.16), 0.02, 0.02, 4, Color(0.22, 0.2, 0.14), false, false)   # sling
			_rifle_at(m, Transform3D(Basis(Vector3.BACK, deg_to_rad(62)), Vector3(0, 0.3, 0.3)))     # rifle slung on the back
			_coil(m)
			if kind == "ghatak":
				for s in [-1.0, 1.0]:
					m.box(Vector3(0.12 * s, 0.4, -0.14), Vector3(0.05, 0.56, 0.02), Color(0.12, 0.12, 0.1))   # harness straps
				m.box(Vector3(0, 0.06, -0.12), Vector3(0.4, 0.07, 0.05), Color(0.12, 0.12, 0.1))
				m.box(Vector3(0.1, 0.02, -0.16), Vector3(0.07, 0.1, 0.03), Color(0.55, 0.55, 0.55))    # karabiner
	m.box(Vector3(0, 0.63, 0), Vector3(0.14, 0.08, 0.14), SKIN)                                   # neck


## A coil of climbing rope worn across the body, right shoulder to left hip (K01, the Young Grenadier portrait).
static func _coil(m: MB) -> void:
	var c := Vector3(0, 0.36, 0)
	var a := Vector3(0.2, 0.28, 0).normalized()      # along the diagonal
	var b := Vector3(0, 0, 1)
	for loop in 2:
		var ra := 0.37 + loop * 0.025
		var rb := 0.2 + loop * 0.02
		var prev := Vector3.ZERO
		for i in 15:
			var t := TAU * i / 14.0
			var p := c + a * cos(t) * ra + b * sin(t) * rb
			if i > 0:
				m.cyl(prev, p, 0.03, 0.03, 4, ROPE.darkened(0.08 * loop), false, false)
			prev = p


## NLI defender (long khaki tunic, grey padded jacket, brown shawl) and the Ladakhi shepherd (long maroon coat, sash).
static func _body_robe(m: MB, kind: String, pal: Array) -> void:
	m.box(Vector3(0, 0.0, 0), Vector3(0.38, 0.22, 0.24), pal[0])                                 # hips
	m.box(Vector3(0, -0.2, 0), Vector3(0.46, 0.34, 0.3), pal[0])                                 # tunic or coat skirt
	m.box(Vector3(0, -0.42, 0), Vector3(0.5, 0.12, 0.32), pal[1])                                # hem at the knee
	if kind == "nli":
		m.box(Vector3(0, 0.36, 0), Vector3(0.48, 0.56, 0.3), NLI_JACKET)                         # padded jacket
		m.box(Vector3(0, 0.2, -0.155), Vector3(0.1, 0.42, 0.02), NLI_JACKET.darkened(0.2))        # opening
		m.box(Vector3(0, 0.56, 0.02), Vector3(0.52, 0.16, 0.34), SHAWL)                          # shawl over the shoulders
		m.box(Vector3(0, 0.36, 0.17), Vector3(0.5, 0.3, 0.04), SHAWL.darkened(0.08))
		m.cyl(Vector3(-0.22, 0.6, -0.17), Vector3(0.22, 0.05, -0.17), 0.03, 0.03, 4, Color(0.3, 0.24, 0.14), false, false)   # bandolier
	else:
		m.box(Vector3(0, 0.36, 0), Vector3(0.48, 0.56, 0.3), pal[0])                             # coat
		m.box(Vector3(0, 0.1, 0), Vector3(0.5, 0.1, 0.32), Color(0.85, 0.6, 0.2))                # sash
		m.box(Vector3(0.08, 0.36, -0.155), Vector3(0.05, 0.5, 0.02), pal[1])                     # wrap edge
	m.box(Vector3(0, 0.63, 0), Vector3(0.14, 0.08, 0.14), SKIN)                                   # neck


static func _head(m: MB, kind: String) -> void:
	var face := PAINT
	match kind:
		"uri", "sentry", "reporter", "general":
			face = SKIN
		"militant", "grenadier", "ghatak", "inf99", "sikh99", "radio99", "nli", "shepherd":
			face = SKIN
	m.ico(Vector3(0, 0.12, 0), 0.13, face, Vector3(0.95, 1.12, 1.0), 0.05)
	match kind:
		"para", "gunner", "radio":
			m.box(Vector3(0.03, 0.12, -0.115), Vector3(0.2, 0.05, 0.03), PAINT2, Transform3D(Basis(Vector3.BACK, deg_to_rad(-25)), Vector3.ZERO))   # paint stripe
			m.ico(Vector3(0, 0.2, 0.01), 0.165, HELMET, Vector3(1.05, 0.72, 1.12), 0.05)       # helmet
			m.box(Vector3(0, 0.15, -0.14), Vector3(0.26, 0.03, 0.06), HELMET.darkened(0.1))   # brim edge
		"tango":
			m.box(Vector3(0.03, 0.12, -0.115), Vector3(0.2, 0.05, 0.03), PAINT2, Transform3D(Basis(Vector3.BACK, deg_to_rad(-25)), Vector3.ZERO))
			m.ico(Vector3(0, 0.2, 0.01), 0.14, Color(0.24, 0.28, 0.16), Vector3(1.0, 0.6, 1.05), 0.04)   # bandana
			m.box(Vector3(0.0, 0.19, 0.15), Vector3(0.08, 0.06, 0.08), Color(0.24, 0.28, 0.16))       # knot
			m.box(Vector3(0.04, 0.15, 0.2), Vector3(0.05, 0.12, 0.03), Color(0.24, 0.28, 0.16))      # tails
		"uri":
			m.ico(Vector3(0, 0.22, 0.0), 0.135, OLIVE[0], Vector3(1.0, 0.5, 1.05), 0.03)         # cap
			m.box(Vector3(0, 0.2, -0.15), Vector3(0.2, 0.025, 0.1), OLIVE[0].darkened(0.1))      # peak
		"sentry":
			m.ico(Vector3(0, 0.2, 0.01), 0.165, KHAKI[0].darkened(0.05), Vector3(1.05, 0.75, 1.1), 0.05)
		"reporter":
			m.ico(Vector3(0, 0.2, 0.03), 0.135, Color(0.1, 0.08, 0.06), Vector3(1.0, 0.6, 1.05), 0.05)
		"general":
			m.ico(Vector3(0, 0.23, 0.0), 0.14, Color(0.27, 0.33, 0.18), Vector3(1.05, 0.45, 1.1), 0.03)
			m.box(Vector3(0, 0.2, -0.13), Vector3(0.24, 0.025, 0.12), Color(0.1, 0.09, 0.08))
			m.box(Vector3(0, 0.19, 0.0), Vector3(0.27, 0.05, 0.27), Color(0.24, 0.29, 0.16))
		"grenadier":
			m.ico(Vector3(0, 0.22, 0.0), 0.135, OLIVE[0], Vector3(1.0, 0.5, 1.05), 0.03)         # cap
			m.box(Vector3(0, 0.2, -0.15), Vector3(0.2, 0.025, 0.1), OLIVE[0].darkened(0.1))      # peak
		"ghatak", "inf99", "radio99":
			m.ico(Vector3(0, 0.2, 0.01), 0.168, HELMET, Vector3(1.06, 0.74, 1.1), 0.05)          # steel helmet
			m.box(Vector3(0, 0.15, 0.0), Vector3(0.33, 0.03, 0.33), HELMET.darkened(0.12))      # rim
		"sikh99":
			m.ico(Vector3(0, 0.2, 0.0), 0.15, Color(0.17, 0.21, 0.11), Vector3(1.0, 0.75, 1.05), 0.04)   # patka
			m.box(Vector3(0, 0.03, -0.07), Vector3(0.22, 0.16, 0.14), Color(0.08, 0.07, 0.06))   # beard
			m.box(Vector3(0, -0.04, -0.06), Vector3(0.14, 0.08, 0.1), Color(0.08, 0.07, 0.06))
		"nli":
			m.ico(Vector3(0, 0.21, 0.01), 0.145, Color(0.45, 0.45, 0.46), Vector3(1.0, 0.62, 1.0), 0.04)   # grey woollen cap
			m.box(Vector3(0, 0.15, 0.0), Vector3(0.3, 0.06, 0.3), Color(0.4, 0.4, 0.41))       # rolled brim
		"shepherd":
			m.ico(Vector3(0, 0.21, 0.01), 0.15, Color(0.3, 0.22, 0.15), Vector3(1.0, 0.7, 1.0), 0.04)    # woollen cap
			for s in [-1.0, 1.0]:
				m.box(Vector3(0.12 * s, 0.1, 0.0), Vector3(0.04, 0.14, 0.12), Color(0.3, 0.22, 0.15))  # ear flaps
		"militant":
			m.box(Vector3(0, 0.07, -0.08), Vector3(0.25, 0.1, 0.12), Color(0.5, 0.46, 0.34))   # scarf over the lower face
			m.ico(Vector3(0, 0.21, 0.01), 0.14, Color(0.1, 0.1, 0.11), Vector3(1.0, 0.65, 1.0), 0.04)   # woollen cap


static func _rifle(m: MB) -> void:
	_rifle_at(m, Transform3D.IDENTITY)


## Assault rifle along +X (muzzle at +X), centre at the origin of xf.
static func _rifle_at(m: MB, xf: Transform3D) -> void:
	m.box(Vector3(0.0, 0.0, 0), Vector3(0.42, 0.08, 0.06), GUN, xf)                        # receiver
	m.box(Vector3(0.36, 0.01, 0), Vector3(0.32, 0.035, 0.035), GUN, xf)                   # barrel
	m.box(Vector3(-0.32, -0.02, 0), Vector3(0.24, 0.09, 0.05), GUN, xf)                  # stock
	m.box(Vector3(0.04, -0.1, 0), Vector3(0.06, 0.16, 0.045), GUN, xf)                   # magazine
	m.box(Vector3(-0.08, -0.08, 0), Vector3(0.05, 0.1, 0.04), GUN, xf)                   # grip
	m.box(Vector3(0.05, 0.06, 0), Vector3(0.1, 0.04, 0.04), GUN.lightened(0.1), xf)      # sight


static func _mi(parent: Node3D, mesh: Mesh, pos := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = pos
	parent.add_child(mi)
	return mi


static func _node(parent: Node3D, nm: String, pos: Vector3) -> Node3D:
	var n := Node3D.new()
	n.name = nm
	n.position = pos
	parent.add_child(n)
	return n


## Build a figure. Returns the joint dictionary (see the header). size scales the whole figure.
static func make(parent: Node3D, kind: String, pos: Vector3, yaw := 0.0, variant := 0, size := 1.0) -> Dictionary:
	var root := Node3D.new()
	root.position = pos
	root.rotation.y = yaw
	root.scale = Vector3.ONE * size
	parent.add_child(root)
	var v := variant % 4
	var f := {"root": root, "kind": kind}
	var hips := _node(root, "hips", Vector3(0, HIP_Y, 0))
	f["hips"] = hips
	for s in [1.0, -1.0]:
		var sfx := "L" if s > 0.0 else "R"
		var leg := _node(hips, "leg" + sfx, Vector3(0.1 * s, 0, 0))
		_mi(leg, _mesh(kind, "thigh", v + (0 if s > 0.0 else 1)))
		var shin := _node(leg, "shin", Vector3(0, -THIGH, 0))
		_mi(shin, _mesh(kind, "shin", v))
		f["leg" + sfx] = leg
		f["shin" + sfx] = shin
	var body := _node(hips, "body", Vector3.ZERO)
	_mi(body, _mesh(kind, "body", v))
	f["body"] = body
	var head := _node(body, "head", Vector3(0, 0.66, 0))
	_mi(head, _mesh(kind, "head", 0))
	f["head"] = head
	for s in [1.0, -1.0]:
		var sfx := "L" if s > 0.0 else "R"
		var arm := _node(body, "arm" + sfx, Vector3(0.27 * s, SHOULDER_Y, 0))
		_mi(arm, _mesh(kind, "upper", v + (0 if s > 0.0 else 2)))
		var fore := _node(arm, "fore", Vector3(0, -UPPER, 0))
		_mi(fore, _mesh(kind, "fore", v))
		f["arm" + sfx] = arm
		f["fore" + sfx] = fore
	if kind in ["para", "gunner", "radio", "tango", "sentry", "inf99", "sikh99", "radio99", "nli"]:
		var rifle := _node(body, "rifle", Vector3(0.02, 0.33, -0.3))
		rifle.rotation = Vector3(0, deg_to_rad(10), deg_to_rad(-32))
		_mi(rifle, _mesh(kind, "rifle", 0))
		f["rifle"] = rifle
	if kind == "gunner":
		var tube := _node(body, "tube", Vector3(0.2, 0.66, 0.05))
		_mi(tube, _mesh(kind, "tube", 0))
		f["tube"] = tube
	hold(f)
	return f


## Arms in the carry position (rifle across the chest), or hanging for the militant and the Uri soldier.
static func hold(f: Dictionary) -> void:
	var k: String = f["kind"]
	var aL: Node3D = f["armL"]
	var aR: Node3D = f["armR"]
	var fL: Node3D = f["foreL"]
	var fR: Node3D = f["foreR"]
	if k == "shepherd":
		aL.rotation = Vector3(0.05, 0, 0.08)
		fL.rotation = Vector3(0.25, 0, 0)
		aR.rotation = Vector3(0.3, 0, -0.1)
		fR.rotation = Vector3(0.9, 0, 0)
		return
	if k in ["militant", "uri", "reporter", "general", "grenadier", "ghatak"]:
		aL.rotation = Vector3(0.05, 0, 0.08)
		aR.rotation = Vector3(0.05, 0, -0.08)
		fL.rotation = Vector3(0.25, 0, 0)
		fR.rotation = Vector3(0.25, 0, 0)
		if k == "militant":
			aR.rotation = Vector3(-0.1, 0, -0.05)
			fR.rotation = Vector3(0.9, 0, 0)          # hand on the sling
		return
	if k == "gunner":
		aR.rotation = Vector3(0.0, 0, -0.05)
		fR.rotation = Vector3(2.4, 0, 0.0)            # steadying the tube on the shoulder
		aL.rotation = Vector3(0.75, 0, -0.45)
		fL.rotation = Vector3(1.1, 0, 0)
		return
	aR.rotation = Vector3(0.35, 0, 0.32)
	fR.rotation = Vector3(1.25, 0, 0)
	aL.rotation = Vector3(0.75, 0, -0.45)
	fL.rotation = Vector3(1.05, 0, 0)


## Tango's halt signal: right fist raised at shoulder height. k 0..1 blends it in.
static func halt_signal(f: Dictionary, k: float) -> void:
	var aR: Node3D = f["armR"]
	var fR: Node3D = f["foreR"]
	aR.rotation = Vector3(lerpf(0.35, 1.6, k), 0, lerpf(0.32, -0.35, k))
	fR.rotation = Vector3(lerpf(1.25, 1.55, k), 0, 0)


## Walking or climbing gait. ph: phase in radians (advance it with distance), amp: stride, lean: forward lean (rad),
## climb 0..1 lifts the knees for steep ground.
static func walk(f: Dictionary, ph: float, amp := 0.45, lean := 0.12, climb := 0.0) -> void:
	var s := sin(ph)
	var lift := climb * 0.45
	(f["legL"] as Node3D).rotation.x = s * amp + lift
	(f["legR"] as Node3D).rotation.x = -s * amp + lift
	(f["shinL"] as Node3D).rotation.x = -maxf(0.0, cos(ph)) * amp * 1.4 - lift * 0.9
	(f["shinR"] as Node3D).rotation.x = -maxf(0.0, -cos(ph)) * amp * 1.4 - lift * 0.9
	(f["hips"] as Node3D).position.y = HIP_Y - lift * 0.12 + absf(cos(ph)) * 0.03 * (1.0 + climb)
	(f["body"] as Node3D).rotation = Vector3(-lean - climb * 0.25, sin(ph) * 0.05, sin(ph) * 0.025)
	(f["head"] as Node3D).rotation.x = lean * 0.6 + climb * 0.2         # look ahead, not at the ground


## Running: longer stride, deep lean, more bounce.
static func run(f: Dictionary, ph: float) -> void:
	walk(f, ph, 0.8, 0.32)
	(f["hips"] as Node3D).position.y = HIP_Y + absf(sin(ph)) * 0.08 - 0.04
	(f["foreL"] as Node3D).rotation.x = 1.25 + sin(ph) * 0.2


## Crouch (k 0..1): knees deep, hips low, torso forward. Feet stay on the ground.
static func crouch(f: Dictionary, k: float, lean := 0.35) -> void:
	for sfx in ["L", "R"]:
		(f["leg" + sfx] as Node3D).rotation.x = 1.35 * k
		(f["shin" + sfx] as Node3D).rotation.x = -2.2 * k
	(f["legL"] as Node3D).rotation.z = 0.12 * k
	(f["legR"] as Node3D).rotation.z = -0.12 * k
	(f["hips"] as Node3D).position.y = HIP_Y - 0.44 * k
	(f["hips"] as Node3D).position.z = 0.12 * k
	(f["body"] as Node3D).rotation = Vector3(-lean * k, 0, 0)
	(f["head"] as Node3D).rotation.x = lean * 0.8 * k


## Kneel on the right knee (k 0..1), left foot forward.
static func kneel(f: Dictionary, k: float) -> void:
	(f["legL"] as Node3D).rotation.x = 1.45 * k
	(f["shinL"] as Node3D).rotation.x = -1.5 * k
	(f["legR"] as Node3D).rotation.x = -0.15 * k
	(f["shinR"] as Node3D).rotation.x = -1.45 * k
	(f["hips"] as Node3D).position.y = HIP_Y - 0.42 * k
	(f["body"] as Node3D).rotation = Vector3(-0.12 * k, 0, 0)


## Look up toward something (radians, + looks up: the face is on -Z, so +x tips it back).
static func look_up(f: Dictionary, a: float) -> void:
	(f["head"] as Node3D).rotation.x = a


## Climbing a steep face (K01, K14): the figure faces the rock (-Z into the wall). ph advances with height climbed.
## Arms reach up in turn, the opposite knee lifts; the body leans into the rock.
static func climb(f: Dictionary, ph: float, k := 1.0) -> void:
	var s := sin(ph)
	var c := cos(ph)
	(f["armL"] as Node3D).rotation = Vector3(lerpf(0.05, 2.5 + 0.45 * s, k), 0, lerpf(0.08, -0.25, k))
	(f["armR"] as Node3D).rotation = Vector3(lerpf(0.05, 2.5 - 0.45 * s, k), 0, lerpf(-0.08, 0.25, k))
	(f["foreL"] as Node3D).rotation.x = lerpf(0.25, 0.35 + 0.3 * maxf(0.0, -s), k)
	(f["foreR"] as Node3D).rotation.x = lerpf(0.25, 0.35 + 0.3 * maxf(0.0, s), k)
	(f["legL"] as Node3D).rotation = Vector3(k * (0.25 + 0.75 * maxf(0.0, -s)), 0, 0.1 * k)
	(f["legR"] as Node3D).rotation = Vector3(k * (0.25 + 0.75 * maxf(0.0, s)), 0, -0.1 * k)
	(f["shinL"] as Node3D).rotation.x = -k * (0.3 + 1.1 * maxf(0.0, -s))
	(f["shinR"] as Node3D).rotation.x = -k * (0.3 + 1.1 * maxf(0.0, s))
	(f["hips"] as Node3D).position = Vector3(0, HIP_Y + 0.04 * c * k, 0.08 * k)
	(f["body"] as Node3D).rotation = Vector3(-0.12 * k, 0.06 * s * k, 0)
	(f["head"] as Node3D).rotation.x = 0.45 * k                     # looking up the face


## Lying prone and crawling forward (S29): body flat, arms reaching ahead in turn. k 0..1 blends from standing.
static func crawl(f: Dictionary, ph: float, k := 1.0) -> void:
	var s := sin(ph)
	(f["hips"] as Node3D).position = Vector3(0, lerpf(HIP_Y, 0.2, k), 0)
	(f["hips"] as Node3D).rotation.x = -1.45 * k
	(f["body"] as Node3D).rotation = Vector3(0, 0.08 * s * k, 0)
	(f["head"] as Node3D).rotation.x = 1.2 * k
	(f["armL"] as Node3D).rotation = Vector3(k * (2.4 + 0.5 * s), 0, -0.3 * k)
	(f["armR"] as Node3D).rotation = Vector3(k * (2.4 - 0.5 * s), 0, 0.3 * k)
	(f["foreL"] as Node3D).rotation.x = 0.7 * k
	(f["foreR"] as Node3D).rotation.x = 0.7 * k
	(f["legL"] as Node3D).rotation = Vector3(0.15 * s * k, 0, 0.15 * k)
	(f["legR"] as Node3D).rotation = Vector3(-0.15 * s * k, 0, -0.15 * k)
	(f["shinL"] as Node3D).rotation.x = -k * (0.2 + 0.6 * maxf(0.0, s))
	(f["shinR"] as Node3D).rotation.x = -k * (0.2 + 0.6 * maxf(0.0, -s))


## Aiming the rifle over a wall (defenders, S02 and S28-S33): rifle to the shoulder.
static func aim(f: Dictionary, k := 1.0) -> void:
	(f["armR"] as Node3D).rotation = Vector3(lerpf(0.35, 1.3, k), 0, lerpf(0.32, 0.25, k))
	(f["foreR"] as Node3D).rotation.x = lerpf(1.25, 0.6, k)
	(f["armL"] as Node3D).rotation = Vector3(lerpf(0.75, 1.45, k), 0, lerpf(-0.45, -0.35, k))
	(f["foreL"] as Node3D).rotation.x = lerpf(1.05, 0.15, k)
	if f.has("rifle"):
		(f["rifle"] as Node3D).rotation = Vector3(0, lerpf(deg_to_rad(10), deg_to_rad(90), k), lerpf(deg_to_rad(-32), 0.0, k))
		(f["rifle"] as Node3D).position = Vector3(lerpf(0.02, 0.15, k), lerpf(0.33, 0.5, k), lerpf(-0.3, -0.35, k))
