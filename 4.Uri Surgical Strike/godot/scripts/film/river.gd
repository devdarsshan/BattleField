class_name River
extends RefCounted
## Set A: the flooded Hydaspes (Jhelum) at the camps, built in code. Water level is y = 0. The river runs along X.
## +Z bank = east bank (Porus, the elephant line). -Z bank = west bank (Alexander's camp).
## Monsoon: wide brown water, wet green plain, mud at the banks, grey rain light.

const XMIN := -900.0
const XMAX := 900.0
const ZMIN := -760.0
const ZMAX := 760.0
const STEP := 6.0
const HW := 105.0            # half width of the river in flood

static var _n1: FastNoiseLite
static var _n2: FastNoiseLite


static func init_noise() -> void:
	if _n1 != null:
		return
	_n1 = FastNoiseLite.new()
	_n1.seed = 326
	_n1.frequency = 0.004
	_n1.fractal_octaves = 3
	_n2 = FastNoiseLite.new()
	_n2.seed = 29
	_n2.frequency = 0.035


static func cz(x: float) -> float:
	return 28.0 * sin(x / 420.0)


## z of the east (Porus) bank waterline at x
static func east(x: float) -> float:
	return cz(x) + HW


## z of the west (Alexander) bank waterline at x
static func west(x: float) -> float:
	return cz(x) - HW


static func bank_dist(x: float, z: float) -> float:
	return absf(z - cz(x)) - HW


static func height(x: float, z: float) -> float:
	var d := bank_dist(x, z)
	if d < 0.0:
		return lerpf(0.25, -4.0, smoothstep(0.0, 30.0, -d))
	var h := 0.25 + 2.3 * smoothstep(0.0, 26.0, d)
	h += 0.9 * _n1.get_noise_2d(x, z) * smoothstep(20.0, 110.0, d)
	h += 0.18 * _n2.get_noise_2d(x, z) * smoothstep(4.0, 30.0, d)
	var far := smoothstep(430.0, 760.0, d)
	h += far * (16.0 + 30.0 * (0.5 + 0.5 * _n1.get_noise_2d(x * 2.0 + 300.0, z * 2.0)))
	return h


static func _land_color(p: Vector3, ny: float) -> Color:
	var d := bank_dist(p.x, p.z)
	var n := _n2.get_noise_2d(p.x * 1.6, p.z * 1.6)
	var big := _n1.get_noise_2d(p.x * 2.6 + 90.0, p.z * 2.6)
	if p.y < -0.15:
		return Color(0.36, 0.28, 0.18).lerp(Color(0.27, 0.22, 0.16), clampf(-p.y / 3.0, 0.0, 1.0))
	if d < 14.0:
		return Color(0.17, 0.11, 0.07).darkened(0.1 * n)                        # dark wet mud at the waterline
	var grass := Color(0.13, 0.46, 0.09).lerp(Color(0.34, 0.6, 0.12), clampf(big * 0.9 + 0.45, 0.0, 1.0))
	grass = grass.darkened(0.07 * n)
	if d < 44.0:
		return Color(0.23, 0.15, 0.085).lerp(grass.darkened(0.08), smoothstep(14.0, 44.0, d) * 0.9)   # trampled, muddy bank
	if big < -0.28:
		grass = grass.lerp(Color(0.5, 0.41, 0.25), 0.55)                         # bare earth patches
	if d > 430.0:
		grass = grass.lerp(Color(0.3, 0.42, 0.33), clampf((d - 430.0) / 300.0, 0.0, 0.8))
	if 1.0 - ny > 0.2:
		grass = grass.lerp(Color(0.43, 0.38, 0.24), 0.35)
	return grass


static func terrain_mesh() -> ArrayMesh:
	var nx := int((XMAX - XMIN) / STEP)
	var nz := int((ZMAX - ZMIN) / STEP)
	var hs := PackedFloat32Array()
	hs.resize((nx + 1) * (nz + 1))
	for ix in nx + 1:
		for iz in nz + 1:
			hs[ix * (nz + 1) + iz] = height(XMIN + ix * STEP, ZMIN + iz * STEP)
	var m := MB.new()
	m._h = 3260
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


static func water(parent: Node3D) -> MeshInstance3D:
	var pm := PlaneMesh.new()
	pm.size = Vector2(XMAX - XMIN + 3000.0, 2.0 * HW + 120.0)
	pm.subdivide_width = 260
	pm.subdivide_depth = 44
	var mi := MeshInstance3D.new()
	mi.mesh = pm
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
render_mode cull_disabled, depth_draw_always;
uniform vec3 deep : source_color = vec3(0.44, 0.29, 0.14);
uniform vec3 shallow : source_color = vec3(0.62, 0.44, 0.22);
uniform vec3 sky : source_color = vec3(0.62, 0.6, 0.6);
varying vec3 wp;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// a fast river in flood: long swells running downstream (+X) plus cross chop
	float w = sin(wp.x * 0.11 - TIME * 1.5) * 0.2 + sin(wp.z * 0.16 + wp.x * 0.05 - TIME * 1.1) * 0.16 + sin((wp.x - wp.z) * 0.27 - TIME * 1.9) * 0.08;
	VERTEX.y += w;
}
void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	if (dot(n, VIEW) < 0.0) { n = -n; }
	NORMAL = n;
	float f = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 3.0);
	float k = 0.5 + 0.5 * sin(wp.x * 0.02 - TIME * 0.2 + wp.z * 0.05);
	vec3 base = mix(deep, shallow, 0.3 + 0.4 * k);
	ALBEDO = mix(base, sky, f * 0.18);
	ROUGHNESS = 0.8;
	SPECULAR = 0.1;
}
"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi


static func mm(parent: Node3D, mesh: Mesh, xs: Array, tint := 0.1, shadow := true) -> MultiMeshInstance3D:
	if xs.is_empty():
		return null
	var mmesh := MultiMesh.new()
	mmesh.transform_format = MultiMesh.TRANSFORM_3D
	mmesh.use_colors = true
	mmesh.mesh = mesh
	mmesh.instance_count = xs.size()
	var rng := RandomNumberGenerator.new()
	rng.seed = xs.size() * 31 + 7
	for i in xs.size():
		mmesh.set_instance_transform(i, xs[i])
		var k := 1.0 + rng.randf_range(-tint, tint)
		mmesh.set_instance_color(i, Color(k, k, k * 0.98))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mmesh
	if not shadow:
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mmi)
	return mmi


static func xf(p: Vector3, s: float, yaw: float) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * s), p)


## True where troops or tents stand, so no trees grow there.
static func staged(x: float, z: float) -> bool:
	var e := z - east(x)
	if e > -2.0 and e < 95.0 and absf(x) < 460.0:
		return true
	var w := west(x) - z
	return w > -2.0 and w < 150.0 and absf(x) < 360.0


static func vegetation(parent: Node3D, density := 1.0) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 326
	var trees: Array = [[], [], [], []]
	var grass: Array = [[], []]
	var rocks: Array = []
	var step := 10.0 / sqrt(density)
	var x := XMIN + 12.0
	while x < XMAX - 12.0:
		var z := ZMIN + 12.0
		while z < ZMAX - 12.0:
			var px := x + rng.randf_range(-4.5, 4.5)
			var pz := z + rng.randf_range(-4.5, 4.5)
			z += step
			var d := bank_dist(px, pz)
			if d < 1.5:
				continue
			var h := height(px, pz)
			var p := Vector3(px, h - 0.15, pz)
			var r := rng.randf()
			var st := staged(px, pz)
			if d < 30.0 or st:
				if r < (0.5 if not st else 0.22):
					grass[rng.randi() % 2].append(xf(p, rng.randf_range(0.9, 1.9), rng.randf() * TAU))
				elif r > 0.985 and not st:
					rocks.append(xf(p, rng.randf_range(0.4, 0.9), rng.randf() * TAU))
				continue
			var grove := 0.5 + 0.5 * _n1.get_noise_2d(px * 3.1 + 500.0, pz * 3.1)
			if r < 0.05 + 0.5 * smoothstep(0.55, 0.8, grove):
				trees[rng.randi() % 4].append(xf(p, rng.randf_range(1.0, 1.9), rng.randf() * TAU))
			elif r < 0.6:
				grass[rng.randi() % 2].append(xf(p, rng.randf_range(1.0, 2.2), rng.randf() * TAU))
		x += step
	for i in 4:
		mm(parent, Flora.tree(i), trees[i], 0.12)
	for i in 2:
		mm(parent, Flora.grass(i), grass[i], 0.16, false)
	mm(parent, Flora.rock(1), rocks, 0.15)


## Rain: streaks in a box that follows the camera. Returns the node; move it to the camera position every frame.
static func rain(parent: Node3D, count := 4200) -> MultiMeshInstance3D:
	var m := MB.new()
	m.jit = 0.0
	var c := Color(0.86, 0.9, 0.95, 1.0)
	m.quad(Vector3(-0.007, 0, 0), Vector3(0.007, 0, 0), Vector3(0.007, 0.95, 0), Vector3(-0.007, 0.95, 0), c)
	m.quad(Vector3(0, 0, -0.007), Vector3(0, 0, 0.007), Vector3(0, 0.95, 0.007), Vector3(0, 0.95, -0.007), c)
	var mesh := m.commit()
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform float box_h = 34.0;
uniform float alpha = 0.2;
void vertex() {
	// every streak sits at y 0 in the box; INSTANCE_CUSTOM.x is its start height (0..1), .y its speed variation
	float sp = 24.0 + 9.0 * INSTANCE_CUSTOM.y;
	VERTEX.x += VERTEX.y * 0.16;      // wind slant
	VERTEX.y += mod(INSTANCE_CUSTOM.x * box_h - TIME * sp, box_h);
}
void fragment() {
	ALBEDO = vec3(0.86, 0.9, 0.95);
	ALPHA = alpha;
}
"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	mesh.surface_set_material(0, mat)
	var mmesh := MultiMesh.new()
	mmesh.transform_format = MultiMesh.TRANSFORM_3D
	mmesh.use_custom_data = true
	mmesh.mesh = mesh
	mmesh.instance_count = count
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	for i in count:
		var rp := Vector3(rng.randf_range(-34, 34), 0.0, rng.randf_range(-34, 34))
		if Vector2(rp.x, rp.z).length() < 6.0:
			rp = Vector3(rp.x, 0.0, rp.z).normalized() * rng.randf_range(6.0, 34.0)      # nothing right on the lens
		mmesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, rp))
		mmesh.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), 0, 0))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mmesh
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.extra_cull_margin = 200.0
	mmi.set_meta("mat", mat)
	parent.add_child(mmi)
	return mmi
