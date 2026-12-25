# Battle Space — Mở rộng quân đội, công trình và Titan

## 1. Tổng quan

Mình đã kiểm kê thư mục `F:\Downloads\image`, gồm **32 ảnh render**.

| Nhóm | Số ảnh | Kế hoạch |
|---|---:|---|
| Công trình | 10 | Triển khai đầu tiên |
| Quân mặt đất | 2 | Triển khai |
| Không quân | 5 | 4 mẫu riêng và 1 bảng tham khảo |
| Hải quân | 4 | Triển khai |
| Titan có tên | 8 | Triển khai sau quân đội |
| Titan form | 3 | Để dành giai đoạn sau |

Sử dụng ảnh render làm thẻ lựa chọn trong HUD, dựng mô hình 3D tương ứng bằng Blender, xuất GLB và tích hợp vào Godot.

Understand Anything hiện chưa có đồ thị mã nguồn của dự án. Mình đã khảo sát trực tiếp mã game để lập kế hoạch.

## 2. Giai đoạn 1 — Công trình mới

Bổ sung 10 công trình theo ảnh render.

| Công trình | Chức năng |
|---|---|
| Missile Launcher Pad | Phóng tên lửa từ kho đạn |
| Missile Factory | Sản xuất tên lửa |
| Air Factory | Sản xuất máy bay |
| Heavy Mortar Turret | Pháo cối tầm xa, sát thương diện rộng |
| Ground Artillery Turret | Phòng thủ mặt đất |
| Anti-Air Turret | Phòng không |
| Energy Storage | Tăng sức chứa điện |
| Mineral Storage | Tăng sức chứa khoáng sản |
| Anti-Air Shield Station | Lá chắn bảo vệ khu vực trước đòn không kích |
| Repair & Assist Station | Sửa chữa và hỗ trợ xây dựng tự động |

Tất cả công trình có mô hình riêng, màu sắc theo phe, thanh máu, tiến độ xây dựng và nâng cấp tối đa cấp 3.

### Hệ thống lưu trữ tài nguyên

Mặc định đề xuất bắt đầu trận với **500/500 khoáng sản và 500/500 điện**.

| Cấp kho | Sức chứa cộng thêm | Tổng nếu có một kho |
|---|---:|---:|
| Không có kho | 0 | 500 |
| Cấp 1 | 100 | 600 |
| Cấp 2 | 150 | 650 |
| Cấp 3 | 225 | 725 |

- Mỗi cấp tăng 50% sức chứa của cấp trước.
- Nhiều kho được cộng dồn.
- Kho điện và kho khoáng sản hoạt động độc lập.
- Khi đầy kho, phần sản lượng dư bị bỏ.
- Kho bị phá sẽ giảm sức chứa tương ứng.
- Công trình chưa xây xong chưa cộng sức chứa.
- AI phải tự xây kho để đủ 675 tài nguyên nâng Commander lên cấp 5.

Mặc định chỉ hai công trình lưu trữ chuyên dụng cộng sức chứa.

## 3. Giai đoạn 2 — Quân đội ba môi trường

### Mặt đất

| Đơn vị | Chức năng |
|---|---|
| Robot Transport Carrier | Chở và triển khai robot mặt đất |
| Heavy Battle Tank | Tăng hạng nặng, giáp cao, pháo mạnh |

### Không quân

| Đơn vị | Chức năng |
|---|---|
| Chiến cơ hạng nặng | Tấn công mặt đất và phòng không |
| Chiến cơ siêu thanh | Đánh chặn tốc độ cao |
| Chiến cơ tên lửa | Sử dụng tên lửa từ kho đạn |
| Tàu bay hạng nặng | Hỏa lực mạnh, chống chịu cao |

Ảnh `máy bay chiến đấu.jpeg` gồm 12 mẫu sẽ dùng làm tài liệu tham khảo trước.

### Hải quân

| Đơn vị | Chức năng |
|---|---|
| Missile Launch Cruiser | Phóng tên lửa từ biển |
| Naval Transport | Chở quân mặt đất vượt biển |
| Aircraft Carrier | Sản xuất và triển khai máy bay trên biển |
| Attack Submarine | Tấn công tàu chiến dưới nước |

Các phương tiện vận chuyển có lệnh lên xe, xuống xe và hiển thị số chỗ. Quân đang được vận chuyển vẫn tính vào giới hạn 500 quân mỗi phe.

### Hệ thống tên lửa

Commander giữ nguyên khả năng phóng tên lửa độc quyền từ cấp 3, không cần nhà máy đạn.

Các đơn vị khác phải sử dụng tên lửa do Missile Factory sản xuất.

Thông số cân bằng ban đầu đề xuất:

| Thuộc tính | Giá trị |
|---|---:|
| Chi phí khoáng sản | 300 |
| Chi phí điện | 400 |
| Thời gian sản xuất | 90 giây |
| Sức chứa mỗi nhà máy | 3 quả |
| Đạn tiêu hao mỗi lần phóng | 1 quả |

Kho đạn dùng chung cho toàn phe. Người chơi chủ động chỉ định mục tiêu để tránh lãng phí tên lửa. Kiểm tra tầm bắn, vùng cấm và số đạn trước khi trừ tài nguyên.

## 4. Giai đoạn 3 — Titan

Ưu tiên tám Titan có tên trong thư mục.

| Titan | Kỹ năng đề xuất |
|---|---|
| Achilles | Khiên phòng thủ và phản công |
| Anubis | Hút năng lượng đối phương |
| Hades | Sát thương diện rộng |
| Poseidon | Tác chiến trên biển và đất liền |
| Vigilante | Cơ động và giáp tăng cường |
| Thor | Sét lan nhiều mục tiêu |
| Wukong | Tạo phân thân chiến đấu |
| Zeus | Phóng điện tầm xa |

Mặc định người chơi chọn một Titan trước trận. Khi Commander đạt cấp 5, có thể biến thành Titan đã chọn.

Giữ điều kiện thắng hiện tại, thời gian hồi biến hình và tỷ lệ máu khi chuyển dạng. AI cũng sử dụng Titan.

Ba ảnh `form_1`, `form_2`, `form_3` chưa đưa vào sản xuất.

## 5. Giai đoạn 4 — Giao diện và điều khiển

### Thanh danh sách cuộn ngang

Thiết kế lại khu vực trong ảnh bạn gửi.

```text
[Xây dựng]  ◀ [Mỏ] [Điện] [Nhà máy] [Xưởng tàu] ▶  1/4
[Sản xuất]  ◀ [Robot 1] [Robot 2] [Robot 3] ... ▶
```

- Nhấn mũi tên trái/phải để chuyển trang.
- Lăn chuột trên thanh danh sách để cuộn.
- Không zoom camera khi cuộn danh sách.
- Hiển thị ảnh render, tên, giá, thời gian và mức tiêu thụ điện.
- Giữ các phím tắt xây dựng hiện có.
- Danh sách sản xuất tự thay đổi theo loại xưởng đang chọn.
- Chuột rê vào thẻ sẽ hiện thông tin chi tiết.

### Kéo chuột chọn quân

Thứ tự ưu tiên mặc định:

1. Drone xây dựng.
2. Quân chiến đấu.
3. Công trình nếu không có quân trong khung.

Giữ **Alt + kéo chuột** để chỉ chọn công trình, kể cả khi có quân đứng bên cạnh.

### Nâng cấp hàng loạt

Khi chọn nhiều công trình, thanh dưới hiển thị:

- Số công trình đã chọn.
- Số công trình có thể nâng cấp.
- Tổng chi phí nâng cấp.
- Nút **Nâng cấp tất cả [U]**.

Công trình cấp 3, đang xây, đang tháo dỡ hoặc đang nâng cấp sẽ được bỏ qua. Nếu thiếu tài nguyên, mặc định nâng những công trình đủ tiền và thông báo số còn lại.

## 6. Hiệu năng và kiểm thử

Kết quả đo gần nhất với 500 quân mỗi phe trên Intel Iris Xe, độ phân giải 1280×720:

| Hành tinh | FPS trung bình | Khung hình chậm nhất |
|---|---:|---:|
| Terra | 13,2 | 218 ms |
| Oceanis | 11,6 | 283 ms |
| Vulkar | 19,2 | 226 ms |
| Cryonis | 18,5 | 251 ms |

Terra đã tăng từ 1,7 lên 13,2 FPS sau các tối ưu ban đầu. Cả bốn lượt thử 18 giây không ghi nhận lỗi Godot, nhưng vẫn còn giật khi giao chiến đông quân.

Vì vậy, trước khi tích hợp hàng loạt mô hình mới sẽ tiếp tục:

- Dựng ba mức chi tiết LOD cho từng mô hình.
- Dùng MultiMesh cho các đơn vị ở xa khi phù hợp.
- Giảm xử lý hoạt ảnh và hiệu ứng ngoài camera.
- Tối ưu kiểm tra va chạm, lựa chọn mục tiêu và tìm đường.
- Giữ nguyên giới hạn 500 quân mỗi phe.

**Mục tiêu hiệu năng là 30 FPS trở lên** trên cấu hình thử nghiệm, cần đo thực tế sau triển khai.

Kiểm thử cuối cùng gồm kinh tế, sức chứa, vận tải, tên lửa, nâng cấp hàng loạt, Titan, camera và AI giao chiến trên cả bốn hành tinh. Chạy riêng các trận đủ 1.000 quân và các trận AI từ khởi đầu tới khi có bên thắng.
