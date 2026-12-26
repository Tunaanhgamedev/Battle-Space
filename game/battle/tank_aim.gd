extends RefCounted
## Hướng pháo tính theo thân xe trên mặt cầu. Mô phỏng quyết định lúc bắn
## cả khi xe ngoài màn hình, không phụ thuộc tốc độ vẽ hay mức chi tiết.
const Sphere = preload("res://scripts/simulation.gd")
const Rules = preload("res://battle/rules.gd")
# Trong tank_lod*.glb, +Z hướng trước, Chassis cao 0,56 m, GroundYaw cao thêm 0,84 m.
const MODEL_SCALE := 1.14
const PIVOT := Vector3(0.,1.40,-.06)*MODEL_SCALE
const AIM_LIMIT := deg_to_rad(8.)
const IDLE_DELAY := 2.5
const PITCH_SPEED := deg_to_rad(75.)
const MIN_ELEVATION := deg_to_rad(-8.)
const MAX_ELEVATION := deg_to_rad(18.)

var turret_turn_speed := deg_to_rad(180.)
var yaw := 0.
var elevation := 0.
var desired_yaw := 0.
var desired_elevation := 0.
var last_update := -INF
var last_contact := -INF
var last_shot := -INF

# Mô phỏng và hình ảnh cùng lấy mẫu từ góc hiện tại tới góc đích.
# Khi sang bước kế tiếp, góc cuối của hình ảnh chính là góc đầu của mô phỏng.
func yaw_after(seconds: float) -> float:
	return wrapf(rotate_toward(yaw,desired_yaw,turret_turn_speed*seconds),-PI,PI)

func elevation_after(seconds: float) -> float:
	return move_toward(elevation,desired_elevation,PITCH_SPEED*seconds)

func update(tank,enemy,now: float,dt: float) -> bool:
	if now-last_update<=dt+.00001:
		yaw = yaw_after(dt)
		elevation = elevation_after(dt)
	last_update = now
	var tracking: bool = (
		is_instance_valid(enemy) and enemy.hp>0. and enemy.team!=tank.team
		and enemy.riding<0 and enemy.layer!=Rules.AIR
		and Rules.dist(tank.up,enemy.up)<=tank.guns.ground[0]
	)
	if tracking:
		last_contact = now
		var frame := Sphere.frame(tank.up,tank.forward)
		var delta: Vector3 = enemy.center()-tank.up*(Sphere.R+tank.altitude)
		var local := frame.transposed()*delta-PIVOT
		desired_yaw = atan2(local.x,local.z)
		desired_elevation = clampf(atan2(local.y,Vector2(local.x,local.z).length()),MIN_ELEVATION,MAX_ELEVATION)
		return absf(angle_difference(yaw,desired_yaw))<=AIM_LIMIT
	# Dừng tại hướng cuối ngay khi mất mục tiêu, chỉ về giữa sau thời gian chờ.
	var hold := now-last_contact<IDLE_DELAY
	desired_yaw = yaw if hold else 0.
	desired_elevation = elevation if hold else 0.
	return false
