# Dùng chung quy tắc kỹ năng. Các giá trị không ghi đè lấy từ lớp gốc.
extends "res://battle/skills/skill.gd"

# Cấu hình riêng của cặp Commander và Titan này.
func _init() -> void:
	# Tên ngắn hiển thị trong menu và trên nút kỹ năng.
	title = "Chắn và phản đòn"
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
	# Bảo vệ trong 5 giây. Giảm sát thương và phản đòn được xử lý trong state.gd theo guard_until.
	cmd.guard_until = sim.time + 5.0
	# Thành công. Game tự phát hoạt ảnh kỹ năng và bắt đầu hồi chiêu.
	return ""
