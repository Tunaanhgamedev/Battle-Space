# Dùng chung quy tắc kỹ năng. Các giá trị không ghi đè lấy từ lớp gốc.
extends "res://battle/skills/skill.gd"

# Cấu hình riêng của cặp Commander và Titan này.
func _init() -> void:
	# Tên ngắn hiển thị trong menu và trên nút kỹ năng.
	title = "Phân thân"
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
	# Lấy quân số và hàng chờ sản xuất của phe mình.
	var base = sim.sides[cmd.team]
	# Tạo tối đa hai phân thân mỗi lần kích hoạt.
	for j in 2:
		# Không chiếm phần quân số đã dành cho lính đang chờ sản xuất.
		if base.units.size()+base.queued >= sim.Rules.LIMIT:
			break
		# Tìm chỗ trống quanh Titan theo kích thước lính mã 3 (Gemini).
		var pos: Vector3 = sim._rally_point(cmd,3)
		if pos.is_zero_approx():
			break
		# Tạo đơn vị, đánh dấu phân thân rồi báo giao diện đổi sang mô hình Titan.
		var uid: int = sim._spawn(cmd.team,3,pos)
		sim.bodies[uid].illusion = true
		sim.changed.emit(uid)
		# Phân thân tồn tại 10 giây. Danh sách clones giúp game thu hồi đúng hạn.
		sim.bodies[uid].expiry = sim.time+10.0
		sim.clones.append(uid)
	# Thành công. Game tự phát hoạt ảnh kỹ năng và bắt đầu hồi chiêu.
	return ""
