extends StaticBody3D
## Ett papper/dokument som går att läsa.

@export var title := "Anteckning"
@export_multiline var text := ""


func get_prompt() -> String:
	return "[E] Läs"


func interact(_player: Node) -> void:
	var hud := get_tree().get_first_node_in_group("hud")
	if hud:
		hud.show_note(title, text)
