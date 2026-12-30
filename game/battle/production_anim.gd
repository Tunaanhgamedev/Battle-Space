extends RefCounted
## Các xưởng cùng quan sát một bước mô phỏng. Không tự phát sinh đơn hoặc đạn.
const Anim = preload("res://scripts/action_anim.gd")
const R = preload("res://battle/rules.gd")
const STAGED := ["AssemblyStage","SiloMechF","SiloMechR","HangarJet","LaunchJet","AssemblyJet","OutputMissile","RearMissile"]
var controller: Anim
var parts := {}
var rest := {}
var sparks: GPUParticles3D
var arc_tip: MeshInstance3D
var phase := ""

func _init(model: Node3D,existing: Anim = null) -> void:
	controller = existing if existing else Anim.new(Anim.prepare(model))
	for part: Node3D in model.find_children("*","Node3D",true,false):
		var tag := String(part.name)
		if tag in STAGED or tag in ["JetPlume","LaunchPlume","WeldArc"]:
			parts[tag] = part
			part.visible = false
		if tag.begins_with("WeldArm") or "Crane" in tag or "Door" in tag or "Deflector" in tag or tag in STAGED or tag in ["JetLift","JetRoll","LaunchLift","LaunchRoll"]:
			rest[part] = part.transform

# GLB xưởng robot chỉ có cánh tay. Đặt đầu hàn trong hệ tọa độ của
# WeldArmFL để nó thực sự đi theo tay khi tay hạ xuống bàn lắp ráp.
func attach_welder(model: Node3D,color:=Color("9ffcff")) -> void:
	var at := model.find_child("WeldSparkPoint",true,false) as Node3D
	if not at:
		var arm := model.find_child("WeldArmFL",true,false) as Node3D
		if not arm:
			return
		at = Node3D.new()
		at.name = "WeldSparkPoint"
		at.position = Vector3(.94,.02,-.49)
		arm.add_child(at)
	sparks = emitter(at,color)
	if not parts.has("WeldArc"):
		arc_tip = MeshInstance3D.new()
		arc_tip.name = "WeldArc"
		arc_tip.mesh = sparks.draw_pass_1
		arc_tip.visible = false
		arc_tip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		at.add_child(arc_tip)

# Hiệu ứng cục bộ quay theo pháp tuyến của hành tinh và đầu hàn.
static func emitter(at: Node3D,color: Color,size:=.018,vapor:=false) -> GPUParticles3D:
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
	mesh.radius = size
	mesh.height = size*2.
	if vapor:
		particles.amount = 8
		particles.lifetime = .85
		process.gravity = Vector3.UP*.6
		process.spread = 15.
		process.initial_velocity_min = .35
		process.initial_velocity_max = .8
		process.scale_min = .35
		process.scale_max = 1.2
	mesh.radial_segments = 6
	mesh.rings = 3
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	if color.a<1.:
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mesh.material = material
	particles.draw_pass_1 = mesh
	at.add_child(particles)
	return particles

func quiet() -> void:
	if sparks:
		sparks.emitting = false
	if arc_tip:
		arc_tip.visible = false

func sync(b,now: float,shown:=true,dt:=0.,speed:=1.) -> void:
	var running := speed>0.
	var online: bool = shown and b.complete() and not b.demolishing
	var shop: bool = b.kind==R.MISSILEWORKS
	var building: bool = online and running and not b.upgrading and b.work_active and (b.fabricating if shop else b.producing_unit())
	var deploying: bool = online and (b.rollout>=0. if shop else b.bay_phase in [1,2])
	var folding: bool = online and (b.folding>0. if shop else b.bay_phase==3)
	var staged: bool = deploying and (not b.delivered if shop else b.bay_phase==1)
	var clip := "idle_loop"
	var at := now
	if deploying:
		clip = "deploy"
		var duration := R.AIR_DEPLOY_SECONDS if b.kind==R.AIRBASE else 1.5
		at = b.rollout/R.DEPLOY_SECONDS if shop else 1.-(b.bay_timer-now)/duration
	elif folding:
		clip = "fold"
		var duration := R.AIR_FOLD_SECONDS if b.kind==R.AIRBASE else 1.5
		at = 1.-b.folding/R.FOLD_SECONDS if shop else 1.-(b.bay_timer-now)/duration
	elif building:
		clip = "produce_loop"
	elif online and running and b.kind==R.CARRIER and b.walking():
		clip = "move_loop"
	if phase!=clip:
		for part: Node3D in rest:
			part.transform = rest[part]
		phase = clip
	if shown:
		if clip=="move_loop":
			controller.cycle(clip,dt,b.pace())
		else:
			controller.sample(clip,at,deploying or folding)
		# Các bản GLB có cả key cẩu và tay hàn trong idle_loop.
		if not building and not deploying and not folding:
			for part: Node3D in rest:
				part.transform = rest[part]
	for tag: String in parts:
		match tag:
			"WeldArc","AssemblyJet","RearMissile": parts[tag].visible = building
			"JetPlume","LaunchPlume": parts[tag].visible = staged and at>=.35
			"LaunchJet": parts[tag].visible = staged
			_: parts[tag].visible = building or staged
	if sparks:
		var welding: bool = building and (not parts.has("WeldArc") or parts.WeldArc.scale.length()>.2)
		sparks.speed_scale = speed
		sparks.emitting = welding
		if arc_tip:
			arc_tip.visible = welding
			arc_tip.scale = Vector3.ONE*(4.+sin(now*48.))
