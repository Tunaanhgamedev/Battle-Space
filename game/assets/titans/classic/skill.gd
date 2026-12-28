# Dùng chung quy tắc kỹ năng. Các giá trị không ghi đè lấy từ lớp gốc.
extends "res://battle/skills/skill.gd"

# Tên lửa riêng của Classic không dùng kho đạn hay tài nguyên của xưởng.
const DAMAGE := 2000.
const FLIGHT_SECONDS := 6.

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
	cooldown = 30.0

# sim là trận đấu, cmd là đơn vị thi triển. Điểm chọn là vector đơn vị trên mặt cầu.
func cast(sim, cmd, point: Vector3) -> String:
	# Tầm và bán kính lấy từ rules.gd. Mô phỏng và hiệu ứng dùng chung thời gian bay.
	sim.schedule_strike(cmd,point,FLIGHT_SECONDS,DAMAGE)
	# Thành công. Game tự phát hoạt ảnh kỹ năng và bắt đầu hồi chiêu.
	return ""
