# Battle Space · Robot Division 01

Năm robot chiến đấu trong [cảnh Blender](blender/BattleSpace_Robots.blend) được dựng từ hình học tự thiết kế cho Battle Space. [Ảnh đội hình 4K](renders/BattleSpace_Lineup.png) dùng bố cục trưng bày. Kích thước và tỉ lệ trong các [GLB](../game/assets/robots/) dùng mét.

## Danh mục và nguồn gốc

| Mã | Robot | Vai trò | Tam giác LOD0 / LOD1 / LOD2 | Nguồn hình học |
| --- | --- | --- | --- | --- |
| BS-01 | Vanguard | Xạ thủ hai chân đối đất | 3588 / 1384 / 456 | [walkers.py](blender/sources/walkers.py) |
| BS-02 | Skyguard | Bánh xích phòng không | 3544 / 1364 / 368 | [flight.py](blender/sources/flight.py) |
| BS-03 | Earthbreaker | Pháo binh bốn chân đối đất | 4364 / 1800 / 536 | [walkers.py](blender/sources/walkers.py) |
| BS-04 | Gemini | Lướt sát đất, đối đất và phòng không độc lập | 3224 / 1364 / 404 | [flight.py](blender/sources/flight.py) |
| BS-05 | Falcon | Drone bay tấn công mặt đất | 2364 / 1116 / 412 | [flight.py](blender/sources/flight.py) |

- Mỗi dòng bao gồm ba mức GLB, hoạt ảnh khớp cứng, ảnh PNG phối cảnh và ảnh PNG nhìn từ trên trong [individual](renders/individual/). Hậu tố `_top` chỉ góc nhìn chiến thuật. Cả hai loại ảnh đều có nền trong suốt, 2048 × 2048 px.
- Khung, vật liệu, màu, biểu tượng chữ V, hoạt ảnh, sân trưng bày, ánh sáng và script tích hợp được tạo cho dự án bằng Codex và Blender 5.0.1. [forge.py](blender/sources/forge.py) định nghĩa các khối và khớp. [studio.py](blender/sources/studio.py) và [hangar.py](blender/sources/hangar.py) tạo cảnh và ảnh render bằng Cycles. Chữ của sân dùng Bfont tích hợp của Blender. Không phân phối file phông rời.
- Nguồn định hướng thiết kế là [spec.md](../spec.md), [Planetary Annihilation](https://planetaryannihilation.com/) và [trang GitHub của hãng](https://github.com/planetary-annihilation). Không nhập model, hình ảnh, texture, âm thanh, logo hay mã từ trò chơi hoặc kho của hãng.
- **Trạng thái cấp phép**. Bộ file được tạo riêng cho Battle Space. Chủ dự án chưa chỉ định giấy phép phát hành lại cho bên thứ ba. Hồ sơ này ghi lại quá trình tạo tài sản, không xác nhận đăng ký bản quyền, quyền độc quyền hoặc tình trạng nhãn hiệu của các tên.

## Xem và sửa trong Blender

Mở file bằng Blender 5.0.1. Nhấn nút **Play** trên Timeline để xem các chuyển động mẫu ở 24 khung hình/giây. Dùng biểu tượng con mắt trong Outliner để ẩn các collection khác khi xem riêng một robot. Bật **Show Overlays** trong 3D Viewport để xem các điểm xoay.

| Khung | Tên clip GLB | Chuyển động |
| --- | --- | --- |
| 1–49 | `idle_loop` | Cảm biến, radar, động cơ hoặc lơ lửng |
| 61–85 | `move_loop` | Đi, lăn bánh, lướt hoặc nghiêng cánh tại chỗ |
| 97–109 | `fire_ground` | Giật nòng đối đất |
| 121–137 | `fire_air` | Giật hai bệ phóng luân phiên |

File Blender chứa năm mẫu LOD0 với bộ phận chỉnh sửa độc lập. Mỗi bộ phận gồm nhiều mảnh hình học, dùng Select Linked trong Edit Mode để chọn một mảnh. Toàn bộ ba LOD được dựng từ cùng nguồn Python. Khung 1 và **F12** cho ảnh đội hình. Màu phe được điều khiển bằng vật liệu `BS_Team`. `BS_Alloy` dùng thuộc tính màu đỉnh `Tint`, còn `BS_Optic` là đèn. Một số mẫu LOD2 lược bỏ đèn.

## Sử dụng trong Godot 4.8

Chép thư mục `game/assets/robots` vào `res://assets/robots` của dự án Godot. Đặt gốc model ở mặt đất, riêng Falcon cần được đặt tại độ cao bay. Trục trước trong Blender là −Y. GLB trong Godot có trục trước +Z, hướng lên +Y. Dùng hướng xuyên tâm của hành tinh làm trục lên. Chọn LOD theo khoảng cách ở lớp hiển thị game.

```gdscript
const RobotVisual = preload("res://assets/robots/robot_visual.gd")
const GEMINI = preload("res://assets/robots/gemini/gemini_lod0.glb")
var robot

func _ready():
    robot = RobotVisual.new(GEMINI)
    add_child(robot.model)
    robot.set_team_color(Color("ea4133"))
    robot.set_moving(true)
    robot.fire(&"ground")
    robot.fire(&"air")
```

- [robot_visual.gd](../game/assets/robots/robot_visual.gd) tách thao tác bắn khỏi di chuyển. Godot có thể rút gọn tên thành `idle` và `move` khi nhập. Script nhận cả hai cách đặt tên và loại các khóa tư thế tĩnh do trình nhập thêm vào clip bắn.
- Dùng `model.find_child("GroundYaw", true, false)` hoặc `AirYaw` để điều khiển góc phương vị quanh Y. Dùng `GroundPitch` hoặc `AirPitch` để nâng hạ quanh X. Giữ góc nghỉ từng mẫu. Các điểm xuất đạn có tiền tố `GroundMuzzle` hoặc `AirMuzzle` và hậu tố L/R khi có hai điểm. Hướng bắn lấy theo `global_transform.basis.z.normalized()`.
- Mặc định người chơi màu xanh. Hàm đổi màu chỉ thay vật liệu trên phiên bản được chọn. `fire` trả về `false` khi robot không có hệ vũ khí tương ứng. Sát thương, đạn, chọn mục tiêu, va chạm, độ cao bay và di chuyển trên mặt cầu thuộc giai đoạn gameplay.

## Dựng lại từ mã nguồn

Chạy trong PowerShell từ thư mục dự án. Lệnh tạo lại sẽ thay thế các sản phẩm cùng tên. Lưu bản sao trước khi chạy nếu đã chỉnh sửa file Blender thủ công. [build.py](blender/sources/build.py) chạy trong phiên Blender nền độc lập.

```powershell
$blender = 'I:\Blender\blender.exe'
$build = 'art/blender/sources/build.py'
& $blender --background --factory-startup --python-exit-code 1 --python $build -- --mode export
& $blender --background --factory-startup --python-exit-code 1 --python $build -- --mode portraits --size 2048 --samples 6
& $blender --background --factory-startup --python-exit-code 1 --python $build -- --mode lineup --size 3840 --samples 6
```

Dùng `--mode save` để chỉ lưu Blender, hoặc `--mode deck --size 1088 --samples 3` để xem nhanh ảnh đội hình. Với `portraits` và `export`, dùng `--units 24` để chọn riêng Skyguard và Gemini. [export.py](blender/sources/export.py) xuất hình học bằng trình glTF của Blender, sau đó ghi từng kênh hoạt ảnh từ cùng dữ liệu khớp với cảnh nguồn.

## Hạm đội và Titan

[Bộ Blender thứ hai](blender/BattleSpace_Fleet.blend) chứa bốn robot mặt nước Barracuda, Manta, Leviathan, Kraken cùng Commander và Titan. [Ảnh đội hình](renders/fleet.png) và sáu ảnh giao diện trong [portraits](../game/assets/portraits/) được kết xuất từ hình học gốc của dự án. Mỗi mẫu có GLB ở ba mức chi tiết. Hai dạng Commander dùng các hoạt ảnh khớp `deploy` và `fold` dài 1,5 giây. Drone, bến tàu, giàn khai thác và công trình do [Godot dựng bằng hình học](../game/battle/structures.gd).

Lệnh tạo lại bộ thứ hai trong Blender 5 sẽ ghi lại tệp Blender, GLB và ảnh của bộ này.

```powershell
& 'I:\Blender\blender.exe' --background --factory-startup --python-exit-code 1 --python 'art/blender/sources/fleet.py'
```

## Công trình, phương tiện và Titan

Bộ [BattleSpace_Expansion.blend](blender/BattleSpace_Expansion.blend) gồm 10 công trình, 10 phương tiện và 8 Titan. Các mô hình low-poly được dựng từ các khối hình bằng [expansion.py](blender/sources/expansion.py). Godot ghép lưới theo từng phe, dùng ba mức chi tiết và đổi vật liệu Team. Các lưới tĩnh dùng khi nhìn xa hoặc khi đông quân. Bộ hoạt ảnh gần nằm trong [BattleSpace_Motion.blend](blender/BattleSpace_Motion.blend), xuất bằng [motion.py](blender/sources/motion.py).

28 thẻ PNG trong [expansion](../game/assets/expansion/) lấy từ thư mục ảnh do người dùng cung cấp. Ảnh ghi Zues dùng tên Zeus trong trò chơi. Ba ảnh form và bảng tổng hợp chiến cơ được giữ ngoài dự án. Quyền sử dụng hình ảnh gốc chưa được kiểm chứng độc lập.

Chạy từ thư mục dự án để xuất lại tệp Blender và 84 tệp GLB. Lệnh này sẽ ghi đè mô hình đã xuất. Ảnh PNG độc lập với bước xuất.

```powershell
blender --background --factory-startup --python-exit-code 1 --python art/blender/sources/expansion.py
godot --headless --path game --import
```

## Các dạng Commander

[command_variants.py](blender/sources/command_variants.py) dựng lại Commander gốc từ fleet.py và tạo bảy biến thể trụ từ commander_hq.py. Zeus dùng [Command HQ](blender/BattleSpace_CommandHQ.blend) và [Zeus](blender/BattleSpace_Zeus.blend). Khi xuất toàn bộ fleet.py, xuất tiếp commander_hq.py để phục hồi đúng tệp commander_lod của Zeus. Bản gốc có tên tài nguyên classic để tránh trùng đường dẫn.
