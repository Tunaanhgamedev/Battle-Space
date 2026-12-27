extends RefCounted
## Model, hoạt ảnh và tia hàn của Nhà máy máy bay. Mọi node là con của model công trình,
## hoạt ảnh chạy theo trạng thái mô phỏng (không dùng Timer), nên bị phá giữa chừng vẫn an toàn.
const Geo = preload("res://scripts/geometry.gd")
const Sim = preload("res://scripts/simulation.gd")
const R = preload("res://battle/rules.gd")
const PATH := "res://assets/robots/air_factory/air_factory_lod%d.glb"
const MODEL_SCALE := 1.0

var root: Node3D
var player: AnimationPlayer
var clip := ""
var arc: Node3D
var jet: Node3D
var sparks: GPUParticles3D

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
	root.add_child(model) # mặt trước glTF +Z = hướng đường băng (forward của công trình)
	Geo.ring(root,Geo.paint(Color(R.COLORS[b.team]),true),Vector3.UP*.1,b.radius+.15,.09)
	_read_exit(model,b)
	for found: AnimationPlayer in model.find_children("*","AnimationPlayer",true,false):
		if found.has_animation("idle_loop"):
			player = found
			break
	if player:
		player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		for loop in ["idle_loop","produce_loop"]:
			if player.has_animation(loop):
				player.get_animation(loop).loop_mode = Animation.LOOP_LINEAR
	arc = model.find_child("WeldArc",true,false)
	jet = model.find_child("HangarJet",true,false)
	sparks = _sparks(model.find_child("WeldSparkPoint",true,false))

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

func _sparks(at: Node3D) -> GPUParticles3D:
	if not at:
		return null
	var particles := GPUParticles3D.new()
	particles.amount = 36
	particles.lifetime = .45
	particles.local_coords = true
	particles.emitting = false
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 70.
	process.initial_velocity_min = 1.5
	process.initial_velocity_max = 2.5
	process.gravity = Vector3(0,-6,0)
	particles.process_material = process
	var mesh := SphereMesh.new()
	mesh.radius = .018
	mesh.height = .036
	mesh.radial_segments = 6
	mesh.rings = 3
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = Color("9ffcff")
	mesh.material = material
	particles.draw_pass_1 = mesh
	at.add_child(particles)
	return particles

func update(dt: float,b,shown: bool,time: float) -> void:
	var working: bool = shown and b.complete() and not b.demolishing
	var producing: bool = working and not b.upgrading and not b.jobs.is_empty() and b.bay_phase==0
	var wanted := "idle_loop"
	if b.bay_phase==1 or b.bay_phase==2:
		wanted = "deploy"
	elif b.bay_phase==3:
		wanted = "fold"
	elif producing:
		wanted = "produce_loop"
	var changed := wanted!=clip
	clip = wanted
	if player and player.has_animation(wanted) and shown:
		if changed:
			player.play(wanted)
		var length := player.get_animation(wanted).length
		# deploy/fold bám đúng tiến trình mô phỏng (tạm dừng, tốc độ 2x, 3x).
		if wanted=="deploy":
			player.seek(clampf(1.-(b.bay_timer-time)/R.AIR_DEPLOY_SECONDS,0.,1.)*length,true)
		elif wanted=="fold":
			player.seek(clampf(1.-(b.bay_timer-time)/R.AIR_FOLD_SECONDS,0.,1.)*length,true)
		elif working:
			player.advance(dt)
	if jet:
		# Máy bay mẫu biến mất đúng lúc đơn vị thật xuất hiện, tránh chồng hai máy bay.
		jet.visible = b.bay_phase!=2
	if sparks:
		var welding := producing
		if producing and arc:
			welding = arc.is_visible_in_tree() and arc.scale.length()>.2
		sparks.emitting = welding
