class_name MB
extends RefCounted
## MeshBuilder: flat-shaded, vertex-coloured low-poly meshes built in code (Saraighat v3, from scratch).
## Every face gets its own normal (flat look) and a tiny per-face colour wobble (the faceted low-poly feel).
## Winding is made robust: the material is double-sided and normals follow the winding, so a mis-ordered face still lights right.

static var _mat: StandardMaterial3D
var v := PackedVector3Array()
var n := PackedVector3Array()
var c := PackedColorArray()
var xf := Transform3D.IDENTITY
var jit := 0.035
var _h := 12345

const PHI := 1.6180339887
const ICO_V := [[-1, PHI, 0], [1, PHI, 0], [-1, -PHI, 0], [1, -PHI, 0], [0, -1, PHI], [0, 1, PHI], [0, -1, -PHI], [0, 1, -PHI],
	[PHI, 0, -1], [PHI, 0, 1], [-PHI, 0, -1], [-PHI, 0, 1]]
const ICO_F := [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
	[3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]


static func material() -> StandardMaterial3D:
	if _mat == null:
		_mat = StandardMaterial3D.new()
		_mat.vertex_color_use_as_albedo = true
		_mat.roughness = 0.93
		_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _mat


func rnd() -> float:
	_h = (_h * 1103515245 + 12345) & 0x7fffffff
	return float(_h) / 2147483647.0


func tri(a: Vector3, b: Vector3, d: Vector3, col: Color) -> void:
	a = xf * a
	b = xf * b
	d = xf * d
	var nn := (b - a).cross(d - a)
	if nn.length_squared() < 1e-10:
		return
	nn = nn.normalized()
	var k := 1.0 + (rnd() - 0.5) * 2.0 * jit
	var cc := Color(col.r * k, col.g * k, col.b * k, col.a)
	v.append(a); v.append(d); v.append(b)
	n.append(nn); n.append(nn); n.append(nn)
	c.append(cc); c.append(cc); c.append(cc)


func quad(a: Vector3, b: Vector3, d: Vector3, e: Vector3, col: Color) -> void:
	tri(a, b, d, col)
	tri(a, d, e, col)


func box(ctr: Vector3, sz: Vector3, col: Color, t := Transform3D.IDENTITY) -> void:
	var h := sz * 0.5
	var p: Array = []
	for i in 8:
		var loc := Vector3((i & 1) * 2 - 1, ((i >> 1) & 1) * 2 - 1, ((i >> 2) & 1) * 2 - 1) * h
		p.append(t * (ctr + loc))
	for f in [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]:
		quad(p[f[0]], p[f[1]], p[f[2]], p[f[3]], col)


func ico(ctr: Vector3, r: float, col: Color, scl := Vector3.ONE, j := 0.0, t := Transform3D.IDENTITY) -> void:
	var pts: Array = []
	for iv in ICO_V:
		var d := Vector3(iv[0], iv[1], iv[2]).normalized()
		var k := 1.0 + (rnd() - 0.5) * 2.0 * j
		pts.append(t * (ctr + d * r * k * scl))
	for f in ICO_F:
		tri(pts[f[0]], pts[f[1]], pts[f[2]], col)


func sphere(ctr: Vector3, r: float, col: Color, scl := Vector3.ONE, lat := 6, lon := 10) -> void:
	var pts: Array = []
	for i in lat + 1:
		var ph := PI * i / lat
		var ring: Array = []
		for k in lon:
			var th := TAU * k / lon
			ring.append(ctr + Vector3(sin(ph) * cos(th), cos(ph), sin(ph) * sin(th)) * r * scl)
		pts.append(ring)
	rings(pts, col, true)


func cyl(a: Vector3, b: Vector3, r0: float, r1: float, seg: int, col: Color, cap0 := false, cap1 := true) -> void:
	var y := (b - a)
	if y.length() < 0.0001:
		return
	y = y.normalized()
	var x := y.cross(Vector3.RIGHT if absf(y.x) < 0.9 else Vector3.FORWARD).normalized()
	var z := x.cross(y).normalized()
	var r0p: Array = []
	var r1p: Array = []
	for i in seg:
		var an := TAU * i / seg
		var d := x * cos(an) + z * sin(an)
		r0p.append(a + d * r0)
		r1p.append(b + d * r1)
	for i in seg:
		var j := (i + 1) % seg
		quad(r0p[i], r0p[j], r1p[j], r1p[i], col)
		if cap1:
			tri(b, r1p[i], r1p[j], col)
		if cap0:
			tri(a, r0p[j], r0p[i], col)


func cone(a: Vector3, b: Vector3, r: float, seg: int, col: Color) -> void:
	cyl(a, b, r, 0.0, seg, col, true, false)


func rings(rs: Array, col: Color, closed := false) -> void:
	# rs: array of rings (arrays of Vector3 with the same count); faces between consecutive rings
	for i in rs.size() - 1:
		var a: Array = rs[i]
		var b: Array = rs[i + 1]
		var cnt := a.size()
		var last := cnt if closed else cnt - 1
		for k in last:
			var k2 := (k + 1) % cnt
			quad(a[k], a[k2], b[k2], b[k], col)


func strip(a: Array, b: Array, col: Color) -> void:
	for k in a.size() - 1:
		quad(a[k], a[k + 1], b[k + 1], b[k], col)


func commit() -> ArrayMesh:
	var m := ArrayMesh.new()
	if v.size() == 0:
		return m
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_COLOR] = c
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.surface_set_material(0, material())
	return m
