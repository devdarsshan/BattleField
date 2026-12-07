extends SceneTree
## Prints part hierarchy, local transforms, mesh bounds and materials for nodes in an imported set. Use it to measure a
## scene before fixing framing or placement (measure, don't guess).
##   godot --headless --path godot -s res://scripts/probe.gd -- <set> <NodeName> [<NodeName> ...]
##   e.g.  -- council KingSeated Atan Noble0

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var set_name: String = args[0]
	var scene: Node = load("res://sets/%s/%s.glb" % [set_name, set_name]).instantiate()
	root.add_child(scene)
	for n in args.slice(1):
		for node in scene.find_children(n + "*", "Node3D", true, false):
			var nd := node as Node3D
			var mi := nd as MeshInstance3D
			var aabb := mi.mesh.get_aabb() if mi and mi.mesh else AABB()
			print("%s parent=%s pos=%s rot=%s aabb_pos=%s aabb_size=%s" % [nd.name, nd.get_parent().name,
				nd.position.snapped(Vector3.ONE * 0.001), nd.rotation_degrees.snapped(Vector3.ONE * 0.1),
				aabb.position.snapped(Vector3.ONE * 0.001), aabb.size.snapped(Vector3.ONE * 0.001)])
			if mi and mi.mesh:
				for s in mi.mesh.get_surface_count():
					var m := mi.mesh.surface_get_material(s)
					print("    surf %d mat=%s" % [s, m.resource_name if m else "-"])
	quit()
