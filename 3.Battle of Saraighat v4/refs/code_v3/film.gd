extends Node3D
## Saraighat v3 film player: builds a beat's world in code (no imported scenes), animates it and renders it.
##   godot --path godot res://film.tscn -- --beat=S01 --stills=0,5,12 --out=C:/path   look tests (JPEGs), then quit
##   godot --path godot res://film.tscn --write-movie f.png --fixed-fps 24 -- --beat=S01   Movie Maker, whole beat
## Options: --density=0.5 (vegetation density, faster loads for tests)

const BEATS := {
	"S01": {"frames": 459, "wav": 17.73, "set": "narrows", "off": 0.0},
	"S02": {"frames": 258, "wav": 9.33, "set": "narrows", "off": 19.13},
	"S03": {"frames": 551, "wav": 21.57, "set": "map", "off": 0.0},
	"S04": {"frames": 427, "wav": 16.41, "set": "map", "off": 22.97},
	"S05": {"frames": 520, "wav": 20.25, "set": "narrows", "off": 40.0},
}
const FPS := 24.0

var beat := "S01"
var info: Dictionary
var world: Node3D
var cam: Camera3D
var sun: DirectionalLight3D
var env: Environment
var cam_attr: CameraAttributesPractical
var fade: ColorRect
var keys: Array = []
var frame := 0
var density := 1.0
var stills: Array = []
var out_dir := ""
var lines := {}
var dbg_cam: Array = []

# narrows state
var ships: Array = []
var flotilla: Array = []
var moored: Array = []
var patrol: Array = []
var puffs: Array = []
var clouds: Array = []
var S := Vector3.ZERO
# map state
var mp := {}
var trail_mat: StandardMaterial3D


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--beat="):
			beat = a.substr(7)
		elif a.begins_with("--density="):
			density = float(a.substr(10))
		elif a.begins_with("--stills="):
			for s in a.substr(9).split(","):
				stills.append(float(s))
		elif a.begins_with("--out="):
			out_dir = a.substr(6)
		elif a.begins_with("--cam="):
			var q := a.substr(6).split(",")
			dbg_cam = [0.0, Vector3(float(q[0]), float(q[1]), float(q[2])), Vector3(float(q[3]), float(q[4]), float(q[5])), float(q[6]) if q.size() > 6 else 50.0]
	info = BEATS[beat]
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	_load_lines()
	world = Node3D.new()
	add_child(world)
	cam = Camera3D.new()
	cam.current = true
	cam.near = 0.1
	cam.far = 6000.0
	cam_attr = CameraAttributesPractical.new()
	cam.attributes = cam_attr
	add_child(cam)
	var cl := CanvasLayer.new()
	cl.layer = 10
	add_child(cl)
	fade = ColorRect.new()
	fade.color = Color(1, 1, 1, 0)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(fade)
	if info["set"] == "narrows":
		_build_narrows()
	else:
		_build_map()
	keys = _keys()
	if dbg_cam.size() > 0:
		keys = [dbg_cam, [100.0, dbg_cam[1], dbg_cam[2], dbg_cam[3]]]
	if stills.size() > 0:
		_render_stills()


func _process(_d: float) -> void:
	if stills.size() > 0:
		return
	if frame >= int(info["frames"]):
		get_tree().quit()
		return
	_apply(frame / FPS)
	frame += 1


func _load_lines() -> void:
	var p := ProjectSettings.globalize_path("res://").path_join("../audio/lines.txt")
	for l in FileAccess.get_file_as_string(p).split("\n"):
		var i := l.find("|")
		if i > 0:
			lines[l.substr(0, i).strip_edges()] = l.substr(i + 1)


func t_word(word: String, nth := 0) -> float:
	# rough time (s into the beat) at which a word is spoken: position in the text, scaled to the recording length
	var txt: String = lines[beat]
	var idx := -1
	for i in nth + 1:
		idx = txt.find(word, idx + 1)
	if idx < 0:
		return 0.0
	return 0.8 + float(idx) / float(txt.length()) * float(info["wav"]) * 0.97


# ============================================================ environment + light
func _setup_env(kind: String) -> void:
	env = Environment.new()
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 500.0 if kind == "narrows" else 260.0
	sun.light_angular_distance = 1.2
	add_child(sun)
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.ssao_enabled = true
	env.ssao_radius = 1.6
	env.ssao_intensity = 1.8
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_hdr_threshold = 1.3
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.3
	env.adjustment_contrast = 1.1
	if kind == "narrows":
		var sky := Sky.new()
		var sm := ProceduralSkyMaterial.new()
		sm.sky_top_color = Color(0.5, 0.64, 0.8)
		sm.sky_horizon_color = Color(0.95, 0.89, 0.76)
		sm.ground_horizon_color = Color(0.9, 0.86, 0.74)
		sm.ground_bottom_color = Color(0.7, 0.68, 0.6)
		sm.sun_angle_max = 25.0
		sm.sun_curve = 0.12
		sky.sky_material = sm
		env.background_mode = Environment.BG_SKY
		env.sky = sky
		env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
		env.ambient_light_energy = 0.75
		env.fog_enabled = true
		env.fog_light_color = Color(0.9, 0.85, 0.72)
		env.fog_density = 0.0007
		env.fog_aerial_perspective = 0.55
		env.fog_sky_affect = 0.5
		env.tonemap_exposure = 1.0
		sun.light_color = Color(1.0, 0.84, 0.62)
		sun.light_energy = 2.6
		sun.basis = Basis.looking_at(Vector3(0.85, -0.36, -0.2), Vector3.UP)
	else:
		env.background_mode = Environment.BG_COLOR
		env.background_color = Color(0.2, 0.15, 0.1)
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color = Color(1.0, 0.95, 0.85)
		env.ambient_light_energy = 0.55
		env.tonemap_exposure = 1.0
		sun.light_color = Color(1.0, 0.92, 0.78)
		sun.light_energy = 1.3
		sun.basis = Basis.looking_at(Vector3(0.45, -0.8, 0.35), Vector3.UP)


# ============================================================ narrows (set A)
func _mi(parent: Node3D, mesh: Mesh, pos := Vector3.ZERO) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.position = pos
	parent.add_child(m)
	return m


func _ground(x: float, z: float) -> float:
	return Narrows.height(x, z)


func _build_narrows() -> void:
	_setup_env("narrows")
	Narrows.init_noise()
	_mi(world, Narrows.terrain_mesh())
	Narrows.water(world)
	Narrows.vegetation(world, density)
	Narrows.villages(world)
	S = Narrows.shelter_pos()
	_shelter()
	if beat == "S01" or beat == "S02":
		_ships(24)
		_moored(7)
		_puffs()
	if beat == "S01":
		_flotilla(10)
	if beat == "S05":
		Narrows.clouds(world, [150.0, 120.0, 175.0, 95.0], 22)
		_patrol()
	if beat == "S02":
		_commander()


func _figure(parent: Node3D, spec_name: String, ground: Vector3, yaw: float, pose: String, nm: String) -> Node3D:
	var ch := Characters.new()
	var pivot := Node3D.new()
	pivot.position = ground
	pivot.rotation.y = yaw
	parent.add_child(pivot)
	var fig := ch.build_standing(pivot, Characters.SPECS[spec_name], nm)
	match pose:
		"kneel":
			fig.position.y = -0.4
			for s in ["L", "R"]:
				fig.get_node("leg" + s).rotation.x = 0.1
				fig.get_node("leg" + s + "/leg" + s + "_lo").rotation.x = -1.5
		"sit":
			fig.position.y = -0.76
			for s in ["L", "R"]:
				fig.get_node("leg" + s).rotation.x = 1.3
				fig.get_node("leg" + s + "/leg" + s + "_lo").rotation.x = -1.1
	return fig


func _shelter() -> void:
	var g := Node3D.new()
	g.name = "Shelter"
	g.position = S
	world.add_child(g)
	var fill := OmniLight3D.new()
	fill.position = Vector3(0.5, 2.6, -1.5)
	fill.light_color = Color(1.0, 0.86, 0.66)
	fill.light_energy = 1.1
	fill.omni_range = 11.0
	fill.shadow_enabled = false
	g.add_child(fill)
	_mi(g, Flora.mat_floor())
	_mi(g, Flora.shelter())
	_mi(g, Flora.pot(), Vector3(2.4, 0.1, 1.5))
	var sw := _mi(g, Flora.sword(), Vector3(-0.2, 0.16, 1.05))
	sw.rotation.y = deg_to_rad(8)
	var bolster := MB.new()
	bolster._h = 21
	bolster.cyl(Vector3(-1.75, 0.3, -0.6), Vector3(-1.75, 0.3, 0.6), 0.2, 0.2, 10, Color(0.82, 0.77, 0.68), true, true)
	_mi(g, bolster.commit())
	# Lachit lies on his back, head to the west on a rolled bolster
	var holder := Node3D.new()
	holder.position = Vector3(0.95, 0.33, 0.0)
	holder.rotation.y = -PI / 2.0
	g.add_child(holder)
	var ch := Characters.new()
	var lach := ch.build_standing(holder, Characters.SPECS["Lachit"], "Lachit")
	lach.rotation.x = deg_to_rad(90)
	# attendants: one kneels at his side with a cool cloth, one sits with a bowl
	var a1 := _figure(g, "Bearer", Vector3(-0.9, 0.1, 0.95), 0.0, "kneel", "Attendant1")
	a1.get_parent().rotation.x = 0.0
	a1.get_node("body/armL").rotation.x = 1.15
	a1.get_node("body/armL/armL_lo").rotation.x = 0.4
	a1.get_node("body/armR").rotation.x = 0.25
	var a2 := _figure(g, "Bearer", Vector3(2.5, 0.1, -0.2), PI / 2.0, "sit", "Attendant2")
	for s in ["L", "R"]:
		a2.get_node("body/arm" + s).rotation.x = 0.7
		a2.get_node("body/arm" + s + "/arm" + s + "_lo").rotation.x = 0.9
	# hilltop planting: bamboo west and south, bananas behind, areca at the river-side edge
	var rng := RandomNumberGenerator.new()
	rng.seed = 33
	for i in 7:
		_plant(Flora.bamboo(i % 3), S + Vector3(rng.randf_range(-12.0, -7.0), 0, rng.randf_range(-6.0, 9.0)), rng)
	for i in 6:
		_plant(Flora.banana(i % 2), S + Vector3(rng.randf_range(-6.0, 7.0), 0, rng.randf_range(5.5, 10.0)), rng)
	for i in 5:
		_plant(Flora.areca(i % 4), S + Vector3(rng.randf_range(6.0, 10.0), 0, rng.randf_range(-9.0, -3.5)), rng)
	for i in 6:
		_plant(Flora.grass(i % 2), S + Vector3(rng.randf_range(-8.0, 9.0), 0, rng.randf_range(-9.0, 9.0)), rng)


func _plant(mesh: Mesh, p: Vector3, rng: RandomNumberGenerator) -> void:
	var h := _ground(p.x, p.z)
	if p.distance_to(Vector3(S.x, h, S.z)) < 4.3:
		return
	var m := _mi(world, mesh, Vector3(p.x, h - 0.1, p.z))
	m.rotation.y = rng.randf() * TAU
	m.scale = Vector3.ONE * rng.randf_range(0.85, 1.25)


func _commander() -> void:
	var b: Dictionary = moored[moored.size() - 1]
	var root: Node3D = b["root"]
	var f := _figure(root, "Captain", Vector3(L_BOW() - 1.6, 0.3, 0.0), -PI / 2.0, "stand", "Commander")
	f.get_node("body/armR").rotation.x = 0.0


func L_BOW() -> float:
	return 6.5


func _ships(n: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var lanes := [-62.0, -24.0, 16.0, 54.0]
	for i in n:
		var d := Boats.ship(world, i)
		(d["root"] as Node3D).scale = Vector3.ONE * 1.3
		var l := i % 4
		var r := i / 4
		ships.append({"root": d["root"], "oars": d["oars"], "x0": -220.0 - 62.0 * r - 18.0 * l + rng.randf_range(-8, 8),
			"zoff": lanes[l] + rng.randf_range(-6.0, 6.0), "v": 3.4, "ph": rng.randf() * TAU})


func _moored(n: int) -> void:
	for i in n:
		var d := Boats.ahom_boat(world, 13.0, i)
		(d["root"] as Node3D).scale = Vector3.ONE * 1.3
		var x := -74.0 + i * 7.5
		moored.append({"root": d["root"], "oars": d["oars"], "x": x, "z": Narrows.cz(x) + Narrows.hw(x) - 3.2 - i * 2.2, "ph": i * 1.7})


func _flotilla(n: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 8
	for i in n:
		var d := Boats.ahom_boat(world, 13.0, 20 + i)
		(d["root"] as Node3D).scale = Vector3.ONE * 1.3
		var x0 := S.x - 12.0 + (i % 5) * 20.0
		flotilla.append({"root": d["root"], "oars": d["oars"], "x0": x0, "z0": Narrows.cz(x0) + (-34.0 + (i / 5) * 30.0 + rng.randf_range(-6, 6)),
			"v": rng.randf_range(5.0, 6.2), "ph": rng.randf() * TAU, "psi0": rng.randf_range(1.9, 2.5)})


func _patrol() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 14
	for i in 8:
		var d := Boats.ahom_boat(world, 13.0, 40 + i)
		(d["root"] as Node3D).scale = Vector3.ONE * 1.3
		var x := rng.randf_range(-260.0, 500.0)
		var side := -1.0 if i % 2 == 0 else 1.0
		var z := Narrows.cz(x) + side * (Narrows.hw(x) - rng.randf_range(10.0, 22.0))
		patrol.append({"root": d["root"], "oars": d["oars"], "x0": x, "z": z, "v": rng.randf_range(1.0, 1.8), "ph": rng.randf() * TAU,
			"dir": 1.0 if i % 3 == 0 else -1.0})


func _puffs() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 99
	var pm := MB.new()
	pm._h = 15
	pm.jit = 0.04
	for sp in [[Vector3(0, 0, 0), 1.0], [Vector3(0.9, -0.2, 0.3), 0.75], [Vector3(-0.8, -0.1, -0.4), 0.8], [Vector3(0.2, 0.7, -0.2), 0.7], [Vector3(-0.2, 0.2, 0.9), 0.65]]:
		pm.sphere(sp[0], sp[1], Color(0.96, 0.95, 0.92), Vector3.ONE, 5, 7)
	var pmesh := pm.commit()
	for i in 46:
		var si := rng.randi() % 10
		var t0 := rng.randf() * 34.0
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.roughness = 1.0
		mat.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		var mi := _mi(world, pmesh)
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		puffs.append({"mi": mi, "mat": mat, "ship": si, "t0": t0, "life": rng.randf_range(6.0, 9.5), "side": 1.0 if rng.randf() < 0.5 else -1.0,
			"off": rng.randf_range(-9.0, 9.0), "size": rng.randf_range(3.0, 5.5)})


func _ship_xz(i: int, tg: float) -> Vector2:
	var s: Dictionary = ships[i]
	var x: float = s["x0"] + s["v"] * tg
	return Vector2(x, Narrows.cz(x) + s["zoff"])


func _update_narrows(t: float) -> void:
	var tg: float = t + float(info["off"])
	for i in ships.size():
		var s: Dictionary = ships[i]
		var p := _ship_xz(i, tg)
		var r: Node3D = s["root"]
		r.position = Vector3(p.x, 0.5 + sin(tg * 0.9 + s["ph"]) * 0.12, p.y)
		r.rotation = Vector3(sin(tg * 0.7 + s["ph"]) * 0.012, -atan((Narrows.cz(p.x + 3.0) - Narrows.cz(p.x - 3.0)) / 6.0), sin(tg * 0.8 + s["ph"]) * 0.016)
		Boats.animate(s["oars"], tg, 0.3, 0.3)
	for m in moored:
		var r2: Node3D = m["root"]
		r2.position = Vector3(m["x"], 0.05 + sin(tg * 1.1 + m["ph"]) * 0.05, m["z"])
		r2.rotation = Vector3(sin(tg * 0.9 + m["ph"]) * 0.012, deg_to_rad(-3.0), sin(tg * 1.2 + m["ph"]) * 0.02)
		Boats.rest_oars(m["oars"])
	for f in flotilla:
		var psi0: float = f["psi0"]
		var x: float = f["x0"]
		var z: float = f["z0"]
		var psi := psi0
		var dt := 0.25
		var tt := 0.0
		while tt < tg:
			psi = psi0 * (1.0 - smoothstep(0.5, 8.0, tt))
			x += f["v"] * cos(psi) * dt * minf(1.0, 0.35 + tt * 0.25)
			z += f["v"] * sin(psi) * dt * 0.35 * minf(1.0, 0.35 + tt * 0.25)
			tt += dt
		psi = psi0 * (1.0 - smoothstep(0.5, 8.0, tg))
		var r3: Node3D = f["root"]
		r3.position = Vector3(x, 0.05 + sin(tg * 1.2 + f["ph"]) * 0.06, z)
		r3.rotation = Vector3(0, -psi, sin(tg * 1.3 + f["ph"]) * 0.02)
		Boats.animate(f["oars"], tg, 0.95, 0.42)
	for p in patrol:
		var dir: float = p["dir"]
		var x2: float = p["x0"] + dir * p["v"] * t
		var r4: Node3D = p["root"]
		r4.position = Vector3(x2, 0.05 + sin(tg * 1.1 + p["ph"]) * 0.05, p["z"] + (Narrows.cz(x2) - Narrows.cz(p["x0"])))
		r4.rotation = Vector3(0, 0.0 if dir > 0 else PI, 0)
		Boats.animate(p["oars"], tg, 0.6, 0.35)
	for pf in puffs:
		var age: float = tg - pf["t0"]
		var mi: MeshInstance3D = pf["mi"]
		if age < 0.0 or age > pf["life"]:
			mi.visible = false
			continue
		var u: float = age / pf["life"]
		var sp := _ship_xz(pf["ship"], pf["t0"])
		var base := Vector3(sp.x + pf["off"], 4.0, sp.y + pf["side"] * 5.0)
		mi.position = base + Vector3(age * 0.9, age * 1.1, age * 0.3 * pf["side"])
		var sz: float = pf["size"] * lerpf(0.35, 1.8, sqrt(u))
		mi.scale = Vector3(sz, sz * 0.8, sz)
		var a := 0.85 * (1.0 - u * u) * smoothstep(0.0, 0.06, u)
		(pf["mat"] as StandardMaterial3D).albedo_color = Color(1, 1, 1, a)
		mi.visible = true
	# S05: "a defeat" -- the light dims
	if beat == "S05":
		var k := smoothstep(16.2, 20.2, t)
		sun.light_energy = lerpf(2.6, 1.0, k)
		env.fog_density = lerpf(0.0007, 0.0016, k)
		env.fog_light_color = Color(0.9, 0.85, 0.72).lerp(Color(0.62, 0.64, 0.66), k)
		env.tonemap_exposure = lerpf(1.0, 0.82, k)
		env.ambient_light_energy = lerpf(0.9, 0.6, k)
		fade.color.a = 1.0 - smoothstep(0.0, 1.5, t)
		for c in clouds:
			pass
	if beat == "S01":
		cam_attr.dof_blur_far_enabled = true
		cam_attr.dof_blur_far_distance = lerpf(5.0, 600.0, smoothstep(0.0, 5.5, t))
		cam_attr.dof_blur_far_transition = lerpf(6.0, 400.0, smoothstep(0.0, 5.5, t))
		cam_attr.dof_blur_amount = lerpf(0.09, 0.0, smoothstep(2.0, 7.0, t))
		cam_attr.dof_blur_far_enabled = t < 7.0


# ============================================================ map (set B)
func _build_map() -> void:
	_setup_env("map")
	mp = MapWorld.build(world)
	var tm := StandardMaterial3D.new()
	trail_mat = mp["trail"].material_override


func _pop(n: Node3D, t: float, t0: float, dur := 0.6) -> void:
	var u := clampf((t - t0) / dur, 0.0, 1.0)
	var s := 0.0 if u <= 0.0 else 1.0 + 1.70158 * pow(u - 1.0, 3.0) + 0.70158 * pow(u - 1.0, 2.0) * 0.0
	if u > 0.0:
		var c1 := 1.70158
		var c3 := c1 + 1.0
		s = 1.0 + c3 * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)
	n.scale = Vector3.ONE * s
	n.visible = u > 0.0


func _update_map(t: float) -> void:
	if beat == "S03":
		_pop(mp["lachit"], t, t_word("Lachit"))
		_pop(mp["fleet"], t, t_word("Aurangzeb"))
		var tg := t_word("Guwahati")
		var u := clampf((t - tg) / 3.0, 0.0, 1.0)
		var ring: MeshInstance3D = mp["ring"]
		ring.scale = Vector3.ONE * (0.6 + u * 0.7) * (1.0 if u > 0.0 else 0.0)
		ring.visible = u > 0.0 and u < 1.0
		(ring.material_override as StandardMaterial3D).albedo_color = Color(1, 1, 1, sin(u * PI) * 0.9)
		for b in mp["blocks"]:
			b.visible = false
		(mp["trail"] as MeshInstance3D).visible = false
	else:
		_pop(mp["lachit"], t, -10.0)
		_pop(mp["fleet"], t, -10.0)
		mp["ring"].visible = false
		var th := t_word("eighteen")
		var blocks: Array = mp["blocks"]
		_pop(blocks[0], t, th)
		_pop(blocks[1], t, th + 0.7)
		var ta := t_word("took its capital") - 0.3
		var p := clampf((t - ta) / 3.0, 0.0, 1.0)
		var tr: MeshInstance3D = mp["trail"]
		tr.visible = p > 0.0
		if p > 0.0:
			tr.mesh = MapWorld.trail_mesh(p)
			if frame % 40 == 0 or stills.size() > 0:
				print("trail p=", p, " verts=", tr.mesh.get_faces().size(), " ta=", ta)
		var fa := 1.0 - smoothstep(ta + 3.7, ta + 4.9, t)
		trail_mat.albedo_color = Color(1, 1, 1, fa)


# ============================================================ cameras
func _keys() -> Array:
	var k: Array = []
	match beat:
		"S01":
			var cS := func(x: float) -> float: return Narrows.cz(x)
			k = [
				[0.0, S + Vector3(0.6, 1.25, -3.3), S + Vector3(-0.9, 0.3, 0.2), 40.0],
				[2.8, S + Vector3(1.6, 1.9, -5.0), S + Vector3(-0.5, 0.5, 0.2), 40.0],
				[5.5, S + Vector3(3.5, 3.4, -10.0), S + Vector3(-0.3, 0.9, 0.0), 42.0],
				[8.0, S + Vector3(10.0, 12.0, -26.0), Vector3(S.x + 25.0, 0.0, cS.call(S.x + 25.0) + 10.0), 44.0],
				[11.5, S + Vector3(14.0, 26.0, -52.0), Vector3(S.x + 30.0, 0.0, cS.call(S.x + 30.0)), 46.0],
				[14.5, S + Vector3(10.0, 40.0, -72.0), Vector3(S.x - 90.0, 0.0, cS.call(S.x - 90.0)), 48.0],
				[19.2, S + Vector3(0.0, 58.0, -100.0), Vector3(S.x - 210.0, 5.0, cS.call(S.x - 210.0)), 50.0],
			]
		"S02":
			var bz := Narrows.cz(25.0) + Narrows.hw(25.0)
			k = [
				[0.0, S + Vector3(0.0, 58.0, -100.0), Vector3(S.x - 210.0, 5.0, Narrows.cz(S.x - 210.0)), 50.0],
				[3.2, Vector3(-4.0, 2.8, Narrows.cz(-4.0) + Narrows.hw(-4.0) - 13.0), Vector3(-90.0, 2.5, Narrows.cz(-90.0) + Narrows.hw(-90.0) - 8.0), 42.0],
				[8.4, Vector3(-52.0, 2.2, Narrows.cz(-52.0) + Narrows.hw(-52.0) - 24.0), Vector3(-260.0, 8.0, Narrows.cz(-260.0) + 10.0), 40.0],
				[10.8, Vector3(-70.0, 2.4, Narrows.cz(-70.0) + Narrows.hw(-70.0) - 20.0), Vector3(-280.0, 8.0, Narrows.cz(-280.0) + 8.0), 40.0],
			]
		"S05":
			k = [
				[0.0, Vector3(570.0, 165.0, Narrows.cz(570.0) + 40.0), Vector3(330.0, 20.0, Narrows.cz(330.0)), 50.0],
				[7.1, Vector3(300.0, 90.0, Narrows.cz(300.0) + 14.0), Vector3(100.0, 15.0, Narrows.cz(100.0)), 50.0],
				[12.0, Vector3(110.0, 52.0, Narrows.cz(110.0) + 6.0), Vector3(-60.0, 20.0, Narrows.cz(-60.0)), 50.0],
				[17.6, Vector3(-20.0, 32.0, Narrows.cz(-20.0) + 6.0), Vector3(-200.0, 10.0, Narrows.cz(-200.0)), 50.0],
				[21.7, Vector3(-120.0, 22.0, Narrows.cz(-120.0)), Vector3(-320.0, 6.0, Narrows.cz(-320.0)), 50.0],
			]
		"S03":
			k = [
				[0.0, Vector3(0, 108, 30), Vector3(0, 0, 0), 45.0],
				[5.5, Vector3(-3, 104, 29), Vector3(-3, 0, 0), 45.0],
				[9.0, Vector3(-26, 80, 26), Vector3(-34, 0, 1), 45.0],
				[15.0, Vector3(-42, 52, 20), Vector3(-46, 0, 0), 45.0],
				[23.0, Vector3(-46, 40, 16), Vector3(-47, 0, 0), 45.0],
			]
		"S04":
			k = [
				[0.0, Vector3(-46, 40, 16), Vector3(-47, 0, 0), 45.0],
				[5.0, Vector3(-48, 46, 18), Vector3(-49, 0, 0), 45.0],
				[8.5, Vector3(-30, 70, 26), Vector3(-31, 0, 0), 45.0],
				[10.4, Vector3(-4, 92, 34), Vector3(-4, 0, 0), 45.0],
				[17.9, Vector3(2, 100, 36), Vector3(2, 0, 0), 45.0],
			]
	return k


func _cam_eval(t: float) -> void:
	var n := keys.size()
	var seg := 0
	if t >= keys[n - 1][0]:
		seg = n - 2
	else:
		for i in n - 1:
			if t <= keys[i + 1][0]:
				seg = i
				break
	var a: Array = keys[seg]
	var b: Array = keys[seg + 1]
	var u := clampf((t - a[0]) / (b[0] - a[0]), 0.0, 1.0)
	var pre: Array = keys[maxi(seg - 1, 0)]
	var post: Array = keys[mini(seg + 2, n - 1)]
	var pos: Vector3 = (a[1] as Vector3).cubic_interpolate(b[1], pre[1], post[1], u)
	var tgt: Vector3 = (a[2] as Vector3).cubic_interpolate(b[2], pre[2], post[2], u)
	cam.position = pos
	cam.look_at(tgt, Vector3.UP)
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.fov = lerpf(a[3], b[3], u)


func _apply(t: float) -> void:
	_cam_eval(t)
	if info["set"] == "narrows":
		_update_narrows(t)
	else:
		_update_map(t)


func _render_stills() -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	for t in stills:
		_apply(t)
		for i in 8:
			await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_jpg("%s/%s_t%05.1f.jpg" % [out_dir, beat, t], 0.9)
		print("SAVED ", beat, " t=", t)
	get_tree().quit()
