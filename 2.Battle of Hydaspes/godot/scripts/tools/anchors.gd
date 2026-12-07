## Screen anchors for the tactical overlays (edit/make_tactical.py). Nothing here changes a scene or draws a pixel:
## film.gd --anchors=FILE builds the beat as usual, steps its camera and units frame by frame, and for every frame
## projects the world points below to the screen.
##
##   godot --headless --path godot res://film.tscn -- --beat=S21 --anchors=C:/.../edit/anchors/S21.json
##
## points() returns name -> Vector3 (a label's point) or name -> Array of Vector3 (an arrow's route, "<name>_path").
extends RefCounted


## The centre of a formation (a set_field block: a Node3D holding MultiMeshes), lifted above the men's heads.
static func centre(n: Node3D, lift := 4.0) -> Vector3:
	var box := AABB()
	var first := true
	for c in n.get_children():
		if c is MultiMeshInstance3D:
			var b: AABB = (c as MultiMeshInstance3D).global_transform * (c as MultiMeshInstance3D).get_aabb()
			box = b if first else box.merge(b)
			first = false
	if first:
		return n.global_position + Vector3(0, lift, 0)
	return Vector3(box.get_center().x, box.position.y + box.size.y + lift, box.get_center().z)


static func points(f: Node, s: Object) -> Dictionary:
	match String(f.beat):
		# world map (set_map wide): cities and the passes, read off the relief texture in its pixels
		"S05":
			return {"pella": s.px(280, 445, 1.5), "babylon": s.px(1180, 715, 3.0), "taxila": s.px(2420, 674, 1.5),
				"hindukush": s.px(2160, 545, 2.0)}
		# Punjab close-up: u, v fractions of punjab_relief.jpg; territory and river points measured on the wash_*.png
		# (the gold wash runs between the Jhelum on its west edge and the Chenab on its east edge)
		"S07":
			return {"gold_land": s.g(0.285, 0.455, 0.5), "jhelum": s.g(0.264, 0.33, 0.3), "chenab": s.g(0.342, 0.35, 0.3)}
		"S08":
			return {"gold_land": s.g(0.33, 0.3, 0.5), "blue_land": s.g(0.21, 0.42, 0.5)}
		"S32":
			var bb: Node3D = s.tokens["blueblock"]
			var gb: Node3D = s.tokens["goldblock"]
			return {"beas": s.g(0.8, 0.5, 0.3), "blocks": (bb.position + gb.position) * 0.5 + Vector3(0, 2.5, 0)}
		"S39":
			return {"gold2": s.g(0.52, 0.47, 0.5)}
		"S40":
			return {"purple": s.g(0.5, 0.6, 0.5)}
		# the battlefield (set_field). S20 pans along the Indian line: labels ride the stretch the camera is looking at
		"S20":
			# the camera tracks along the line: every elephant and infantry block is a candidate ("eles*", "foot*");
			# make_tactical keeps, per label, the one that stays best in frame while the label is up
			var out := {"wingL": centre(s.blocks["icavL"]), "wingR": centre(s.blocks["icavR"])}
			for i in s.elephants.size():
				out["eles%d" % i] = (s.elephants[i]["root"] as Node3D).global_position + Vector3(0, 4.6, 0)
			for k in s.blocks.keys():
				if String(k).begins_with("foot"):
					out[k] = centre(s.blocks[k], 2.5)
			return out
		"S21":
			# the arrow shows where Coenus is going: from his horsemen now, along the rest of their route round the flank
			var route := [Vector3(120, 0, -90.0), Vector3(380, 0, -70.0), Vector3(430, 0, 40.0), Vector3(380, 0, 110.0), Vector3(310, 0, 96.0)]
			var tc: float = f.t_word("Coenus") - 0.5
			var fi: float = smoothstep(tc, f.dur() - 1.0, f.frame / f.FPS) * (route.size() - 1)
			var now: Vector3 = (s.blocks["coenus"] as Node3D).position
			var path: Array = [s.gp(now.x, now.z, 1.0)]
			for j in range(int(fi) + 1, route.size()):
				path.append(s.gp(route[j].x, route[j].z, 1.0))
			if path.size() < 2:
				path.append(s.gp(route[-1].x, route[-1].z, 1.0))
			return {"alexcav": centre(s.blocks["alexcav"]), "icavR": centre(s.blocks["icavR"]),
				"coenus": centre(s.blocks["coenus"]), "coenus_path": path}
		"S22":
			return {"phalanx": centre(s.blocks["phal0"], 2.0)}
		"S24":
			var cp: Array = []
			for i in 9:
				var x := lerpf(-650.0, -540.0, i / 8.0)
				cp.append(Vector3(x, 1.5, -10.0))
			return {"crossing": centre(s.blocks["craterus"]), "crossing_path": cp}
	return {}
