# Dùng chung quy tắc kỹ năng. Các giá trị không ghi đè lấy từ lớp gốc.
extends "res://battle/skills/skill.gd"

# Cấu hình riêng của cặp Commander và Titan này.
func _init() -> void:
	# Tên ngắn hiển thị trong menu và trên nút kỹ năng.
	title = "Vượt biển"

# Chạy một lần sau khi biến thành Titan. sim là trận đấu, cmd là đơn vị sở hữu kỹ năng.
func on_transform(sim, cmd) -> void:
	# Dùng lớp di chuyển trên không để vượt biển. Khi hạ trụ, game tự trả về lớp mặt đất.
	cmd.layer = sim.Rules.AIR
