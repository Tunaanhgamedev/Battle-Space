extends RefCounted
## Model, hoạt ảnh và hiệu ứng của Nhà máy tên lửa. Mọi node là con của model công trình,
## hoạt ảnh chạy theo trạng thái mô phỏng (không dùng Timer), nên bị phá giữa chừng vẫn an toàn.
const Geo = preload("res://scripts/geometry.gd")
const R = preload("res://battle/rules.gd")
const PATH := "res://assets/robots/missile_factory/missile_factory_lod%d.glb"
const MODEL_SCALE := 1.0

var root: Node3D
var state
const Production = preload("res://battle/production_anim.gd")
var production: Production
var stacks: Array[GPUParticles3D] = []
var vents: GPUParticles3D
var flash: OmniLight3D
var flash_ring: MeshInstance3D
var flash_left := 0.0

static func available() -> bool:
	return ResourceLoader.exists(PATH % 1) or ResourceLoader.exists(PATH % 0)

func _init(parent: Node3D,b,match_state) -> void:
	state = match_state
	# Ẩn khối nhà dựng bằng code, giữ viền màu phe để phân biệt.
	for child in parent.get_children():
		child.visible = false
	root = Node3D.new()
	parent.add_child(root)
	var path := PATH % 1
	if not ResourceLoader.exists(path):
		path = PATH % 0
	var model: Node3D = load(path).instantiate()
	model.scale = Vector3.ONE*MODEL_SCALE
	production = Production.new(model)
	root.add_child(model) # mặt trước glTF +Z = hướng forward của công trình
	Geo.ring(root,Geo.paint(Color(R.COLORS[b.team]),true),Vector3.UP*.1,b.radius+.15,.09)
	production.attach_welder(model)
	for marker in ["ExhaustStackL","ExhaustStackR"]:
		var steam := _particles(model,marker,Color(.75,.8,.86,.28),18,2.2,12.,.9,.22,Vector3(0,.5,0))
		if steam:
			stacks.append(steam)
	vents = _particles(model,"SpawnPoint",Color(.8,1.,1.,.5),60,.9,55.,3.5,.14,Vector3(0,.4,0))
	if not vents:
		vents = _particles(model,"DeployExit",Color(.8,1.,1.,.5),60,.9,55.,3.5,.14,Vector3(0,.4,0))
	if vents:
		vents.one_shot = true
		vents.explosiveness = .7
	var exit: Node3D = model.find_child("DeployExit",true,false)
	if exit:
		flash = OmniLight3D.new()
		flash.light_color = Color("9ffcff")
		flash.omni_range = 9.
		flash.visible = false
		exit.add_child(flash)
		flash_ring = Geo.ring(exit,Geo.paint(Color("baffffcc"),true),Vector3.UP*.1,1.,.05)
		flash_ring.visible = false

func _particles(model: Node3D,marker: String,color: Color,amount: int,life: float,spread: float,
		velocity: float,size: float,gravity: Vector3) -> GPUParticles3D:
	var at: Node3D = model.find_child(marker,true,false)
	if not at:
		return null
	var particles := GPUParticles3D.new()
	particles.amount = amount
	particles.lifetime = life
	particles.local_coords = true # "lên" theo công trình, đúng trên mặt cầu
	particles.emitting = false
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = spread
	process.initial_velocity_min = velocity*.6
	process.initial_velocity_max = velocity
	process.gravity = gravity
	particles.process_material = process
	var mesh := SphereMesh.new()
	mesh.radius = size*.5
	mesh.height = size
	mesh.radial_segments = 6
	mesh.rings = 3
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	if color.a<1.:
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mesh.material = material
	particles.draw_pass_1 = mesh
	at.add_child(particles)
	return particles

func update(dt: float,b,shown: bool,speed: float) -> void:
	var before := production.phase
	production.sync(b,state.time,shown,dt,speed)
	if vents:
		vents.speed_scale = speed
	if production.phase!="deploy":
		flash_left = 0.
		if vents:
			vents.emitting = false
	elif before!="deploy" and b.rollout<.8:
		if vents:
			vents.restart()
		flash_left = .8-b.rollout
	for steam in stacks:
		steam.speed_scale = speed
		steam.emitting = production.phase=="produce_loop"
	flash_left = maxf(0.,flash_left-dt)
	if flash:
		flash.visible = flash_left>0.
		flash.light_energy = flash_left*5.
		flash_ring.visible = flash_left>0.
		flash_ring.scale = Vector3.ONE*(1.+(.8-flash_left)*3.)
