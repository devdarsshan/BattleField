extends Node3D
## Saraighat v3 set player. Plays a set (Blender-modelled and exported with tools/export_set_gltf.py, or later Godot-native)
## frame by frame: baked animation, camera cuts at the Blender markers, per-frame depth of
## field, the AgX grade and the lights glTF cannot carry. Two modes (user args after `--`):
##   --frames=100,190,270 --out=C:/path   render those frames as JPEGs, then quit   (look tests)
##   (none) + Godot's --write-movie        play every frame start..end once at the fixed fps, then quit (Movie Maker)
##   --set=<name>                          which set under res://sets/<name>/ (default: council, the S24 trial)
##   --old-figures                         keep the Blender figures instead of the Godot characters (comparison)

var SET := "council"
const TUNE := {
	"exposure": 1.15,         # tonemap exposure multiplier on top of Blender's view exposure
	"point_scale": 1.0,       # multiplier on imported glTF point/spot light energy
	"sun_scale": 1.0,         # multiplier on imported sun energy
	"area_energy": 1.6,       # Godot omni energy for each former Blender area light
	"ambient": 0.55,          # sky ambient light energy
	"dof_amount": 0.05,
}

var meta: Dictionary
var player: AnimationPlayer
var cams := {}
var cam_attr := {}
var vis_nodes := {}
var frame := 0
var test_frames: Array = []
var out_dir := ""
var f_to := -1


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--set="):
			SET = arg.substr(6)
	meta = JSON.parse_string(FileAccess.get_file_as_string("res://sets/%s/%s_meta.json" % [SET, SET]))
	var scene: Node3D = load("res://sets/%s/%s.glb" % [SET, SET]).instantiate()
	add_child(scene)
	player = scene.find_child("AnimationPlayer", true, false)
	for c in scene.find_children("*", "Camera3D", true, false):
		cams[String(c.name)] = c
		var a := CameraAttributesPractical.new()
		c.attributes = a
		cam_attr[String(c.name)] = a
	for n in meta.get("visibility", {}):
		var node := scene.find_child(String(n).validate_node_name(), true, false)
		if node and node is Node3D:
			vis_nodes[n] = node
		else:
			print("visibility: node not found ", n)
	if not OS.get_cmdline_user_args().has("--old-figures"):
		Characters.new().apply(scene)          # Godot-native character designs (characters.gd)
	_fix_light_shafts(scene)
	_setup_lights(scene)
	_setup_environment()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--frames="):
			for s in arg.substr(9).split(","):
				test_frames.append(int(s))
		elif arg.begins_with("--out="):
			out_dir = arg.substr(6)
	frame = int(meta["frame_start"])
	if test_frames.size() > 0:
		_render_tests()


func _process(_delta: float) -> void:
	if test_frames.size() > 0:
		return
	if frame > int(meta["frame_end"]):
		get_tree().quit()
		return
	_apply_frame(frame)
	frame += 1


func _apply_frame(f: int) -> void:
	var fps := float(meta["fps"])
	if player:
		player.play("Scene")
		player.seek(f / fps, true)
		player.pause()
	# render visibility keyed in Blender (glTF cannot carry it)
	for n in vis_nodes:
		var hidden_frames: Array = meta["visibility"][n]
		vis_nodes[n].visible = not hidden_frames.has(float(f))
	# camera cut: the last marker at or before this frame
	var cam_name := ""
	for cut in meta["cuts"]:
		if int(cut["frame"]) <= f:
			cam_name = cut["camera"]
	var cam: Camera3D = cams.get(cam_name)
	if cam:
		cam.current = true
		_apply_lens(cam, cam_name, f)
		_apply_dof(cam_name, f)


func _apply_lens(cam: Camera3D, cam_name: String, f: int) -> void:
	# Blender sensor fit AUTO on a landscape frame fits the sensor WIDTH; Godot's fov is vertical (keep height)
	var c: Dictionary = meta["cameras"][cam_name]
	var lens_list: Array = c["lens_per_frame"]
	var lens := float(lens_list[clampi(f - int(meta["frame_start"]), 0, lens_list.size() - 1)])
	var res: Array = meta["resolution"]
	var half_h := float(c["sensor_width"]) * 0.5 * float(res[1]) / float(res[0])
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.fov = rad_to_deg(2.0 * atan(half_h / lens))


func _apply_dof(cam_name: String, f: int) -> void:
	var c: Dictionary = meta["cameras"][cam_name]
	var a: CameraAttributesPractical = cam_attr[cam_name]
	if not c["use_dof"]:
		a.dof_blur_far_enabled = false
		a.dof_blur_near_enabled = false
		return
	var i := clampi(f - int(meta["frame_start"]), 0, c["focus"].size() - 1)
	var s := float(c["focus"][i])                    # focus distance, m
	var fl := float(c["lens"]) / 1000.0              # focal length, m
	var n := float(c["fstop"])
	var coc := 0.03 / 1000.0 * float(c["sensor_width"]) / 36.0
	var h := fl * fl / (n * coc) + fl                # hyperfocal distance
	var near := s * (h - fl) / (h + s - 2.0 * fl)
	var far := 1.0e4 if s >= h else s * (h - fl) / (h - s)
	a.dof_blur_far_enabled = far < 5000.0
	a.dof_blur_far_distance = s + (far - s) * 0.5
	a.dof_blur_far_transition = maxf(far - s, 0.05)
	a.dof_blur_near_enabled = true
	a.dof_blur_near_distance = maxf(near - (s - near) * 0.5, 0.01)
	a.dof_blur_near_transition = maxf(s - near, 0.05)
	a.dof_blur_amount = TUNE["dof_amount"]


func _fix_light_shafts(scene: Node) -> void:
	# Blender's sunbeam is a Transparent+Emission mix shader, which glTF exports as an opaque white mesh: rebuild it
	# as a faint additive glow
	for m in scene.find_children("*Shaft*", "MeshInstance3D", true, false):
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.albedo_color = Color(1.0, 0.86, 0.6, 0.10)
		mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
		mat.distance_fade_min_distance = 0.3
		mat.distance_fade_max_distance = 2.5
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _setup_lights(scene: Node) -> void:
	for l in scene.find_children("*", "Light3D", true, false):
		# glTF stores physical units: point/spot = W * 683/(4*pi) candela, sun = W/m2 * 683 lux. Undo that to get Blender's
		# watts, then map to Godot's non-physical scale (fire 50 W -> 1.0, sun 7.5 -> ~2.2).
		l.shadow_enabled = true
		if l is DirectionalLight3D:
			var strength: float = l.light_energy / 683.0
			l.light_energy = strength * 0.3 * TUNE["sun_scale"]
			l.light_angular_distance = float(meta["sun"]["angle_deg"]) if meta["sun"] else 1.0
			l.directional_shadow_max_distance = 60.0
		else:
			var watts: float = l.light_energy / (683.0 / (4.0 * PI))
			if l is SpotLight3D:
				l.light_energy = watts * 0.012 * TUNE["point_scale"]
				l.spot_range = 20.0
			else:
				l.light_energy = watts * 0.02 * TUNE["point_scale"]
				l.omni_range = 6.0
	# Blender area lights (not in glTF) -> soft omni lights; Blender Z-up (x, y, z) -> Godot Y-up (x, z, -y)
	for al in meta["area_lights"]:
		var o := OmniLight3D.new()
		var p: Array = al["pos"]
		o.position = Vector3(p[0], p[2], -p[1])
		o.light_color = Color(al["color"][0], al["color"][1], al["color"][2])
		o.light_energy = TUNE["area_energy"]
		o.light_size = float(al["size"]) * 0.5
		o.omni_range = 14.0
		o.omni_attenuation = 1.0
		o.shadow_enabled = true
		add_child(o)


func _setup_environment() -> void:
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	var r = meta["sky_ramp"]
	if r and r.size() >= 2:
		sm.sky_top_color = Color(r[-1][0], r[-1][1], r[-1][2])
		sm.sky_horizon_color = Color(r[0][0], r[0][1], r[0][2])
		sm.ground_horizon_color = sm.sky_horizon_color
		sm.ground_bottom_color = sm.sky_horizon_color.darkened(0.3)
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = TUNE["ambient"]
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = pow(2.0, float(meta["view"]["exposure"])) * TUNE["exposure"]
	env.ssao_enabled = true
	env.ssao_radius = 0.8
	env.ssao_intensity = 1.6
	env.ssil_enabled = true
	env.glow_enabled = true
	env.glow_intensity = 0.6
	env.glow_hdr_threshold = 1.2
	env.adjustment_enabled = true
	var comp: Dictionary = meta["compositor"]
	env.adjustment_saturation = float(comp.get("saturation", 1.0))
	env.adjustment_contrast = 1.0 + float(comp.get("contrast", 0.0)) / 50.0
	env.adjustment_brightness = 1.0 + float(comp.get("bright", 0.0)) / 100.0
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)


func _render_tests() -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	for f in test_frames:
		_apply_frame(f)
		for i in 10:                                  # let SSAO/SSIL/TAA settle
			await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_jpg("%s/%s_godot_f%04d.jpg" % [out_dir, SET, f], 0.92)
		print("SAVED frame ", f)
	get_tree().quit()
