extends AnimatableBody3D
## En dörr som svänger kring sin egen origo (gångjärnet). Titta på den och tryck E.
## Skriptet måste sitta på själva kroppen: flyttas den via en förälder följer kollisionen inte med.

@export var open_angle := 100.0  ## Grader. Negativt värde = öppnas åt andra hållet.
@export var duration := 2.4
@export var open_sound: AudioStream

var is_open := false
var _closed_rotation := 0.0
var _tween: Tween

@onready var audio: AudioStreamPlayer3D = $Audio


func _ready() -> void:
	_closed_rotation = rotation.y


func get_prompt() -> String:
	return "[E] Stäng dörren" if is_open else "[E] Öppna dörren"


func interact(_player: Node) -> void:
	is_open = not is_open
	var target := _closed_rotation + (deg_to_rad(open_angle) if is_open else 0.0)
	if _tween:
		_tween.kill()
	_tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	_tween.tween_property(self, "rotation:y", target, duration)
	if open_sound:
		audio.stream = open_sound
		audio.pitch_scale = randf_range(0.9, 1.05)
		audio.play()
