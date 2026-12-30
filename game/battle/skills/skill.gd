extends RefCounted
## Mỗi phe giữ một bản riêng trong suốt trận.
# PASSIVE là nội tại, AUTO tự dùng khi đủ điều kiện. POINT chọn điểm, INSTANT bấm để dùng ngay.
enum Mode { PASSIVE, AUTO, POINT, INSTANT }
enum AttackMode { RANGED_ONLY, HYBRID, MELEE_ONLY }
var attack_mode := AttackMode.HYBRID
var melee_range := 13.0 # Khoảng cách tâm đến tâm, tính bằng mét.

func configure_attacks(guns: Dictionary) -> void:
	if attack_mode == AttackMode.MELEE_ONLY:
		guns.erase("air")
		guns.ground[0] = melee_range

func uses_melee(distance: float) -> bool:
	return attack_mode != AttackMode.RANGED_ONLY and distance <= melee_range

# Tên ngắn hiển thị trên màn chọn Titan và trong trận.
var title := "Kỹ năng"
# Chọn một chế độ ở trên. Nội tại không có nút bấm.
var mode := Mode.PASSIVE
# Cấp Commander tối thiểu để mở kỹ năng.
var level := 5
# true chỉ cho dùng sau biến hình, false cho cả hai dạng.
var titan_only := true
# Số giây mô phỏng phải chờ sau mỗi lần dùng thành công.
var cooldown := 0.0
# Tầm chọn điểm hoặc tìm địch, tính bằng mét trên mặt cầu.
var reach := 0.0
# Khoảng cách tối thiểu tới điểm chọn (m).
var minimum := 0.0
# Bán kính vòng xem trước (m). Tự viết hiệu ứng trong cast().
var radius := 0.0
# Hệ số tốc độ khi ở dạng Titan. Giá trị 1.0 giữ tốc độ gốc.
var speed_factor := 1.0
# Tỷ lệ sát thương nhận vào khi ở dạng Titan. Ví dụ 0.8 là giảm 20%.
var damage_taken := 1.0

# Chỉ hai chế độ chủ động mới cần nút trên giao diện.
func active() -> bool:
	return mode == Mode.POINT or mode == Mode.INSTANT

# Kiểm tra phe người chơi, cấp, dạng hiện tại và thời gian chuyển dạng.
func unlocked(cmd) -> bool:
	return cmd.team == 0 and cmd.level >= level and (not titan_only or cmd.titan) and cmd.transition == 0

# Chạy khi hoàn tất biến thành Titan. sim là trận đấu, cmd là Commander của phe này.
func on_transform(_sim, _cmd) -> void:
	pass

# Trả chuỗi rỗng khi thành công. Chuỗi khác rỗng báo lỗi, AUTO sẽ thử lại sau 1 giây.
func cast(_sim, _cmd, _point: Vector3) -> String:
	return "Chưa cài đặt kỹ năng."

# Tìm địch trong reach, bỏ qua lính đang ngồi trên phương tiện.
func nearby(sim, cmd) -> Array:
	var enemies := []
	for body in sim.bodies.values():
		if body.team != cmd.team and not body.hidden and body.riding < 0 and sim.Rules.dist(body.up,cmd.up) < reach:
			enemies.append(body)
	return enemies
