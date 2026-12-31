@tool
extends StaticBody3D
## Spiraltrappa i stål. Origo ligger i centrum på övre planets golvnivå och trappan går nedåt.
## Man kliver på från lokala +X. Steg, räcke och kollision byggs automatiskt från värdena nedan.

@export var height := 4.0: set = _set_height  ## Höjdskillnad mellan planen.
@export var radius := 1.5: set = _set_radius
@export var inner_radius := 0.15: set = _set_inner_radius
@export var steps := 20: set = _set_steps
@export var total_degrees := 540.0: set = _set_total_degrees  ## Hur långt trappan vrider sig.
@export var landing_degrees := 60.0: set = _set_landing_degrees  ## Vilplanets bredd överst.
@export var clockwise := false: set = _set_clockwise
@export var top_guard := true: set = _set_top_guard  ## Durkplåt och räcke runt hålet på övre plan.
@export var collar_radius := 2.25: set = _set_collar_radius
@export var rail_height := 1.0
@export var step_material: Material: set = _set_step_material
@export var rail_material: Material: set = _set_rail_material

var _generated: Array[Node] = []


func _ready() -> void:
	_rebuild()


func _set_height(v: float) -> void:
	height = v; _rebuild()

func _set_radius(v: float) -> void:
	radius = v; _rebuild()

func _set_inner_radius(v: float) -> void:
	inner_radius = v; _rebuild()

func _set_steps(v: int) -> void:
	steps = max(v, 1); _rebuild()

func _set_total_degrees(v: float) -> void:
	total_degrees = v; _rebuild()

func _set_landing_degrees(v: float) -> void:
	landing_degrees = v; _rebuild()

func _set_clockwise(v: bool) -> void:
	clockwise = v; _rebuild()

func _set_top_guard(v: bool) -> void:
	top_guard = v; _rebuild()

func _set_collar_radius(v: float) -> void:
	collar_radius = v; _rebuild()

func _set_step_material(v: Material) -> void:
	step_material = v; _rebuild()

func _set_rail_material(v: Material) -> void:
	rail_material = v; _rebuild()


## Punkt på trappan: radie, vinkel (radianer) och höjd.
func _p(r: float, a: float, y: float) -> Vector3:
	if clockwise:
		a = -a
	return Vector3(r * cos(a), y, r * sin(a))


func _rebuild() -> void:
	if not is_node_ready():
		return
	for n in _generated:
		n.queue_free()
	_generated.clear()

	var rise := height / steps
	var half_landing := deg_to_rad(landing_degrees) / 2.0
	var step_angle := deg_to_rad(total_degrees) / steps
	var steps_st := SurfaceTool.new()
	steps_st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rail_st := SurfaceTool.new()
	rail_st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var faces := PackedVector3Array()

	# Vilplan överst.
	var landing_parts := 4
	for i in landing_parts:
		var a0 := -half_landing + i * (2.0 * half_landing / landing_parts)
		var a1 := a0 + 2.0 * half_landing / landing_parts
		_plate(steps_st, a0, a1, inner_radius, radius, 0.0, 0.05)
		_face_quad(faces, _p(inner_radius, a0, 0), _p(radius, a0, 0), _p(radius, a1, 0), _p(inner_radius, a1, 0))
	# Räcke längs vilplanets bakkant.
	_beam(rail_st, _p(radius, -half_landing, rail_height), _p(inner_radius, -half_landing, rail_height), 0.05)
	_beam(rail_st, _p(radius, -half_landing, 0), _p(radius, -half_landing, rail_height), 0.035)
	_face_quad(faces, _p(inner_radius, -half_landing, 0), _p(radius, -half_landing, 0),
			_p(radius, -half_landing, rail_height), _p(inner_radius, -half_landing, rail_height))

	# Trappsteg, ytterräcke och kollision (en mjuk spiralramp).
	var sub := 4
	for i in steps:
		var a0 := half_landing + i * step_angle
		var a1 := a0 + step_angle
		var y_top := -(i + 0.5) * rise
		_plate(steps_st, a0, a1 + step_angle * 0.08, inner_radius, radius, y_top, 0.05)
		var y0 := -i * rise
		var y1 := -(i + 1) * rise
		_beam(rail_st, _p(radius, a0, y0 + rail_height), _p(radius, a1, y1 + rail_height), 0.05)
		_beam(rail_st, _p(radius, a0, y0 + rail_height * 0.5), _p(radius, a1, y1 + rail_height * 0.5), 0.025)
		var am := (a0 + a1) / 2.0
		_beam(rail_st, _p(radius, am, y_top), _p(radius, am, y_top + rail_height + rise * 0.5), 0.035)
		for s in sub:
			var b0 := a0 + step_angle * s / sub
			var b1 := a0 + step_angle * (s + 1) / sub
			var h0 := y0 - rise * s / sub
			var h1 := y0 - rise * (s + 1) / sub
			_face_quad(faces, _p(inner_radius, b0, h0), _p(radius, b0, h0), _p(radius, b1, h1), _p(inner_radius, b1, h1))
			_face_quad(faces, _p(radius, b0, h0), _p(radius, b1, h1),
					_p(radius, b1, h1 + rail_height + 0.3), _p(radius, b0, h0 + rail_height + 0.3))

	# Durkplåt och räcke runt hålet i övre planets golv.
	if top_guard:
		var parts := 32
		for i in parts:
			var a0 := TAU * i / parts
			var a1 := TAU * (i + 1) / parts
			_plate(steps_st, a0, a1, radius, collar_radius, 0.012, 0.012)
			_face_quad(faces, _p(radius, a0, 0.012), _p(collar_radius, a0, 0.012),
					_p(collar_radius, a1, 0.012), _p(radius, a1, 0.012))
		var guard_start := half_landing
		var guard_end := TAU - half_landing
		var guard_parts := 20
		for i in guard_parts:
			var a0 := guard_start + (guard_end - guard_start) * i / guard_parts
			var a1 := guard_start + (guard_end - guard_start) * (i + 1) / guard_parts
			_beam(rail_st, _p(radius, a0, rail_height), _p(radius, a1, rail_height), 0.05)
			_beam(rail_st, _p(radius, a0, rail_height * 0.5), _p(radius, a1, rail_height * 0.5), 0.025)
			_beam(rail_st, _p(radius, a0, 0), _p(radius, a0, rail_height), 0.035)
			_face_quad(faces, _p(radius, a0, 0), _p(radius, a1, 0),
					_p(radius, a1, rail_height + 0.3), _p(radius, a0, rail_height + 0.3))
		_beam(rail_st, _p(radius, guard_end, 0), _p(radius, guard_end, rail_height), 0.035)

	steps_st.generate_normals()
	rail_st.generate_normals()
	_add_mesh(steps_st.commit(), step_material)
	_add_mesh(rail_st.commit(), rail_material)

	# Mittpelare.
	var column := MeshInstance3D.new()
	var column_mesh := CylinderMesh.new()
	column_mesh.top_radius = inner_radius
	column_mesh.bottom_radius = inner_radius
	column_mesh.height = height + rail_height
	column_mesh.radial_segments = 16
	column.mesh = column_mesh
	column.material_override = rail_material
	column.position.y = (rail_height - height) / 2.0
	_add(column)
	var column_shape := CylinderShape3D.new()
	column_shape.radius = inner_radius
	column_shape.height = height + rail_height
	var column_col := CollisionShape3D.new()
	column_col.shape = column_shape
	column_col.position.y = column.position.y
	_add(column_col)

	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(faces)
	var col := CollisionShape3D.new()
	col.shape = shape
	_add(col)


func _add(n: Node) -> void:
	add_child(n, false, Node.INTERNAL_MODE_FRONT)
	_generated.append(n)


func _add_mesh(mesh: Mesh, mat: Material) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	if mat is BaseMaterial3D:
		mat = mat.duplicate()
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = mat
	_add(mi)


func _face_quad(faces: PackedVector3Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	faces.append_array([a, b, c, a, c, d])


func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	for v in [a, b, c, a, c, d]:
		st.add_vertex(v)


## Plåt mellan två vinklar och två radier, med ovansidan på höjden y.
func _plate(st: SurfaceTool, a0: float, a1: float, r0: float, r1: float, y: float, thickness: float) -> void:
	var t: Array[Vector3] = [_p(r0, a0, y), _p(r1, a0, y), _p(r1, a1, y), _p(r0, a1, y)]
	var b: Array[Vector3] = []
	for v in t:
		b.append(v - Vector3(0, thickness, 0))
	_quad(st, t[3], t[2], t[1], t[0])
	_quad(st, b[0], b[1], b[2], b[3])
	for i in 4:
		var j := (i + 1) % 4
		_quad(st, t[i], t[j], b[j], b[i])


## Fyrkantig stång mellan två punkter.
func _beam(st: SurfaceTool, from: Vector3, to: Vector3, size: float) -> void:
	var dir := (to - from).normalized()
	var ref := Vector3.UP if absf(dir.y) < 0.9 else Vector3.RIGHT
	var side := dir.cross(ref).normalized() * size / 2.0
	var up := side.cross(dir).normalized() * size / 2.0
	var offs: Array[Vector3] = [side + up, -side + up, -side - up, side - up]
	for i in 4:
		var j := (i + 1) % 4
		_quad(st, from + offs[i], from + offs[j], to + offs[j], to + offs[i])
