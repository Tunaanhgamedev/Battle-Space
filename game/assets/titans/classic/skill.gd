# Dùng chung quy tắc kỹ năng. Các giá trị không ghi đè lấy từ lớp gốc.
extends "res://battle/skills/skill.gd"

# Cấu hình riêng của cặp Commander và Titan này.
func _init() -> void:
	# Tên ngắn hiển thị trong menu và trên nút kỹ năng.
	title = "Tên lửa tầm xa"
	# Người chơi bấm nút rồi chọn một điểm trên hành tinh.
	mode = Mode.POINT
	# Cấp Commander tối thiểu để mở khóa.
	level = 3
	# true chỉ dùng ở dạng Titan. false cho phép cả hai dạng.
	titan_only = false
	# Thời gian hồi sau khi thành công, tính bằng giây trong trận.
	cooldown = 60.0

# sim là trận đấu, cmd là đơn vị thi triển. Điểm chọn là vector đơn vị trên mặt cầu.
func cast(sim, cmd, point: Vector3) -> String:
	# Tầm và bán kính lấy từ rules.gd. Ghi điểm rơi, thời điểm nổ sau 6 giây.
	sim.strikes.append({"team":cmd.team,"up":point,"due":sim.time+6.0})
	# Phát hiệu ứng bay từ tâm Commander tới mặt đất.
	sim.strike.emit(cmd.center(),sim.terrain.surface(point),cmd.team)
	# Nếu đổi thời gian bay, cập nhật cả thông báo và hoạt ảnh trong presentation.gd.
	sim.message.emit("Đã phóng tên lửa. Còn 6 giây tới mục tiêu.")
	# Thành công. Game tự phát hoạt ảnh kỹ năng và bắt đầu hồi chiêu.
	return ""
