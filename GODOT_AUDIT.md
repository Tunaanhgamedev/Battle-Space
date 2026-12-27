# Kiểm toán Battle Space: Titans trên Godot 4.8

**PARTIALLY VERIFIED** · Nhánh `main` · Mốc Git `cb3ef95` · Windows x64 · Godot `4.8.stable.official.6b1d9928d`

## 1. Phạm vi

Rà soát bản làm việc hiện có, sửa lỗi có thể kiểm chứng và đo chi phí mô phỏng. Trước khi sửa, Git liệt kê 244 tệp đang thay đổi, gồm 238 tệp nhập tài nguyên và 6 script trận đấu. Bản đối chiếu là bản sao thư mục `game` ở thời điểm bắt đầu, bao gồm cả phần người dùng đang làm. Không đổi cân bằng, thông số đồ họa, bản đồ, nội dung 3D, plugin hoặc cấu hình dự án. Không commit.

## 2. Kiến trúc và luồng thực thi

| Thành phần | Vai trò và phụ thuộc |
|---|---|
| `game/project.godot` | Mở `battle/duel.tscn`, dùng GL Compatibility, trần 90 FPS, khung thiết kế 1440 × 810. Không khai báo Autoload, Input Map riêng hay plugin biên tập. |
| `battle/duel.gd`, `scripts/controls.gd`, `scripts/orbit.gd` | Nhận phím, chuột, chạm và các hành động mũi tên mặc định. Menu → chọn điểm hạ cánh → trận đấu → tạm dừng hoặc kết thúc. Bãi tập `range.tscn` chuyển cảnh hai chiều bằng đường dẫn khi chạy. |
| `battle/state.gd`, `rules.gd`, `opponent.gd` | Mô phỏng theo bước 0,05 giây từ vòng vật lý. Mỗi phe có tài nguyên, công trình và đơn vị. AI lập kế hoạch theo chu kỳ 0,85 giây. ID thực thể nối lệnh, trạng thái và hình ảnh. |
| `atlas.gd`, `navigation.gd`, `harbor.gd`, `planet0.res` đến `planet3.res` trong `game/battle` | Địa hình cầu, AStar3D, phép thử mặt đất và nước, tìm bờ, luồng xuất tàu và ô neo. Mô phỏng va chạm bằng bán kính và lưới không gian. GDExtension `BattleSpatial` phục vụ Windows x64, có đường xử lý GDScript khi không dùng DLL. |
| `presentation.gd`, `structures.gd`, `scripts/unit_art.gd` | Tiếp nhận tín hiệu tạo, xóa, đổi dạng, bắn và trúng đòn. Tạo model, LOD, MultiMesh và hiệu ứng ở các nhánh Units và Effects. |
| `battle/skills`, `assets/titans`, `assets/robots` | Kỹ năng riêng từng dạng, hiệu ứng, clip hoạt ảnh. Mốc sát thương Vanguard do mô phỏng quyết định. `burst.tscn` cung cấp hiệu ứng hạt. |
| `battle/hud.gd`, `scripts/interface.gd`, `scripts/sound.gd` | HUD 2D trong CanvasLayer, thẻ công trình, chọn mục tiêu, thanh tài nguyên. Âm thanh tổng hợp tại chỗ, tối đa 10 bộ phát. |
| `tools/test_economy.gd`, `tools/skirmish.gd`, `battle/broadcast.gd` | Kiểm tra kinh tế, ra lệnh từng bước, chạy AI đối đầu. Không cài thêm bộ khung kiểm thử. |

Kiểm kê bên trong dự án có 61 GDScript, 3 cảnh, 7 shader, 4 tài nguyên hành tinh, 216 GLB và 86 PNG. Khi rà đường dẫn tĩnh, ảnh riêng của xưởng lính là tài nguyên duy nhất được tham chiếu chưa có trên đĩa. Việc rà chuỗi tĩnh không bao quát mọi đường dẫn được ghép khi chạy. Không thấy cơ chế lưu trận, RPC, xác thực hoặc chế độ mạng trong mã đã kiểm tra.

## 3. Phát hiện, thứ tự sửa và cách xác minh

| Mức | Phát hiện và nguyên nhân | Can thiệp và kiểm chứng |
|---|---|---|
| Cao | HUD gọi `load()` với ảnh xưởng chưa có ngay khi mở menu. Godot vẫn trả mã thoát 0. Bảng chân dung cũ còn dùng chung các khóa số từ 35 trở lên cho Titan và đơn vị. | Tách đường nạp chân dung Titan. Kiểm tra tài nguyên tùy chọn, dùng thẻ Vanguard có sẵn khi thiếu. Khởi động lại và xem khung hình trang 2 trên Vulkar. |
| Cao đối với công cụ mô phỏng | `ore 999` truy cập ngoài mảng, phát sinh lỗi GDScript trước khi tới `quit` và làm tiến trình chờ mãi. Một số lệnh đọc đối số thứ hai vô điều kiện. | Kiểm tra số lượng, kiểu, chỉ số vỉa và số hữu hạn trước khi cập nhật trạng thái. Chạy chuỗi sai xen với lệnh đúng và xác nhận điểm đang chọn được giữ nguyên. |
| Trung bình | Nếu nguồn phóng biến mất giữa hai sự kiện chuột, thao tác phóng có thể đọc `selected[0]` khi danh sách rỗng. | Tra lại thực thể, phe và loại vũ khí trước khi đổi chế độ ngắm. Đã kiểm tra mã và biên dịch. Cần tái hiện chính xác bằng chuột. |
| Trung bình | Camera tra node mặt trời từng khung, thao tác đặt mỏ nội suy lại 480 điểm vốn đã lưu theo trận, quân chờ đi qua xử lý di chuyển và bắn dù không có mục tiêu. | Lưu node khi dựng hành tinh, dùng chung tọa độ HUD, rút ngắn vòng xử lý đơn vị chờ. Giữ kiểm tra tháp pháo, thời gian nạp, phân thân và trạng thái thoát xưởng. Đối chiếu số phát bắn và thời điểm kỹ năng cùng seed. |
| Trung bình | Khi thoát mô phỏng nhanh, một lượt báo còn 5 đối tượng. Trong 8 lần lặp với log chi tiết có 1 lượt còn 2 AudioStreamWAV và 4 AudioStreamPlaybackWAV. | Bỏ khởi tạo âm thanh khi cả màn hình và bộ trộn chạy headless/Dummy, trừ lúc xuất phim. Lặp lại 8 lần và đo âm lượng phim. |
| Thấp | Bộ đếm nâng cấp 3D lấy lượng công việc còn lại, tốc độ hỗ trợ và điện hiển thị riêng. Thời gian thực có thể khác khi hệ số thay đổi. | Ghi nhận để đánh giá giao diện sau. Chưa thay công thức nâng cấp. |

## 4. Các tệp thay đổi trong lượt kiểm toán

| Đường dẫn từ gốc Git | Thay đổi |
|---|---|
| [game/battle/hud.gd](game/battle/hud.gd) | Nạp ảnh của Titan và đơn vị riêng. Dùng thẻ được lớp cha nạp khi xưởng chưa có ảnh. |
| [game/battle/duel.gd](game/battle/duel.gd) | Quản lý tham chiếu KeyLight theo vòng đời hành tinh, tái sử dụng tọa độ quặng, xác thực nguồn phóng. |
| [game/battle/state.gd](game/battle/state.gd) | Bỏ công việc thừa của quân chờ, loại bộ đếm đã hết hạn. |
| [game/scripts/sound.gd](game/scripts/sound.gd) | Tránh tạo âm thanh trong mô phỏng không có đầu ra. Bảo vệ thao tác phát khi danh sách trống. |
| [tools/skirmish.gd](tools/skirmish.gd) | Xác thực tham số và bỏ qua dòng trống trong chuỗi lệnh. |
| [GODOT_AUDIT.md](GODOT_AUDIT.md) | Bản đồ kiến trúc, các thay đổi, kết quả đo, giới hạn và cách chạy lại. |

## 5. Kiểm thử

**Đã đạt**

- 61/61 script trò chơi qua `--check-only`. Kiểm tra riêng công cụ skirmish, nhập tài nguyên, chạy editor headless và khởi động cảnh chính. Nhập tài nguyên trên bản sao để giữ các tệp .import trong thư mục làm việc.
- 20/20 kiểm tra kinh tế và drone đạt. Nhà máy đang nâng cấp giữ Earthbreaker trong hàng đợi khi thiếu điện. Khi đạt cấp 2, đơn vị ra xưởng, hàng đợi về 0. Hủy một lệnh rồi phá nhà máy còn một lệnh đưa số quân chờ từ 2 xuống 1 và 0. Lệnh sản xuất sau khi phá bị từ chối.
- Các chỉ số mỏ −1, 480 và 999 bị từ chối. Chỉ số 479 hợp lệ vẫn là điểm đang chọn sau lệnh sai. Vỉa đã xây mỏ bị từ chối khi thử xây lại. Xử lý đúng hai trường hợp Commander bị hạ bằng lệnh mô phỏng, người thắng là đối phương và lệnh xây tiếp theo bị từ chối.
- Khởi chạy bãi tập chung, xe tăng trên đồi, Vanguard, kho mẫu, trạm sửa chữa và hai chế độ xem trước bến tàu. Kiểm tra trang 2 của thanh xây bằng hình ảnh. Đã chạy lệnh sản xuất Vanguard, Light Scout và Tactical qua mô phỏng.
- Trên Oceanis, chế độ `--cycle` chạy đủ 9 cặp Commander/Titan, ghi 18 lần dùng kỹ năng chính, camera từ 13 đến 3.700 m. Chế độ này tự bổ sung quân, hồi máu hai chỉ huy và dành chỗ cho phân thân Wukong. Trên Cryonis, chạy 90 khung với 500 quân mỗi phe qua `--script-grid`, log xác nhận `native=false`.
- Mỗi hành tinh chạy một tình huống đưa tàu thứ nhất về cửa khi tàu thứ hai đang sản xuất. Ở giây 41 xưởng giữ lệnh tại 100%. Đến giây 48,9 cả hai đã rời luồng, không còn lệnh chờ và khoảng hở dương.
- Sau sửa âm thanh, 8/8 lượt Vanguard thoát sạch. Cả 48 đòn đều giữ đúng mốc 0,450 của hoạt ảnh. Đo phim 48 khung ở 20 FPS có tiếng PCM stereo 48 kHz, đỉnh −17,0 dB. Đã xem một khung hình lúc chém.

**AI đấu ở độ khó vừa** · Mỗi bản đồ chạy 900 giây mô phỏng. Bảng ghi quân còn lại và số tàu trong đó ở giây 900. Cả bốn lượt chạm giới hạn thời gian, chưa phân thắng bại.

| Hành tinh | Quân xanh / đỏ | Tàu xanh / đỏ | HP chỉ huy xanh / đỏ |
|---|---:|---:|---:|
| Terra | 123 / 140 | 14 / 27 | 25.000 / 25.000 |
| Oceanis | 92 / 113 | 8 / 18 | 23.771 / 25.000 |
| Vulkar | 84 / 124 | 12 / 10 | 25.000 / 25.000 |
| Cryonis | 149 / 85 | 10 / 9 | 25.000 / 25.000 |

**Lần chạy lỗi và kiểm tra lại**

- Lần nhập đầu trên bản sao báo lỗi ghi an toàn do môi trường hạn chế. Nhập lại với quyền ghi thiết lập editor đã sạch, cả bước mở editor và khởi động game đều thành công.
- Lỗi ảnh, lệnh ngoài mảng và cảnh báo âm thanh đã được tái hiện trước sửa. Phiên treo do lệnh sai đã được dừng đúng theo PID và tham số chạy. Sau sửa, các phép thử tương ứng không còn ghi những lỗi đó.
- Một lượt kiểm tra dài đã nhận nhầm chuỗi tham số và chỉ chạy 240 giây trống. Kết quả đó được loại bỏ. Lượt đúng với đầy đủ lệnh chạy 290 giây và xác nhận Earthbreaker hoàn thành.

## 6. Hiệu năng

Đồ họa thật trên Intel Iris Xe, OpenGL Compatibility 1280 × 720, tắt VSync. Mỗi lượt dài 18 giây trên Terra, camera xoay và zoom 13–3.700 m. Khởi đầu 500 quân mỗi phe. Chế độ mixed giữ hai chỉ huy sống, quân số giảm theo giao chiến. Hai lượt trước và hai lượt sau xen kẽ. Loại lượt đang nhập tài nguyên đồng thời. P95 là thời gian mà 95% khung hình hoàn tất trong ngưỡng đó.

| Lượt | FPS trung bình | P95 (ms) | Khung lâu nhất (ms) | Số phát bắn | Quân cuối lượt |
|---|---:|---:|---:|---:|---:|
| Trước 1 | 38,4 | 51,77 | 300,43 | 14.369 | 433 |
| Sau 1 | 41,8 | 53,90 | 281,06 | 14.522 | 425 |
| Trước 2 | 36,4 | 56,93 | 283,21 | 14.522 | 425 |
| Sau 2 | 40,7 | 51,90 | 415,14 | 14.454 | 428 |

Trung bình hai lượt thay đổi từ 37,4 lên 41,25 FPS. Mẫu ngắn và tốc độ mô phỏng có dao động. Có khung sau sửa kéo dài 415 ms, vì vậy vẫn còn hiện tượng khựng. Cần đo tiếp riêng khâu dựng khung hình và tải tài nguyên bằng Profiler khi tái hiện. Các lượt này đo phần tối ưu mô phỏng và hiển thị, trước thay đổi chỉ dành cho âm thanh headless.

So sánh cố định cùng seed 731, biến thể 0, 512 khung, 8,55 giây mô phỏng, 1.000 quân cuối lượt. Trước và sau đều ghi 9.238 phát bắn và hai mốc dùng kỹ năng 0,65 và 3,30 giây. Thời gian mô phỏng trung bình do game tự đo giảm từ 8,14 xuống 6,80 ms mỗi khung trong cặp đo này. Lượt kiểm tra cuối sau khi bỏ âm thanh Dummy ghi 5,75 ms, cùng 9.238 phát bắn. Đây là phép thử headless riêng. Không dùng tốc độ chạy headless để kết luận FPS đồ họa.

## 7. Rủi ro hồi quy và phần chưa xác minh

- Cần thử thủ công trường hợp bệ phóng bị phá giữa nhấn và thả chuột, kéo chọn, chuyển menu, tạm dừng và tiếp tục, đặt mỏ sát đường chân trời và đổi hành tinh bằng giao diện.
- Chưa đo bộ nhớ liên tục qua nhiều giờ, chưa kiểm hết kỹ năng phụ, chưa chạy đến kết quả tự nhiên của bốn trận AI. Chưa xác nhận hiệu năng trên GPU khác, bản xuất, thiết bị di động hoặc máy không có DLL. Không thấy cấu hình xuất bản trong dự án.
- `state.gd` tập trung nhiều trách nhiệm. Các ID tài nguyên vẫn phụ thuộc thứ tự bảng trong `rules.gd`. Nên bổ sung kiểm tra dữ liệu khi mở rộng danh mục. Không tách kiến trúc trong lượt này.
- Ảnh riêng của xưởng lính vẫn chưa có. HUD tự ưu tiên `res://assets/portraits/infantry_factory.png` khi tệp được thêm và nhập vào Godot. Không dựng model mới trong lượt kiểm toán này.

## 8. Chạy lại

Từ thư mục gốc với Godot 4.8 trong PATH, chạy trên bản sao nếu cần giữ nguyên siêu dữ liệu nhập tài nguyên. Đối với AI, thay 0 bằng 1, 2 và 3 để chọn bản đồ.

```powershell
godot --headless --path game --import
godot --headless --path game --editor --quit
godot --headless --path game --check-only --script res://battle/duel.gd
godot --headless --path game --quit-after 20
godot --headless --path game --script "$PWD/tools/test_economy.gd"
godot --headless --path game --script "$PWD/tools/skirmish.gd" -- 0 "ore 479|preview 6|ore 480|preview 6|train 0|status|quit"
godot --headless --path game --script "$PWD/tools/skirmish.gd" -- 0 "pause|select 1 2 3|coast|build 10|time 14|train 12 11|time 18|fleet|train 12 11|select 13|gate 12|move|time 9|fleet|time 1.9|fleet|time 6|fleet|quit"
godot --headless --path game --script res://battle/broadcast.gd -- 0 900 1 --titans
godot --headless --path game --verbose --fixed-fps 30 --quit-after 180 -- --vanguard-range --melee-log --seed=731
godot --headless --path game --fixed-fps 20 --quit-after 1800 -- --frontline --mixed --skill-showcase --cycle --titan=0 --planet=1 --seed=731
godot --headless --path game --fixed-fps 60 --quit-after 540 -- --frontline --mixed --skill-showcase --planet=0 --titan=0 --seed=731
godot --path game --rendering-method gl_compatibility --resolution 1280x720 --disable-vsync -- --frontline --mixed --planet=0 --titan=0 --seed=731
```

Đọc cả mã thoát và log chứa `ERROR`, `SCRIPT ERROR`, `WARNING`. Nhật ký cục bộ nằm trong `.range_work/audit26/` và không được Git theo dõi.

## 9. Kết luận

**PARTIALLY VERIFIED**. Các kiểm tra tự động nêu trên đã hoàn thành. Đã đối chiếu thay đổi theo tệp, kiểm tra `git diff --check` và xác nhận không xóa tệp theo dõi nào. Việc xác nhận phát hành còn phụ thuộc vào kiểm tra tương tác thực tế, phân tích khung hình chậm và thử bản đóng gói.
