extends SceneTree
var p: CharacterBody3D
func walk(target: Vector3, label := "", timeout := 900) -> bool:
	Input.action_press("move_forward")
	for i in timeout:
		var d := target - p.global_position
		d.y = 0
		if d.length() < 0.25:
			Input.action_release("move_forward")
			return true
		p.rotation.y = atan2(-d.x, -d.z)
		await physics_frame
	Input.action_release("move_forward")
	print("  FASTNADE på väg mot ", target, " ", label, " står på ", p.global_position.snapped(Vector3.ONE * 0.01))
	return false
func route(name: String, pts: Array) -> void:
	var ok := true
	for t in pts:
		if not await walk(t, name):
			ok = false; break
	print("%s: %s  slutpos %s" % [name, "OK" if ok else "MISSLYCKADES", p.global_position.snapped(Vector3.ONE * 0.01)])
func _init() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	for i in 60: await physics_frame
	p = main.get_node("Player")
	for d in main.get_node("Level/Upper/Doors").get_children() + main.get_node("Level/Lower/Doors").get_children():
		d.interact(p)
	for i in 200: await physics_frame
	await route("In i förläggningen", [Vector3(0, 0, -7), Vector3(-3, 0, -7)])
	await route("Tillbaka och in i förrådet", [Vector3(0, 0, -7), Vector3(0, 0, -11), Vector3(3, 0, -11)])
	await route("Rak trappa ner", [Vector3(0, 0, -11), Vector3(0, 0, -15.8), Vector3(1.75, 0, -15.8), Vector3(5.85, 0, -15.8), Vector3(5.85, 0, -17.3), Vector3(1.8, 0, -17.3), Vector3(0, 0, -17.3)])
	await route("Nedre rum", [Vector3(0, 0, -18.5), Vector3(-3, 0, -18.6), Vector3(0, 0, -18.5), Vector3(0, 0, -11.5), Vector3(3, 0, -11.5), Vector3(0, 0, -11.5), Vector3(0, 0, -20.5), Vector3(0, 0, -24)])
	# Spiraltrappa upp: från nedre korridoren in i trapprummet och runt
	var pts: Array = [Vector3(0, 0, -20.5), Vector3(0, 0, -13.9), Vector3(-2.6, 0, -14.3), Vector3(-4.4, 0, -14.4)]
	var c := Vector3(-3.75, 0, -12.5)
	var a := 570.0
	while a >= 0.0:
		pts.append(c + Vector3(cos(deg_to_rad(a)), 0, sin(deg_to_rad(a))) * 0.95)
		a -= 30.0
	pts.append_array([Vector3(-1.9, 0, -12.5), Vector3(0, 0, -12.5)])
	await route("Spiraltrappa upp", pts)
	pts.reverse()
	await route("Spiraltrappa ner", pts)
	await route("Rak trappa upp", [Vector3(0, 0, -17.3), Vector3(1.8, 0, -17.3), Vector3(5.85, 0, -17.3), Vector3(5.85, 0, -15.8), Vector3(1.75, 0, -15.8), Vector3(0, 0, -15.8)])
	main.get_node("Level/Upper/Props/Breaker").interact(p)
	for i in 120: await physics_frame
	var lamps = get_nodes_in_group("powered")
	print("lampor ", lamps.size(), " tända ", lamps.filter(func(l): return l.light.visible).size(), " brum ", main.get_node("Level/Audio/GeneratorHum").playing)
	quit()
