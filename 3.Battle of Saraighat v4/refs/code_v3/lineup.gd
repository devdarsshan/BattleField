extends Node3D
## Character line-up for approval (V3_PLAN.md phase 2): every spec in Characters.SPECS stands in a row on a plain floor,
## lit like the film, and is saved as front and three-quarter sheets plus a face close-up row.
##   godot --path godot --resolution 1600x900 res://lineup.tscn -- --out=C:/.../review/lineup

var out_dir := ""


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):
			out_dir = arg.substr(6)
	var kit := Characters.new()
	var names: Array = Characters.SPECS.keys()
	var gap := 1.0
	for i in names.size():
		var spec: Dictionary = Characters.SPECS[names[i]]
		var fig := kit.build_standing(self, spec, String(names[i]))
		fig.position = Vector3((i - (names.size() - 1) * 0.5) * gap, 0, 0)
	_floor_and_light()
	if out_dir != "":
		_shoot(names.size() * gap)


func _floor_and_light() -> void:
	var floor := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(30, 30)
	floor.mesh = pm
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color(0.62, 0.5, 0.38)
	floor.material_override = fm
	add_child(floor)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -30, 0)
	sun.light_energy = 2.2
	sun.light_color = Color(1.0, 0.93, 0.82)
	sun.shadow_enabled = true
	add_child(sun)
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.45, 0.62, 0.86)
	sm.sky_horizon_color = Color(0.85, 0.82, 0.78)
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.7
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.5
	env.ssao_enabled = true
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.15
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)


func _shoot(width: float) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var cam := Camera3D.new()
	add_child(cam)
	cam.current = true
	var shots := {
		"front": [Vector3(0, 1.1, -width * 0.95 - 1.5), Vector3(0, 1.0, 0), 35.0],
		"three_quarter": [Vector3(width * 0.45, 1.3, -width * 0.8 - 1.0), Vector3(0, 1.0, 0), 35.0],
		"faces": [Vector3(0, 1.72, -width * 0.62 - 0.6), Vector3(0, 1.68, 0), 18.0],
	}
	for key in shots:
		var s: Array = shots[key]
		cam.fov = s[2]
		cam.look_at_from_position(s[0], s[1], Vector3.UP)
		for i in 8:
			await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/lineup_%s.jpg" % [out_dir, key], 0.92)
		print("SAVED ", key)
	get_tree().quit()
