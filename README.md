# Battle Space · Đấu AI trên hành tinh

Mở **[Battle Space.cmd](Battle%20Space.cmd)** trên máy Windows này hoặc mở [game/project.godot](game/project.godot) bằng Godot 4.8 và nhấn **F5**. Chọn một hành tinh, mức Dễ, Vừa hoặc Khó rồi bắt đầu. Bạn chỉ huy phe xanh. Hạ Commander hoặc Titan đỏ để thắng. **Xem AI đấu** cho phép tiếp quản quân xanh giữa trận.

Để thử ngay, mở **[Thu hai quan.cmd](Thu%20hai%20quan.cmd)** để tiếp quản xưởng tàu trên Oceanis ở phút 2 giây 19 hoặc **[Thu Titan.cmd](Thu%20Titan.cmd)** để tiếp quản Titan trên Cryonis ở phút 9 giây 46. Trò chơi mô phỏng phần đầu trận trước khi trao quyền điều khiển nên có thể cần đợi vài chục giây. Nhấn **C** để chọn Titan rồi nhấp phải lên mặt đất.

[Chọn hành tinh](art/gameplay/arenas1000.png) · [Đầu trận](art/gameplay/opening1000.png) · [Xưởng đóng tàu](art/gameplay/harbor.png) · [Titan trên Cryonis](art/gameplay/titan.png) · [Robot mới](art/renders/fleet.png)

## Camera và chế độ xem tự động

Camera bắt đầu ở 68 m và có thể thu phóng từ 13 đến 3.700 m. Để xem hai AI đấu nhanh với camera tự xoay và thu phóng, chạy `godot --path game -- --orbit-tour --planet=0 --seed=731` từ thư mục dự án. Chọn 0 cho Terra, 1 cho Oceanis, 2 cho Vulkar hoặc 3 cho Cryonis. Game ghi kết quả vào console và tự đóng khi có bên thắng.

## Phút đầu tiên

1. Bạn có 3 drone, 1 Vanguard và 1 Gemini, cùng 400 kim loại và 240 điện ban đầu. Khi chưa chọn drone, nhấn **Q** rồi chọn một vỉa vàng. Tiếp theo dùng **W** đặt máy phát điện và **E** đặt nhà máy ở hai vị trí trống. Ba drone rảnh sẽ nhận ba việc riêng.
2. Chọn một hoặc nhiều drone bằng chuột trái, giữ Shift hoặc kéo khung. **D** chọn cả đội xây dựng. Đặt công trình hoặc nhấp phải vào công trình dang dở để hỗ trợ. Một nhà máy cần 10 giây thi công với 1 drone, 5 giây với 2 và khoảng 3,33 giây với 3 khi đủ điện. Thời gian bay tính riêng. Drone xếp việc theo hàng đợi: bấm tiếp việc mới khi drone đang bận thì việc đó chờ tới lượt, xong việc này drone tự chuyển sang việc kế tiếp; mục tiêu bị phá hoặc hết việc thì bỏ qua. Nhấp phải đất trống hoặc **S** xóa hàng đợi.
3. Chọn nhà máy rồi nhấn **1–6** để tạo Vanguard, Skyguard, Earthbreaker, Gemini, Falcon hoặc drone. **T** mở bảng sản xuất. Mỗi xưởng chứa 8 lệnh. Mỗi phe có tối đa 500 đơn vị tính cả drone và hàng đợi. Nếu mất tất cả drone lẫn nhà máy, dùng **Cứu trợ drone** (60 KL) ở bảng Commander.
4. **N** tìm bến gần Commander hoặc chuyển đến một xưởng tàu đã hoàn thành. **R** mở chế độ xây xưởng ở các ký hiệu neo ven bờ. Chọn xưởng rồi nhấn **1–4** để sản xuất Barracuda tuần tra, Manta phòng không, Leviathan pháo tầm xa hoặc Kraken đa năng.

## Địa hình và kinh tế

| Bản đồ | Nước | Chiến trường |
| --- | ---: | --- |
| Terra | 35% | Đồng bằng và đồi thấp |
| Oceanis | 65% | Bán đảo và eo biển |
| Vulkar | 25% | Miệng núi lửa và thung lũng |
| Cryonis | 45% | Cao nguyên băng và khe núi |

- Mỗi trận diễn ra trên một hành tinh bán kính 1.000 m. Đường bộ và đường thủy nối hai vùng căn cứ. Quân mặt đất và Titan đi vòng địa hình dốc, tàu chỉ đi trên nước. Drone và Falcon bay qua cả hai. Nếu chỉ tới vùng ngoài khả năng di chuyển của đơn vị, game tìm điểm gần đích trên địa hình phù hợp.
- Mỗi bản đồ có 288 vỉa trong đất liền, 96 ven bờ và 96 ngoài khơi. Ba vỉa cạnh mỗi căn cứ nằm gần nhau để khởi đầu. Các vỉa còn lại cách nhau tối thiểu 42 m. Nhấn **Q** để đặt mỏ trên biểu tượng vàng hoặc giàn khai thác trên biểu tượng xanh ngọc. Phá mỏ đối thủ rồi xây lại để giành quyền khai thác.
- Nhà máy và máy phát có thể xây trên đất bằng trống ở xa Commander. Trừ kim loại khi đặt lệnh. Thiếu điện làm chậm đào tạo quân và nâng cấp; việc thi công chỉ dùng phần điện còn lại nên không kéo sản xuất đi xuống. Hủy lệnh để hoàn phần kim loại chưa dùng. Mỗi mỏ thêm 4,6 kim loại/giây, mỗi máy phát thêm 13 điện/giây ở mức thu nhập chuẩn.

## Chọn đội và nâng cấp

Hai nút **Drone [D]** và **Lính chiến [0]** ở góc dưới bên phải chọn riêng toàn bộ đội xây dựng hoặc quân chiến đấu. **C** chọn Commander hoặc Titan.

Chọn một công trình đã hoàn thành — mỏ, giàn khai thác, máy phát, nhà máy hoặc xưởng tàu — rồi nhấn **U** hoặc bấm **Nâng cấp** ở thanh dưới. Cả hai phe dùng cùng chi phí. Nâng cấp chạy theo đồng hồ riêng, mỗi drone giúp đỡ làm đồng hồ trôi thêm 2 giây mỗi giây: mỏ 60/120 giây, máy phát 75/150, xưởng tàu 105/210 và nhà máy 120/240 (cấp 2 / cấp 3). Khi nâng cấp, nhà máy hoặc xưởng tàu đó tạm dừng sản xuất và giữ nguyên phần trăm tiến độ cùng hàng đợi. Khi hoàn tất hoặc hủy nâng cấp, xưởng tự sản xuất tiếp. Mỗi đơn vị giảm 2 giây ở cấp 2 và 4 giây ở cấp 3 so với cấp 1.

| Cấp | Sản lượng so với gốc | Mỏ hoặc giàn | Máy phát | Giá nâng mỏ / máy phát |
| --- | --- | --- | --- | --- |
| 1 | 100% | 4,6 KL/s | 13 điện/s | — |
| 2 | 200% | 9,2 KL/s | 26 điện/s | 70 / 75 KL |
| 3 | 300% | 13,8 KL/s | 39 điện/s | 140 / 150 KL |

## Commander và Titan

Commander tự cung cấp 1,6 kim loại/giây từ cấp 1 và thêm 1 kim loại/giây mỗi lần lên cấp, đạt 5,6 ở cấp 5 kể cả khi không có mỏ.

Commander tự cấp 3 điện/giây ở cấp 1 và thêm 2 điện/giây mỗi lần lên cấp. Từ cấp 1 đến 5, sản lượng lần lượt là 3, 5, 7, 9 và 11 điện/giây, kể cả khi không có máy phát. Titan giữ mức 11 điện/giây. Điện từ máy phát được cộng riêng.

Chọn **C** hoặc nhấp bảng Commander góc trái. Lên cấp gồm hai bước: đồng hồ nạp đủ số giây của cấp hiện tại, rồi trừ một lần kim loại và điện. Thiếu tài nguyên thì nạp xong vẫn phải chờ và game sẽ nhắc số còn thiếu. Có thể tạm dừng nạp. Nạp liên tục không gián đoạn, mốc sớm nhất lên cấp 5 là phút thứ 18.

| Cấp | Thời gian nạp | Kim loại / điện | Mở khóa |
| --- | ---: | ---: | --- |
| 2 | 120 giây | 200 / 200 | Tự hồi 15 HP mỗi giây |
| 3 | 180 giây | 300 / 300 | Chọn Tên lửa rồi nhấp mục tiêu trong tầm 2.094 m (không bắn được trong bán kính 100 m quanh Commander). Cảnh báo 6 giây. Sát thương tối đa 1.300, giảm về 0 ở bán kính 40 m. Hồi 60 giây. |
| 4 | 300 giây | 450 / 450 | Tầm pháo thường tăng 50% |
| 5 | 480 giây | 675 / 675 | Biến Titan và hạ trụ trên đất trống. Hồi đổi dạng 30 giây. |

Dạng trụ có 7.000 HP và dùng được tên lửa. Titan có 10.000 HP, di chuyển 7 m/s trên đất bằng, tăng sát thương pháo 50% và bắn tầm ngắn hơn 25%. Hai dạng giữ chung tỷ lệ máu và thời gian hồi.

## Điều khiển

- Nhấp trái, kéo khung hoặc giữ Shift để chọn. **0** chọn quân chiến đấu thông thường, giữ drone ở lại làm việc. Nhấp phải để đi, nhấp vào địch để tấn công, **F** tiến đánh Commander địch, **S** dừng và tự vệ.
- **Tab** mở toàn cảnh, **Home / End** tìm Commander hai phe, **Space** tìm nhóm đã chọn. Kéo chuột giữa hoặc phải để xoay. Trên màn hình cảm ứng, chạm để chọn hoặc ra lệnh, kéo một ngón để xoay và chụm hai ngón để zoom.
- **P** tạm dừng, **H** hướng dẫn, **M** âm thanh. Đổi tốc độ 1×, 2× hoặc 3× cạnh đồng hồ. **Esc** hủy thao tác, bỏ chọn hoặc tạm dừng.

## Dữ liệu và mô phỏng

[Thông số](game/battle/rules.gd) · [Mô phỏng](game/battle/state.gd) · [AI](game/battle/opponent.gd) · [Mô hình](art/ASSET_CREDITS.md). Bốn tệp `planet0.res` đến `planet3.res` đã chứa lưới, độ cao, tuyến đi, bến và vỉa. Chơi thông thường chỉ cần Godot. Để tạo lại bản đồ, chạy `python tools/planets.py` với NumPy và SciPy, sau đó `godot --headless --path game --script ../tools/bake.gd` từ thư mục dự án.

Chạy `godot --headless --path game --script res://battle/broadcast.gd -- 1 900 1` để xem thông số trận AI trên Oceanis. Các tham số lần lượt là chỉ số hành tinh 0–3, số giây tối đa, độ khó 0–2 và số quân bổ sung tùy chọn mỗi bên. Công cụ [skirmish.gd](tools/skirmish.gd) cho phép nhập lệnh mô phỏng cục bộ, dùng `help` để xem lệnh.

## Sân tập

Chọn **Sân tập** ở màn hình đầu để dùng lại chế độ bắn bia. Các phím bên dưới chỉ áp dụng cho sân tập. Ảnh và phim ở phần này được ghi trước khi tăng bán kính hành tinh.

[Ảnh sân tập](art/gameplay/range.png) · [Góc nhìn toàn hành tinh](art/gameplay/planet.png) · [Đoạn bắn thử](art/gameplay/BattleSpace.mp4)

## Thử trong một phút

1. Cả năm robot đã được chọn. Nhấn **F** hoặc **Bắn thử** để mỗi vũ khí tìm bia gần nhất phù hợp. Bia đỏ không phản công và tự hồi sau 4 giây.
2. Nhấn **2** để chọn Skyguard rồi nhấp một bia bay có dấu mũi tên. Nhấn **4** rồi **F** để xem Gemini bắn cả hai loại bia.
3. Nhấn **0**, nhấp phải lên một vùng trống để di chuyển theo đội hình. Kéo chuột giữa để xoay, lăn bánh xe để thu phóng. Thử **Tab** để xem hành tinh, **Space** để trở về đội và **Home** để nhìn lại bãi tập.

| Thao tác | Chuột và bàn phím |
| --- | --- |
| Chọn một robot | Nhấp trái lên robot, ảnh dưới màn hình hoặc phím 1–5 |
| Chọn nhóm | Kéo khung bằng chuột trái, giữ Shift để thêm hoặc bớt. Phím 0 chọn tất cả |
| Di chuyển | Nhấp phải lên đất hoặc nước. Lệnh mới hủy mục tiêu cũ |
| Tấn công | Nhấp trái hoặc phải vào bia đỏ. Robot tự đến gần nếu cần |
| Bắn thử | F chọn bia theo từng hệ vũ khí và dừng khi hạ mục tiêu |
| Dừng, bỏ chọn | S dừng lệnh đang thực hiện. Esc bỏ chọn nhưng vẫn giữ lệnh |
| Xoay camera | Kéo chuột giữa, kéo chuột phải hoặc giữ các phím mũi tên |
| Âm thanh, trợ giúp, đặt lại | M, H và R |

Trên màn hình cảm ứng ngang, chạm robot để chọn, chạm mặt cầu để di chuyển, chạm bia để bắn. Kéo một ngón để xoay và chụm hai ngón để thu phóng. Các nút dưới màn hình thay thế phím tắt.

## Mô hình và cơ chế

- **1 Vanguard** bắn mặt đất. **2 Skyguard** bắn bia bay. **3 Earthbreaker** bắn pháo xa nhất. **4 Gemini** có hai tháp độc lập. **5 Falcon** bay và bắn xuống đất.
- Vị trí đơn vị được lưu bằng pháp tuyến trên mặt cầu bán kính 1.000 m. Sân tập riêng cho năm robot cũ cho phép di chuyển tự do. Nước, đá và đèn hiệu là cảnh trí. Falcon di chuyển trên một lớp cao hơn mặt đất.
- [Thông số](game/scripts/roster.gd) tách khỏi [mô phỏng](game/scripts/simulation.gd) và [hiển thị](game/scripts/actors.gd). Mỗi bộ thông số súng lần lượt gồm tầm bắn theo cung mặt cầu, giây giữa hai lần bắn, sát thương và tốc độ đạn. Thay đổi ở đây để cân bằng sân tập.
- [Danh mục robot và nguồn gốc](art/ASSET_CREDITS.md) mô tả các GLB và file Blender. Bản chạy dùng LOD0 của năm robot và ảnh chân dung từ bộ render. Hành tinh, bia, hiệu ứng, âm thanh và HUD được tạo riêng trong dự án. Shader bầu trời và mặt đất nằm trong `game/shaders`.
