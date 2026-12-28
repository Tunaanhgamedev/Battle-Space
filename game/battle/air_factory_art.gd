extends RefCounted
## Model, hoạt ảnh và tia hàn của Nhà máy máy bay. Mọi node là con của model công trình,
## hoạt ảnh chạy theo trạng thái mô phỏng (không dùng Timer), nên bị phá giữa chừng vẫn an toàn.
const Geo = preload("res://scripts/geometry.gd")
const Sim = preload("res://scripts/simulation.gd")
const R = preload("res://battle/rules.gd")
const PATH := "res://assets/robots/air_factory/air_factory_lod%d.glb"
const MODEL_SCALE := 1.0

var root: Node3D
const Production = preload("res://battle/production_anim.gd")
var production: Production

static func _path(lod: int) -> String:
	for level in [clampi(lod,0,2),1,0,2]:
		if ResourceLoader.exists(PATH % level):
			return PATH % level
	return ""

static func available() -> bool:
	return _path(1)!=""

func _init(parent: Node3D,b,lod: int) -> void:
	# Ẩn khối nhà dựng bằng code, giữ viền màu phe để phân biệt.
	for child in parent.get_children():
		child.visible = false
	root = Node3D.new()
	parent.add_child(root)
	var model: Node3D = load(_path(lod)).instantiate()
	model.scale = Vector3.ONE*MODEL_SCALE
	production = Production.new(model)
	root.add_child(model) # mặt trước glTF +Z = hướng đường băng (forward của công trình)
	Geo.ring(root,Geo.paint(Color(R.COLORS[b.team]),true),Vector3.UP*.1,b.radius+.15,.09)
	_read_exit(model,b)
	production.attach_welder(model)

# Vị trí TakeoffExit trên hành tinh, để mô phỏng sinh đơn vị đúng điểm đó.
# Tính theo chuỗi transform tới root, không bị ảnh hưởng bởi độ co khi đang xây.
func _read_exit(model: Node3D,b) -> void:
	var exit: Node3D = model.find_child("TakeoffExit",true,false)
	if not exit:
		return
	var local := Transform3D.IDENTITY
	var node: Node3D = exit
	while node and node!=root:
		local = node.transform*local
		node = node.get_parent() as Node3D
	var world: Vector3 = Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))*local.origin
	b.exit_up = world.normalized()
	b.exit_height = world.length()-(Sim.R+b.altitude)

func update(b,shown: bool,time: float,speed: float) -> void:
	production.sync(b,time,shown,0.,speed)
