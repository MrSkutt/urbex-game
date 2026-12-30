extends AudioStreamPlayer3D
## Spelar sitt ljud med slumpmässiga mellanrum, t.ex. vattendropp.

@export var min_interval := 1.5
@export var max_interval := 6.0


func _ready() -> void:
	_loop()


func _loop() -> void:
	while is_inside_tree():
		await get_tree().create_timer(randf_range(min_interval, max_interval)).timeout
		pitch_scale = randf_range(0.85, 1.2)
		play()
