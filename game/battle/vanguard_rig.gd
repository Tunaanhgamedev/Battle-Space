extends "res://battle/joint_motion.gd"
## Ba GLB có cùng khớp, thời lượng và điểm MeleeTip. Không dùng đường ngắm súng.
const Combat = preload("res://scripts/sword_motion.gd")
const S = preload("res://scripts/simulation.gd")
const SCENES = [
	preload("res://assets/robots/vanguard/vanguard_lod0.glb"),
	preload("res://assets/robots/vanguard/vanguard_lod1.glb"),
	preload("res://assets/robots/vanguard/vanguard_lod2.glb")
]
const SCALE := .86
const STRIDE := 3.4 # mét đi được sau hai bước
const PLANTED := .18
const TRAIL_TIME := .135
static var plasma: ShaderMaterial
static var burst: ImmediateMesh
var walk_clip: String
var idle_clip: String
var lod: int
var tip: Node3D
var hips: Node3D
var legs := []
var ribbon: ImmediateMesh
var trail: MeshInstance3D
var history: Array[Vector3] = []
var last_time := -1.

func _init(level: int,parent: Node3D,paint: Color) -> void:
	super(SCENES[level],parent,paint)
	lod = level
	# Godot có thể bỏ hậu tố _loop khi nhập GLB và bật chế độ lặp.
	walk_clip = "move_loop" if player.has_animation("move_loop") else "move"
	idle_clip = "idle_loop" if player.has_animation("idle_loop") else "idle"
	root.scale = Vector3.ONE*SCALE
	tip = root.find_child("MeleeTip",true,false)
	hips = root.find_child("Pelvis",true,false)
	for side in ["R","L"]:
		var thigh := root.find_child("Thigh"+side,true,false) as Node3D
		var shin := thigh.find_child("Shin"+side,true,false) as Node3D
		var foot := shin.find_child("Foot"+side,true,false) as Node3D
		legs.append([thigh,shin,foot])
	# Bao gồm cả các khớp trống không có lưới khi ngắt hoạt ảnh giữa chừng.
	for joint: Node3D in root.find_children("*","Node3D",true,false):
		rest[joint] = joint.transform

static func _material() -> ShaderMaterial:
	if not plasma:
		plasma = ShaderMaterial.new()
		plasma.shader = preload("res://battle/sword.gdshader")
	return plasma

static func spark() -> MeshInstance3D:
	if not burst:
		burst = ImmediateMesh.new()
		burst.surface_begin(Mesh.PRIMITIVE_TRIANGLES,_material())
		for i in 14:
			var axis := Vector3(cos(2.4*i),sin(2.4*i),.31*(i%5-2)).normalized()
			var side := axis.cross(Vector3.BACK).normalized()*.066
			burst.surface_set_uv(Vector2.ONE)
			burst.surface_add_vertex(-side)
			burst.surface_add_vertex(side)
			burst.surface_set_uv(Vector2(.76,.6))
			burst.surface_add_vertex(axis*(.5+.19*(i%4)))
		burst.surface_end()
	var node := MeshInstance3D.new()
	node.mesh = burst
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node

# Bước IK gốc dài 0,5 m ở tỉ lệ 1. Dùng pha move_loop theo quãng đường,
# giải lại hai khớp theo chiều dài chân thật để đế giày đứng yên khi chịu lực.
func _run(cycle: float) -> void:
	sample(false,0.,-1.,walk_clip,cycle)
	hips.position.y -= .12
	for i in 2:
		var thigh: Node3D = legs[i][0]
		var shin: Node3D = legs[i][1]
		var foot: Node3D = legs[i][2]
		var u := fposmod(cycle+i*.5,1.)
		var swing := clampf((u-PLANTED)/(1.-PLANTED),0.,1.)
		var extent := STRIDE*PLANTED/SCALE
		var z := extent*(.5-u/PLANTED) if u<PLANTED else -.5*extent*cos(PI*swing)
		var y := hips.position.y-.13-.26*pow(sin(PI*swing),2.)
		var a := Vector2(shin.position.y,shin.position.z).length()
		var b := Vector2(foot.position.y,foot.position.z).length()
		var c := clampf(Vector2(y,z).length(),.01,a+b)
		var bend := atan2(z,y)
		var upper := bend+acos(clampf((a*a+c*c-b*b)/(2.*a*c),-1.,1.))
		var lower := bend-acos(clampf((b*b+c*c-a*a)/(2.*b*c),-1.,1.))
		var q1 := atan2(shin.position.z,-shin.position.y)-upper
		var q2 := atan2(foot.position.z,-foot.position.y)-lower
		thigh.rotation.x = q1
		shin.rotation.x = q2-q1
		foot.rotation.x = -q2

func _swing(t: float,amount: float) -> void:
	sample(false,0.,-1.,"fire_ground",t)
	var thrust := smoothstep(.10,.225,t)*(1.-smoothstep(.245,.49,t))
	root.position.z = amount*thrust
	# Chồm tới khi bổ, sau đó bật về tư thế thủ. Hai chân lệch nhau lúc tiếp đất.
	var airborne := sin(PI*thrust)
	root.position.y = .12*airborne-.055*thrust
	for i in 2:
		var thigh: Node3D = legs[i][0]
		var shin: Node3D = legs[i][1]
		var foot: Node3D = legs[i][2]
		thigh.rotation.x = (-.32 if i==0 else .08)*thrust-.32*airborne
		shin.rotation.x = .24*thrust+.55*airborne
		foot.rotation.x = -thigh.rotation.x-shin.rotation.x

func _arc(t: float,amount: float) -> void:
	if not trail:
		ribbon = ImmediateMesh.new()
		trail = MeshInstance3D.new()
		trail.mesh = ribbon
		trail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.get_parent().add_child(trail)
	# Lấy mẫu phụ theo thời gian clip, cả lúc tua nhanh. Các đỉnh dùng tọa độ
	# tương đối với thân để giữ độ chính xác khi xa tâm hành tinh.
	if last_time>t or last_time<0. or t-last_time>TRAIL_TIME:
		last_time = maxf(.10,t-TRAIL_TIME)
		history.clear()
	var holder := root.get_parent() as Node3D
	while last_time+.012<=t:
		last_time += .012
		_swing(last_time,amount)
		var edge := holder.to_local(tip.global_position)
		history.append(edge)
		history.append(edge.lerp(holder.to_local(tip.get_parent_node_3d().global_position),.69))
		if history.size()>24:
			history.pop_front()
			history.pop_front()
	_swing(t,amount)
	trail.visible = history.size()>=4
	if not trail.visible:
		return
	ribbon.clear_surfaces()
	ribbon.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP,_material())
	var opacity := 1.-smoothstep(.235,.35,t)
	for i in range(0,history.size(),2):
		var fade := opacity*maxf(.0,1.-(history.size()-2-i)*.006/TRAIL_TIME)
		ribbon.surface_set_uv(Vector2(1.,fade))
		ribbon.surface_add_vertex(history[i])
		ribbon.surface_set_uv(Vector2(0.,fade))
		ribbon.surface_add_vertex(history[i+1])
	ribbon.surface_end()

func show_pose(b,now: float,fraction: float) -> void:
	var action: Combat = b.melee
	var t := (now-action.started)*Combat.SPEED
	var holder := root.get_parent() as Node3D
	var normal: Vector3 = action.previous.slerp(b.up,fraction) if action.step_length>0. else b.up
	holder.transform = Transform3D(S.frame(normal,b.forward),normal*(S.R+b.altitude))
	root.visible = true
	root.position = Vector3.ZERO
	if t>=.1 and t<.35:
		_arc(t,action.lunge)
		return
	last_time = -1.
	if trail:
		trail.visible = false
	if t>=0. and t<Combat.CLIP:
		_swing(t,action.lunge)
	elif b.walking() and action.step_length>0.:
		var distance := action.stride-action.step_length*(1.-fraction)
		_run(fposmod(distance/STRIDE,1.))
	else:
		sample(false,0.,-1.,idle_clip,fposmod(now+b.id*.17,2.))

func hide() -> void:
	root.visible = false
	if trail:
		trail.visible = false
	last_time = -1.

func dispose() -> void:
	hide()
	root.queue_free()
	if trail:
		trail.queue_free()
