# Dùng chung quy tắc kỹ năng. Các giá trị không ghi đè lấy từ lớp gốc.
extends "res://battle/skills/skill.gd"

# Cấu hình riêng của cặp Commander và Titan này.
func _init() -> void:
	# Tên ngắn hiển thị trong menu và trên nút kỹ năng.
	title = "Giáp cơ động"
	# Nội tại khi biến hình. Nhân tốc độ gốc với 1,55 (tăng 55%).
	speed_factor = 1.55
	# Chỉ nhận 78% sát thương, tương đương giảm 22%.
	damage_taken = 0.78
