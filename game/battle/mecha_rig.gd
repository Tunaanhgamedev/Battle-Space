extends "res://battle/joint_motion.gd"
## Lấy mẫu theo quãng đường, không dùng thời gian thực của AnimationPlayer.
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")
# Khoảng chân quét trong nửa chu kỳ x2 ở tỉ lệ gốc của GLB.
# Hai chân dùng biên độ IK ×4. Với chân nhện lấy 4 × cánh tay đòn × sin(góc hông).
const STRIDES := {
	R.SCOUT:.50, R.ASSAULT:.488, R.GUNNER:.44, R.TACTICAL:.48,
	R.RECON_WALKER:.84, R.SIEGE_WALKER:.702, R.HEXAPOD:.502
}
var lod: int
var yaw: Node3D
var pitch: Node3D
var ports := {}
var actions := {}
var walk: String
var idle: String
var size: float

func _init(kind: int,level: int,parent: Node3D,paint_color: Color,library: ModelLibrary=ModelLibrary.new()) -> void:
	var slug: String = R.spec(kind).id
	super(library.robot(slug,level),parent,paint_color)
	lod = level
	size = scale_for(kind)
	root.scale = Vector3.ONE*size
	yaw = root.find_child("GroundYaw",true,false)
	pitch = root.find_child("GroundPitch",true,false)
	walk = "move_loop" if player.has_animation("move_loop") else "move"
	idle = "idle_loop" if player.has_animation("idle_loop") else "idle"
	for part: Node3D in root.find_children("*","Node3D",true,false):
		rest[part] = part.transform
		if "Muzzle" in String(part.name):
			ports[String(part.name)] = part
	for name in player.get_animation_list():
		if not name.begins_with("fire_") and name!="ram_attack":
			continue
		var a := player.get_animation(name)
		var tracks := []
		for i in a.get_track_count():
			if a.track_get_key_count(i)<2:
				continue
			var part := player.get_node(player.root_node).get_node_or_null(a.track_get_path(i)) as Node3D
			if part and rest.has(part) and not String(part.name).begins_with("Hip"):
				# Các track này là nhịp thở/chuyển động nền, không phải giật nòng.
				if part==yaw or part==pitch or part.name in [&"Pelvis",&"RadarDish"]:
					continue
				if kind==R.GUNNER and name=="fire_air" and not String(part.name).begins_with("Missile"):
					continue
				if kind==R.HEXAPOD and name=="fire_ground" and part.name==&"RoofSlide":
					actions.coax = [a,[[part,i]]]
					continue
				tracks.append([part,i])
		actions[name] = [a,tracks]

static func scale_for(kind: int) -> float:
	return 1.22 if kind in R.WALKERS else (1. if kind in [R.SIEGE,R.HOVERTANK] else .86)

func _brace_track(tag: String,_bank: String) -> bool:
	return tag.begins_with("Arm") or tag.begins_with("MissileMount") or tag.begins_with("Spade") or tag=="DozerBlade"

func place(sim,b,fraction: float) -> void:
	controller.clear_layers()
	var m = b.mech
	var now: float = sim.time+.05*fraction
	var base := root.get_parent() as Node3D
	var p: Vector3 = b.up
	if m.step>0. and b.walking():
		p = m.previous.slerp(b.up,fraction)
	base.transform = Transform3D(S.frame(p,b.forward),p*(S.R+b.altitude))
	for part: Node3D in last_pose:
		part.transform = last_pose[part]
	last_pose.clear()
	var dist: float = m.stride-m.step*(1.-fraction)
	var moving: bool = b.walking() and m.step>.0001
	var action := walk if moving else idle
	var at := fposmod(dist/(float(STRIDES.get(b.kind,.86))*size),1.) if moving else fposmod(now,2.)
	if m.kneel>0. and not moving:
		action = "deploy" if m.deploying else "fold"
		at = 1.5*(m.kneel if m.deploying else 1.-m.kneel)
	if player.has_animation(action):
		if action!=current:
			for part: Node3D in rest:
				part.transform = rest[part]
			current = action
		controller.sample(action,at)
		if moving and m.kneel>0. and not m.deploying:
			# Thu bộ gá khi rời tư thế ngắm, chân vẫn theo quãng đường.
			controller.overlay("fold","stance",1.5*(1.-m.kneel),_brace_track)
	var target = sim.bodies.get(m.aim)
	if target and target.riding<0 and yaw:
		last_pose[yaw] = yaw.transform
		var local: Vector3 = yaw.get_parent_node_3d().global_basis.inverse()*(target.center()-yaw.global_position)
		yaw.rotation.y = atan2(local.x,local.z)
		if pitch:
			last_pose[pitch] = pitch.transform
			local = pitch.get_parent_node_3d().global_basis.inverse()*(target.center()-pitch.global_position)
			pitch.rotation.x = -clampf(atan2(local.y,Vector2(local.x,local.z).length()),-.55,1.34)
	# Chỉ chồng phần giật nòng. Không đặt lại chân hoặc góc tháp khi đang đi.
	for name in m.actions:
		if not actions.has(name):
			continue
		var anim: Animation = actions[name][0]
		var age: float = now-m.actions[name]
		if age<0. or age>=anim.length:
			continue
		controller.state = Anim.FIRING
		for entry in actions[name][1]:
			var part: Node3D = entry[0]
			var i: int = entry[1]
			if not last_pose.has(part):
				last_pose[part] = part.transform
			var initial: Transform3D = rest[part]
			match anim.track_get_type(i):
				Animation.TYPE_POSITION_3D:
					part.position += anim.position_track_interpolate(i,age)-initial.origin
				Animation.TYPE_ROTATION_3D:
					part.quaternion *= initial.basis.get_rotation_quaternion().inverse()*anim.rotation_track_interpolate(i,age)
