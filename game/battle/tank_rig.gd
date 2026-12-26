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

func place(b,dt: float,tick: float,substep:=0.) -> void:
	var turret: Aim = b.turret
	var now := tick+substep
	var age := now-turret.last_shot
	# Trong recon_lod*.glb, fire_ground dài 0,5s gồm nửa giật nòng trái (0..0,12s)
	# và nửa giật nòng phải (0,125..0,245s) để 2 nòng giật ngắn so le theo phát bắn.
	var shot_sample := age
	if recon:
		shot_sample = (age+(.125 if turret.last_muzzle==1 else 0.)) if (age>=0. and age<.12) else -1.
	sample(b.moving,dt,shot_sample,"",0.)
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
