extends StaticBody3D
## Huvudbrytaren i generatorrummet. Startar generatorn och tänder alla lampor i gruppen "powered".

@export var switch_sound: AudioStream
@export var hum_path: NodePath  ## AudioStreamPlayer3D med generatorbrummet.
@export var lever_path: NodePath

var powered := false


func get_prompt() -> String:
	return "" if powered else "[E] Starta generatorn"


func interact(_player: Node) -> void:
	if powered:
		return
	powered = true
	var lever := get_node_or_null(lever_path) as Node3D
	if lever:
		create_tween().tween_property(lever, "rotation:x", deg_to_rad(-70), 0.25)
	if switch_sound:
		var audio: AudioStreamPlayer3D = $Audio
		audio.stream = switch_sound
		audio.play()
	var hum := get_node_or_null(hum_path) as AudioStreamPlayer3D
	if hum:
		hum.play()
	# Lamporna tänds med liten fördröjning, som när gamla lysrör värms upp.
	await get_tree().create_timer(1.2).timeout
	get_tree().call_group("powered", "set_powered", true)
	var hud := get_tree().get_first_node_in_group("hud")
	if hud:
		hud.show_hint("Strömmen är tillbaka.")
