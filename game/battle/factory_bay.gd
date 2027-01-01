extends RefCounted
const ModelLibrary = preload("res://scripts/model_library.gd")
## Xưởng xe, hỗ trợ và tàu. Mô hình trên bàn lắp chỉ đọc hàng đợi.
const R = preload("res://battle/rules.gd")
const Anim = preload("res://scripts/action_anim.gd")
const Production = preload("res://battle/production_anim.gd")
const Structures = preload("res://battle/structures.gd")
const Harbor = preload("res://battle/harbor.gd")
const SLIP := Harbor.SLIP
const DEPLOY := Harbor.DEPLOY_SECONDS
const FOLD := 1.5
const HANDOFF := DEPLOY+.45
var root: Node3D
var library: ModelLibrary
var anim: Anim
var parts := {}
var rest := {}
var flashes: Array[Node3D] = []
var sparks: Array[GPUParticles3D] = []
var preview: Node3D
var product := -1
var product_lod := -1
var meshes := {}
var hologram: ShaderMaterial
var level: int
var paint: StandardMaterial3D
var cutaway := {}
var next_shore_check := -1.
var shore_bounds := Rect2()

static func dock_up(shore: Vector3,forward: Vector3) -> Vector3:
	return Harbor.center(shore,forward)

static func dock_pose(shore: Vector3,forward: Vector3) -> Transform3D:
	var normal := dock_up(shore,forward)
	return Transform3D(R.Sphere.frame(normal,forward),normal*R.Sphere.R)

static func handoff(kind: int) -> float:
	return DEPLOY if kind==R.DOCK else HANDOFF

func _init(parent: Node3D,kind: int,team: int,lod: int,assets: ModelLibrary=ModelLibrary.new()) -> void:
	level = lod
	var slug: String = R.BAY_MODELS[kind]
	library = assets
	root = library.robot(slug,lod).instantiate()
	anim = Anim.new(Anim.prepare(root))
	if anim.player.has_animation("move_loop"):
		anim.player.get_animation("move_loop").loop_mode = Animation.LOOP_NONE
	parent.add_child(root)
	for part: Node3D in root.find_children("*","Node3D",true,false):
		var tag := String(part.name)
		parts[tag] = part
		if tag.begins_with("WeldArc") or tag.begins_with("RadarWave"):
			part.visible = false
			flashes.append(part)
		elif tag.begins_with("WeldSparkPoint") and lod<2:
			var fx := Production.emitter(part,Color("a9ffff"),.09 if kind==R.DOCK else .022)
			fx.amount = 12
			fx.visible = false
			sparks.append(fx)
		if tag.begins_with("WeldArm") or tag.begins_with("Door") or "Hoist" in tag or "Crane" in tag:
			rest[part] = part.transform
		if team==1 and part is MeshInstance3D:
			_tint(part)
	if kind==R.DOCK:
		root.position.y -= parent.to_local(parts.WaterlineMark.global_position).y

func _tint(part: MeshInstance3D) -> void:
	for i in part.mesh.get_surface_count():
		var mat := part.mesh.surface_get_material(i)
		if mat and mat.resource_name=="BS_Team":
			if not paint:
				paint = mat.duplicate()
				paint.albedo_color = Color(R.COLORS[1])
			part.set_surface_override_material(i,paint)

# Không thay vật liệu dùng chung của GLB hoặc mô hình tàu đang đóng.
func _dock_materials(inverse: Transform3D) -> void:
	for part in parts.values():
		if not part is MeshInstance3D or not part.mesh:
			continue
		for i in part.mesh.get_surface_count():
			var source := part.get_active_material(i) as StandardMaterial3D
			if not source:
				continue
			if not cutaway.has(source):
				var mat := ShaderMaterial.new()
				mat.shader = preload("res://battle/dock_cutaway.gdshader")
				mat.set_shader_parameter("paint",source.albedo_color)
				mat.set_shader_parameter("glow",source.emission*source.emission_energy_multiplier if source.emission_enabled else Color.BLACK)
				mat.set_shader_parameter("rough",source.roughness)
				mat.set_shader_parameter("metal",source.metallic)
				mat.set_shader_parameter("world_to_dock",Projection(inverse))
				mat.set_shader_parameter("slip",Vector4(-Harbor.LEFT,-Harbor.REAR,Harbor.RIGHT,Harbor.FRONT))
				cutaway[source] = mat
			part.set_surface_override_material(i,cutaway[source])

func _shore_view(sim,b) -> void:
	if sim.time<next_shore_check:
		return
	next_shore_check = sim.time+.5
	var inverse := dock_pose(b.up,b.forward).affine_inverse()
	var shore := Rect2()
	for base in sim.sides:
		for id in base.buildings+[base.commander]:
			var wall = sim.bodies.get(id)
			if not wall or wall.kind==R.DOCK or (wall.team!=0 and wall.hidden):
				continue
			if b.up.distance_squared_to(wall.up)*R.Sphere.R*R.Sphere.R>100.*100.:
				continue
			var point: Vector3 = inverse*wall.center()
			var bounds := Rect2(Vector2(point.x,point.z),Vector2.ZERO).grow(wall.radius+8.)
			shore = shore.merge(bounds) if shore.has_area() else bounds
	if shore==shore_bounds:
		return
	shore_bounds = shore
	if cutaway.is_empty():
		_dock_materials(inverse)
	for mat in cutaway.values():
		mat.set_shader_parameter("shore",Vector4(shore.position.x,shore.position.y,shore.end.x,shore.end.y))

func quiet() -> void:
	for fx in sparks:
		fx.emitting = false
		fx.visible = false
	for part in flashes:
		part.visible = false
	_clear()

func _clear() -> void:
	if preview:
		preview.visible = false
		preview.queue_free()
		preview = null
		meshes.clear()
		hologram = null
		product = -1

static func fleet_detail(kind: int,distance: float,crowded: bool) -> int:
	# Dùng cùng mức chi tiết trước và sau khi rời ụ để không mất vạch trên boong.
	var far := 230. if kind in Harbor.LARGE else 150.
	return 2 if distance>far or crowded else (1 if distance>60. else 0)

func _assemble(kind: int,team: int,art: Structures) -> void:
	product = kind
	var drone := kind==R.DRONE
	var sea := kind in R.NAVAL_LINE
	var anchor: Node3D = parts.DronePadCenter if drone else parts.BuildAnchor
	preview = Node3D.new()
	preview.name = "AssemblyStage"
	anchor.add_child(preview)
	preview.process_mode = Node.PROCESS_MODE_DISABLED
	var unit: Node3D
	if drone:
		# Dùng cùng hình học với drone thật (không có GLB riêng).
		unit = art.fabber(preview,team)
	else:
		var slug: String = R.spec(kind).id
		unit = library.robot(slug,product_lod).instantiate()
		Anim.prepare(unit)
		preview.add_child(unit)
		for part: Node3D in unit.find_children("*","Node3D",true,false):
			var tag := String(part.name)
			if "Flash" in tag or "Plume" in tag or "Wake" in tag or tag in Production.STAGED or tag=="WeldArc":
				part.visible = false
	var box := AABB()
	var inverse := preview.global_transform.affine_inverse()
	for mesh: MeshInstance3D in unit.find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree() or not mesh.mesh:
			continue
		var bounds: AABB = (inverse*mesh.global_transform)*mesh.get_aabb()
		box = bounds if meshes.is_empty() else box.merge(bounds)
		meshes[mesh] = mesh.material_override
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if team==1 and not drone:
			_tint(mesh)
	var fit := 1.
	if sea:
		var water := unit.find_child("WaterlineMark",true,false) as Node3D
		if water:
			unit.position.y -= preview.to_local(water.global_position).y
	else:
		# Chiều rộng cửa 2,64 m. Không sửa tỉ lệ của đơn vị mô phỏng.
		if not drone:
			fit = minf(1.,minf(2.54/maxf(.01,box.size.x),1.78/maxf(.01,box.size.y)))
		unit.scale *= fit
		unit.position -= Vector3(box.get_center().x,box.position.y,box.get_center().z)*fit
	hologram = ShaderMaterial.new()
	hologram.shader = preload("res://battle/assembly.gdshader")
	var up := preview.global_basis.y.normalized()
	hologram.set_shader_parameter("up",up)
	hologram.set_shader_parameter("floor_level",preview.global_position.dot(up)+unit.position.y+box.position.y*fit)
	hologram.set_shader_parameter("height",maxf(.01,box.size.y*fit))
	for mesh in meshes:
		mesh.material_override = hologram

func _depart(unit,age: float) -> void:
	if hologram:
		for mesh in meshes:
			mesh.material_override = meshes[mesh]
		hologram = null
	var drone: bool = unit.kind==R.DRONE
	var exit: Vector3 = parts.DroneTakeoffExit.global_position if drone else parts.DeployExit.global_position
	var start: Vector3 = preview.get_parent().global_position
	var ramp: Vector3 = start.lerp(exit,.5) if drone else parts.SpawnPoint.global_position
	var t := smoothstep(.22,DEPLOY,age)
	if age<=DEPLOY:
		preview.global_position = start.lerp(ramp,t*2.) if t<.5 else ramp.lerp(exit,t*2.-1.)
		if unit.kind in R.NAVAL_LINE:
			# Tàu bám tiếp tuyến mặt biển suốt đoạn ra ụ, kể cả lúc đổi mô hình.
			var up := preview.global_position.normalized()
			preview.global_transform = Transform3D(R.Sphere.frame(up,exit-start),up*R.Sphere.R)
	else:
		var to: Vector3 = unit.up*(R.Sphere.R+unit.altitude+(5.2 if drone else 0.))
		preview.global_position = exit.lerp(to,smoothstep(DEPLOY,HANDOFF,age))

func sync(sim,b,speed: float,art: Structures,distance: float,crowded: bool) -> void:
	if b.kind==R.DOCK:
		_shore_view(sim,b)
	var age: float = sim.time-b.rollout_start
	var online: bool = b.complete() and not b.demolishing
	var launching: bool = online and age<DEPLOY+FOLD
	var working: bool = online and not launching and speed>0. and b.work_active and b.producing_unit()
	var key := "idle_loop"
	var at: float = sim.time
	if launching:
		key = "deploy" if age<DEPLOY else "fold"
		at = age if age<DEPLOY else age-DEPLOY
	elif working:
		key = "produce_loop"
	if key!=anim.clip:
		for part: Node3D in rest:
			part.transform = rest[part]
	anim.sample(key,at)
	for part in flashes:
		part.visible = working
	for fx in sparks:
		fx.speed_scale = speed
		fx.visible = working
		fx.emitting = working
	var unit = sim.bodies.get(b.rollout_unit) if launching and age<handoff(b.kind) else null
	var kind := -1
	if unit:
		kind = unit.kind
	elif online and not launching and not b.jobs.is_empty():
		kind = b.jobs[0]
	var detail := fleet_detail(kind,distance,crowded) if b.kind==R.DOCK else level
	if kind!=product or detail!=product_lod or (preview and not unit and not hologram):
		_clear()
	if kind<0:
		return
	if not preview:
		product_lod = detail
		_assemble(kind,b.team,art)
	if unit:
		_depart(unit,age)
	else:
		hologram.set_shader_parameter("progress",b.progress)
