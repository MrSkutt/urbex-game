extends CharacterBody3D
## Förstapersonsspelare: gå, springa, hoppa, ficklampa och interaktion.

@export var walk_speed := 2.8
@export var sprint_speed := 4.8
@export var jump_velocity := 3.6
@export var mouse_sensitivity := 0.0022
@export var step_length := 1.7  ## Meter mellan varje fotsteg.
@export var footstep_sounds: Array[AudioStream] = []
@export var flashlight_lag := 14.0  ## Högre = ficklampan följer blicken snabbare.
## Ficklampans läge relativt kameran (hålls i höger hand). Får inte vara noll:
## en spotlight exakt i kamerans position renderas fel i Forward+.
@export var flashlight_offset := Vector3(0.22, -0.2, 0.05)

var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var _step_distance := 0.0
var _bob_time := 0.0
var _target: Node = null  ## Det interagerbara objekt vi tittar på just nu.
var _hud: Node = null

@onready var head: Node3D = $Head
@onready var camera: Camera3D = $Head/Camera
@onready var interact_ray: RayCast3D = $Head/Camera/Interact
@onready var flashlight: SpotLight3D = $Head/Flashlight
@onready var footsteps: AudioStreamPlayer = $Footsteps
@onready var click: AudioStreamPlayer = $Click


func _ready() -> void:
	interact_ray.add_exception(self)
	flashlight.global_transform = _flashlight_target()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	_hud = get_tree().get_first_node_in_group("hud")


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * mouse_sensitivity)
		head.rotate_x(-event.relative.y * mouse_sensitivity)
		head.rotation.x = clampf(head.rotation.x, deg_to_rad(-85), deg_to_rad(85))
	elif event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event.is_action_pressed("pause"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event.is_action_pressed("fullscreen"):
		var window := get_window()
		window.mode = (Window.MODE_WINDOWED if window.mode == Window.MODE_FULLSCREEN
				else Window.MODE_FULLSCREEN)
	elif event.is_action_pressed("flashlight"):
		flashlight.visible = not flashlight.visible
		click.play()
	elif event.is_action_pressed("interact"):
		if _hud and _hud.is_reading():
			_hud.hide_note()
		elif _target:
			_target.interact(self)


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= _gravity * delta
	elif Input.is_action_just_pressed("jump"):
		velocity.y = jump_velocity

	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := (transform.basis * Vector3(input.x, 0, input.y)).normalized()
	var speed := sprint_speed if Input.is_action_pressed("sprint") else walk_speed
	var accel := 10.0 if is_on_floor() else 2.0
	velocity.x = lerpf(velocity.x, direction.x * speed, accel * delta)
	velocity.z = lerpf(velocity.z, direction.z * speed, accel * delta)
	move_and_slide()

	_update_footsteps(delta)


func _process(delta: float) -> void:
	# Ficklampan släpar lite efter blicken, vilket ger en mer handhållen känsla.
	var t := clampf(flashlight_lag * delta, 0.0, 1.0)
	flashlight.global_transform = flashlight.global_transform.interpolate_with(
			_flashlight_target(), t).orthonormalized()
	_update_interaction()


func _flashlight_target() -> Transform3D:
	return camera.global_transform * Transform3D(Basis.IDENTITY, flashlight_offset)


func _update_footsteps(delta: float) -> void:
	var horizontal_speed := Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and horizontal_speed > 0.5:
		_step_distance += horizontal_speed * delta
		_bob_time += horizontal_speed * delta
		if _step_distance >= step_length:
			_step_distance = 0.0
			_play_footstep()
	else:
		_step_distance = step_length * 0.5
	# Lätt gungning i kameran när man går.
	var bob := sin(_bob_time * TAU / (step_length * 2.0) * 2.0) * 0.025
	camera.position.y = lerpf(camera.position.y, bob if horizontal_speed > 0.5 else 0.0, 10.0 * delta)


func _play_footstep() -> void:
	if footstep_sounds.is_empty():
		return
	footsteps.stream = footstep_sounds.pick_random()
	footsteps.pitch_scale = randf_range(0.9, 1.1)
	footsteps.play()


func _update_interaction() -> void:
	var found: Node = null
	if interact_ray.is_colliding():
		var node := interact_ray.get_collider() as Node
		while node and not node.has_method("interact"):
			node = node.get_parent()
		found = node
	_target = found
	if _hud:
		_hud.set_prompt(_target.get_prompt() if _target and _target.has_method("get_prompt") else "")
