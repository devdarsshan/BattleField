extends SceneTree
## Prints the ground height around Flat Top (x = GX) on a 10 m grid, to place cameras. Never renders.
func _init() -> void:
	var s = load("res://scripts/film/set_p3.gd").new()
	s._init_noise()
	var top: Vector3 = s.crest(s.GX)
	print("top ", top)
	var hdr := "z  x  "
	for ix in range(-6, 7):
		hdr += "%6d" % int(s.GX + ix * 10)
	print(hdr)
	for iz in range(-12, 6):
		var z: float = top.z + iz * 10.0
		var row := "%5d " % int(z)
		for ix in range(-6, 7):
			row += "%6d" % int(s.h(s.GX + ix * 10.0, z) - top.y)
		print(row)
	quit()
