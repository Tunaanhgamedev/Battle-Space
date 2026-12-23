# Đặc tả dự án: Game RTS trên hành tinh (tên tạm)

Ngày lập: 23/12/2026

## 1. Mục tiêu
- Game chiến thuật thời gian thực trên hành tinh hình cầu, lấy cảm hứng từ Planetary Annihilation, dùng tên và hình ảnh riêng.
- Chạy trên **web** (dễ tiếp cận, làm bản thử) và **app** (Google Play, sau đó App Store) để có thu nhập.

## 2. Công nghệ
- Godot 4 bản thường, viết bằng **GDScript** (Godot 4 C# chưa xuất được web).
- Git + GitHub, Blender.
- Android Studio (SDK) và JDK để xuất Android; Mac + Xcode cho iOS.
- Cần thử hiệu năng sớm. Nếu GDScript quá chậm, cân nhắc tối ưu bằng GDExtension (phải thử trên web) hoặc xem lại engine.

## 3. Phạm vi bản đầu (offline, đấu AI)

### Có
- 1 hành tinh nhỏ, 100–200 đơn vị, trận 10–15 phút.
- Tài nguyên: kim loại và năng lượng (thu và chi theo thời gian).
- Đơn vị: Commander, fabber, 2 loại lính.
- Công trình: nhà máy, mỏ kim loại, máy phát điện.
- Thắng khi Commander địch bị tiêu diệt.
- AI theo luật: xây mỏ, điện, nhà máy; đủ quân thì tấn công. Độ khó chỉnh bằng tốc độ kinh tế và thời điểm tấn công.
- Điều khiển: chuột và cảm ứng (xoay, phóng to hành tinh; chọn, di chuyển, tấn công, xây).

### Chưa làm
- Chơi mạng, nhiều hành tinh, quỹ đạo, titan, siêu vũ khí, chiến dịch cốt truyện.

## 4. Kiến trúc
- Tách **mô phỏng trận đấu** khỏi **hiển thị**.
- Người chơi và AI đều hành động qua cùng một loại **lệnh** (di chuyển, xây, tấn công).
- Đơn vị di chuyển trên mặt cầu, "hướng lên" tính từ tâm hành tinh.
- Số liệu đơn vị để trong file dữ liệu riêng để dễ cân bằng.

## 5. Hình ảnh và âm thanh
- Giai đoạn đầu dùng hình khối: trụ lớn (Commander), hộp nhỏ (lính), hộp to (nhà máy), trụ dẹt (mỏ). Xanh là người chơi, đỏ là địch.
- Sau đó chuyển sang low-poly: Kenney, Quaternius, tự làm bằng Blender hoặc thuê.
- Mỗi loại đơn vị có hình dáng khác nhau rõ rệt.
- Ghi nguồn và giấy phép của mọi file. Không lấy file từ game đã cài.

## 6. Lộ trình
| Mốc | Việc cần làm | Xong khi |
|---|---|---|
| 0. Học | Hướng dẫn "Your first 2D/3D game" của Godot | Tự làm được scene đơn giản |
| 1. Hành tinh | Camera, chọn quân, di chuyển trên mặt cầu | Chạy được trên web và Android |
| 2. Hiệu năng | Thử 200 đơn vị, tìm đường | Mượt trên điện thoại test |
| 3. Kinh tế | Tài nguyên, xây dựng, sản xuất quân | Xây được căn cứ |
| 4. Chiến đấu | Máu, tầm bắn, sát thương, thắng thua | Đánh trọn một trận |
| 5. AI | AI theo luật | AI tự xây và tấn công |
| 6. Thử nghiệm | Giao diện, âm thanh, đăng itch.io | Có phản hồi từ người chơi |
| 7. Phát hành | Google Play, sau đó App Store | Bản app được duyệt |
| 8. Online | 1 đấu 1 bằng mã phòng | Web và app chơi chung |

## 7. Chơi online (giai đoạn sau)
- WebSocket trước (WebRTC nếu cần độ trễ thấp hơn).
- Server giữ quyền quyết định, người chơi chỉ gửi lệnh.
- VPS nhỏ (ước tính 5–10 USD/tháng), ưu tiên Singapore.
- Cần xử lý: mất kết nối, chống gian lận. Ghép trận và xếp hạng làm sau cùng.
- Tìm hiểu quy định cấp phép trò chơi điện tử tại Việt Nam trước khi phát hành online.

## 8. Phát hành và thu nhập
- Web: bản demo miễn phí.
- App: bán skin, chiến dịch hoặc gói bỏ quảng cáo (chốt sau khi có người chơi thử).
- Apple Developer: 99 USD/năm. Google Play: 25 USD một lần.
- Tài khoản Google cá nhân mới: thường cần thử kín với ít nhất 12 người trong 14 ngày.
- Chuẩn bị: tên, icon, ảnh giới thiệu, chính sách quyền riêng tư.

## 9. Chuẩn bị trước khi bắt đầu
- [ ] Máy tính (RAM từ 8 GB, nên 16 GB)
- [ ] Cài Godot 4 và export templates
- [ ] Cài Git, tạo repo GitHub
- [ ] Cài Blender
- [ ] Điện thoại Android để test
- [ ] Cài Android Studio và JDK
- [ ] Học GDScript, node/scene/signal, vector 3D
- [ ] Chốt tên tạm và phong cách hình ảnh

## 10. Câu hỏi còn mở
- Làm một mình hay có nhóm? Mỗi tuần dành bao nhiêu giờ?
- Ngân sách tối đa?
- Kinh nghiệm lập trình hiện tại?
- Online có bắt buộc không?
- Màn hình ngang hay dọc trên điện thoại? (đề xuất: ngang)
