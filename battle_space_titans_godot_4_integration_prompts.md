# Battle Space: Titans — Tổng Hợp Prompt Tích Hợp Godot 4

Tài liệu này tổng hợp toàn bộ prompt tích hợp cho các công trình, đơn vị không quân và hạm đội hải quân đã xuất từ Blender 5 (`.glb` 3 mức LOD, chuẩn 4 vật liệu, trục cục bộ `-Y` tiến / `+Z` lên).

---

## Mục Lục Nhanh

| STT | Phân loại | Slug / Asset ID | Vai trò chính |
| :--- | :--- | :--- | :--- |
| 1 | Công trình & Vũ khí | `missile_pad` + `icbm_missile` | Bệ phóng tên lửa chiến lược & Tên lửa bay độc lập |
| 2 | Công trình Sản xuất | `missile_factory` | Nhà máy sản xuất tên lửa & đưa ra lò |
| 3 | Công trình Sản xuất | `air_factory` | Nhà máy tạo máy bay & lính trên không |
| 4 | Không quân (`air_factory`) | `vtol_strike` | Robot bay không kích VTOL (4 vũ khí: 2 súng trong + 2 tên lửa ngoài) |
| 5 | Không quân (`air_factory`) | `heavy_gunship` | Tàu bay hạng nặng (6 vũ khí liên thanh, bay chậm, rơi nổ lan địch & ta) |
| 6 | Không quân (`air_factory`) | `fighter` | Máy bay chiến đấu phản lực (7 vũ khí, càng 3 bánh) |
| 7 | Không quân (`air_factory`) | `gunship_drone` | Robot bay vũ trang 4 rô-to chữ H (3 cụm vũ khí) |
| 8 | Không quân (`air_factory`) | `missile_jet` | Chiến cơ tên lửa hạng nhẹ (6 vũ khí: 2 pháo plasma + 4 tên lửa) |
| 9 | Không quân (`air_factory`) | `supersonic_jet` | Chiến cơ siêu thanh hạng nhẹ thân dài thon (6 vũ khí, cánh mũi Canard) |
| 10 | Không quân (`air_factory`) | `heavy_fighter` | Chiến cơ hạng nặng 0,8× Titan (9 vũ khí, trùm cuối Air Factory) |
| 11 | Hải quân (`ship_factory`) | `attack_sub` | Tàu ngầm tấn công (nổi nửa thân / lặn tàng hình cần Radar, bắn 3 miền) |
| 12 | Hải quân (`ship_factory`) | `aircraft_carrier` | Siêu mẫu hạm 45,6m (nhà máy bay di động, chỉ phòng không, cần biển ≥ 3×) |
| 13 | Hải quân (`ship_factory`) | `naval_transport` | Siêu tàu đổ bộ 32,8m (chở quân mặt đất, không sản xuất, không bắn, cần biển ≥ 3×) |
| 14 | Hải quân (`ship_factory`) | `missile_cruiser` | Tàu bệ phóng tên lửa (tự tạo 8 quả: 4 trước + 4 sau, 4 pháo 360°, bật Radar) |

---

# PHẦN I. CÔNG TRÌNH SẢN XUẤT & TÊN LỬA CHIẾN LƯỢC

## 1. Bệ Phóng Tên Lửa (`missile_pad`) & Tên Lửa Bay (`icbm_missile`)

```text
Hãy tích hợp công trình chiến lược **Bệ Phóng Tên Lửa (`missile_pad`)** và thực thể **Tên Lửa Chiến Lược Bay (`icbm_missile`)** vào dự án Battle Space: Titans (Godot 4):

### 1. Tài nguyên 3D nạp từ Blender
- **Công trình Bệ Phóng:** `game/assets/robots/missile_pad/missile_pad_lod{0,1,2}.glb` (kèm icon `portraits/missile_pad.png` đặt trong bảng `Xây dựng [B]`).
- **Thực thể Tên Lửa Bay:** `game/assets/robots/icbm_missile/icbm_missile_lod{0,1,2}.glb` (mũi tên lửa hướng theo `-Z` cục bộ trong Godot, dùng `look_at()` bám quỹ đạo mượt mà).

### 2. Vòng đời Công trình Sản Xuất Tên Lửa (4 Trạng Thái Rõ Ràng)
1. **Đang sản xuất / Chế tạo tên lửa (`PRODUCING`):**
   - Ngay khi xây xong hoặc sau khi vừa phóng xong 1 quả, người chơi có thể bấm sản xuất tên lửa chiến lược (hoặc tự động chế tạo khi đủ tài nguyên Kim loại/Điện, có thanh tiến trình nạp tên lửa rõ trên HUD của công trình).
   - Phát lặp clip **`produce_loop`** (tên lửa trồi dần lên từ hầm nạp, cánh tay cẩu thủy lực căn chỉnh, 2 cầu tiếp nhiên liệu kiểm tra khớp, radar quay nhanh).
2. **Sẵn sàng phóng (`READY`):**
   - Phát lặp clip **`idle_loop`** (tên lửa đứng vững trên bệ, khóa chặt bởi tay cẩu & 2 cầu kẹp, radar xoay 360°), bật sáng nút **Phóng Tên Lửa** (dùng chung hệ thống chọn vùng `Ground Targeting` hiện có để chọn vị trí đánh phá trên bản đồ/hành tinh).
   - Khi người chơi mở chế độ ngắm chọn vùng (trước lúc bấm xác nhận), có thể phát **`deploy`** (mở bung tay cẩu, gập 2 cầu kẹp về tháp, mở 4 lá chắn phản lực) để tạo cảm giác bệ phóng đã mở chốt sẵn sàng; nếu hủy ngắm thì phát **`fold`** khóa lại.
3. **Cử chỉ khai hỏa & Chuyển giao sang Tên lửa bay (`LAUNCHING`):**
   - Ngay khi người chơi xác nhận tọa độ mục tiêu:
     - Phát clip **`launch_seq`** (3.0s) trên công trình `missile_pad` (fallback `fire_ground`): tay cẩu & 2 cầu kẹp bật bung dứt khoát → 4 lá chắn phản lực mở góc → luồng lửa đẩy phụt rực xuống hố phóng (sinh thêm `GPUParticles3D` khói trắng dày + tia lửa cam phun ngang ra 2 cửa xả của bệ) → tên lửa `MissileRoot` bứt tốc phóng thẳng đứng lên trời.
     - Tại đúng thời điểm mũi tên lửa vượt qua độ cao của node **`LaunchClearance`** (~65%–75% clip `launch_seq`), **ẩn node `MissileRoot`** trên bệ phóng và **sinh lập tức thực thể `icbm_missile`** tại đúng tọa độ toàn cục đó (giữ hướng thẳng đứng ban đầu để chuyển giao liền mạch 100%, không bị khựng hay nhảy hình).
4. **Đóng bệ & Chờ chu kỳ mới (`RELOADING`):**
   - Sau khi `launch_seq` kết thúc, phát clip **`fold`** thu 4 lá chắn, đóng tay cẩu & 2 cầu kẹp về vị trí chờ rồi chuyển sang trạng thái chờ sản xuất quả tên lửa tiếp theo (khi bắt đầu sản xuất lại thì bật `visible = true` cho `MissileRoot` cùng clip `produce_loop`).

### 3. Quỹ đạo Bay Thực & Vụ Nổ Tên Lửa Chiến Lược (`icbm_missile`)
- **Quỹ đạo parabol / đường cong Bezier 3 điểm:** Tên lửa `icbm_missile` phát lặp clip **`move_loop`** (thân xoay khí động học nhẹ + đuôi lửa đẩy rung liên tục), tiếp tục vọt cao lên đỉnh quỹ đạo (apex cao vút trên bầu trời), uốn cong mượt mà theo đường cong Bezier bậc 3 rồi lao bổ nhào tăng tốc xuống đúng tọa độ mục tiêu.
- **Xoay mũi bám quỹ đạo:** Mỗi khung hình cập nhật `icbm.look_at(next_position, Vector3.UP)` (xử lý an toàn vector `up` khi tên lửa đang bay thẳng đứng gần góc 90° để không bị lỗi `look_at` trùng trục) và gắn vệt khói trắng dài + ánh sáng cam bám theo node **`ThrustTrail`**.
- **Va chạm & Nổ diện rộng:** Khi `WarheadTip` chạm mặt đất tại mục tiêu, giải phóng `icbm_missile`, gây sát thương nổ AOE cực lớn (mạnh nhất ở tâm nổ, giảm dần ra rìa, cộng thêm hệ số phá công trình) kèm hiệu ứng VFX vụ nổ chiến lược 3 nhịp (chớp sáng lõi trắng–cam → cầu lửa & nấm khói bốc cao → vòng sóng xung kích lan rộng trên mặt đất + rung camera nhẹ nếu đang nhìn vùng nổ).
- **Cân bằng & Chống lỗi:** Đảm bảo nếu Bệ Phóng bị phá hủy sau khi tên lửa đã rời bệ thì quả `icbm_missile` đang bay vẫn tiếp tục bay đến mục tiêu và nổ bình thường (không bị null reference).
```

---

## 2. Nhà Máy Sản Xuất Tên Lửa (`missile_factory`)

```text
Hãy tích hợp công trình sản xuất **Nhà Máy Sản Xuất Tên Lửa (`missile_factory`)** nạp từ `game/assets/robots/missile_factory/missile_factory_lod{0,1,2}.glb` (kèm icon `portraits/missile_factory.png` trong bảng `Xây dựng [B]`) vào dự án Battle Space: Titans (Godot 4) với đầy đủ hiệu ứng sản xuất, cử chỉ đưa tên lửa ra lò và liên kết sử dụng tên lửa:

### 1. Quy trình Sản Xuất & Hiệu Ứng 3D (Production VFX)
- **Trạng thái chờ (`IDLE` — chưa sản xuất hoặc kho tên lửa đã đầy):**
  - Phát lặp clip **`idle_loop`** (2 chảo radar trên tháp điều khiển quay 360°, cửa cổng trước đóng kín).
- **Trạng thái đang sản xuất tên lửa (`PRODUCING`):**
  - Khi người chơi đặt hàng sản xuất tên lửa (hoặc bật chế độ tự động chế tạo khi còn chỗ trong kho), phát lặp clip **`produce_loop`** (4 cánh tay robot liên tục gập xuống hàn lắp ráp, tia hồ quang `WeldArc` nhấp nháy trên thân tên lửa, cầu trục treo di chuyển, 2 chảo radar quay nhanh 720°, 2 thùng tiếp liệu trượt đều ở 2 cửa phụ).
  - **VFX bổ sung gắn trực tiếp theo Empty markers của `.glb`:**
    - Tại **`WeldSparkPoint`**: phát tia lửa hàn điện màu xanh cyan–trắng bắn nhẹ (`GPUParticles3D` nhẹ, đồng bộ bật/tắt theo nhịp nhấp nháy của quá trình hàn).
    - Tại **`ExhaustStackL`** và **`ExhaustStackR`**: phát luồng hơi nóng / khói công nghiệp mỏng bốc lên từ 2 ống khói sau nóc.

### 2. Cử Chỉ "Đưa Ra Lò" & Đưa Tên Lửa Vào Sử Dụng (`ROLLOUT / DELIVERY`)
- Ngay khi tiến trình chế tạo 1 quả tên lửa đạt **100%**:
  1. Phát clip **`deploy`**: 4 cánh tay robot thu gọn lên cao, 2 cánh cửa thép trước (`MainDoorL/R`) trượt mở rộng sang hai bên, quả tên lửa hoàn chỉnh (`OutputMissile`) trượt mượt từ khoang lắp ráp thẳng ra bệ ray xuất xưởng tại **`DeployExit`**.
  2. **VFX Ra Lò tại `SpawnPoint` / `DeployExit`:** Phát luồng hơi áp suất màu trắng–cyan xịt nhẹ khi cửa lò vừa mở kèm 1 xung ánh sáng quét (scan flash) xác nhận tên lửa hoàn tất.
  3. **Cấp tên lửa để sử dụng ngay:**
     - Ngay thời điểm `OutputMissile` ra tới cuối bệ ray (`~85%` clip `deploy`), **cộng +1 Tên lửa sẵn sàng** vào hệ thống tên lửa của người chơi (nếu người chơi đã xây **Bệ Phóng Tên Lửa `missile_pad`**, tự động ưu tiên nạp thẳng quả tên lửa vào bệ phóng đang trống để sẵn sàng phóng `icbm_missile`; đồng thời hiển thị số lượng tên lửa dự trữ trên HUD để có thể khai hỏa liên tục ngay khi bệ phóng đóng nắp xong).
     - Bật thông báo ngắn gọn trên HUD (ví dụ: `"Tên lửa mới đã ra lò — Sẵn sàng khai hỏa!"`).
  4. **Đóng lò & Tiếp tục dây chuyền:** Sau khi tên lửa ra lò được thu nạp, phát clip **`fold`** (đóng kín 2 cánh cửa thép trước và đưa 4 tay hàn về vị trí sẵn sàng). Nếu hàng đợi sản xuất vẫn còn tên lửa, tự động chuyển ngay về `produce_loop`; nếu hết hàng đợi thì về `idle_loop`.

### 3. Yêu cầu kỹ thuật & Cân bằng
- Footprint công trình khớp đúng kích thước lưới (~6.8m × 7.4m), mặt trước (`-Y`) hướng về phía cổng xuất lò `DeployExit`, không chặn vùng đường đi của xe phía trước bệ ray.
- Nếu xây nhiều `missile_factory`, tốc độ sản xuất tên lửa tăng song song (mỗi nhà máy chạy chu kỳ `produce_loop` → `deploy` độc lập và cộng chung vào kho/bệ phóng).
- Xử lý an toàn `GPUParticles3D` và timer nếu nhà máy bị phá hủy giữa lúc đang sản xuất hoặc đang chạy `deploy` (không lỗi null reference).
```

---

## 3. Nhà Máy Tạo Máy Bay / Lính Trên Không (`air_factory`)

```text
Hãy tích hợp mô hình 3D mới cho công trình **Nhà Máy Tạo Máy Bay / Lính Trên Không (`air_factory`)** từ `game/assets/robots/air_factory/air_factory_lod{0,1,2}.glb` (kèm icon `portraits/air_factory.png` trong bảng `Xây dựng [B]`) vào dự án Battle Space: Titans (Godot 4):

### 1. Vai trò & Danh sách Đơn vị Trên Không
- `air_factory` là nhà máy chuyên sản xuất toàn bộ các đơn vị bay (`missile_jet`, `supersonic_jet`, `fighter`, `vtol_strike`, `gunship_drone`, `heavy_gunship`, `heavy_fighter`).
- Footprint đặt công trình vừa khớp thân hangar (~7.2m × 7.9m), hướng mặt trước (`-Y`) về phía Đường Băng Cất Cánh (`RunwayPoint` → `TakeoffExit`) để đơn vị bay cất cánh thoáng ra ngoài, không va chạm vào collider công trình.

### 2. Đồng bộ Hoạt ảnh Sản Xuất & Chuỗi Cất Cánh
1. **Chờ lệnh (`IDLE`):** Phát lặp **`idle_loop`** (chảo radar tháp không lưu quay 360°, cần cẩu tháp đung đưa nhẹ).
2. **Đang chế tạo (`PRODUCING`):**
   - Phát lặp **`produce_loop`** (4 cánh tay robot hàn lắp ráp thân tiêm kích, tia hồ quang `WeldArc` nhấp nháy, cần cẩu tháp xoay qua lại, radar quay nhanh 720°).
   - **VFX Hàn lắp ráp:** Gắn một `GPUParticles3D` tia lửa hàn màu xanh cyan–trắng gọn nhẹ tại tọa độ toàn cục của node **`WeldSparkPoint`**, tự bật khi đang sản xuất và tắt khi hoàn tất.
3. **Xuất xưởng & Cất cánh (`LAUNCH / SPAWN`):**
   - Khi hoàn tất 1 đơn vị bay:
     - Phát clip **`deploy`** (4 tay hàn thu gọn, 2 tấm chắn phản lực đầu đường băng gập phẳng xuống, máy bay mẫu `HangarJet` phụt lửa lăn đà từ `SpawnPoint` qua `RunwayPoint` và cất cánh vút lên tới **`TakeoffExit`**).
     - Ngay tại thời điểm máy bay mẫu đạt đỉnh cất cánh (~85%–95% clip `deploy`), **sinh đơn vị bay thực tế** của người chơi tại tọa độ toàn cục của **`TakeoffExit`** (đang ở độ cao bay hành trình, tự động bay thẳng ra điểm tập kết / rally point trên không, không bị vướng địa hình hay kẹt cửa nhà máy).
     - Sau đó phát nhanh **`fold`** để dựng lại tấm chắn phản lực, hạ 4 tay hàn về tư thế chuẩn bị rồi chuyển về `produce_loop` (nếu còn hàng đợi) hoặc `idle_loop`.
```

---

# PHẦN II. ĐỘI HÌNH KHÔNG QUÂN (`air_factory`)

## 4. VTOL Aerial Strike Mecha (`vtol_strike`) — 4 Vũ Khí (2 Súng Trong + 2 Tên Lửa Ngoài)

```text
Hãy cập nhật lại hệ thống vũ khí và hoạt ảnh tấn công cho đơn vị **VTOL Aerial Strike Mecha (`vtol_strike`)** (nạp từ `game/assets/robots/vtol_strike/vtol_strike_lod{0,1,2}.glb`, kèm icon `portraits/vtol_strike.png`, sản xuất từ `air_factory`) trong Battle Space: Titans (Godot 4) với đủ **4 vũ khí tách thành 2 cụm hồi chiêu độc lập (2 súng trong + 2 tên lửa ngoài)**:

### 1. Hai cụm vũ khí độc lập (tổng 4 súng — đều đánh được CẢ Đất lẫn Không)
1. **Cụm Trong — 2 Súng Plasma Liên Thanh (`InnerGunMuzzleL`, `InnerGunMuzzleR`):**
   - **Tầm bắn:** Tầm trung (`~14–16 m`).
   - **Cơ chế bắn:** Hồi chiêu ngắn (`~0.9–1.2s`), bắn loạt **4 viên đạn Plasma xanh cyan** tốc độ cao luân phiên Trái → Phải → Trái → Phải từ `InnerGunMuzzleL` và `InnerGunMuzzleR` (đạn động năng/plasma bay nhanh, không AOE, chuyên diệt bộ binh, xe nhẹ và không chiến).
2. **Cụm Ngoài — 2 Bệ Tên Lửa Dẫn Đường Dưới Cánh (`OuterMissileMuzzleL`, `OuterMissileMuzzleR`):**
   - **Tầm bắn:** **Xa hơn 2 súng trong** (`~19–22 m`) để mở màn tấn công từ xa ngay khi vừa tiếp cận.
   - **Cơ chế bắn:** Hồi chiêu riêng (`~3.0–3.6s`), mỗi lần khai hỏa phóng **2 quả tên lửa dẫn đường lệch nhịp `0.15s`** từ `OuterMissileMuzzleR` và `OuterMissileMuzzleL` (tên lửa tự uốn quỹ đạo bám mục tiêu + vệt khói sáng + sát thương xuyên giáp và nổ AOE nhỏ — cực mạnh trước xe tăng, tàu chiến, công trình và máy bay nặng).

### 2. Phân bổ 4 Clip Hoạt Ảnh Tấn Công Theo Đúng Khoảng Cách & Hồi Chiêu
- **Trường hợp A — Địch ở tầm xa (chỉ trong tầm 2 Tên Lửa Ngoài, chưa vào tầm 2 Súng Trong):**
  - Chỉ khai hỏa 2 tên lửa ngoài từ `OuterMissileMuzzleL/R` và phát clip **`fire_missiles`** (2 súng trong đứng yên, 2 cụm tên lửa ngoài chúi khóa & giật phóng kèm tia phụt đuôi), đồng thời VTOL tiếp tục lướt vào tầm bắn súng trong.
- **Trường hợp B — Địch trong tầm cả 4 súng & Tên Lửa Ngoài đã hồi chiêu xong (Full 4-Weapon Salvo):**
  - **Đánh mục tiêu mặt đất:** Khai hỏa **đồng thời cả 4 súng** (`InnerGunMuzzleL/R` + `OuterMissileMuzzleL/R`) và phát clip **`fire_ground`**.
  - **Đánh mục tiêu trên không:** Khai hỏa **đồng thời cả 4 súng** và phát clip **`fire_air`**.
- **Trường hợp C — Địch trong tầm nhưng 2 Tên Lửa Ngoài đang hồi chiêu:**
  - Chỉ bắn liên tục **2 súng trong** từ `InnerGunMuzzleL/R` và phát clip **`fire_blasters`**.

### 3. Bay VTOL & VFX Đuôi Phản Lực
- Khi đang bay tiếp cận phát **`move_loop`** (2 động cơ VTOL nghiêng về trước + vệt plasma mảnh gắn theo `ExhaustL` / `ExhaustR`); khi dừng treo yểm trợ tại chỗ có thể dùng `idle_loop` hoặc `deploy` (ngửa động cơ VTOL phanh khí ổn định hỏa lực).
```

---

## 5. Tàu Bay Hạng Nặng (`heavy_gunship`) — 6 Vũ Khí Liên Thanh + Bay Chậm + Rơi Nổ Địch & Ta

```text
Hãy cập nhật hệ thống chiến đấu cho đơn vị **Tàu Bay Hạng Nặng (`heavy_gunship`)** (nạp từ `game/assets/robots/heavy_gunship/heavy_gunship_lod{0,1,2}.glb`, kèm icon `portraits/heavy_gunship.png`, sản xuất tại `air_factory`) trong Battle Space: Titans (Godot 4) với đủ **6 vũ khí liên thanh độc lập**, tốc độ bay rất chậm và vụ nổ tự hủy gây sát thương lên cả địch lẫn ta:

### 1. Cấu hình đủ 6 vũ khí chạy hồi chiêu độc lập (Đều đánh được CẢ Đất lẫn Không)
1. **Súng 1 & 2 (Ở trong — 2 Súng Liên Thanh 6 Nòng):** `InnerGunMuzzleR`, `InnerGunMuzzleL`
   - **Tầm bắn:** Tầm trung (`~14–16 m`).
   - **Cơ chế:** Bắn liên thanh tốc độ cực nhanh (`8–10 phát/giây`), luân phiên 2 nòng Gatling bắn vệt đạn plasma xanh cyan dày đặc.
2. **Súng 3 & 4 (Ở giữa — 2 Hộp Tên Lửa 12 Ống sườn thân):** `MidPodMuzzleR`, `MidPodMuzzleL`
   - **Tầm bắn:** Tầm trung–xa (`~17–19 m`).
   - **Cơ chế:** Bắn **rốc-két liên thanh tốc độ nhanh** (xả loạt 4–6 quả rốc-két nhỏ liên tiếp lệch nhịp giữa 2 hộp sườn, cooldown ngắn `~1.8–2.2s`), sát thương nổ AOE nhỏ.
3. **Súng 5 (Ở ngoài cánh phải — 1 Hộp Tên Lửa 15 Ống):** `OuterPodMuzzle`
   - **Tầm bắn:** Tầm trung–xa (`~18–20 m`).
   - **Cơ chế:** Xả **mưa rốc-két liên thanh dày đặc** (5–6 quả liên tiếp cách nhau `0.08s`, cooldown `~2.2–2.6s`) kèm độ tỏa nhẹ (spread).
4. **Súng 6 (Ở ngoài cánh trái — 4 Quả Tên Lửa To Dẫn Đường):** `HeavyMissileMuzzle1`, `HeavyMissileMuzzle2`, `HeavyMissileMuzzle3`, `HeavyMissileMuzzle4`
   - **Tầm bắn:** **Xa nhất (`~21–24 m`)**.
   - **Cơ chế:** Phóng **liên hoàn nhanh cả 4 quả tên lửa to** cách nhau `0.15s` theo đúng thứ tự `1 → 2 → 3 → 4` từ 4 node muzzle riêng (cooldown cả loạt `~3.8–4.5s`). Sát thương xuyên giáp + nổ AOE lớn.

### 2. Đồng bộ 5 Clip Hoạt Ảnh Tấn Công
- **Từ 2 nhóm vũ khí trở lên cùng xả:** Phát **`fire_ground`** (mục tiêu đất) hoặc **`fire_air`** (mục tiêu không).
- **Địch ở tầm xa nhất (chỉ trong tầm 4 quả tên lửa to ngoài):** Phát **`fire_heavy_missiles`**.
- **Chỉ 3 hộp rốc-két (2 hộp giữa + 1 hộp ngoài) đang xả:** Phát **`fire_mid_pods`**.
- **Chỉ 2 súng liên thanh 6 nòng ở trong đang xả:** Phát **`fire_inner`**.

### 3. Di chuyển Rất Chậm & Rơi Nổ Gây Dame Lên Cả Địch Lẫn Ta
- **Tốc độ di chuyển rất chậm:** Bay và xoay thân chậm, bù lại máu và giáp siêu dày. Phát **`move_loop`** khi di chuyển và treo tại chỗ (`idle_loop` / `deploy`) khi oanh tạc.
- **Tự hủy gây sát thương CẢ Địch lẫn Ta khi bị bắn hạ:**
  - Khi HP về `0`, chuyển sang trạng thái rơi mất lái (`DYING`), ngắt điều khiển và vũ khí, phát clip **`death_crash`** (~1.2–1.5s) kèm khói lửa từ `CoreBlastOrigin` cho đến khi chạm mặt đất/mặt nước.
  - Khi chạm đất (hoặc hết `death_crash`), kích nổ lò phản ứng diện rộng tại **`CoreBlastOrigin`**: gây **sát thương nổ AOE rất lớn cho TẤT CẢ đơn vị và công trình trong bán kính ~8–10 m, bao gồm CẢ QUÂN ĐỊCH LẪN QUÂN TA (bỏ qua lọc phe/friendly-fire)**, giảm dần từ tâm ra rìa kèm VFX cầu lửa lõi plasma + vòng sóng xung kích + rung camera nhẹ.
```

---

## 6. Máy Bay Chiến Đấu (`fighter`) — Tiêm Kích Phản Lực 7 Vũ Khí

```text
Hãy thêm đơn vị tiêm kích tốc độ cao mới vào **Nhà Máy Tạo Máy Bay (`air_factory`)**: **Máy Bay Chiến Đấu (`fighter`)** nạp model từ `game/assets/robots/fighter/fighter_lod{0,1,2}.glb` (kèm icon `portraits/fighter.png`) trong Battle Space: Titans (Godot 4):

1. **Vai trò Tiêm kích siêu thanh tốc độ cao (Fast Air-Superiority & Strike Jet):**
   - Sản xuất tại `air_factory`, cất cánh trực tiếp từ `TakeoffExit`.
   - Tốc độ bay rất nhanh, bay lượn vòng chiến thuật mượt mà (nghiêng cánh bank-roll khi đổi hướng), phát **`move_loop`** với vệt lửa đốt sau mảnh bám theo 2 node **`ExhaustL`** / **`ExhaustR`**; máu mỏng hơn `vtol_strike` và `heavy_gunship`.
2. **Hệ thống vũ khí 3 tầng tách biệt (Đánh chặn trên không là chủ lực + Không kích mặt đất):**
   - **Không chiến (`fire_air`):** Phóng tên lửa đánh chặn tốc độ cực cao từ 2 ray đầu cánh **`TipMissileMuzzleR/L`** và 2 tên lửa đa năng **`MidMissileMuzzleR/L`**, kết hợp bắn liên thanh từ pháo mũi **`NoseGunMuzzle`**.
   - **Không kích mặt đất (`fire_ground` / `fire_bombs`):** Bổ nhào nhanh thả/phóng cặp đạn công kích hạng nặng từ 2 giá treo trong **`InnerPodMuzzleR/L`** (xuyên giáp + nổ AOE nhỏ) kèm loạt đạn pháo mũi **`NoseGunMuzzle`**.
   - Khi các tên lửa đang hồi chiêu, vẫn bắn liên thanh bằng pháo mũi phát clip **`fire_gun`**.
3. **Hạ cánh bảo trì (tùy chọn):** Khi đậu tại sân bay/căn cứ có thể phát **`deploy`** để bung càng hạ cánh 3 bánh và tắt luồng đốt sau, phát **`fold`** thu càng khi cất cánh lại.
```

---

## 7. Heavy Gunship Drone (`gunship_drone`) — 4 Rô-to Chữ H

```text
Hãy thêm đơn vị không quân mới vào **Nhà Máy Tạo Máy Bay (`air_factory`)**: **Heavy Gunship Drone (`gunship_drone` — Robot Bay Vũ Trang Hạng Nặng)** nạp model từ `game/assets/robots/gunship_drone/gunship_drone_lod{0,1,2}.glb` (kèm icon `portraits/gunship_drone.png`) trong Battle Space: Titans (Godot 4):

1. **Vai trò Drone Hỏa Lực Yểm Trợ Tầm Trung–Nặng (Quad-Rotor Gunship Drone):**
   - Sản xuất tại `air_factory`, cất cánh từ `TakeoffExit`.
   - Cơ động đứng treo ổn định trên không nhờ 4 rô-to chữ H (nhanh hơn `heavy_gunship` nhưng chậm hơn `vtol_strike` và `fighter`), máu và giáp ở mức trung–nặng, phát **`move_loop`** khi di chuyển và **`idle_loop` / `deploy`** khi đứng treo yểm trợ tại chỗ.
2. **Hệ thống 3 Vũ Khí Yểm Trợ Độc Lập (Đánh Cả Đất lẫn Không):**
   - **Pháo Xoay Gatling Plasma 6 Nòng ở giữa (`GatlingMuzzle`):** Bắn liên thanh tốc độ cao (vệt đạn plasma xanh cyan dày, tầm trung). Khi 2 bệ rốc-két đang hồi chiêu, vẫn bắn liên tục và phát clip **`fire_gatling`**.
   - **2 Bệ Rốc-két 9 Ống dưới cánh (`RocketMuzzleR`, `RocketMuzzleL`):** Tầm bắn xa hơn pháo Gatling một chút, chạy hồi chiêu riêng (`~2.6s–3.2s`) phóng loạt 4–6 quả rốc-két lệch nhịp giữa 2 bên gây sát thương nổ AOE nhỏ. Khi địch mới vào tầm rốc-két, phát clip **`fire_rockets`**.
   - **Xả đồng thời cả 3 vũ khí:** Khai hỏa cùng lúc từ `GatlingMuzzle` + `RocketMuzzleR/L` và phát **`fire_ground`** (mục tiêu đất) hoặc **`fire_air`** (mục tiêu trên không).
3. **VFX 4 luồng nâng:** Gắn hiệu ứng sóng gió/ánh sáng cyan mảnh dưới 4 node **`ExhaustFL`**, **`ExhaustFR`**, **`ExhaustRL`**, **`ExhaustRR`** khi bay thấp gần mặt đất hoặc mặt nước.
```

---

## 8. Chiến Cơ Tên Lửa Hạng Nhẹ (`missile_jet`)

```text
Hãy thêm đơn vị không quân hạng nhẹ mới vào **Nhà Máy Tạo Máy Bay (`air_factory`)**: **Chiến Cơ Tên Lửa Hạng Nhẹ (`missile_jet`)** nạp model từ `game/assets/robots/missile_jet/missile_jet_lod{0,1,2}.glb` (kèm icon `portraits/missile_jet.png`) trong Battle Space: Titans (Godot 4):

1. **Vai trò Chiến Cơ Đánh Chặn & Phóng Tên Lửa Hạng Nhẹ (Light Missile Fighter):**
   - Sản xuất tại `air_factory` với **giá rẻ hơn, thời gian sản xuất nhanh hơn** `fighter`, `vtol_strike` và `heavy_gunship` để xây thành phi đội cơ động (3–5 chiếc).
   - **Cơ động siêu nhanh, máu mỏng:** Tốc độ bay và độ linh hoạt lượn vòng rất cao, cất cánh từ `TakeoffExit`, phát **`move_loop`** với 2 luồng đốt sau mảnh bám theo **`ExhaustR`** và **`ExhaustL`**.
2. **Hệ thống 6 Vũ Khí (4 Tên Lửa Phóng Loạt Nhanh + 2 Pháo Plasma Trong Cánh):**
   - **Cụm 1 — 4 Tên Lửa Hạng Nhẹ (`MidMissileMuzzleR`, `MidMissileMuzzleL`, `TipMissileMuzzleR`, `TipMissileMuzzleL`):** Bắn được CẢ không lẫn đất ở tầm mở màn xa (`~19–21 m`), phóng loạt nhanh 4 quả cách nhau `0.12s` theo thứ tự `MidR → MidL → TipR → TipL` (cooldown `~2.8–3.2s`).
   - **Cụm 2 — 2 Pháo Plasma Hộp Vuông Trong Cánh (`PlasmaMuzzleR`, `PlasmaMuzzleL`):** Tầm bắn trung bình (`~13–15 m`), bắn loạt liên thanh tia plasma xanh cyan luân phiên 2 bên.
   - **Đồng bộ 4 clip bắn:** Mở màn tầm xa phát **`fire_missiles`**; trong tầm cả 6 súng phát **`fire_ground`** hoặc **`fire_air`**; khi 4 tên lửa hồi chiêu phát **`fire_plasma`**.
3. **Hạ cánh bảo trì (tùy chọn):** Phát **`deploy`** bung càng 3 bánh và tắt luồng đốt sau; phát **`fold`** thu càng khi xuất kích.
```

---

## 9. Chiến Cơ Siêu Thanh Hạng Nhẹ (`supersonic_jet`) — Thân Dài Thon, Cánh Mũi Canard

```text
Hãy thêm đơn vị tiêm kích siêu thanh mới vào **Nhà Máy Tạo Máy Bay (`air_factory`)**: **Chiến Cơ Siêu Thanh Hạng Nhẹ (`supersonic_jet`)** nạp model từ `game/assets/robots/supersonic_jet/supersonic_jet_lod{0,1,2}.glb` (kèm icon `portraits/supersonic_jet.png`) trong Battle Space: Titans (Godot 4):

1. **Vai trò Đánh Chặn & Đột Kích Siêu Thanh (Ultra-Fast Canard Interceptor):**
   - Sản xuất tại `air_factory` (cất cánh từ `TakeoffExit`) với **tốc độ bay nhanh nhất toàn game** và góc cua siêu linh hoạt nhờ cặp cánh mũi Canard; giá hạng nhẹ–trung, máu mỏng.
   - Phát **`move_loop`** với 2 vệt lửa đốt sau siêu thanh kéo dài bám theo **`ExhaustR`** và **`ExhaustL`**.
2. **Hệ thống 6 Vũ Khí (2 Pháo Rail Plasma Đầu Cánh + 4 Tên Lửa Dưới Cánh — Đánh Cả Không lẫn Đất):**
   - **Cụm 1 — 2 Pháo Rail Plasma Đầu Cánh (`TipLaserMuzzleR`, `TipLaserMuzzleL`):** Tốc độ đạn tia cực nhanh, bắn loạt liên thanh 4 phát luân phiên 2 đầu cánh (hồi chiêu `~0.85–1.1s`).
   - **Cụm 2 — 4 Tên Lửa Dưới Cánh (`InnerMissileMuzzleR`, `InnerMissileMuzzleL`, `OuterMissileMuzzleR`, `OuterMissileMuzzleL`):** Tầm bắn xa hơn (`~19–22 m`), hồi chiêu `~3.0–3.5s` phóng loạt nối tiếp `InnerR → InnerL → OuterR → OuterL` (cách nhau `0.12s`).
   - **Đồng bộ 4 clip tấn công:** Tầm xa phát **`fire_missiles`**; trong tầm cả 6 vũ khí phát **`fire_ground`** hoặc **`fire_air`**; khi 4 tên lửa hồi chiêu phát **`fire_lasers`**.
3. **Phanh khí Canard (`deploy` / `fold`):** Khi giảm tốc đột ngột hoặc tuần tra điểm tập kết có thể phát **`deploy`** mở góc 2 cánh mũi Canard hãm khí, rồi phát **`fold`** khi tăng tốc trở lại.
```

---

## 10. Chiến Cơ Hạng Nặng (`heavy_fighter`) — 0,8× Titan, Trùm Cuối Air Factory

```text
Hãy thêm đơn vị không quân tối thượng (trùm cuối) vào **Nhà Máy Tạo Máy Bay (`air_factory`)**: **Chiến Cơ Hạng Nặng (`heavy_fighter`)** nạp model từ `game/assets/robots/heavy_fighter/heavy_fighter_lod{0,1,2}.glb` (kèm icon `portraits/heavy_fighter.png`) trong Battle Space: Titans (Godot 4):

### 1. Kích Thước 0.8× Titan, Trâu Bò Nhất & Chậm Chạp Nhất Nhà Máy
- **Kích thước thực tế:** Giữ đúng tỷ lệ khổng lồ (~6.75m × 8.25m, tương đương **0.8 lần kích thước Titan**). Khi xuất xưởng từ `air_factory`, sinh trực tiếp ngoài khoảng không thoáng trên cao (dịch thêm `+1.5m` chiều cao và tiến nhẹ phía trước `TakeoffExit`) để cánh không vướng thân nhà máy.
- **Thông số Apex Unit:** Giá đắt nhất và chế tạo lâu nhất trong `air_factory` (chỉ xếp sau Titan); máu & giáp trâu bò nhất toàn bộ không quân; tốc độ di chuyển & xoay thân chậm chạp nhất trong `air_factory`.

### 2. Hỏa Lực Tốt Nhất Nhà Máy — 4 Cụm Vũ Khí Độc Lập (Tổng 9 Súng)
1. **Cụm 1 — Pháo Công Thành Plasma Dưới Cằm (`MainCannonMuzzle`):** Bắn cả mục tiêu mặt đất lẫn trên không cỡ lớn ở tầm xa (`~20–23 m`), sát thương xuyên giáp cực lớn + nổ plasma lan nhỏ. Khi chỉ pháo cằm bắn, phát **`fire_siege`**.
2. **Cụm 2 — 2 Tháp Pháo Tự Động Đôi Trên Lưng (`DorsalTurretR/L` → `DorsalMuzzleR/L`):** Tự động xoay 360° ngắm bắn độc lập cả máy bay/drone bám đuôi lẫn bộ binh/xe nhẹ mặt đất. Khi chỉ 2 tháp pháo lưng bắn tự vệ, phát **`fire_turrets`**.
3. **Cụm 3 — 2 Quả Bom / Ngư Lôi Công Thành Trong Cánh (`HeavyBombMuzzleR`, `HeavyBombMuzzleL`):** CHỈ đánh mục tiêu mặt đất / công trình / tàu chiến / Titan (cooldown `~4.0–4.8s`), sát thương nổ AOE rất lớn + phá công trình cực mạnh.
4. **Cụm 4 — 4 Tên Lửa Hạng Nặng Ngoài Cánh (`MidMissileMuzzleR/L`, `OuterMissileMuzzleR/L`):** Bắn được CẢ trên không lẫn dưới đất ở tầm xa (`~22–25 m`), phóng nối tiếp `MidR → MidL → OuterR → OuterL` cách nhau `0.15s`.
- **Đồng bộ clip tấn công:** Tổng công kích mặt đất phát **`fire_ground`**; không chiến tổng lực phát **`fire_air`**; oanh tạc tầm xa bằng bom + 4 tên lửa ngoài phát **`fire_bombs`**.
- **VFX Phản lực:** Gắn 2 luồng lửa/khói đốt sau cỡ lớn bám theo **`ExhaustR`** và **`ExhaustL`**; khi hạ cánh bảo trì phát **`deploy`** thả càng 3 bánh.
```

---

# PHẦN III. HẠM ĐỘI HẢI QUÂN (`ship_factory`)

## 11. Tàu Ngầm Tấn Công (`attack_sub`) — Nổi Nửa Thân, Lặn Tàng Hình Cần Radar, Bắn 3 Miền

```text
Hãy thêm đơn vị hải quân tàng hình mới vào **Xưởng Đóng Tàu Chiến (`ship_factory` / Naval Shipyard)**: **Tàu Ngầm Tấn Công (`attack_sub`)** nạp model từ `game/assets/robots/attack_sub/attack_sub_lod{0,1,2}.glb` (kèm icon `portraits/attack_sub.png`) trong Battle Space: Titans (Godot 4) với 3 cơ chế cốt lõi sau:

### 1. Cơ Chế 2 Trạng Thái Độ Sâu (Nổi Đúng 1 Nửa Thân ↔ Lặn Chìm Hoàn Toàn)
- **Căn mớn nước chính xác bằng `WaterlineMark`:** Ở trạng thái **Nổi (`SURFACED`)**, chỉ đúng 1 nửa thân trên nhô lên trên mặt biển, toàn bộ nửa thân dưới tối màu và 2 chân vịt ngập dưới nước.
- **Chuyển đổi Nổi / Lặn (`Lặn / Nổi [D]`):**
  - **Lặn (`SURFACED → SUBMERGED`):** Phát clip **`deploy`** (4 cánh lặn chúc góc, thu gọn cụm kính tiềm vọng, mũi chúi xuống và chìm hoàn toàn xuống dưới mặt nước, kèm VFX bong bóng) → lặp **`submerged_loop`**.
  - **Ngoi lên (`SUBMERGED → SURFACED`):** Phát clip **`fold`** → về `idle_loop` / `move_loop`.
  - Lúc nổi chạy 100% tốc độ & tầm nhìn rộng hơn; lúc lặn chạy ~75–80% tốc độ nhưng **tàng hình hoàn toàn**.

### 2. Cơ Chế Tàng Hình Dưới Nước — CHỈ Bị Radar Dò Ra Mới Xác Định Vị Trí Để Bắn
- Khi đang **Lặn (`SUBMERGED`)**: vô hình và không thể bị chọn làm mục tiêu bởi các đơn vị/trụ thông thường của địch.
- Kiểm tra tọa độ **`RadarSignature`** nằm trong `radar_detection_radius` của công trình/đơn vị có Radar/Sonar của địch:
  - **Chưa bị quét:** Ẩn hoàn toàn model & thanh máu với địch; phe ta thấy tàu hơi mờ xanh dưới nước.
  - **Bị Radar quét trúng (`detected_by_radar = true`):** Lộ vị trí kèm vòng ping cảnh báo trên mặt nước → địch mới được khóa mục tiêu và bắn hạ. Thoát khỏi vùng Radar ~1.5s sẽ ẩn tàng hình trở lại.

### 3. Hệ Thống Ngư Lôi & Tên Lửa Đa Miền (Đất – Biển – Trên Không)
Có thể khai hỏa ở cả 2 trạng thái Nổi lẫn Lặn (khi lặn phát **`fire_submerged`**):
- **Mục tiêu Mặt Biển:** Phóng 2 quả Ngư Lôi từ **`SeaTorpedoMuzzleR/L`** (`fire_sea` khi nổi, `fire_submerged` khi lặn).
- **Mục tiêu Mặt Đất:** Bật 4 nắp hầm VLS, phóng Ngư Lôi Bay / Tên Lửa Hành Trình từ **`MultiMuzzle1..4`** (`fire_ground` khi nổi, `fire_submerged` khi lặn).
- **Mục tiêu Trên Không:** Bật 4 nắp hầm VLS, phóng Tên Lửa Đối Không từ **`MultiMuzzle1..4`** (`fire_air` khi nổi, `fire_submerged` khi lặn).
- Tách hồi chiêu độc lập giữa 2 ống phóng ngư lôi biển (`~2.2–2.6s`) và cụm 4 hầm phóng VLS (`~3.4–4.0s`).
```

---

## 12. Tàu Chứa & Sản Xuất Máy Bay (`aircraft_carrier`) — 45,6m Siêu Khổng Lồ, Chỉ Phòng Không, Cần Biển ≥ 3×

```text
Hãy cập nhật kích thước, điều kiện hạ thủy trên biển lớn và cơ chế hoạt động cho siêu chiến hạm **Tàu Chứa & Sản Xuất Máy Bay (`aircraft_carrier`)** nạp từ `game/assets/robots/aircraft_carrier/aircraft_carrier_lod{0,1,2}.glb` (kèm icon `portraits/aircraft_carrier.png`) trong Battle Space: Titans (Godot 4):

### 1. Kích Thước Siêu Khổng Lồ (>9× Máy Bay To Nhất & To Hơn Cả Titan)
- Giữ nguyên scale 1:1 từ file `.glb` (~45.6m dài × 23.1m rộng × 21.0m cao — diện tích boong lớn hơn gấp 15 lần `heavy_fighter` và lớn hơn cả Titan).
- Căn mặt nước theo **`WaterlineMark`** (`z = 2.16m`); cập nhật collider, selection ring và thanh máu tương xứng. Máu & giáp siêu nặng, tốc độ di chuyển & quay đầu rất chậm.

### 2. Ràng Buộc Bắt Buộc: KHÔNG Được Sản Xuất Ở Vùng Nước Nhỏ — Phải Là Vùng Biển Lớn Gấp ≥ 3 Lần Mẫu Hạm
Xây dựng hàm `validate_carrier_sea_requirement(ship_factory)` (có cache):
1. **Đo vùng nước liên thông (Flood-Fill / BFS)** từ cửa hạ thủy của `ship_factory` trên lưới mặt nước sâu đi được.
2. **Điều kiện vượt qua:**
   - `connected_sea_area >= 3.0 * carrier_footprint_area` (tối thiểu `>= 3.165 m²` mặt nước sâu liên thông).
   - Khoảng trống cửa hạ thủy `clearance_width >= 1.5 * carrier_width` để không kẹt bờ.
3. **Khóa UI & AI:** Nếu không đạt chuẩn, khóa (disable) nút đóng `aircraft_carrier`, chặn AI gọi đóng và hiện cảnh báo: `"Không thể đóng Mẫu Hạm tại đây — Cần vùng biển lớn gấp ít nhất 3 lần kích thước tàu!"`.

### 3. Cơ Chế Nhà Máy Tạo Máy Bay Di Động + Chỉ Bắn Trên Không
- Mở bảng **`Sản xuất [T]`** giống hệt `air_factory` để tạo đủ mọi đơn vị không quân ngay trên biển: đang chế tạo phát **`produce_loop`** + tia lửa hàn tại `WeldSparkPoint`; hoàn tất phát **`deploy`** cho tiêm kích phóng dọc boong rồi sinh đơn vị bay thật tại **`TakeoffExit`** (hồi máu/tiếp tế cho máy bay đồng minh bay gần `LandingDeck`), sau đó phát **`fold`**.
- **Chỉ phòng không (`can_attack_ground = false`, `can_attack_sea = false`, `can_attack_air = true`):** 2 tháp pháo đôi sau đuôi (`AATurretL/R` → `AAMuzzleL/R`) và 1 bệ tên lửa giữa đảo (`AATurretMid` → `AAMuzzleMid`) tự xoay 360° chỉ bắn mục tiêu trên không bằng clip **`fire_air`**.
```

---

## 13. Tàu Chở Quân & Phương Tiện Mặt Đất (`naval_transport`) — 32,8m, Không Sản Xuất, Không Bắn

```text
Hãy thêm đơn vị hải quân vận tải siêu lớn mới vào **Xưởng Đóng Tàu Chiến (`ship_factory`)**: **Tàu Chở Quân & Phương Tiện Mặt Đất (`naval_transport`)** nạp model từ `game/assets/robots/naval_transport/naval_transport_lod{0,1,2}.glb` (kèm icon `portraits/naval_transport.png`) trong Battle Space: Titans (Godot 4):

### 1. Siêu Tàu Đổ Bộ Khổng Lồ — Không Sản Xuất & Không Thể Bắn
- Giữ nguyên scale 1:1 (~32.8m dài × 21.3m rộng × 15.8m cao); căn mặt nước theo **`WaterlineMark`** (`z = 1.87m`) kèm vệt bọt sau `ExhaustR/L`.
- **Không sản xuất (`can_produce = false`)** và **Không thể bắn (`can_attack_ground = false`, `can_attack_sea = false`, `can_attack_air = false`)**; chỉ có giáp dày và máu rất lớn để chở quân đổ bộ.

### 2. Ràng Buộc Vùng Biển Lớn (≥ 3× Kích Thước Tàu)
- Áp dụng chung hàm kiểm tra vùng nước liên thông tại `ship_factory`: khóa nút đóng & chặn AI nếu `connected_sea_area < 3.0 * transport_footprint_area` (~2.100 m²) hoặc cửa hạ thủy hẹp hơn `1.4 * transport_width`.

### 3. Cơ Chế Chuyên Chở & Đổ Bộ Quân Mặt Đất Qua Cầu Mũi (`BowRamp`)
- **Sức chứa (`cargo_capacity = 16` slot trọng lượng):** Bộ binh Mecha `1` slot, Xe cơ giới/Walker vừa `2` slot, Siêu nặng `3–4` slot (không chở đơn vị bay, tàu biển, Titan).
- **Lên tàu (Embark):** Tàu cập bờ, xoay mũi (`-Y`) hướng vào bờ, phát **`deploy`** (hạ cầu mũi `BowRamp` + mở 2 cửa hầm `HangarDoorL/R` + vươn 2 cần cẩu) → lặp **`load_loop`**. Quân đi qua `BeachRally` → `RampExit` lên tàu; tối đa 8 đơn vị đầu hiển thị ngay trên **`CargoSlot1..8`** (tắt AI/va chạm/vũ khí khi ngồi trên boong), dư thì ẩn vào hầm sau. Xong phát **`fold`**.
- **Đổ bộ (`Đổ bộ [U]`):** Chọn vị trí bờ biển → tàu tự cập bờ, phát **`deploy`** → **`load_loop`**, lần lượt thả quân chạy từ `LoadBay` → `RampExit` → `BeachRally` rồi phát **`fold`**. Nếu tàu chìm ngoài khơi sâu, toàn bộ quân bên trong bị tiêu diệt theo tàu.
```

---

## 14. Tàu Bệ Phóng Tên Lửa (`missile_cruiser`) — 8 Tên Lửa Tự Tạo (4 Trước + 4 Sau), 4 Pháo 360°, Radar Khuếch Đại

```text
Hãy thêm chiến hạm chủ lực mới vào **Xưởng Đóng Tàu Chiến (`ship_factory`)**: **Tàu Bệ Phóng Tên Lửa (`missile_cruiser`)** nạp model từ `game/assets/robots/missile_cruiser/missile_cruiser_lod{0,1,2}.glb` (kèm icon `portraits/missile_cruiser.png`) trong Battle Space: Titans (Godot 4) với 4 hệ thống cơ chế cốt lõi:

### 1. Kho Dự Trữ 8 Quả Tên Lửa & Cơ Chế Tự Chế Tạo Trên Tàu
- **Bắt buộc tự tạo tên lửa mới được phóng** (tối đa **8 quả**):
  - **4 ô hầm cất phía trước (`fwd_slots[1..4]`):** Nằm ẩn dưới nắp hầm đóng kín.
  - **4 quả dự trữ phía sau (`aft_reserve = 0..4`):** Đồng bộ hiển thị bằng 4 node **`AftMissile1..4`** (`visible = (i <= aft_reserve)`).
- Khi đang chế tạo phát lặp **`produce_loop`**. Ưu tiên nạp vào ô trống đầu tiên của 4 hầm trước (`1 → 4`), đầy thì xếp lên `AftMissile1 → 4`.

### 2. Phóng Tên Lửa Theo Đúng Số Hầm (`1..4`) & Hiệu Ứng Tụt Tên Lửa Sau Để Nạp
- Hiển thị **4 nút phóng theo số `[1] [2] [3] [4]`** trên HUD tàu.
- **Khi khai hỏa ô số `k` (`1..4`):**
  1. Đánh dấu `fwd_slots[k] = false`, phát đúng clip **`launch_{k}`** (`launch_1..4`): CHỈ duy nhất nắp hầm `FwdHatch{k}` mở bật, lửa đẩy `FwdPlume{k}` phụt sáng và `FwdMissile{k}` phóng thẳng đứng lên trời (kèm khói trắng tại `FwdLaunchOrigin{k}`).
  2. Khi mũi tên lửa vượt **`FwdLaunchClear{k}`** (~70% clip), ẩn `FwdMissile{k}` và **sinh thực thể tên lửa bay `icbm_missile`** bay theo quỹ đạo Bezier tới mục tiêu nổ AOE lớn.
- **Thay/nạp tên lửa từ sau lên trước:** Khi ô trước trống và `aft_reserve > 0`, cho các node `AftMissile{i}` cần chuyển tụt mượt `-1.82m` chìm xuống hầm dưới boong rồi ẩn (hoặc phát clip **`reload_bay`** khi nạp cả loạt), giảm `aft_reserve` và nạp đầy lại `fwd_slots[1..4]`.

### 3. Bốn Tháp Pháo 2 Nòng Chuyên Dụng Xoay 360° (Đất/Biển + Trên Không)
- 4 tháp pháo **`TurretMidL`**, **`TurretMidR`**, **`TurretAftL`**, **`TurretAftR`** xoay tự do 360° bám mục tiêu trong tầm (không khóa `rz` trong `fire_ground` / `fire_air`):
  - **Đánh Mặt Đất & Mặt Biển (`fire_ground`):** Bắn liên thanh 2 nòng từ `GunMuzzle{Tag}L/R`.
  - **Đánh Trên Không (`fire_air`):** Nòng ngẩng `-48°`, bắn đạn phòng không liên thanh.

### 4. Chế Độ Bật Radar (`Radar [R]`): Dò Tàu Ngầm & Khuếch Đại Tầm Bắn
- Khi **BẬT Radar Khuếch Đại (`radar_active = true`)**:
  1. Phát **`deploy`** (vươn `RadarExtender` + bung `RadarPulseRing`, radar quay nhanh `720°`) → lặp **`radar_loop`**.
  2. **Dò tàu ngầm tầm rất xa:** Tăng gấp đôi bán kính Radar/Sonar, lập tức làm lộ toàn bộ **`attack_sub`** đang lặn tàng hình trong vùng quét.
  3. **Khuếch đại tầm bắn:** Tăng mạnh tầm bắn cho cả **4 tháp pháo 2 nòng (`+35%–45%`)** lẫn **vùng phóng 8 quả tên lửa (`+40%–60%`)** (đổi lại tiêu thụ nhẹ điện năng hoặc giảm ~25% tốc độ di chuyển). Khi tắt phát **`fold`**.
- Căn mớn nước theo **`WaterlineMark`** (`z = 0.78m`) kèm 2 vệt bọt sau `ExhaustR/L`.
```