extends Node3D
## Saraighat v4 film player (copied from Hydaspes 2026-11-18): builds a beat's world in code, animates it and renders it.
##   godot --path godot res://film.tscn -- --beat=S01 --stills=0,5,12 --out=C:/path   look tests (JPEGs), then quit
##   godot --path godot res://film.tscn --write-movie f.png --fixed-fps 24 -- --beat=S01   Movie Maker, whole beat
## Options: --density=0.5 (vegetation), --cam=x,y,z,tx,ty,tz,fov (debug camera), --test=elephant (asset sheet)
## Beats and timings come from res://beats.json (made from the narration takes). Each set lives in set_<name>.gd with
## build(f), keys(f) and update(f, t); this file holds the shared camera, looks (light and colour) and helpers.

const FPS := 24.0
const KING := 1.45          # Porus is drawn larger than life so he reads from a distance

var BEATS := {}
var beat := "S01"
var test := ""
var short := ""              # "V1a" etc. when rendering a vertical Short segment
var info: Dictionary
var world: Node3D
var cam: Camera3D
var sun: DirectionalLight3D
var env: Environment
var sm: ProceduralSkyMaterial
var cam_attr: CameraAttributesPractical
var fade: ColorRect
var keys: Array = []
var frame := 0
var density := 1.0
var stills: Array = []
var out_dir := ""
var lines := {}
var dbg_cam: Array = []
var stage: RefCounted
var frames_dir := ""          # --frames=DIR: save each frame ourselves, only after it has really been drawn
var _busy := false
var anchors_out := ""         # --anchors=FILE: screen positions for edit/make_tactical.py (scripts/tools/anchors.gd)

var rain: MultiMeshInstance3D
var flames: Array = []
var _flame_mat: StandardMaterial3D


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--beat="):
			beat = a.substr(7)
		elif a.begins_with("--density="):
			density = float(a.substr(10))
		elif a.begins_with("--test="):
			test = a.substr(7)
		elif a.begins_with("--stills="):
			for s in a.substr(9).split(","):
				stills.append(float(s))
		elif a.begins_with("--out="):
			out_dir = a.substr(6)
		elif a.begins_with("--frames="):
			frames_dir = a.substr(9)
		elif a.begins_with("--anchors="):
			anchors_out = a.substr(10)
		elif a.begins_with("--cam="):
			var q := a.substr(6).split(",")
			dbg_cam = [0.0, Vector3(float(q[0]), float(q[1]), float(q[2])), Vector3(float(q[3]), float(q[4]), float(q[5])), float(q[6]) if q.size() > 6 else 50.0]
	BEATS = JSON.parse_string(FileAccess.get_file_as_string("res://beats.json"))
	if beat.begins_with("V"):
		# a vertical Short segment (godot/shorts.json, Playbook 0a): staged by its source beat's set, with that set's
		# _short_keys() camera; f.beat becomes the source beat so the staging and word timings follow it
		var sh: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://shorts.json"))
		short = beat
		info = sh[short]
		beat = String(info["src"])
	else:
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
	_setup_env()
	var cl := CanvasLayer.new()
	cl.layer = 10
	add_child(cl)
	fade = ColorRect.new()
	fade.color = Color(0, 0, 0, 0)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(fade)
	var set_name: String = "test" if test != "" else String(info["set"])
	if set_name.begins_with("map"):
		set_name = "map"
	stage = (load("res://scripts/film/set_%s.gd" % set_name) as GDScript).new()
	stage.call("build", self)
	keys = stage.call("short_keys", self) if short != "" else stage.call("keys", self)
	if dbg_cam.size() > 0:
		keys = [dbg_cam, [100.0, dbg_cam[1], dbg_cam[2], dbg_cam[3]]]
	if stills.size() > 0:
		_render_stills()
	elif anchors_out != "":
		_export_anchors()


func _process(_d: float) -> void:
	if stills.size() > 0 or anchors_out != "":
		return
	if frames_dir != "":
		_capture_step()
		return
	if frame >= int(info["frames"]):
		get_tree().quit()
		return
	_apply(frame / FPS)
	frame += 1


## Frame capture without Movie Maker: Movie Maker saves a picture every tick even when the window cannot draw
## (minimised or hidden), which froze some renders. Here a frame is saved only after RenderingServer has drawn it.
func _capture_step() -> void:
	if _busy:
		return
	if frame >= int(info["frames"]):
		get_tree().quit()
		return
	if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_MINIMIZED:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	_busy = true
	_apply(frame / FPS)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(frames_dir.path_join("f%08d.png" % frame))
	frame += 1
	_busy = false


func _load_lines() -> void:
	var p := ProjectSettings.globalize_path("res://").path_join("../audio/lines.txt")
	for l in FileAccess.get_file_as_string(p).split("\n"):
		var i := l.find("|")
		if i > 0:
			lines[l.substr(0, i).strip_edges()] = l.substr(i + 1)


## Rough time (s into the beat) at which a word is spoken: position in the text, scaled to the recording length.
func t_word(word: String, nth := 0) -> float:
	var txt: String = lines[beat]
	var idx := -1
	for i in nth + 1:
		idx = txt.find(word, idx + 1)
	if idx < 0:
		return 0.0
	return 0.8 + float(idx) / float(txt.length()) * float(info["wav"]) * 0.97


## Film time: seconds since the start of the film, so motion carries across beats of the same set.
func gt(t: float) -> float:
	return t + float(info["off"])


func dur() -> float:
	return float(info["len"])


# ============================================================ looks (light and colour). Rich, never flat grey.
func _setup_env() -> void:
	env = Environment.new()
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 420.0
	sun.light_angular_distance = 2.5
	add_child(sun)
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_white = 6.0
	env.ssao_enabled = true
	env.ssao_radius = 1.8
	env.ssao_intensity = 2.0
	env.glow_enabled = true
	env.glow_intensity = 0.7
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 1.15
	env.adjustment_enabled = true
	var sky := Sky.new()
	sm = ProceduralSkyMaterial.new()
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.fog_enabled = true
	env.fog_aerial_perspective = 0.35
	env.fog_sky_affect = 0.25
	look("day")


func _sky(top: Color, hor: Color, ground: Color) -> void:
	sm.sky_top_color = top
	sm.sky_horizon_color = hor
	sm.ground_horizon_color = hor.darkened(0.03)
	sm.ground_bottom_color = ground
	sm.sky_curve = 0.22
	sm.sun_angle_max = 40.0
	sm.sun_curve = 0.3


func _sun(col: Color, energy: float, dir: Vector3, shadow := 0.75) -> void:
	sun.light_color = col
	sun.light_energy = energy
	sun.shadow_opacity = shadow
	sun.basis = Basis.looking_at(dir.normalized(), Vector3.UP)


func look(kind: String) -> void:
	env.adjustment_saturation = 1.4
	env.adjustment_contrast = 1.14
	env.tonemap_exposure = 1.1
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.fog_enabled = true
	match kind:
		"rain":        # monsoon: deep storm blue above, pale horizon, a warm low sun
			_sky(Color(0.1, 0.24, 0.5), Color(0.78, 0.76, 0.7), Color(0.4, 0.34, 0.3))
			env.ambient_light_energy = 1.0
			env.fog_light_color = Color(0.46, 0.6, 0.78)
			env.fog_density = 0.0015
			env.tonemap_exposure = 1.12
			_sun(Color(1.0, 0.9, 0.74), 1.35, Vector3(0.55, -0.36, 0.76))
		"day":         # clear bright day
			_sky(Color(0.16, 0.42, 0.86), Color(0.86, 0.9, 0.92), Color(0.5, 0.48, 0.4))
			env.ambient_light_energy = 0.95
			env.fog_light_color = Color(0.72, 0.82, 0.92)
			env.fog_density = 0.0007
			_sun(Color(1.0, 0.93, 0.78), 2.3, Vector3(0.5, -0.62, 0.45))
		"break":       # the battle: sun breaking through after the storm, strong light, blue and gold
			_sky(Color(0.06, 0.3, 0.86), Color(0.62, 0.8, 0.96), Color(0.4, 0.42, 0.36))
			env.ambient_light_energy = 0.8
			env.fog_light_color = Color(0.6, 0.78, 0.95)
			env.fog_density = 0.0005
			env.tonemap_exposure = 0.98
			_sun(Color(1.0, 0.9, 0.68), 2.0, Vector3(0.62, -0.5, 0.42))
		"dust":        # the height of the fight: dust in the air, hot light
			_sky(Color(0.1, 0.3, 0.76), Color(0.96, 0.72, 0.4), Color(0.5, 0.4, 0.28))
			env.ambient_light_energy = 0.8
			env.fog_light_color = Color(0.95, 0.66, 0.34)
			env.fog_density = 0.0016
			env.tonemap_exposure = 0.98
			_sun(Color(1.0, 0.8, 0.5), 2.1, Vector3(0.7, -0.42, 0.3))
		"evening":     # golden hour
			_sky(Color(0.16, 0.26, 0.6), Color(1.0, 0.62, 0.3), Color(0.5, 0.36, 0.3))
			env.ambient_light_energy = 0.8
			env.fog_light_color = Color(1.0, 0.68, 0.42)
			env.fog_density = 0.0014
			_sun(Color(1.0, 0.66, 0.34), 2.5, Vector3(0.85, -0.2, 0.42), 0.8)
		"dusk":        # after sunset: violet-blue, a last band of orange
			_sky(Color(0.05, 0.1, 0.4), Color(0.5, 0.38, 0.6), Color(0.2, 0.16, 0.24))
			sm.sky_curve = 0.1
			env.ambient_light_energy = 0.75
			env.fog_light_color = Color(0.36, 0.34, 0.6)
			env.fog_density = 0.0016
			_sun(Color(0.7, 0.66, 1.0), 0.9, Vector3(0.6, -0.4, 0.5), 0.6)
		"night":       # a bright blue night with warm firelight (never black)
			_sky(Color(0.02, 0.05, 0.22), Color(0.1, 0.2, 0.5), Color(0.05, 0.07, 0.16))
			env.ambient_light_energy = 1.5
			env.fog_light_color = Color(0.1, 0.2, 0.46)
			env.fog_density = 0.0018
			env.tonemap_exposure = 1.25
			_sun(Color(0.56, 0.7, 1.0), 0.95, Vector3(-0.4, -0.7, -0.35), 0.7)
		"map":         # parchment on a table: flat warm light
			env.background_mode = Environment.BG_COLOR
			env.background_color = Color(0.2, 0.14, 0.09)
			env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
			env.ambient_light_color = Color(1.0, 0.95, 0.85)
			env.ambient_light_energy = 0.6
			env.fog_enabled = false
			env.adjustment_saturation = 1.3
			_sun(Color(1.0, 0.92, 0.78), 1.4, Vector3(0.45, -0.8, 0.35), 0.6)
		"candle":      # the map table by candle-light
			env.background_mode = Environment.BG_COLOR
			env.background_color = Color(0.05, 0.03, 0.03)
			env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
			env.ambient_light_color = Color(1.0, 0.8, 0.6)
			env.ambient_light_energy = 0.28
			env.fog_enabled = false
			_sun(Color(1.0, 0.8, 0.6), 0.25, Vector3(0.3, -0.9, 0.2), 0.5)
	if kind != "map" and kind != "candle":
		# ACES keeps colours rich (AgX faded them); it runs brighter, so every outdoor look is pulled down here
		env.tonemap_exposure *= 0.66
		env.adjustment_saturation = minf(env.adjustment_saturation, 1.22)
		env.ambient_light_energy *= 0.8


# ============================================================ helpers for the sets
func mi(parent: Node3D, mesh: Mesh, pos := Vector3.ZERO, yaw := 0.0, size := 1.0) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.position = pos
	m.rotation.y = yaw
	m.scale = Vector3.ONE * size
	parent.add_child(m)
	return m


## A named character from characters.gd, feet on `pos`, facing -Z turned by yaw. gear: optional mesh hung on the figure.
func hero(parent: Node3D, spec: String, pos: Vector3, yaw := 0.0, size := 1.0, gear: Mesh = null) -> Node3D:
	var holder := Node3D.new()
	holder.position = pos
	holder.rotation.y = yaw
	holder.scale = Vector3.ONE * size
	parent.add_child(holder)
	var fig := Characters.new().build_standing(holder, Characters.SPECS[spec], spec)
	if gear != null:
		mi(fig, gear)
	return fig


## Seat a standing figure astride (elephant or horse): thighs out, shins hanging.
func astride(fig: Node3D, spread := 0.95) -> void:
	for s in [1.0, -1.0]:
		var sfx := "L" if s > 0.0 else "R"
		(fig.get_node("leg" + sfx) as Node3D).rotation = Vector3(0.35, 0, spread * s)
		(fig.get_node("leg" + sfx + "/leg" + sfx + "_lo") as Node3D).rotation = Vector3(-0.2, 0, -spread * 0.85 * s)
	(fig.get_node("body/armR") as Node3D).rotation.x = 0.35
	(fig.get_node("body/armL") as Node3D).rotation.x = 0.2


## A character on a horse. Returns {"root", "fig", "horse"}; root faces -Z turned by yaw.
func rider(parent: Node3D, spec: String, coat: Color, pos: Vector3, yaw := 0.0, star := false, gear: Mesh = null, gait := 0, size := 1.0) -> Dictionary:
	var root := Node3D.new()
	root.position = pos
	root.rotation.y = yaw
	root.scale = Vector3.ONE * size
	parent.add_child(root)
	var horse := mi(root, Beasts.horse_mesh(coat, star, gait))
	var fig := hero(root, spec, Vector3(0, 1.72 - 0.9, 0.12), 0.0, 1.0, gear)
	astride(fig, 0.55)
	return {"root": root, "fig": fig, "horse": horse}


func flame_mat() -> StandardMaterial3D:
	if _flame_mat == null:
		_flame_mat = StandardMaterial3D.new()
		_flame_mat.vertex_color_use_as_albedo = true
		_flame_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_flame_mat.emission_enabled = true
		_flame_mat.emission = Color(1.0, 0.5, 0.12)
		_flame_mat.emission_energy_multiplier = 9.0
	return _flame_mat


## A camp fire: logs, a flickering flame, optionally a warm light.
func fire(parent: Node3D, pos: Vector3, size := 3.0, light := 0.0, reach := 30.0) -> void:
	mi(parent, Troops.fire_logs(), pos)
	var fl := mi(parent, Troops.flame(), pos, 0.0, size)
	fl.material_override = flame_mat()
	fl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flames.append({"mi": fl, "ph": float(flames.size()) * 2.4, "s": size})
	if light > 0.0:
		var ol := OmniLight3D.new()
		ol.position = pos + Vector3(0, 1.6, 0)
		ol.light_color = Color(1.0, 0.62, 0.28)
		ol.light_energy = light
		ol.omni_range = reach
		ol.shadow_enabled = false
		parent.add_child(ol)


## A hand torch (flame plus light) to hang on a moving node.
func torch(parent: Node3D, pos: Vector3, light := 5.0) -> void:
	var fl := mi(parent, Kit.torch_flame(), pos)
	fl.material_override = flame_mat()
	fl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if light > 0.0:
		var ol := OmniLight3D.new()
		ol.position = pos + Vector3(0, 0.3, 0)
		ol.light_color = Color(1.0, 0.62, 0.28)
		ol.light_energy = light
		ol.omni_range = 16.0
		ol.shadow_enabled = false
		parent.add_child(ol)


func smoke_mat(alpha := 0.36) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(1, 1, 1, alpha)
	m.roughness = 1.0
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func add_rain(count := 4200) -> void:
	rain = River.rain(world, count)


# ============================================================ camera and frame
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
	# Uri: a neighbour key much farther away than this segment makes the spline overshoot (the camera swings off
	# the subject or into the ground), so its pull is limited to twice the segment length
	var pos: Vector3 = (a[1] as Vector3).cubic_interpolate(b[1], _tame(pre[1], a[1], b[1]), _tame(post[1], b[1], a[1]), u)
	var tgt: Vector3 = (a[2] as Vector3).cubic_interpolate(b[2], _tame(pre[2], a[2], b[2]), _tame(post[2], b[2], a[2]), u)
	cam.position = pos
	cam.look_at(tgt, Vector3.UP)
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.fov = lerpf(a[3], b[3], u)


## Neighbour point q of segment end p (other end o), pulled in to at most twice |p - o| from p.
func _tame(q: Vector3, p: Vector3, o: Vector3) -> Vector3:
	var lim := 2.0 * p.distance_to(o)
	var d := q - p
	if d.length() > lim and lim > 0.0:
		return p + d.normalized() * lim
	return q


func _apply(t: float) -> void:
	_cam_eval(t)
	stage.call("update", self, t)
	var g := gt(t)
	for f in flames:
		var fm: MeshInstance3D = f["mi"]
		var s: float = f["s"]
		var k := 1.0 + 0.16 * sin(g * 9.0 + f["ph"]) + 0.1 * sin(g * 14.3 + f["ph"] * 2.0)
		fm.scale = Vector3(s, s * k, s)
		fm.rotation.y = g * 1.7 + f["ph"]
	if rain:
		rain.position = cam.position + Vector3(0, -17.0, 0)


## Pinhole projection of a world point into a size.x x size.y frame (camera keeps height, cam.fov is vertical).
## Returns (x, y, depth in front of the camera; <= 0 means behind).
func _project(v: Vector3, size: Vector2) -> Vector3:
	var l := cam.global_transform.affine_inverse() * v
	var d := -l.z
	if d <= 0.001:
		return Vector3(-1e4, -1e4, d)
	var fy := 1.0 / tan(deg_to_rad(cam.fov) * 0.5)
	var fx := fy / (size.x / size.y)
	return Vector3((l.x / d * fx + 1.0) * 0.5 * size.x, (1.0 - l.y / d * fy) * 0.5 * size.y, d)


## Steps the beat frame by frame (no drawing) and writes each anchor's screen position: [x, y, in front of the camera].
func _export_anchors() -> void:
	var A: GDScript = load("res://scripts/tools/anchors.gd")
	var size := Vector2(1920, 1080)       # headless windows are 64x64, so project by hand at the film's frame size
	var tracks := {}
	var n := int(info["frames"])
	for i in n:
		frame = i
		_apply(i / FPS)
		var pts: Dictionary = A.points(self, stage)
		for k in pts.keys():
			if not tracks.has(k):
				tracks[k] = []
			var v = pts[k]
			if v is Vector3:
				var p := _project(v, size)
				(tracks[k] as Array).append([snappedf(p.x, 0.1), snappedf(p.y, 0.1), 1 if p.z > 0.0 else 0])
			else:
				var row: Array = []
				for q in v:
					var pq := _project(q, size)
					row.append([snappedf(pq.x, 0.1), snappedf(pq.y, 0.1)])
				(tracks[k] as Array).append(row)
	var fa := FileAccess.open(anchors_out, FileAccess.WRITE)
	fa.store_string(JSON.stringify({"beat": beat, "frames": n, "w": size.x, "h": size.y, "anchors": tracks}))
	fa.close()
	print("ANCHORS ", beat, " ", n, " frames ", tracks.keys())
	get_tree().quit()


func _render_stills() -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	for t in stills:
		_apply(t)
		for i in 8:
			await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var nm := (short if short != "" else beat) if test == "" else test
		img.save_jpg("%s/%s_t%05.1f.jpg" % [out_dir, nm, t], 0.9)
		print("SAVED ", nm, " t=", t)
	get_tree().quit()
