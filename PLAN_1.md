# Battle Space — Thiết kế bộ 5 robot chiến đấu

## 1. Định hướng

Battle Space sẽ là game chiến thuật thời gian thực trên hành tinh hình cầu, phát triển bằng Godot 4 và GDScript theo [spec.md](E:/Battle_Space_Titans/spec.md), hướng đến Web và Android.

Lấy cảm hứng từ quy mô chiến trường và sự phối hợp binh chủng của [Planetary Annihilation](https://planetaryannihilation.com/) cùng cách tổ chức dự án tham khảo từ [GitHub chính thức](https://github.com/planetary-annihilation).

**Giai đoạn đầu tiên tập trung hoàn thiện 5 robot nguyên bản trong Blender**, có hoạt ảnh và sẵn sàng tích hợp vào Godot.

## 2. Bộ robot chiến đấu

| Mã | Tên đề xuất | Thiết kế | Vũ khí | Mục tiêu |
|---|---|---|---|---|
| BS-01 | **Vanguard** | Hai chân, giáp vai lớn, thân nghiêng về trước | Pháo plasma đôi | Mặt đất |
| BS-02 | **Skyguard** | Bánh xích, radar xoay, hai bệ phóng hướng lên | Tên lửa phòng không | Trên không |
| BS-03 | **Earthbreaker** | Bốn chân chống chịu lực, thân thấp, nòng pháo dài | Đại pháo điện từ tầm xa | Mặt đất |
| BS-04 | **Gemini** | Lướt sát mặt đất, giáp rộng, hai hệ vũ khí độc lập | Pháo năng lượng và tên lửa | Cả hai |
| BS-05 | **Falcon** | Drone bay cánh chữ V, động cơ kép, pháo dưới bụng | Pháo xung năng lượng | Mặt đất |

Tất cả đều chiến đấu từ xa. Gemini có thể ngắm và khai hỏa hai hệ vũ khí độc lập, phục vụ khả năng tấn công đồng thời khi triển khai gameplay.

Đội hình này mở rộng từ hai loại lính trong spec theo lựa chọn của bạn. Commander và robot xây dựng sẽ được thiết kế ở đợt tiếp theo.

## 3. Phong cách hình ảnh và kỹ thuật

### Nhận diện riêng của Battle Space

- Phong cách sci-fi low-poly với giáp góc cạnh, cạnh vát và các lớp cơ khí lộ ra ở khớp.
- Giáp trắng xám, khung kim loại graphite, đèn năng lượng xanh ngọc.
- Mảng giáp màu xanh dành cho người chơi và đỏ dành cho đối phương.
- Họa tiết chữ V tách đôi làm đặc điểm nhận diện chung.
- Mỗi robot có hình dáng đủ khác biệt để nhận biết từ camera chiến thuật trên cao.

Toàn bộ hình học, vật liệu và hoạt ảnh được tự dựng trong Blender. Lưu nguồn gốc tài sản và thông tin cấp phép để phục vụ phát hành thương mại sau này.

### Tiêu chuẩn model

| Hạng mục | Tiêu chuẩn |
|---|---|
| Blender | 5.0.1 đã kết nối |
| Godot | 4.8 đã xác nhận trên máy |
| Định dạng nguồn | `.blend` |
| Định dạng game | `.glb` |
| Độ chi tiết LOD0 | 2.000–5.000 tam giác mỗi robot |
| Độ chi tiết LOD1 | Tối đa 50% LOD0 |
| Độ chi tiết LOD2 | Tối đa 25% LOD0 |
| Vật liệu | Tối đa 4 vật liệu mỗi robot |
| Hoạt ảnh | 24 FPS, chuyển động tại chỗ |

Các giới hạn hình học là mục tiêu ban đầu để phục vụ trận đấu 100–200 đơn vị. Hiệu năng thực tế sẽ được đo trong Godot ở giai đoạn tiếp theo.

### Hoạt ảnh và khớp điều khiển

- `idle_loop` — Trạng thái chờ, chuyển động cảm biến và động cơ.
- `move_loop` — Bước chân, chuyển động bánh xích hoặc hiệu ứng lướt và bay.
- `fire_ground` — Khai hỏa và giật nòng đối đất.
- `fire_air` — Khai hỏa hệ thống phòng không.

Mỗi robot chỉ chứa hoạt ảnh phù hợp với vũ khí của mình. Tách riêng khớp xoay tháp, nâng nòng, điểm xuất đạn và chuyển động thân để có thể vừa di chuyển vừa bắn.

## 4. Quy trình thực hiện và bàn giao

1. Tạo cảnh Blender riêng cho Battle Space, giữ nguyên cảnh hiện có.
2. Dựng Vanguard trước để xác lập tỷ lệ, vật liệu và phong cách chung.
3. Dựng bốn robot còn lại với hình dáng và cơ cấu chuyển động riêng.
4. Hoàn thiện khớp, hoạt ảnh, vật liệu đổi màu phe và các mức LOD.
5. Render ảnh từng robot và ảnh đội hình tổng hợp.
6. Xuất GLB và kiểm tra khả năng nhập vào Godot.

Cấu trúc thư mục dự kiến:

```text
Battle_Space_Titans/
├── spec.md
├── art/
│   ├── blender/
│   │   ├── BattleSpace_Robots.blend
│   │   └── sources/
│   ├── renders/
│   │   ├── individual/
│   │   └── BattleSpace_Lineup.png
│   └── ASSET_CREDITS.md
└── game/
    └── assets/
        └── robots/
            ├── vanguard/
            ├── skyguard/
            ├── earthbreaker/
            ├── gemini/
            └── falcon/
```

Mỗi thư mục robot chứa ba file GLB tương ứng ba mức LOD. Mỗi robot có ảnh render nền trong suốt 2048 × 2048, ảnh nhìn từ trên cao và ảnh phối cảnh ba phần tư. Ảnh đội hình chung có độ phân giải 4K.

## 5. Tiêu chí nghiệm thu

- Đủ 5 robot hoàn chỉnh trong Blender, có thể tiếp tục chỉnh sửa.
- Phân biệt được từng loại robot khi nhìn từ trên cao ở kích thước nhỏ.
- Chuyển đổi màu xanh và đỏ mà không cần dựng lại model.
- Hoạt ảnh di chuyển lặp mượt, vũ khí khai hỏa đúng vị trí, các bộ phận không xuyên nhau ở tư thế chính.
- Gemini vận hành được hai cụm vũ khí độc lập.
- GLB nhập thành công vào Godot, giữ đúng tỷ lệ, hướng, vật liệu, khớp và hoạt ảnh.
- Có đầy đủ file nguồn, ảnh render và hồ sơ nguồn gốc tài sản.

**Phạm vi đợt này là bộ model Blender.** Sau khi hoàn thiện sẽ chuyển sang xây dựng hành tinh, camera, điều khiển robot và hệ thống chiến đấu trong Godot theo lộ trình của spec.

Hiện Blender đã kết nối thành công và Godot đã được xác nhận. Chưa có model nào được tạo vì phiên làm việc đang ở chế độ lập kế hoạch.
