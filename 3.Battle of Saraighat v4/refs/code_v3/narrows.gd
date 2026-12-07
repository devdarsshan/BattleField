class_name Narrows
extends RefCounted
## Set A: the Guwahati narrows, built in code. The Brahmaputra squeezed between steep green hills; Itakhuli hill (south bank,
## Lachit's shelter on its flank) and Aswakranta (north bank). Water level is y = 0. +X is upstream (east), -X is downstream
## (west, where the Mughal fleet comes from), -Z is north, +Z is south.

const XMIN := -1000.0
const XMAX := 1000.0
const ZMIN := -470.0
const ZMAX := 470.0
const STEP := 4.0
const BARS := [[-470.0, 20.0, 75.0, 20.0], [-340.0, -55.0, 50.0, 14.0], [390.0, -30.0, 70.0, 18.0], [530.0, 45.0, 55.0, 15.0],
	[270.0, 28.0, 45.0, 12.0], [-600.0, -30.0, 60.0, 16.0]]

static var _n1: FastNoiseLite
static var _n2: FastNoiseLite
static var _plateau := Vector3.ZERO


static func init_noise() -> void:
	if _n1 != null:
		return
	_n1 = FastNoiseLite.new()
	_n1.seed = 11
	_n1.frequency = 0.0065
	_n1.fractal_octaves = 3
	_n2 = FastNoiseLite.new()
	_n2.seed = 5
	_n2.frequency = 0.03
	var sx := -30.0
	var sz := cz(sx) + hw(sx) + 52.0
	_plateau = Vector3(sx, 0, sz)
	_plateau.y = raw_height(sx, sz)


static func cz(x: float) -> float:
	return 22.0 * sin(x / 230.0 + 0.6) + 10.0 * sin(x / 90.0)


static func hw(x: float) -> float:
	return lerpf(140.0, 46.0, exp(-pow(x / 190.0, 2.0)))


static func shelter_pos() -> Vector3:
	return _plateau


static func raw_height(x: float, z: float) -> float:
	var c := cz(x)
	var w := hw(x)
	var dz := z - c
	var d := absf(dz) - w
	var h := 0.0
	if d < 0.0:
		h = lerpf(0.4, -3.0, smoothstep(0.0, 12.0, -d))
		for b in BARS:
			var ex: float = (x - b[0]) / b[2]
			var ez: float = (z - (c + b[1])) / b[3]
			var e: float = ex * ex + ez * ez
			if e < 1.0:
				h = maxf(h, lerpf(-3.0, 0.55, smoothstep(0.0, 0.7, 1.0 - e)))
		return h
	var nar := exp(-pow(x / 190.0, 2.0))
	var rw := lerpf(150.0, 34.0, nar)
	var t := smoothstep(0.0, 1.0, clampf(d / rw, 0.0, 1.0))
	var base := 32.0 + 26.0 * _n1.get_noise_2d(x, z) + 0.1 * clampf(d - rw, 0.0, 600.0)
	var hill := 0.0
	if dz > 0.0:
		hill += 46.0 * exp(-(pow(x + 30.0, 2.0) + pow(d - 55.0, 2.0)) / (2.0 * 75.0 * 75.0))
	else:
		hill += 30.0 * exp(-(pow(x - 40.0, 2.0) + pow(d - 50.0, 2.0)) / (2.0 * 80.0 * 80.0))
	var far := 80.0 * smoothstep(240.0, 620.0, d)
	h = 0.4 + smoothstep(0.0, 10.0, d) * 1.6 + t * (base + hill + _n2.get_noise_2d(x, z) * 2.2) + far * t
	return h


static func height(x: float, z: float) -> float:
	var h := raw_height(x, z)
	if _plateau != Vector3.ZERO:
		var dd := Vector2(x - _plateau.x, z - _plateau.z).length()
		h = lerpf(_plateau.y, h, smoothstep(11.0, 26.0, dd))
	return h


static func bank_dist(x: float, z: float) -> float:
	return absf(z - cz(x)) - hw(x)


# ------------------------------------------------------------------ terrain mesh
static func terrain_mesh() -> ArrayMesh:
	var nx := int((XMAX - XMIN) / STEP)
	var nz := int((ZMAX - ZMIN) / STEP)
	var hs := PackedFloat32Array()
	hs.resize((nx + 1) * (nz + 1))
	for ix in nx + 1:
		for iz in nz + 1:
			hs[ix * (nz + 1) + iz] = height(XMIN + ix * STEP, ZMIN + iz * STEP)
	var m := MB.new()
	m._h = 4242
	m.jit = 0.05
	for ix in nx:
		for iz in nz:
			var x0 := XMIN + ix * STEP
			var z0 := ZMIN + iz * STEP
			var a := Vector3(x0, hs[ix * (nz + 1) + iz], z0)
			var b := Vector3(x0 + STEP, hs[(ix + 1) * (nz + 1) + iz], z0)
			var c := Vector3(x0 + STEP, hs[(ix + 1) * (nz + 1) + iz + 1], z0 + STEP)
			var d := Vector3(x0, hs[ix * (nz + 1) + iz + 1], z0 + STEP)
			if (ix + iz) % 2 == 0:
				_face(m, a, b, c)
				_face(m, a, c, d)
			else:
				_face(m, a, b, d)
				_face(m, b, c, d)
	return m.commit()


static func _face(m: MB, a: Vector3, b: Vector3, c: Vector3) -> void:
	var cen := (a + b + c) / 3.0
	var nn := (b - a).cross(c - a).normalized()
	if nn.y < 0.0:
		nn = -nn
	m.tri(a, b, c, _land_color(cen, nn.y))


static func _land_color(p: Vector3, ny: float) -> Color:
	var d := bank_dist(p.x, p.z)
	var n := _n2.get_noise_2d(p.x * 1.7, p.z * 1.7)
	if p.y < -0.2:
		return Color(0.40, 0.36, 0.28).lerp(Color(0.30, 0.3, 0.26), clampf(-p.y / 3.0, 0, 1))
	if d < 0.0:
		return Color(0.62, 0.55, 0.36).darkened(0.05 * n)
	if p.y < 1.6 and d < 22.0:
		return Color(0.78, 0.67, 0.48).darkened(0.06 * n)
	var slope := 1.0 - ny
	var col := Color(0.34, 0.54, 0.16).lerp(Color(0.18, 0.38, 0.12), clampf(p.y / 40.0, 0.0, 1.0))
	col = col.lerp(Color(0.5, 0.58, 0.26), clampf(n * 0.5 + 0.2, 0.0, 0.5))
	if slope > 0.17 and p.y > 6.0:
		col = col.lerp(Color(0.42, 0.38, 0.22), clampf((slope - 0.2) * 2.4, 0.0, 0.45))
	if p.y > 90.0:
		col = col.lerp(Color(0.4, 0.5, 0.34), clampf((p.y - 90.0) / 60.0, 0.0, 0.6))
	return col


# ------------------------------------------------------------------ water
static func water(parent: Node3D) -> MeshInstance3D:
	var pm := PlaneMesh.new()
	pm.size = Vector2(XMAX - XMIN + 2400.0, ZMAX - ZMIN + 400.0)
	pm.subdivide_width = 230
	pm.subdivide_depth = 48
	var mi := MeshInstance3D.new()
	mi.mesh = pm
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
render_mode cull_disabled, depth_draw_always;
uniform vec3 deep : source_color = vec3(0.3, 0.42, 0.38);
uniform vec3 shallow : source_color = vec3(0.46, 0.56, 0.5);
uniform vec3 sky : source_color = vec3(0.6, 0.68, 0.7);
varying vec3 wp;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float w = sin(wp.x * 0.09 + TIME * 0.7) * 0.18 + sin(wp.z * 0.13 - TIME * 0.55 + wp.x * 0.03) * 0.15 + sin((wp.x + wp.z) * 0.21 + TIME * 0.9) * 0.07;
	VERTEX.y += w;
}
void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	if (dot(n, VIEW) < 0.0) { n = -n; }
	NORMAL = n;
	float f = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 3.0);
	float k = 0.5 + 0.5 * sin(wp.x * 0.015 + wp.z * 0.02);
	vec3 base = mix(deep, shallow, 0.35 + 0.3 * k);
	ALBEDO = mix(base, sky * 0.7, f * 0.22);
	ROUGHNESS = 0.55;
	SPECULAR = 0.2;
}
"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi


# ------------------------------------------------------------------ vegetation, huts
static func _mm(parent: Node3D, mesh: Mesh, xs: Array, tint := 0.12, shadow := true) -> void:
	if xs.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = xs.size()
	var rng := RandomNumberGenerator.new()
	rng.seed = xs.size()
	for i in xs.size():
		mm.set_instance_transform(i, xs[i])
		var k := 1.0 + rng.randf_range(-tint, tint)
		mm.set_instance_color(i, Color(k, k, k * 0.98))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	if not shadow:
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mmi)


static func _xf(p: Vector3, s: float, rng: RandomNumberGenerator, tilt := 0.0) -> Transform3D:
	var b := Basis(Vector3.UP, rng.randf() * TAU)
	if tilt > 0.0:
		b = b * Basis(Vector3.RIGHT, rng.randf_range(-tilt, tilt)) * Basis(Vector3.BACK, rng.randf_range(-tilt, tilt))
	return Transform3D(b.scaled(Vector3.ONE * s), p)


static func vegetation(parent: Node3D, density := 1.0) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 2024
	var trees: Array = [[], [], [], []]
	var bamboo: Array = [[], [], []]
	var areca: Array = [[], [], [], []]
	var banana: Array = [[], []]
	var grass: Array = [[], []]
	var rocks: Array = []
	var step := 9.0 / sqrt(density)
	var x := XMIN + 20.0
	while x < XMAX - 20.0:
		var z := ZMIN + 20.0
		while z < ZMAX - 20.0:
			var px := x + rng.randf_range(-4.0, 4.0)
			var pz := z + rng.randf_range(-4.0, 4.0)
			z += step
			var h := height(px, pz)
			if h < 1.4:
				continue
			var d := bank_dist(px, pz)
			if Vector2(px - _plateau.x, pz - _plateau.z).length() < 17.0:
				continue
			var hn := height(px + 3.0, pz) - height(px - 3.0, pz)
			var hz := height(px, pz + 3.0) - height(px, pz - 3.0)
			var sl := sqrt(hn * hn + hz * hz) / 6.0
			var p := Vector3(px, h - 0.2, pz)
			var r := rng.randf()
			if d < 16.0:
				if r < 0.25:
					grass[rng.randi() % 2].append(_xf(p, rng.randf_range(0.8, 1.5), rng))
				elif r < 0.33:
					rocks.append(_xf(p, rng.randf_range(0.6, 1.4), rng, 0.2))
				continue
			if sl > 2.3 and rng.randf() < 0.6:
				continue
			var ndens := 0.5 + 0.5 * _n1.get_noise_2d(px * 2.3, pz * 2.3)
			if r > 0.2 + 0.7 * ndens:
				if r < 0.3 and h < 14.0:
					grass[rng.randi() % 2].append(_xf(p, rng.randf_range(1.0, 1.8), rng))
				continue
			if d < 70.0 and h < 12.0:
				var q := rng.randf()
				if q < 0.35:
					areca[rng.randi() % 4].append(_xf(p, rng.randf_range(0.8, 1.2), rng))
				elif q < 0.6:
					banana[rng.randi() % 2].append(_xf(p, rng.randf_range(0.9, 1.4), rng))
				elif q < 0.8:
					bamboo[rng.randi() % 3].append(_xf(p, rng.randf_range(0.8, 1.3), rng))
				else:
					trees[rng.randi() % 4].append(_xf(p, rng.randf_range(1.1, 1.7), rng))
			else:
				var q2 := rng.randf()
				if q2 < 0.1:
					bamboo[rng.randi() % 3].append(_xf(p, rng.randf_range(0.9, 1.4), rng))
				elif q2 < 0.18 and h < 40.0:
					areca[rng.randi() % 4].append(_xf(p, rng.randf_range(0.8, 1.1), rng))
				else:
					trees[rng.randi() % 4].append(_xf(p, rng.randf_range(1.3, 2.1), rng))
		x += step
	for b in BARS:
		for i in 16:
			var bx: float = b[0] + rng.randf_range(-0.6, 0.6) * b[2]
			var bz: float = cz(bx) + b[1] + rng.randf_range(-0.5, 0.5) * b[3]
			if height(bx, bz) > 0.2:
				grass[rng.randi() % 2].append(_xf(Vector3(bx, height(bx, bz) - 0.1, bz), rng.randf_range(1.2, 2.2), rng))
	for i in 4:
		_mm(parent, Flora.tree(i), trees[i])
		_mm(parent, Flora.areca(i), areca[i], 0.1)
	for i in 3:
		_mm(parent, Flora.bamboo(i), bamboo[i])
	for i in 2:
		_mm(parent, Flora.banana(i), banana[i])
		_mm(parent, Flora.grass(i), grass[i], 0.15, false)
	_mm(parent, Flora.rock(1), rocks, 0.15)


static func villages(parent: Node3D) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	var huts: Array = [[], []]
	var sites := [[-260.0, 1.0], [-120.0, -1.0], [140.0, 1.0], [300.0, -1.0], [-560.0, 1.0], [470.0, -1.0], [-360.0, -1.0], [80.0, -1.0]]
	for s in sites:
		var sx: float = s[0]
		var side: float = s[1]
		var placed := 0
		var tries := 0
		while placed < 5 and tries < 80:
			tries += 1
			var px := sx + rng.randf_range(-26.0, 26.0)
			var pz := cz(px) + side * (hw(px) + rng.randf_range(8.0, 40.0))
			var h := height(px, pz)
			if h < 1.3 or h > 7.5:
				continue
			if Vector2(px - _plateau.x, pz - _plateau.z).length() < 20.0:
				continue
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.9, 1.2))
			huts[rng.randi() % 2].append(Transform3D(b, Vector3(px, h - 0.1, pz)))
			placed += 1
	_mm(parent, Flora.hut(0), huts[0], 0.06)
	_mm(parent, Flora.hut(1), huts[1], 0.06)


static func clouds(parent: Node3D, ys: Array, count := 16) -> void:
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.roughness = 1.0
	mat.albedo_color = Color(1, 1, 1, 0.78)
	var rng := RandomNumberGenerator.new()
	rng.seed = 909
	for i in count:
		var mi := MeshInstance3D.new()
		mi.mesh = Flora.cloud(i)
		mi.material_override = mat
		mi.position = Vector3(rng.randf_range(-700, 700), ys[i % ys.size()] + rng.randf_range(-10, 15), rng.randf_range(-260, 260))
		mi.scale = Vector3.ONE * rng.randf_range(1.2, 2.4)
		mi.rotation.y = rng.randf() * TAU
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.name = "Cloud%d" % i
		parent.add_child(mi)
