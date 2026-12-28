extends "res://battle/joint_motion.gd"
## Các mức chi tiết dùng chung gốc khớp. Đọc đúng điểm đặt nòng từ GLB,
## không dịch tia đạn bằng một khoảng ước lượng tính từ tâm thân xe.
const Aim = preload("res://battle/tank_aim.gd")
const Sphere = preload("res://scripts/simulation.gd")
const SCENES = [
	preload("res://assets/robots/tank/tank_lod0.glb"),
	preload("res://assets/robots/tank/tank_lod1.glb"),
	preload("res://assets/robots/tank/tank_lod2.glb")
]
const RECON_SCENES = [
	preload("res://assets/robots/recon/recon_lod0.glb"),
	preload("res://assets/robots/recon/recon_lod1.glb"),
	preload("res://assets/robots/recon/recon_lod2.glb")
]
const PARTS = ["Chassis","GroundYaw","GroundPitch","CannonSlide","CoaxSlide"]
const RECON_PARTS = ["Chassis","GroundYaw","GroundPitch","CannonSlideL","CannonSlideR","SensorPod"]
const RECON_TIPS = ["GroundMuzzleL","GroundMuzzleR"]
static var diagnostics := "--turret-log" in OS.get_cmdline_user_args()
var recon := false
var joints: Array[Node3D] = []
var tips: Array[Node3D] = []
var _poses: Array[Transform3D] = []
var _slides: Array = [null,null]
var _chassis: Array[Transform3D] = []
var _sensor: Array[Transform3D] = []

func _init(lod: int,parent: Node3D,paint: Color,is_recon:=false) -> void:
	recon = is_recon
	var scenes: Array = RECON_SCENES if recon else SCENES
	super(scenes[lod],parent,paint)
	var part_names: Array = RECON_PARTS if recon else PARTS
	for key in part_names:
		joints.append(root.find_child(key,true,false))
	var tip_names: Array = RECON_TIPS if recon else ["GroundMuzzle","CoaxMuzzle"]
	for key in tip_names:
		tips.append(root.find_child(key,true,false))
	# fire_ground có một track giật Chassis quanh X của xe. Khi ngắm ngang
	# hoặc về sau, chỉ cho hai nòng và ăng-ten giật, giữ nguyên thân xe.
	recoil = recoil.filter(func(track): return track[0]!=joints[0])
	if lod==2:
		_prepare_batch()

## LOD xa dùng chung hai tư thế nền (đứng và chạy). Tính khớp bằng phép
## nhân ma trận thay vì tua AnimationPlayer và cập nhật cả cây node mỗi xe.
func _prepare_batch() -> void:
	for part in joints:
		_poses.append(part.transform)
	for track in recoil:
		var index := joints.find(track[0])
		if index in [3,4] and track[1].track_get_type(track[2])==Animation.TYPE_POSITION_3D:
			_slides[index-3] = track
	for running in [false,true]:
		sample(running,0.,-1.,"",0.)
		var pose := joints[0].transform
		var parent := joints[0].get_parent_node_3d()
		while parent and parent!=root:
			pose = parent.transform*pose
			parent = parent.get_parent_node_3d()
		_chassis.append(pose)
		if recon:
			_sensor.append(joints[5].transform)

func batch_pose(b,tick: float,substep: float,parts: Array,output: Dictionary) -> void:
	var turret: Aim = b.turret
	var running := int(b.walking())
	var offset := substep if tick==turret.last_update else 0.
	var basis := Sphere.frame(b.up,b.forward).scaled_local(Vector3.ONE*Aim.MODEL_SCALE)
	var base := Transform3D(basis,b.up*(Sphere.R+b.altitude))*_chassis[running]
	var yaw := base*Transform3D(Basis(Vector3.UP,turret.yaw_after(offset)),_poses[1].origin)
	var pitch := yaw*Transform3D(Basis(Vector3.RIGHT,-turret.elevation_after(offset)),_poses[2].origin)
	output[parts[0]].append(base)
	output[parts[1]].append(yaw)
	output[parts[2]].append(pitch)
	var age := tick+substep-turret.last_shot
	if recon:
		age = (age+(.125 if turret.last_muzzle==1 else 0.)) if age>=0. and age<.12 else -1.
		output[parts[5]].append(yaw*_sensor[running])
	for index in 2:
		var pose := _poses[index+3]
		if age>=0. and age<.5 and _slides[index]!=null:
			var track: Array = _slides[index]
			var anim: Animation = track[1]
			pose.origin = anim.position_track_interpolate(track[2],age)
		output[parts[index+3]].append(pitch*pose)

func place(b,dt: float,tick: float,substep:=0.) -> void:
	var turret: Aim = b.turret
	var now := tick+substep
	var age := now-turret.last_shot
	# Trong recon_lod*.glb, fire_ground dài 0,5s gồm nửa giật nòng trái (0..0,12s)
	# và nửa giật nòng phải (0,125..0,245s) để 2 nòng giật ngắn so le theo phát bắn.
	var shot_sample := age
	if recon:
		shot_sample = (age+(.125 if turret.last_muzzle==1 else 0.)) if (age>=0. and age<.12) else -1.
	sample(b.walking(),dt*b.pace(),shot_sample,"",0.)
	var offset := substep if tick==turret.last_update else 0.
	joints[1].rotation.y = turret.yaw_after(offset)
	# Nòng GLB chĩa theo +Z. Góc nâng dương tương ứng quay âm quanh X.
	joints[2].rotation.x = -turret.elevation_after(offset)
	var basis := Sphere.frame(b.up,b.forward).scaled_local(Vector3.ONE*Aim.MODEL_SCALE)
	root.global_transform = Transform3D(basis,b.up*(Sphere.R+b.altitude))

	if diagnostics and dt>0.:
		var forward := joints[0].global_basis.z.normalized()
		var bearing := joints[1].global_basis.z.normalized()
		print("TURRET t=%.3f id=%d moving=%s hull=%s yaw=%.2f pitch=%.2f idle=%.3f slide=%.3f" % [
			now,b.id,b.moving,forward,rad_to_deg(forward.signed_angle_to(bearing,b.up)),
			rad_to_deg(asin(clampf(joints[2].global_basis.z.normalized().dot(b.up),-1.,1.))),
			now-turret.last_contact,joints[3].position.z])
