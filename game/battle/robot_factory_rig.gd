extends RefCounted
const ModelLibrary = preload("res://scripts/model_library.gd")
## 3D rig and GLB marker reader for Nhà Máy Sản Xuất Robot (robot_factory).
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")
const PATHS := [
	"res://assets/robots/robot_factory/robot_factory_lod0.glb",
	"res://assets/robots/robot_factory/robot_factory_lod1.glb",
	"res://assets/robots/robot_factory/robot_factory_lod2.glb"
]
const DEPLOY_SECONDS := 1.5
const FOLD_SECONDS := 1.5
# Khung thân công trình ~8.3 m × 7.4 m, không chặn vùng cầu đổ bộ phía trước (+Z > 2.35 m).
const HULL_HALF_X := 4.15
const HULL_MIN_Z := -3.7
const HULL_MAX_Z := 2.35

static var _markers_ready := false
static var _spawn_local := Vector3(0., 0.18, 2.05)
static var _exit_local := Vector3(0., 0.05, 4.45)

var root: Node3D
const Production = preload("res://battle/production_anim.gd")
var production: Production
var spawn_node: Node3D
var exit_node: Node3D

static func scene(lod := 0) -> PackedScene:
	return load(PATHS[clampi(lod,0,PATHS.size()-1)])

static func _load_markers() -> void:
	if _markers_ready:
		return
	_markers_ready = true
	var packed := scene(0)
	if not packed:
		return
	var probe := packed.instantiate() as Node3D
	if not probe:
		return
	preload("res://scripts/action_anim.gd").prepare(probe)
	var sp := probe.find_child("SpawnPoint", true, false) as Node3D
	var ex := probe.find_child("DeployExit", true, false) as Node3D
	if sp:
		_spawn_local = _to_root(probe, sp)
	if ex:
		_exit_local = _to_root(probe, ex)
	probe.free()

static func _to_root(root_node: Node3D, node: Node3D) -> Vector3:
	var xform := node.transform
	var p := node.get_parent()
	while p and p != root_node:
		if p is Node3D:
			xform = (p as Node3D).transform * xform
		p = p.get_parent()
	return xform.origin

static func spawn_local() -> Vector3:
	_load_markers()
	return _spawn_local

static func exit_local() -> Vector3:
	_load_markers()
	return _exit_local

static func to_planet(up: Vector3, forward: Vector3, local_pos: Vector3) -> Vector3:
	var frame := S.frame(up, forward)
	return S.point_on_sphere(up, frame.x * local_pos.x + frame.z * local_pos.z)

static func spawn_world(up: Vector3, forward: Vector3) -> Vector3:
	return to_planet(up, forward, spawn_local())

static func exit_world(up: Vector3, forward: Vector3) -> Vector3:
	return to_planet(up, forward, exit_local())

# Giữ trục cầu của GLB. Chỉ bàn giao di chuyển khi cả đuôi đã ra ngoài vùng đẩy.
static func apron_world(up: Vector3, forward: Vector3, radius: float) -> Vector3:
	var p := exit_local()
	p.z = maxf(p.z, R.RADIUS[R.BARRACKS]+radius+.85)
	return to_planet(up,forward,p)

# Kiểm tra điểm có đè vào khối thân nhà máy (~8.3 × 7.4 m) hay không; chừa trống cầu đổ bộ phía trước.
static func hull_blocked(factory_up: Vector3, factory_forward: Vector3, point_up: Vector3, unit_radius: float) -> bool:
	var delta := (point_up - factory_up) * S.R
	var frame := S.frame(factory_up, factory_forward)
	var lx := delta.dot(frame.x)
	var lz := delta.dot(frame.z)
	var cx := clampf(lx, -HULL_HALF_X, HULL_HALF_X)
	var cz := clampf(lz, HULL_MIN_Z, HULL_MAX_Z)
	var dx := lx - cx
	var dz := lz - cz
	return dx * dx + dz * dz < unit_radius * unit_radius

func _init(parent: Node3D, team: int, lod := 0,assets: ModelLibrary=ModelLibrary.new()) -> void:
	_load_markers()
	var packed := assets.scene(PATHS[clampi(lod,0,PATHS.size()-1)])
	root = packed.instantiate() as Node3D
	production = Production.new(root)
	production.attach_welder(root)
	parent.add_child(root)
	spawn_node = root.find_child("SpawnPoint", true, false) as Node3D
	exit_node = root.find_child("DeployExit", true, false) as Node3D
	if team == 1:
		var paint: StandardMaterial3D
		for part: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
			if not part.mesh:
				continue
			for i in part.mesh.get_surface_count():
				var mat := part.get_active_material(i)
				if mat is StandardMaterial3D and (mat.resource_name == "BS_Team" or mat.resource_name.begins_with("Team")):
					if not paint:
						paint = mat.duplicate() as StandardMaterial3D
						paint.albedo_color = Color(R.COLORS[1])
					part.set_surface_override_material(i, paint)

func spawn_global() -> Vector3:
	return spawn_node.global_position if is_instance_valid(spawn_node) else root.global_position

func exit_global() -> Vector3:
	return exit_node.global_position if is_instance_valid(exit_node) else root.global_position

func sync(b, now: float, speed: float) -> void:
	production.sync(b,now,true,0.,speed)
