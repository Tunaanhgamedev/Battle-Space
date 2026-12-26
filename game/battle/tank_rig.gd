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
const PARTS = ["Chassis","GroundYaw","GroundPitch","CannonSlide","CoaxSlide"]
static var diagnostics := "--turret-log" in OS.get_cmdline_user_args()
var joints: Array[Node3D] = []
var tips: Array[Node3D] = []

func _init(lod: int,parent: Node3D,paint: Color) -> void:
	super(SCENES[lod],parent,paint)
	for key in PARTS:
		joints.append(root.find_child(key,true,false))
	for key in ["GroundMuzzle","CoaxMuzzle"]:
		tips.append(root.find_child(key,true,false))
	# fire_ground có một track giật Chassis quanh X của xe. Khi ngắm ngang
	# hoặc về sau, chỉ cho hai nòng và ăng-ten giật, giữ nguyên thân xe.
	recoil = recoil.filter(func(track): return track[0]!=joints[0])

func place(b,dt: float,tick: float,substep:=0.) -> void:
	var turret: Aim = b.turret
	var now := tick+substep
	var age := now-turret.last_shot
	# sample ghép clip fire_ground lên move_loop/idle_loop theo giờ mô phỏng.
	sample(b.moving,dt,age,"",0.)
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
