# Dùng chung quy tắc kỹ năng. Các giá trị không ghi đè lấy từ lớp gốc.
extends "res://battle/skills/skill.gd"

# Cấu hình riêng của cặp Commander và Titan này.
func _init() -> void:
	# Tên ngắn hiển thị trong menu và trên nút kỹ năng.
	title = "Sát thương vùng"
	# Tự kích hoạt cho cả hai phe khi đã thành Titan cấp 5.
	mode = Mode.AUTO
	# Thời gian hồi sau khi thành công, tính bằng giây trong trận.
	cooldown = 12.0
	# Tầm tìm địch hoặc chọn điểm (m). Đặt số dương khi gọi nearby().
	reach = 65.0

# sim là trận đấu, cmd là đơn vị thi triển. Điểm chọn là vector đơn vị trên mặt cầu.
func cast(sim, cmd, _point: Vector3) -> String:
	# Tìm địch trong tầm. Nếu chưa có địch, thử lại sau 1 giây và chưa tính hồi chiêu.
	var enemies := nearby(sim,cmd)
	if enemies.is_empty():
		return "Không có mục tiêu."
	# Đếm số địch đã trúng đòn trong lần dùng này.
	var hits := 0
	for target in enemies:
		# Lấy địch đầu tiên làm tâm, bỏ qua mục tiêu cách tâm hơn 18 m.
		if sim.Rules.dist(enemies[0].up,target.up) > 18.0:
			continue
		# Gây 140 sát thương cơ bản cho từng mục tiêu hợp lệ.
		sim._impact(target,140.0)
		hits += 1
		# Dừng khi trận kết thúc hoặc đã đánh trúng 6 mục tiêu.
		if sim.winner >= 0 or hits >= 6:
			break
	# Thành công. Game tự phát hoạt ảnh kỹ năng và bắt đầu hồi chiêu.
	return ""
