# Battle Space · 1.000 quân và kỹ năng hai dạng

Godot 4.8 trên Intel Iris Xe, OpenGL Compatibility, cửa sổ 1280 × 720, tắt V-Sync. Khi đông quân, game dùng tỷ lệ kết xuất 3D 70%, tắt MSAA và bóng của đèn chính. [Dữ liệu từng lượt](frontline-skills.csv).

## Cách đo

Mỗi lượt bắt đầu với 500 đơn vị mỗi phe. Cả hai Commander đứng ở mặt trận, được hồi đầy máu mỗi bước mô phỏng để trận không kết thúc sớm. Đơn vị tử trận được thay bằng quân tiếp viện. Wukong dành tối đa năm chỗ cho mồi nhử theo giới hạn quân số. Quân số trước và ngay sau đòn diện rộng có thể khác nhau. Phe xanh dùng đường kích hoạt của người chơi. AI đỏ vẫn bị khóa kỹ năng riêng.

Mỗi lượt kéo dài khoảng 8,5 giây mô phỏng. Camera quay và zoom từ 13 đến 3.700 m theo chu kỳ 4 giây. Chỉ tính khung hình trong lượt, bỏ thời gian nạp trận. FPS của hành tinh là trung bình cộng của chín lượt. P95 là thời gian mà 95% khung hình trong một lượt không vượt quá. Mốc 60 FPS tương ứng 16,67 ms mỗi khung.

Chạy từ thư mục dự án, thay mã hành tinh 0–3. Bỏ `--cycle` để chỉ đo cặp đã chọn.

```shell
godot --path game --rendering-method gl_compatibility --disable-vsync --resolution 1280x720 -- --frontline --mixed --skill-showcase --cycle --seed=731 --planet=0 --titan=0
```

## Kết quả

| Hành tinh | Lượt | Chiêu đã dùng | FPS TB | FPS thấp nhất – cao nhất theo lượt | P95 tệ nhất (ms) | Khung dài nhất (ms) |
|---|---:|---:|---:|---:|---:|---:|
| Terra | 9 | 18 | 34.2 | 23.0 – 46.4 | 102.4 | 189.6 |
| Oceanis | 9 | 18 | 29.7 | 18.3 – 47.7 | 122.3 | 210.5 |
| Vulkar | 9 | 18 | 32.7 | 19.4 – 38.7 | 116.9 | 267.1 |
| Cryonis | 9 | 18 | 27.4 | 20.9 – 38.6 | 118.8 | 244.6 |

**Cách đọc kết quả**. Đây là các lượt đo trong quá trình tối ưu. Vulkar đã có bản sửa Classic. Terra và lượt đo lại Oceanis có thêm bộ nhớ đệm mô hình và giảm cập nhật khi zoom xa. Không dùng các số này để kết luận một hành tinh vốn nhanh hơn hành tinh khác. Lần chạy Oceanis ban đầu có lỗi đọc thuộc tính code của tên lửa Classic và một khung hình 12.937 ms ở lượt Achilles. Bảng dùng kết quả chạy lại sau sửa.

## Chi tiết

| Hành tinh | Cặp | FPS | P95 (ms) | P99 (ms) | Max (ms) | Lần bắn | Chiêu |
|---|---|---:|---:|---:|---:|---:|---:|
| Terra | Achilles | 30.1 | 74.4 | 151.3 | 168.6 | 8850 | 2 |
| Terra | Anubis | 30.0 | 70.0 | 153.8 | 162.9 | 8504 | 2 |
| Terra | Hades | 26.6 | 87.1 | 169.2 | 189.6 | 7889 | 2 |
| Terra | Poseidon | 38.0 | 56.8 | 62.1 | 84.8 | 8095 | 2 |
| Terra | Vigilante | 36.1 | 63.5 | 86.7 | 101.3 | 8706 | 2 |
| Terra | Thor | 23.0 | 102.4 | 122.2 | 149.7 | 7880 | 2 |
| Terra | Wukong | 34.6 | 71.4 | 104.4 | 164.5 | 8942 | 2 |
| Terra | Zeus | 43.2 | 50.0 | 59.3 | 67.7 | 8495 | 2 |
| Terra | Classic | 46.4 | 46.0 | 54.1 | 58.4 | 8703 | 2 |
| Oceanis | Achilles | 37.7 | 54.3 | 88.0 | 210.5 | 9034 | 2 |
| Oceanis | Anubis | 47.7 | 43.7 | 53.5 | 72.2 | 8795 | 2 |
| Oceanis | Hades | 37.3 | 60.5 | 114.4 | 129.9 | 8107 | 2 |
| Oceanis | Poseidon | 37.0 | 62.3 | 90.6 | 128.5 | 8223 | 2 |
| Oceanis | Vigilante | 29.6 | 68.8 | 110.1 | 139.8 | 8936 | 2 |
| Oceanis | Thor | 19.8 | 104.1 | 139.2 | 156.8 | 8178 | 2 |
| Oceanis | Wukong | 18.8 | 112.4 | 141.9 | 154.0 | 9153 | 2 |
| Oceanis | Zeus | 18.3 | 122.3 | 150.4 | 164.5 | 8609 | 2 |
| Oceanis | Classic | 21.0 | 100.5 | 134.8 | 135.3 | 8964 | 2 |
| Vulkar | Achilles | 33.3 | 60.7 | 148.8 | 207.7 | 9509 | 2 |
| Vulkar | Anubis | 38.6 | 54.4 | 70.8 | 72.4 | 9254 | 2 |
| Vulkar | Hades | 33.2 | 64.8 | 109.1 | 152.2 | 8520 | 2 |
| Vulkar | Poseidon | 36.4 | 54.1 | 62.9 | 109.5 | 8896 | 2 |
| Vulkar | Vigilante | 26.6 | 90.9 | 174.2 | 188.4 | 9305 | 2 |
| Vulkar | Thor | 33.3 | 65.9 | 87.2 | 106.1 | 8685 | 2 |
| Vulkar | Wukong | 38.7 | 50.1 | 79.7 | 179.6 | 9503 | 2 |
| Vulkar | Zeus | 19.4 | 116.9 | 169.4 | 181.3 | 9135 | 2 |
| Vulkar | Classic | 35.2 | 59.4 | 126.8 | 267.1 | 9406 | 2 |
| Cryonis | Achilles | 22.0 | 118.8 | 208.9 | 244.6 | 9190 | 2 |
| Cryonis | Anubis | 20.9 | 111.3 | 143.1 | 169.7 | 8964 | 2 |
| Cryonis | Hades | 23.0 | 92.1 | 130.1 | 134.2 | 8210 | 2 |
| Cryonis | Poseidon | 31.0 | 85.4 | 125.2 | 143.9 | 8539 | 2 |
| Cryonis | Vigilante | 38.6 | 55.3 | 76.3 | 104.3 | 9046 | 2 |
| Cryonis | Thor | 28.0 | 85.4 | 155.2 | 176.5 | 8315 | 2 |
| Cryonis | Wukong | 27.9 | 102.3 | 133.6 | 138.3 | 9276 | 2 |
| Cryonis | Zeus | 26.4 | 93.0 | 160.3 | 214.0 | 8707 | 2 |
| Cryonis | Classic | 28.9 | 69.4 | 92.0 | 106.1 | 9117 | 2 |

## Cảnh Thor riêng

Chạy 650 khung hình với `--print-fps --disable-vsync -- --skill-showcase --titan=5` sau khi sửa biểu tượng. Godot ghi 62, 61, 67, 83, 90, 84 và 86 FPS. Cảnh này có ít lính, số liệu không dùng trong bảng 1.000 quân.
