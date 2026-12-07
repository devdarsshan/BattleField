class_name Fx
extends RefCounted
## Timed effects shared by the Kargil sets (taken from Uri's set_line.gd and made a helper):
## shell bursts and muzzle flashes (a glow ball plus a light pulse), tracers and rockets (glowing streaks),
## drifting smoke. Make one Fx per set: add events in build(), call step(f, t) from the set's update().

var ev: Array = []


## A burst or flash at p, peaking at time t (s into the beat). e: light energy, size: glow ball radius, reach: light range.
func flash(f: Node, p: Vector3, t: float, e := 30.0, size := 1.6, col := Color(1.0, 0.8, 0.5), reach := 26.0, len := 0.2) -> void:
	var ol := OmniLight3D.new()
	ol.position = p
	ol.light_color = col
	ol.light_energy = 0.0
	ol.omni_range = reach
	ol.shadow_enabled = false
	f.world.add_child(ol)
	var m := MB.new()
	m.ico(Vector3.ZERO, 1.0, col, Vector3.ONE, 0.3)
	var mi: MeshInstance3D = f.mi(f.world, m.commit(), p)
	mi.material_override = f.flame_mat()
	mi.scale = Vector3.ZERO
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ev.append({"k": "flash", "l": ol, "m": mi, "t": t, "e": e, "s": size, "w": len})


## A run of flashes at p (a machine gun at a bunker slit): from t0 to t1, one every `gap` seconds.
func burst_fire(f: Node, p: Vector3, t0: float, t1: float, gap := 0.16, e := 8.0) -> void:
	var t := t0
	var i := 0
	while t < t1:
		flash(f, p, t, e, 0.35, Color(1.0, 0.85, 0.45), 10.0, 0.06)
		t += gap * (1.0 + 0.4 * sin(i * 2.3))
		i += 1


## A glowing streak (tracer or rocket) from a to b, starting at t, taking dur; repeat > 0 makes it come again.
func streak(f: Node, a: Vector3, b: Vector3, t: float, dur: float, col: Color, thick := 0.12, length := 6.0, repeat := 0.0) -> void:
	var m := MB.new()
	m.jit = 0.0
	m.box(Vector3(0, 0, -length * 0.5), Vector3(thick, thick, length), col)
	var mi: MeshInstance3D = f.mi(f.world, m.commit(), a)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	mat.emission_enabled = true
	mat.emission = col
	mat.emission_energy_multiplier = 6.0
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visible = false
	ev.append({"k": "streak", "m": mi, "a": a, "b": b, "t": t, "d": dur, "r": repeat})


## A smoke puff rising and spreading from p after time t (shell smoke, drifting battle smoke). life in seconds.
func smoke(f: Node, p: Vector3, t: float, size := 6.0, life := 8.0, col := Color(0.55, 0.55, 0.58), alpha := 0.5, drift := Vector3(1.5, 2.0, 0.0)) -> void:
	var mat: StandardMaterial3D = f.smoke_mat(alpha)
	var mi: MeshInstance3D = f.mi(f.world, Camp.puff(ev.size(), col), p)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visible = false
	ev.append({"k": "smoke", "m": mi, "mat": mat, "t": t, "s": size, "life": life, "p": p, "dr": drift, "a": alpha})


func step(_f: Node, t: float) -> void:
	for e in ev:
		match e["k"]:
			"flash":
				var w: float = e["w"]
				var k := exp(-pow((t - float(e["t"])) / w, 2.0))
				(e["l"] as OmniLight3D).light_energy = float(e["e"]) * k
				(e["m"] as MeshInstance3D).scale = Vector3.ONE * float(e["s"]) * k
			"streak":
				var mi: MeshInstance3D = e["m"]
				var tt := t - float(e["t"])
				if float(e["r"]) > 0.0 and tt > 0.0:
					tt = fposmod(tt, float(e["r"]))
				var u := tt / float(e["d"])
				mi.visible = u >= 0.0 and u <= 1.0
				if mi.visible:
					var a: Vector3 = e["a"]
					var b: Vector3 = e["b"]
					mi.position = a.lerp(b, u)
					mi.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.95 else Vector3.RIGHT)
			"smoke":
				var u2 := (t - float(e["t"])) / float(e["life"])
				var ms: MeshInstance3D = e["m"]
				ms.visible = u2 > 0.0 and u2 < 1.0
				if ms.visible:
					ms.scale = Vector3.ONE * float(e["s"]) * (0.35 + 0.9 * sqrt(u2))
					ms.position = (e["p"] as Vector3) + (e["dr"] as Vector3) * (t - float(e["t"]))
					(e["mat"] as StandardMaterial3D).albedo_color.a = float(e["a"]) * smoothstep(0.0, 0.08, u2) * (1.0 - u2)
