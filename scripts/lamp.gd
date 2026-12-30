extends Node3D
## Taklampa som får ström från generatorn. Ligger i gruppen "powered".

@export var flicker := false  ## Trasigt lysrör som blinkar.
@export var energy := 1.6

var _on := false
var _material: StandardMaterial3D
var _flicker_timer := 0.0

@onready var light: OmniLight3D = $Light
@onready var tube: MeshInstance3D = $Tube


func _ready() -> void:
	# Egen kopia av materialet så att varje lampa kan tändas/blinka för sig.
	_material = tube.get_active_material(0).duplicate()
	tube.material_override = _material
	_apply(false)


func set_powered(on: bool) -> void:
	_on = on
	_apply(on)


func _process(delta: float) -> void:
	if not (_on and flicker):
		return
	_flicker_timer -= delta
	if _flicker_timer <= 0.0:
		var lit := randf() > 0.35
		_apply(lit)
		_flicker_timer = randf_range(0.03, 0.25) if lit else randf_range(0.03, 0.6)


func _apply(lit: bool) -> void:
	light.visible = lit
	light.light_energy = energy
	_material.emission_enabled = lit
