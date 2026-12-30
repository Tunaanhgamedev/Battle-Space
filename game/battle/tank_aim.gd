extends RefCounted
## Hướng pháo tính theo thân xe trên mặt cầu. Mô phỏng quyết định lúc bắn
## cả khi xe ngoài màn hình, không phụ thuộc tốc độ vẽ hay mức chi tiết.
const State = preload("res://battle/state.gd")
const Sphere = preload("res://scripts/simulation.gd")
const Rules = preload("res://battle/rules.gd")
# Trong tank_lod*.glb, +Z hướng trước, Chassis cao 0,56 m, GroundYaw cao thêm 0,84 m.
# Trong recon_lod*.glb, +Z hướng trước, Chassis cao 0,54 m, GroundYaw cao thêm 0,78 m, lùi 0,12 m.
const MODEL_SCALE := 1.14
const PIVOT := Vector3(0.,1.40,-.06)*MODEL_SCALE
const RECON_PIVOT := Vector3(0.,1.32,-.12)*MODEL_SCALE
const AIM_LIMIT := deg_to_rad(8.)
const IDLE_DELAY := 2.5
const PITCH_SPEED := deg_to_rad(75.)
const MIN_ELEVATION := deg_to_rad(-8.)
const MAX_ELEVATION := deg_to_rad(18.)

var recon := false
var pivot := PIVOT
var aim_limit := AIM_LIMIT
var turret_turn_speed := deg_to_rad(180.)
var pitch_speed := PITCH_SPEED
var min_elevation := MIN_ELEVATION
var max_elevation := MAX_ELEVATION
var muzzle_index := 0
var last_muzzle := 0
var yaw := 0.
var elevation := 0.
var desired_yaw := 0.
var desired_elevation := 0.
var last_update := -INF
var last_contact := -INF
var target_distance := INF
var _last_up := Vector3.ZERO
var _last_forward := Vector3.ZERO
var _to_local := Basis.IDENTITY
var last_shot := -INF

func _init(is_recon:=false) -> void:
	recon = is_recon
	if recon:
		pivot = RECON_PIVOT
		turret_turn_speed = deg_to_rad(320.)
		pitch_speed = deg_to_rad(140.)
		aim_limit = deg_to_rad(10.)
		min_elevation = deg_to_rad(-12.)
		max_elevation = deg_to_rad(24.)

# Mô phỏng và hình ảnh cùng lấy mẫu từ góc hiện tại tới góc đích.
# Khi sang bước kế tiếp, góc cuối của hình ảnh chính là góc đầu của mô phỏng.
func yaw_after(seconds: float) -> float:
	return wrapf(rotate_toward(yaw,desired_yaw,turret_turn_speed*seconds),-PI,PI)

func elevation_after(seconds: float) -> float:
	return move_toward(elevation,desired_elevation,pitch_speed*seconds)

func update(tank: State.Body,enemy: State.Body,now: float,dt: float) -> bool:
	# Giữ thời điểm cập nhật khi pháo đã về giữa, tránh dựng lại góc cho xe đang chờ.
	if not enemy and yaw==0. and desired_yaw==0. and elevation==0. and desired_elevation==0.:
		last_update = now
		return false
	if now-last_update<=dt+.00001:
		if yaw!=desired_yaw:
			yaw = yaw_after(dt)
		if elevation!=desired_elevation:
			elevation = elevation_after(dt)
	last_update = now
	var fire_reach: float = float(tank.guns.ground[0])
	var track_reach: float = maxf(fire_reach,tank.vision_range) if recon else fire_reach
	var up := tank.up
	target_distance = up.angle_to(enemy.up)*Sphere.R if enemy else INF
	var tracking: bool = (
		enemy!=null and enemy.hp>0. and enemy.team!=tank.team
		and enemy.riding<0 and enemy.layer!=Rules.AIR
		and target_distance<=track_reach
	)
	if tracking:
		last_contact = now
		# Tách quân có thể đổi pháp tuyến ngay cả khi xe đứng yên.
		var forward := tank.forward
		if up!=_last_up or forward!=_last_forward:
			_last_up = up
			_last_forward = forward
			_to_local = Sphere.frame(up,forward).transposed()
		var delta: Vector3 = enemy.center()-up*(Sphere.R+tank.altitude)
		var local := _to_local*delta-pivot
		desired_yaw = atan2(local.x,local.z)
		desired_elevation = clampf(atan2(local.y,Vector2(local.x,local.z).length()),min_elevation,max_elevation)
		return target_distance<=fire_reach and absf(angle_difference(yaw,desired_yaw))<=aim_limit
	# Dừng tại hướng cuối ngay khi mất mục tiêu, chỉ về giữa sau thời gian chờ.
	var hold := now-last_contact<IDLE_DELAY
	desired_yaw = yaw if hold else 0.
	desired_elevation = elevation if hold else 0.
	return false
