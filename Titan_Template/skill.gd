# Dùng chung quy tắc kỹ năng. Các giá trị không ghi đè lấy từ lớp gốc.
extends "res://battle/skills/skill.gd"

# Cấu hình riêng của cặp Commander và Titan này.
func _init() -> void:
	# Đòn thường sau biến hình. Có thể chọn RANGED_ONLY hoặc MELEE_ONLY.
	attack_mode = AttackMode.HYBRID
	melee_range = 13.0
	# Tên ngắn hiển thị trong menu và trên nút kỹ năng.
	title = "Chưa có kỹ năng"
	# Nội tại. Đổi thành Mode.AUTO để tự dùng, Mode.POINT để chọn điểm hoặc Mode.INSTANT để bấm dùng ngay.
	mode = Mode.PASSIVE
	# Cấp Commander tối thiểu để mở khóa.
	level = 5
	# true chỉ dùng ở dạng Titan. false cho phép cả hai dạng.
	titan_only = true
	# Thời gian hồi sau khi thành công, tính bằng giây trong trận.
	cooldown = 0.0
	# Tầm tìm địch hoặc chọn điểm (m). Đặt số dương khi gọi nearby().
	reach = 0.0
	# Khoảng cách tối thiểu khi chọn điểm (m).
	minimum = 0.0
	# Vòng xem trước vùng ảnh hưởng (m). Tự xử lý mục tiêu trong cast().
	radius = 0.0

# Chạy một lần sau khi biến thành Titan. sim là trận đấu, cmd là đơn vị sở hữu kỹ năng.
func on_transform(_sim, _cmd) -> void:
	# Thay pass bằng hiệu ứng nội tại. Dấu gạch dưới đánh dấu tham số chưa dùng.
	pass

# sim là trận đấu, cmd là đơn vị thi triển. Điểm chọn là vector đơn vị trên mặt cầu.
func cast(_sim, _cmd, _point: Vector3) -> String:
	# POINT nhận điểm trên mặt cầu. AUTO và INSTANT nhận Vector3.ZERO.
	# Thay dòng return bên dưới bằng hiệu ứng rồi trả về "" để tính hồi chiêu.
	# Trả về thông báo lỗi nếu chưa thể dùng. AUTO sẽ thử lại sau 1 giây.
	return "Chưa có kỹ năng."
