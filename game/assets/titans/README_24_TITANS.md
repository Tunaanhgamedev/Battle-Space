# 24 Titan và Commander

Mỗi thư mục mang tên mã của một Titan, ví dụ `ra/` hoặc `guan_yu/`. Game ưu tiên mô hình, hoạt ảnh, ảnh và các mức chi tiết trong thư mục đó. Game nạp kỹ năng từ `skills/skill.gd` và `skill.json`. Sau khi thay tài nguyên, đợi Godot nhập xong rồi chạy lại game.

| Tệp | Nội dung |
| --- | --- |
| `commander.glb`, `titan.glb` | Mô hình LOD0, giữ nguyên hoạt ảnh nhúng nếu có |
| `commander.png`, `titan.png` | Ảnh chọn nhân vật và biểu tượng kỹ năng |
| `pair.png` | Ảnh cặp khi chọn xem ảnh gốc |
| `mounted.png`, `flight.png` | Biểu tượng khi đổi dạng tương ứng |
| `<dạng>_animations.tres` | AnimationLibrary tùy chọn cho từng dạng. Clip trùng tên được ưu tiên hơn clip nhúng |
| `skill.json` | Toàn bộ cấu hình của nhân vật, gồm kỹ năng Commander, Titan và dạng phụ nếu có |
| `skills/skill.gd` | Script riêng của Titan, nạp `../skill.json` và kế thừa `skill_package.gd` dùng chung |
| `assets.json` | Tên mã, nguồn JSON, bảng LOD, tên clip nhúng và các điểm gắn VFX đã khai báo |
| `*_lod1.glb`, `*_lod2.glb` | Mức chi tiết trung bình và xa. Thiếu mức nào thì dùng GLB không hậu tố của cùng dạng |

Quan Vũ và Thánh Gióng có thêm `mounted.glb`. Quetzalcoatl có `flight.glb`. Cleopatra có `scarab_drone.glb` và các LOD của drone. Danh sách clip rỗng nghĩa là mô hình gốc không chứa hoạt ảnh. Danh sách điểm gắn VFX rỗng nghĩa là không có điểm gắn riêng trong bảng cấu hình.

## Tài nguyên dự phòng

Game tìm tệp theo tên trong bảng. `assets.json` là bản kê khi đóng gói. Ví dụ, nếu thiếu `commander_lod2.glb`, game thử `commander.glb` rồi mới tìm mô hình cũ trong `game/assets/robots/hq_<slug>/`. Khi chuyển mức chi tiết, game chờ thao tác biến hình hoặc hoạt ảnh một lần kết thúc. Nếu hai mức dùng chung một GLB, game giữ nguyên model đang hiển thị.

Ảnh chân dung và ảnh dạng phụ còn có nguồn dự phòng trong `game/assets/portraits/`. Ảnh cặp còn có nguồn dự phòng trong `game/assets/pairs/` và `art/renders/titan/`. Giữ các nguồn này khi thay tệp trong gói. Chín Titan cũ vẫn theo quy ước trong `README.md`.

## Đọc kỹ năng trong Godot

```gdscript
var ra = preload("res://assets/titans/ra/skills/skill.gd").new()
var commander = ra.create_skill("commander")
var top = ra.create_skill("titan", 1)
var secondary = ra.create_skill("titan", 2)
```

Mỗi lần gọi `create_skill()` tạo một đối tượng riêng. Giữ đối tượng cho từng ô trong trận để thời gian hồi được duy trì. Dạng `mounted` và `flight` cũng dùng ô 1 và 2. Hàm trả về `null` nếu nhân vật không có dạng hoặc ô đó.

`transformation()` trả về cấu hình biến hình hoặc từ điển rỗng. `config()` trả về bản sao đầy đủ, gồm cả dữ liệu nội tại và VFX. Mã riêng có thể đặt trong `skills/skill.gd`. Gói được dùng chung giữa các phe, nên giữ trạng thái từng trận và thời gian hồi trong đối tượng kỹ năng.

## Đăng ký và thứ tự

Danh sách `PACKAGES` trong `game/battle/skills/titan_skill_config.gd` nạp từng script theo thứ tự 01–24. Giữ nguyên thứ tự để không đổi chỉ số nhân vật. Ba tệp nhóm JSON ghi trong `assets.json` được giữ để đối chiếu. Game không còn đọc kỹ năng từ ba tệp đó.

Giữ script của 24 Titan trong thư mục con `skills/`. Bộ quét `skill.gd` cấp gốc bỏ qua tên mã và tên hiển thị của các gói đã đăng ký. Chín Titan cũ vẫn dùng cấu trúc ban đầu.
