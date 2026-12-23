# Battle Space — Mở rộng hành tinh, hải quân và Commander Titan

## 1. Tổng quan

Nâng cấp Battle Space thành game chiến thuật có chiến trường trên bộ, trên biển và trên không. Người chơi có thể mở rộng căn cứ khắp hành tinh, điều khiển nhiều drone xây dựng, nâng cấp Commander và biến hình thành Titan.

Giữ nguyên 5 robot hiện tại, cơ chế chiến đấu, hệ thống kinh tế và chế độ đấu AI. Các model mới sẽ được thiết kế nguyên bản bằng Blender, đồng bộ với phong cách hiện có.

## 2. Hành tinh và địa hình

### Bốn hành tinh có thể lựa chọn

Tăng bán kính hành tinh từ **R = 200 lên R = 500**, tương đương diện tích chiến trường lớn gấp 6,25 lần.

| Hành tinh | Địa hình | Tỷ lệ nước |
|---|---|---:|
| Terra | Đồng bằng xanh, sông, biển và đồi thấp | 35% |
| Oceanis | Đại dương, bán đảo và những eo đất hẹp | 65% |
| Vulkar | Núi đá, miệng núi lửa và thung lũng | 25% |
| Cryonis | Cao nguyên băng, hồ nước và khe núi | 45% |

Màn hình trước trận sẽ hiển thị hình ảnh hành tinh, tên, đặc điểm địa hình và lựa chọn độ khó AI. Mỗi trận diễn ra trên một hành tinh được chọn.

### Địa hình ảnh hưởng trực tiếp đến chiến thuật

- Tạo mặt nước có chuyển động sóng nhẹ, đường bờ biển và hiệu ứng phản sáng.
- Tạo độ cao thực tế cho đồi, núi, vùng trũng và miệng hố.
- Lính bộ phải đi vòng qua núi dốc, vực sâu và biển. Đồi thoải làm giảm tốc độ di chuyển.
- Quân thủy chỉ di chuyển trên mặt nước. Không quân và drone bay được qua mọi địa hình.
- Luôn bảo đảm có đường bộ nối hai căn cứ và tuyến biển kết nối vùng ven bờ của hai phe.
- Điều chỉnh camera để quan sát được toàn bộ hành tinh hoặc phóng sát từng robot.

### Phân bố tài nguyên

Mỗi hành tinh dự kiến có **480 vỉa khoáng sản**.

| Vị trí | Số lượng |
|---|---:|
| Đất liền | 288 |
| Ven biển | 96 |
| Ngoài biển | 96 |

Giữ ba vỉa gần mỗi căn cứ để khởi đầu công bằng. Các vỉa còn lại phân bố ngẫu nhiên có kiểm soát, cách nhau tối thiểu 42 m, tránh tạo thành hàng thẳng hoặc cụm quá dày.

Drone có thể xây giàn khai thác ngoài biển. AI cũng có thể chiếm, bảo vệ và tái chiếm cả mỏ trên đất lẫn ngoài biển.

## 3. Hải quân và drone xây dựng

### Bốn robot đường thủy mới

Thiết kế bốn model Blender riêng, có màu nhận diện phe, tháp pháo xoay, hiệu ứng khai hỏa và vệt nước khi di chuyển.

| Robot | Vai trò | Mục tiêu | Giá kim loại |
|---|---|---|---:|
| Barracuda | Tuần tra tốc độ cao | Tàu và mục tiêu trên bờ | 85 |
| Manta | Phòng không | Máy bay và drone | 95 |
| Leviathan | Pháo hạm tầm xa | Tàu và công trình trên bờ | 175 |
| Kraken | Chiến đấu đa năng | Đất, biển và không | 150 |

Bổ sung **xưởng đóng tàu ven bờ** giá 180 kim loại. Drone xây xưởng tại vị trí tiếp giáp đất và nước, có đủ khoảng trống để hạ thủy robot.

Các robot hiện tại có vũ khí đối đất cũng có thể bắn mục tiêu trên mặt biển khi trong tầm.

### Drone trở thành đơn vị điều khiển độc lập

Mỗi phe bắt đầu với **3 drone xây dựng**, cùng hai robot chiến đấu ban đầu.

- Drone có 180 HP, bay với tốc độ 24 m/s, có thể bị phòng không tiêu diệt và được tính vào giới hạn quân số.
- Nhà máy trên đất sản xuất thêm drone với giá 60 kim loại trong 8 giây.
- Có thể chọn riêng, chọn nhóm, điều động, dừng hoặc giao nhiệm vụ xây dựng.
- Khi chưa chọn drone, game tự điều drone rảnh gần nhất. Nếu tất cả đang bận, công trình sẽ được xếp hàng.
- Bỏ giới hạn xây dựng trong vòng 23 m quanh Commander. Nhà máy và máy phát điện được xây trên mọi vùng đất đủ phẳng, còn trống.

**Nhiều drone cùng xây sẽ cộng tuyến tính tốc độ làm việc.**

| Số drone | Tốc độ | Xây nhà máy | Xây máy phát |
|---:|---:|---:|---:|
| 1 | 100% | 10 giây | 6 giây |
| 2 | 200% | 5 giây | 3 giây |
| 3 | 300% | 3,33 giây | 2 giây |
| 4 | 400% | 2,5 giây | 1,5 giây |

Chỉ tính drone đã đến công trình. Điện tiêu thụ tăng theo số drone, tổng chi phí kim loại giữ nguyên. Khi thiếu điện, tốc độ xây dựng giảm tương ứng.

Công trình đang xây giữ lại tiến độ nếu drone bị phá hủy hoặc chuyển nhiệm vụ. Drone khác có thể tiếp tục. Nếu mất toàn bộ drone và nhà máy, Commander có thể sản xuất một drone cứu trợ với chi phí thông thường.

## 4. Commander và Titan

### Hệ thống nâng cấp 5 cấp

Commander tự nạp nhiên liệu từ điện và kim loại dư kể từ đầu trận. Ưu tiên điện cho xây dựng và sản xuất, giữ lại tối thiểu 155 kim loại dự phòng khi nạp. Người chơi có thể tạm dừng quá trình này.

| Cấp | Thời gian nạp thêm | Kim loại | Điện | Khả năng |
|---|---:|---:|---:|---|
| 1 | Khởi đầu | — | — | Pháo phòng thủ cơ bản |
| 2 | 60 giây | 60 | 180 | Tự hồi 3 HP/giây |
| 3 | 100 giây | 150 | 500 | Mở khóa tên lửa hủy diệt |
| 4 | 140 giây | 280 | 980 | Tăng 30% tầm bắn pháo thường |
| 5 | 180 giây | 450 | 1.620 | Mở khóa biến hình Titan |

Tài nguyên được trừ dần trong quá trình nạp. Khi thiếu một trong hai loại, tiến độ giảm theo lượng tài nguyên khả dụng.

Nếu kinh tế luôn đáp ứng đủ, Commander đạt cấp 5 sớm nhất vào **phút thứ 8**.

### Tên lửa hủy diệt cấp 3

- Tầm bắn 120° theo mặt cầu, khoảng 1.047 m, vừa đủ tới căn cứ ban đầu của đối phương.
- Sát thương tối đa 160 HP trong bán kính 16 m, giảm dần ra ngoài tâm nổ.
- Thời gian hồi 60 giây.
- Người chơi chủ động chọn điểm bắn trên hành tinh.
- Đối phương nhận cảnh báo và có 6 giây để di chuyển khỏi vùng nguy hiểm.
- Hiển thị đường bay cong, vệt khói, vòng cảnh báo và hiệu ứng vụ nổ.
- Chỉ sử dụng khi Commander ở dạng trụ.

Tên lửa phù hợp để phá đội hình tập trung hoặc hỗ trợ tấn công căn cứ. Một quả không đủ tiêu diệt robot chiến đấu đầy máu.

### Biến hình Titan cấp 5

Tạo model Commander và Titan mới bằng Blender với hoạt ảnh biến hình hai chiều, chân cơ khí lớn, giáp vai và hệ thống pháo hạng nặng.

| Thuộc tính | Commander | Titan |
|---|---|---|
| Máu tối đa | 4.800 | 7.200 |
| Di chuyển | Cố định | 7,5 m/s trên đất |
| Hỏa lực thường | Cơ bản | Tăng 50% sát thương |
| Tự hồi máu | 3 HP/s | 3 HP/s |
| Tên lửa chiến lược | Có | Không |
| Phòng không | Có | Có |

- Người chơi chủ động biến hình và có thể trở về dạng Commander trên vùng đất hợp lệ.
- Thời gian hồi giữa hai lần biến hình là 30 giây.
- Giữ nguyên tỷ lệ máu và thời gian hồi kỹ năng khi đổi dạng để tránh lợi dụng biến hình hồi máu.
- Titan tuân thủ địa hình và tìm đường như quân bộ, với kích thước va chạm lớn hơn.
- Commander hoặc Titan bị tiêu diệt đều dẫn đến thất bại.

## 5. Kiến trúc Godot, AI và kiểm thử

### Thay đổi kỹ thuật

- Tách dữ liệu hành tinh thành cấu hình riêng gồm bán kính, địa hình, mực nước, vị trí căn cứ và phân bố quặng.
- Dùng chung dữ liệu độ cao cho hiển thị, chọn vị trí bằng chuột, xây dựng, di chuyển và AI.
- Xây dựng lưới tìm đường trên mặt cầu, sử dụng A* và tái sử dụng tuyến đường cho các nhóm quân cùng mục tiêu. Tách khả năng di chuyển thành `LAND`, `WATER` và `AIR`.
- Thay drone dùng chung của mỗi phe bằng các đơn vị có ID riêng. Mỗi công trình quản lý danh sách drone được phân công.
- Mở rộng lệnh xây dựng, hỗ trợ công trình, sản xuất, phóng tên lửa và biến hình để người chơi và AI sử dụng chung.
- Bổ sung giao diện chọn hành tinh, thanh nhiên liệu, cấp Commander, nút biến hình, nút tên lửa, số drone rảnh và tiến độ xây dựng.
- Tối ưu bằng các mức chi tiết model, chia nhỏ địa hình và ẩn đối tượng phía sau hành tinh.

### AI đối thủ

AI sẽ biết phân chia ba drone để phát triển kinh tế song song, xây căn cứ tiền tuyến, sản xuất drone thay thế, xây hải quân và tranh giành mỏ biển. AI cũng sử dụng hệ thống nâng cấp Commander, tên lửa và Titan theo cùng quy tắc với người chơi.

Khi Commander đối phương di chuyển dưới dạng Titan, AI sẽ cập nhật vị trí mục tiêu thực tế.

### Thứ tự triển khai

| Giai đoạn | Nội dung | Điều kiện hoàn thành |
|---|---|---|
| 1 | R = 500, bốn hành tinh, biển, núi và tìm đường | Quân đi đúng địa hình trên cả bốn bản đồ |
| 2 | Drone độc lập và xây dựng tự do | Ba drone xây riêng hoặc phối hợp đúng tốc độ |
| 3 | Model hải quân, xưởng đóng tàu và mỏ biển | Sản xuất, di chuyển và giao chiến trên biển |
| 4 | Commander năm cấp và tên lửa | Nạp tài nguyên, hồi máu và khai hỏa đúng quy tắc |
| 5 | Model Titan và biến hình | Đổi dạng hai chiều, chiến đấu và xác định thắng thua |
| 6 | AI, giao diện và tối ưu | Hoàn thành trận đấu trên cả bốn hành tinh |

Kiểm thử thêm các tình huống thiếu điện, drone bị tiêu diệt giữa lúc xây, quân mắc kẹt tại bờ biển, AI chiếm lại mỏ, Titan đổi dạng khi gần hết máu và hiệu năng với 200 đơn vị.

Các thông số giá, máu và sát thương mới là giá trị cân bằng đề xuất ban đầu. Mục tiêu vẫn là một trận đấu khoảng 10–15 phút, hỗ trợ điều khiển chuột và cảm ứng.
