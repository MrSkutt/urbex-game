extends SceneTree
func _init() -> void:
	var out := {}
	for d in DirAccess.get_directories_at("res://assets/models"):
		var s = load("res://assets/models/%s/%s.gltf" % [d, d]).instantiate()
		root.add_child(s)
		var box := AABB(); var first := true; var n := 0
		for mi in s.find_children("*", "MeshInstance3D", true, false):
			var b: AABB = mi.global_transform * mi.get_aabb()
			box = b if first else box.merge(b); first = false; n += 1
		out[d] = [box.position.x, box.position.y, box.position.z, box.size.x, box.size.y, box.size.z, n]
		print("%-30s pos %s size %s meshes %d" % [d, box.position.snapped(Vector3.ONE*0.01), box.size.snapped(Vector3.ONE*0.01), n])
		s.free()
	var f = FileAccess.open("res://tools/model_sizes.json", FileAccess.WRITE); f.store_string(JSON.stringify(out)); f.close()
	quit()
