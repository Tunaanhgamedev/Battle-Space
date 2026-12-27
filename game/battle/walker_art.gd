extends RefCounted
## Hiển thị Recon Walker: chân theo hướng chạy, buồng lái xoay độc lập, 4 súng.
const Sim = preload("res://scripts/simulation.gd")
const Geo = preload("res://scripts/geometry.gd")
const R = preload("res://battle/rules.gd")
const PATH := "res://assets/robots/recon_walker/recon_walker_lod%d.glb"
const TEAM_PATH := "res://assets/robots/robot_visual.gd"
const MODEL_SCALE := 1.0
const CLIP_SPEED := 15.0    # m/s mà move_loop được làm cho. Chỉnh nếu chân bị trượt.

var world: Node3D
var effects: Node3D
var state
var id: int
var lod := 1
var node: Node3D
var marker: MeshInstance3D
var yaw: Node3D
var pitch: Node3D
var muzzles := {}
var motion: AnimationPlayer
var gunner: AnimationPlayer
var rest_pitch := 0.0
var aim_az := 0.0
var aim_el := 0.0
var speed := 0.0
var last_up := Vector3.ZERO
var last_time := 0.0
var next_missile := 0
var shots: Array = []
var tracer := Geo.paint(Color("ffe08a"),true)
var rocket := Geo.paint(Color("fff2d3"),true)
var smoke := Geo.paint(Color("d0e1ed87"),true)

func _init(world_node: Node3D,fx: Node3D,match_state,unit_id: int,b,ring_material: Material,detail:=1) -> void:
	world = world_node
	effects = fx
	state = match_state
	id = unit_id
	last_up = b.up
	last_time = state.time
	node = Node3D.new()
	world.add_child(node)
	node.name = "ReconWalker_%d" % id
	node.transform = Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))
	var radius: float = b.radius+.35
	marker = Geo.ring(node,ring_material,Vector3.UP*.12,radius,.062)
	marker.visible = false
	_build(detail,b.team)

var body_model: Node3D

func _build(detail: int,team: int) -> void:
	lod = detail
	motion = null
	gunner = null
	var path := PATH % detail
	if not ResourceLoader.exists(path):
		push_warning("Thiếu model: "+path)
		body_model = Node3D.new()
		node.add_child(body_model)
		Geo.box(body_model,smoke,Vector3.UP*1.8,Vector3(1.6,1.4,2.0))
	else:
		var scene: PackedScene = load(path)
		var actor = null
		# Dùng robot_visual có sẵn để đổi màu phe.
		if ResourceLoader.exists(TEAM_PATH):
			actor = load(TEAM_PATH).new(scene)
			body_model = actor.model
		else:
			body_model = scene.instantiate()
		node.add_child(body_model)
		if actor and team==1:
			actor.set_team_color(Color(R.COLORS[1]))
		for player: AnimationPlayer in body_model.find_children("*","AnimationPlayer",true,false):
			player.active = false # tự điều khiển bằng hai lớp bên dưới
		motion = _layer(scene,"move_loop")
		gunner = _layer(scene,"fire_ground")
		if motion and motion.has_animation("move_loop"):
			motion.get_animation("move_loop").loop_mode = Animation.LOOP_LINEAR
			motion.play("move_loop")
	body_model.scale = Vector3.ONE*MODEL_SCALE
	yaw = body_model.find_child("GroundYaw",true,false)
	pitch = body_model.find_child("GroundPitch",true,false)
	rest_pitch = pitch.rotation.x if pitch else 0.0
	aim_el = rest_pitch
	for key in ["GroundMuzzleL","GroundMuzzleR","AirMuzzleL","AirMuzzleR"]:
		muzzles[key] = body_model.find_child(key,true,false)

# Tạo một AnimationPlayer riêng từ clip gốc, để chân và súng chạy cùng lúc.
func _layer(scene: PackedScene,needed: String) -> AnimationPlayer:
	var source: Node = scene.instantiate()
	var result: AnimationPlayer = null
	for original: AnimationPlayer in source.find_children("*","AnimationPlayer",true,false):
		if not original.has_animation(needed):
			continue
		var holder: Node = body_model.get_node_or_null(source.get_path_to(original.get_parent()))
		if not holder:
			break
		result = AnimationPlayer.new()
		holder.add_child(result)
		result.root_node = original.root_node
		result.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		for library in original.get_animation_library_list():
			result.add_animation_library(library,original.get_animation_library(library).duplicate(true))
		break
	source.free()
	return result

func set_lod(detail: int,b) -> void:
	body_model.free()
	_build(detail,b.team)

func free_nodes() -> void:
	for shot in shots:
		shot.node.queue_free()
	shots.clear()
	node.queue_free()

func shoot(channel: String,victim,seconds: float) -> void:
	var missile := channel.begins_with("missile")
	var key := "GroundMuzzleR" if channel=="rifle_r" else "GroundMuzzleL"
	if missile:
		key = "AirMuzzleR" if next_missile%2 else "AirMuzzleL"
		next_missile += 1
	var muzzle: Node3D = muzzles.get(key)
	var from: Vector3 = muzzle.global_position if muzzle else node.position+node.basis.y*2.2
	var finish: Vector3 = victim.center()
	var bullet: MeshInstance3D
	if missile:
		bullet = Geo.ball(effects,rocket,from,.16)
	else:
		bullet = Geo.box(effects,tracer,from,Vector3(.05,.05,1.3))
	shots.append({"node":bullet,"from":from,"to":finish,"time":0.0,"span":seconds,"missile":missile,"puff":0.0})
	_puff(from,rocket if missile else tracer,.22,.08)
	_play_fire(channel)

func _play_fire(channel: String) -> void:
	if not gunner:
		return
	var clip := "fire_rifles"
	if channel=="missile_air":
		clip = "fire_air"
	elif channel=="missile_ground":
		clip = "fire_ground"
	elif gunner.is_playing() and gunner.current_animation in ["fire_air","fire_ground"]:
		return # không cắt ngang loạt tên lửa
	if not gunner.has_animation(clip):
		clip = "fire_ground"
	if gunner.has_animation(clip):
		gunner.stop(true)
		gunner.play(clip)

func _puff(at: Vector3,material: Material,size: float,life: float) -> void:
	var ball := Geo.ball(effects,material,at,size)
	shots.append({"node":ball,"left":life,"life":life})

func update(dt: float,b,shown: bool,active: bool) -> void:
	# Vận tốc thực theo thời gian mô phỏng, để chân không trượt.
	if state.time>last_time:
		speed = last_up.angle_to(b.up)*Sim.R/(state.time-last_time)
		last_up = b.up
		last_time = state.time
	node.visible = shown
	node.transform = Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))
	marker.visible = active
	_fly(dt)
	if not shown:
		return
	if motion and motion.has_animation("move_loop"):
		if b.moving and speed>.3:
			if motion.current_animation!="move_loop":
				motion.play("move_loop")
			motion.advance(dt*speed/CLIP_SPEED)
		else:
			motion.play("move_loop")
			motion.seek(0.0,true)
	if gunner and gunner.is_playing():
		gunner.advance(dt)
	_aim(dt,b)

# Đặt sau hoạt ảnh để clip không ghi đè góc ngắm.
func _aim(dt: float,b) -> void:
	if not yaw:
		return
	var ground = state.bodies.get(b.locks.get("ground",-1))
	var target = ground if ground else state.bodies.get(b.locks.get("air",-1))
	var az := 0.0
	var el := rest_pitch
	if target:
		var v: Vector3 = yaw.get_parent().global_basis.inverse()*(target.center()-yaw.global_position)
		az = atan2(v.x,v.z)
		# Súng trường chỉ ngẩng/cúi theo mục tiêu đất; bệ tên lửa tự ngẩng bằng clip fire_air.
		if ground:
			el = clampf(-atan2(v.y,Vector2(v.x,v.z).length()),-.5,.6)
	aim_az = lerp_angle(aim_az,az,1.-exp(-dt*18.))
	aim_el = lerpf(aim_el,el,1.-exp(-dt*14.))
	yaw.rotation.y = aim_az
	if pitch:
		pitch.rotation.x = aim_el

func _fly(dt: float) -> void:
	var puffs: Array = []
	for i in range(shots.size()-1,-1,-1):
		var s: Dictionary = shots[i]
		if s.has("left"):
			s.left -= dt
			if s.left<=0:
				s.node.queue_free()
				shots.remove_at(i)
			else:
				s.node.scale = Vector3.ONE*(s.left/s.life)
			continue
		s.time += dt
		var t: float = clampf(s.time/maxf(.01,s.span),0.,1.)
		var next: Vector3 = s.from.lerp(s.to,t)
		if s.missile:
			next += next.normalized()*(4.*t*(1.-t)*3.0)
			s.puff -= dt
			if s.puff<=0:
				s.puff = .04
				puffs.append(next)
		var bullet: Node3D = s.node
		var step := next-bullet.position
		if step.length_squared()>.0001:
			var along := step.normalized()
			bullet.basis = Basis.looking_at(along,Sim.tangent(along,next.normalized()))
		bullet.position = next
		if t>=1.:
			bullet.queue_free()
			shots.remove_at(i)
	for at in puffs:
		_puff(at,smoke,.14,.3)
