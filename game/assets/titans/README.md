# Thay Commander và Titan

## Thêm Titan mới

1. Sao chép cả thư mục [Titan_Template](../../../Titan_Template) từ gốc dự án vào `game/assets/titans/`. Mẫu nằm ngoài Godot để tránh sao chép mã UID và thông tin import.
2. Đổi tên bản sao, ví dụ `Atlas`. Game lấy tên thư mục để hiển thị và giữ nguyên chữ hoa trong đường dẫn. Tránh tên trùng, tên bắt đầu bằng dấu chấm hoặc gạch dưới và tên dành riêng `Titan_Template`.
3. Thay hai ảnh PNG và hai GLB chứa hoạt ảnh. Mẫu dùng sẵn cặp Zeus để có thể chạy ngay. Sửa `skill.gd` trong bản sao khi đã có ý tưởng.
4. Mở Godot, đợi nhập tài nguyên xong và chạy lại game. Game tự tìm thư mục có `skill.gd` kế thừa trực tiếp `res://battle/skills/skill.gd`. Các Titan mới nằm sau chín lựa chọn cũ, theo thứ tự tên thư mục. Không cần sửa danh sách đăng ký.

## Đòn thường của Titan

Trong `_init()` của `skill.gd`, đặt `attack_mode` theo bảng dưới. Cấu hình áp dụng cho cả người chơi và AI sau khi biến hình. Commander giữ vũ khí gốc.

| Giá trị | Hành vi |
| --- | --- |
| `AttackMode.HYBRID` (mặc định) | Đánh trực tiếp mục tiêu mặt đất hoặc mặt nước trong `melee_range`, bắn khi xa hơn. Vẫn bắn máy bay. |
| `AttackMode.RANGED_ONLY` | Luôn bắn, kể cả khi áp sát. Classic dùng chế độ này. |
| `AttackMode.MELEE_ONLY` | Chỉ đánh gần. Lệnh tập trung đưa Titan vào tầm đánh. Không bắn máy bay. |

`melee_range` mặc định là 13 m tính từ tâm đến tâm. Chọn tầm đủ vượt khoảng cách va chạm và nằm trong tầm súng khi dùng HYBRID. Đòn gần dùng chung sát thương và hồi chiêu với súng mặt đất, gây sát thương ngay khi đánh. Thêm clip `melee` để thay chuyển động lao ngắn mặc định.

## Thay tài nguyên

Mỗi cặp có một thư mục riêng trong `game/assets/titans/`. Chọn `classic`, `achilles`, `anubis`, `hades`, `poseidon`, `vigilante`, `thor`, `wukong` hoặc `zeus`. Ví dụ, để thay Commander của Zeus, đặt ảnh ở `zeus/commander.png` và mô hình ở `zeus/commander.glb`. Giữ nguyên các file Titan nếu chỉ thay Commander.

| Tệp trong thư mục | Công dụng |
| --- | --- |
| `commander.png`, `titan.png` | Hai ảnh vuông trong màn chọn. Nên dùng nền trong suốt. |
| `pair.png` | Ảnh ghép tùy chọn, tỷ lệ 16∶9, hiện khi bấm Xem ảnh gốc. |
| `commander.glb`, `titan.glb` | Mô hình 3D có thể kèm hoạt ảnh. Từng dạng thiếu file sẽ dùng mẫu có sẵn. |
| `commander.tscn`, `titan.tscn` | Cảnh Godot thay thế, ưu tiên hơn GLB. Có thể dùng để chỉnh kích thước hoặc hướng. |
| `commander_animations.tres`, `titan_animations.tres` | AnimationLibrary tùy chọn cho mô hình GLB hoặc TSCN **trong cùng thư mục**. Clip trùng tên sẽ thay clip nhúng. |

Sau khi chép file, mở Godot để nhập tài nguyên rồi chạy lại trận. Khi xuất bản hãy đưa tất cả tài nguyên vào bản xuất. Ảnh PNG chỉ đổi hình trên menu.

## Quy ước mô hình và hoạt ảnh

Dùng Node3D làm gốc, trục +Y hướng lên và +Z hướng về phía trước trong Godot. Đặt chân tại gốc, một đơn vị là một mét. Bán kính va chạm của Commander là 3,5 m, Titan là 4,6 m. Đặt tên vật liệu cần đổi màu cho đội đỏ là `BS_Team` (StandardMaterial3D).

Game dùng AnimationPlayer đầu tiên bên trong cảnh. Nếu dùng thư viện ngoài, đường dẫn track phải khớp rig. Dùng hoạt ảnh tại chỗ vì game điều khiển vị trí.

- `idle` đứng yên, `move` di chuyển. Bật lặp cho hai clip này.
- `fire` bắn thường. `fire_ground` và `fire_air` được ưu tiên theo kênh bắn nếu có. `skill` phát khi kích hoạt kỹ năng thành công. Tắt lặp cho các clip này.
- `deploy` trên Commander khi hóa Titan, `fold` trên Titan khi hạ trụ. Có thể dùng tên `transform` thay thế trong mỗi file. Game phát hết clip của dạng hiện tại trong 1,5 giây rồi đổi mô hình.
- Có thể bỏ qua các clip chưa vẽ. Chọn đúng cặp ở menu và chạy thử với `--arsenal --workshop --titan=7` sau dấu `--` để xem Zeus biến hình.

## Kỹ năng

Tám cặp có tên dùng [bảng chiêu Commander và Titan](../../battle/skills/forms.gd). Xem [thông số và luồng kỹ năng](../../battle/skills/BALANCE.md). File `skill.gd` trong thư mục của từng cặp giữ nội tại hoặc chiêu tự động cũ. Chọn Titan và nhấn G để dùng kỹ năng phụ, kể cả Zeus và Classic. File [classic/skill.gd](classic/skill.gd) giữ tên lửa gốc. Các lớp dùng chung quy ước trong [skill.gd](../../battle/skills/skill.gd).

Titan tự thêm bằng thư mục mẫu vẫn dùng `skill.gd` như trước. Nếu muốn dùng cả hai dạng, thêm tên hiển thị vào cả hai bảng trong `forms.gd`, cài đặt mã hiệu ứng trong `powers.gd` và hình ảnh trong `visuals.gd`.

```gdscript
extends "res://battle/skills/skill.gd"

func _init() -> void:
    title = "Tên kỹ năng"
    mode = Mode.POINT
    level = 5
    titan_only = true
    cooldown = 30.0
    reach = 120.0
    minimum = 0.0
    radius = 5.0

func cast(sim, cmd, point: Vector3) -> String:
    # Viết hiệu ứng ở đây. Trả về "" khi thành công.
    return "Chưa cài đặt kỹ năng."
```

`POINT` chọn điểm trên mặt cầu (vector đơn vị), `INSTANT` dùng ngay, `AUTO` do mô phỏng tự kích hoạt cho người chơi, `PASSIVE` áp dụng qua `on_transform(sim, cmd)` khi chuyển sang Titan hoặc hệ số `speed_factor` và `damage_taken`. Hai chế độ chủ động nhận lệnh từ người chơi. AI bị khóa toàn bộ kỹ năng độc quyền. Đặt `titan_only = false` nếu Commander cũng dùng được. Khoảng cách tính bằng mét, hồi chiêu tính bằng giây. Chuỗi lỗi giữ nguyên thời gian hồi. Kỹ năng tự động thất bại thử lại sau một giây.
