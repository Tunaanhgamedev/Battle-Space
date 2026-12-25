# Battle Space · Kết quả kiểm tra bản mở rộng

Godot 4.8 trên Windows, Intel Iris Xe, OpenGL Compatibility, 1280 × 720, VSync tắt. Mỗi bản đồ có một lượt đo 18 giây với 500 quân mỗi phe lúc bắt đầu. Camera xoay, zoom từ 13 m đến 3.700 m và trở về. Quân bị tiêu diệt trong lúc đo. Cảnh thử dùng 5 robot cơ bản cùng lực lượng khởi đầu. Trên 400 thực thể, game giảm độ phân giải 3D xuống 70% mỗi chiều và tắt MSAA cùng bóng mặt trời. Có tiến trình mô phỏng AI riêng chạy đồng thời.

| Hành tinh | FPS TB | P95 (ms) | Chậm nhất (ms) | Lượt bắn | Quân còn lại |
|---|---:|---:|---:|---:|---:|
| Terra | 30.1 | 82.967 | 194.712 | 13523 | 603 |
| Oceanis | 41.5 | 46.421 | 138.701 | 12821 | 520 |
| Vulkar | 41.9 | 48.474 | 164.114 | 12708 | 402 |
| Cryonis | 40.1 | 50.001 | 180.783 | 11653 | 489 |

P95 là thời gian mà 95% khung hình không vượt quá. FPS trung bình đạt mục tiêu ở cả bốn lượt. Các khung hình chậm vẫn có thể gây khựng.

## AI đấu từ đầu trận

Chạy riêng bằng broadcast.gd ở mức Vừa, mỗi cặp một trận. Cả hai bên đều biến hình trên cả bốn hành tinh.

| Hành tinh | Xanh | Đỏ | Thời gian mô phỏng | Thắng |
|---|---|---|---:|---|
| Terra | Achilles | Anubis | 25:52 | Xanh |
| Oceanis | Hades | Poseidon | 20:11 | Xanh |
| Vulkar | Vigilante | Thor | 20:07 | Đỏ |
| Cryonis | Wukong | Zeus | 24:20 | Xanh |

## Kiểm tra bổ sung

- 20 kiểm tra kinh tế đạt. Đã sửa vị trí kiểm tra sản lượng khi mỏ chưa hoàn thành và đối số khi phá mỏ trong công cụ kiểm tra cũ.
- Hai kho nâng chung đến cấp 3 đưa trần lên 725 mỗi loại. Phá kho điện đưa trần điện về 500.
- Đưa hai lính lên phương tiện rồi thả xuống giữ nguyên quân số. Xưởng tàu đóng được tàu sân bay và tàu sân bay tạo được chiến cơ siêu thanh.
- Phóng khi hết đạn bị từ chối. Mục tiêu trong vùng cấm không mất đạn. Phóng hợp lệ mất một quả và gây sát thương sau 6 giây.
- Đã kiểm tra hình ảnh menu, căn cứ, xưởng tàu và màn chơi thường. Các lệnh mô phỏng kiểm tra nâng cấp nhóm, chưa thử trực tiếp tất cả tổ hợp chuột và phím.
