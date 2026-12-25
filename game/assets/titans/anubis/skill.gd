# Dùng chung quy tắc kỹ năng. Các giá trị không ghi đè lấy từ lớp gốc.
extends "res://battle/skills/skill.gd"

# Cấu hình riêng của cặp Commander và Titan này.
func _init() -> void:
	# Tên ngắn hiển thị trong menu và trên nút kỹ năng.
	title = "Hút điện"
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
	# Phe được đánh số 0 và 1. Lấy kho điện của phe đối diện.
	var enemy = sim.sides[1-cmd.team]
	# Hút tối đa 140 điện, không vượt số điện còn trong kho địch.
	var amount := minf(140.0,enemy.power)
	# Trừ điện đối phương rồi cộng vào kho phe mình, có giới hạn sức chứa.
	enemy.power -= amount
	sim.sides[cmd.team].power += amount
	# Thành công. Game tự phát hoạt ảnh kỹ năng và bắt đầu hồi chiêu.
	return ""
