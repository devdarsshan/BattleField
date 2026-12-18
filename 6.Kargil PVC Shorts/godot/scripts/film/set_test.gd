extends RefCounted
## Asset sheets for Kargil (kit copied from Uri):  godot res://film.tscn -- --test=kit --stills=0 --out=DIR
##   --test=kit     the figures (front line-up and poses), compared with ../refs/flow/cast/
##   --test=props   pines, rocks, sangar, launch-pad shelter

var figs: Array = []


func build(f: Node) -> void:
	f.look("day")
	f.env.tonemap_exposure *= 0.62
	f.sun.light_energy *= 0.75
	var gm := MB.new()
	gm.quad(Vector3(-80, 0, -80), Vector3(80, 0, -80), Vector3(80, 0, 80), Vector3(-80, 0, 80), Color(0.36, 0.4, 0.24))
	f.mi(f.world, gm.commit())
	if f.test == "props":
		f.mi(f.world, Mtn.sangar(), Vector3(-6, 0, 6), 0.4)
		f.mi(f.world, Mtn.shelter(0), Vector3(4, 0, 4), -0.3)
		f.mi(f.world, Mtn.shelter(1), Vector3(9, 0, 9), 0.5)
		for i in 4:
			f.mi(f.world, Mtn.pine(i), Vector3(-14.0 + i * 3.2, 0, 14.0 + (i % 2) * 3.0))
		for i in 3:
			f.mi(f.world, Mtn.boulder(i), Vector3(14.0 + i * 3.0, 0, 2.0 + i * 2.0))
		Soldiers.make(f.world, "para", Vector3(-1, 0, 2), PI)
		return
	# front line-up, facing the camera (-Z)
	var kinds := ["grenadier", "ghatak", "inf99", "sikh99", "radio99", "nli", "shepherd"]
	for i in kinds.size():
		figs.append(Soldiers.make(f.world, kinds[i], Vector3(-4.5 + i * 1.5, 0, 0), 0.0, i))
	Soldiers.aim(figs[5], 1.0)
	# poses, back row
	var w := Soldiers.make(f.world, "inf99", Vector3(16.0, 0, 0), -0.6, 1)
	Soldiers.walk(w, 0.9, 0.45, 0.12, 0.0)
	var c := Soldiers.make(f.world, "ghatak", Vector3(18.0, 0, 0), -0.6, 2)
	Soldiers.walk(c, 0.4, 0.4, 0.12, 1.0)
	var r := Soldiers.make(f.world, "sikh99", Vector3(20.0, 0, 0), -0.6, 3)
	Soldiers.run(r, 1.2)
	var k := Soldiers.make(f.world, "nli", Vector3(22.0, 0, 0), -0.6, 0)
	Soldiers.crouch(k, 1.0)
	var kn := Soldiers.make(f.world, "grenadier", Vector3(24.0, 0, 0), -0.6, 1)
	Soldiers.climb(kn, 0.8)
	var cr := Soldiers.make(f.world, "grenadier", Vector3(26.5, 0, 1.0), -0.6, 1)
	Soldiers.crawl(cr, 0.5)


func keys(f: Node) -> Array:
	if f.test == "props":
		return [[0.0, Vector3(0, 9.0, -22.0), Vector3(0, 2.0, 6.0), 50.0], [100.0, Vector3(0, 9.0, -22.0), Vector3(0, 2.0, 6.0), 50.0]]
	# t 0: the front line-up; t 10: the poses, seen from the side (they face -0.6 rad)
	return [[0.0, Vector3(0.0, 1.9, -8.5), Vector3(0.0, 1.0, 1.2), 44.0], [5.0, Vector3(0.0, 1.9, -8.5), Vector3(0.0, 1.0, 1.2), 44.0],
		[5.01, Vector3(27.0, 1.7, -7.5), Vector3(21.0, 0.8, 0.0), 44.0], [100.0, Vector3(27.0, 1.7, -7.5), Vector3(21.0, 0.8, 0.0), 44.0]]


func update(_f: Node, _t: float) -> void:
	pass
