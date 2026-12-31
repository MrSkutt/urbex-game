@tool
extends StaticBody3D
## Rak trappa. Origo ligger vid översta trappstegets kant och trappan går nedåt längs lokala +X.
## Kollisionen är en slät ramp så att spelaren glider mjukt över stegen.

@export var steps := 10: set = _set_steps
@export var rise := 0.2: set = _set_rise  ## Steghöjd.
@export var tread := 0.3: set = _set_tread  ## Stegdjup.
@export var width := 1.35: set = _set_width
@export var material: Material: set = _set_material

var _generated: Array[Node] = []


func _ready() -> void:
	_rebuild()


func _set_steps(v: int) -> void:
	steps = max(v, 1); _rebuild()

func _set_rise(v: float) -> void:
	rise = v; _rebuild()

func _set_tread(v: float) -> void:
	tread = v; _rebuild()

func _set_width(v: float) -> void:
	width = v; _rebuild()

func _set_material(v: Material) -> void:
	material = v; _rebuild()


func _rebuild() -> void:
	if not is_node_ready():
		return
	for n in _generated:
		n.queue_free()
	_generated.clear()

	var run := steps * tread
	var drop := steps * rise
	var angle := atan2(drop, run)
	var length := sqrt(run * run + drop * drop)

	# Synliga trappsteg.
	var step_mesh := BoxMesh.new()
	step_mesh.size = Vector3(tread, rise * 2.0, width)
	for i in steps:
		var mi := MeshInstance3D.new()
		mi.mesh = step_mesh
		mi.material_override = material
		mi.position = Vector3((i + 0.5) * tread, -(i + 0.5) * rise - rise, 0)
		_add(mi)

	# Bärande platta under stegen.
	var slab := MeshInstance3D.new()
	var slab_mesh := BoxMesh.new()
	slab_mesh.size = Vector3(length, 0.2, width)
	slab.mesh = slab_mesh
	slab.material_override = material
	slab.rotation.z = -angle
	slab.position = Vector3(run / 2.0, -drop / 2.0, 0) - Vector3(sin(angle), cos(angle), 0) * (rise + 0.12)
	_add(slab)

	# Kollision: en ramp från översta till nedersta kanten.
	var shape := BoxShape3D.new()
	shape.size = Vector3(length, 0.2, width)
	var col := CollisionShape3D.new()
	col.shape = shape
	col.rotation.z = -angle
	col.position = Vector3(run / 2.0, -drop / 2.0, 0) - Vector3(sin(angle), cos(angle), 0) * 0.1
	_add(col)


func _add(n: Node) -> void:
	add_child(n, false, Node.INTERNAL_MODE_FRONT)
	_generated.append(n)
