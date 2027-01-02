# Battle Space · Đấu AI trên hành tinh

Mở **[Battle Space.cmd](Battle%20Space.cmd)** trên máy Windows này hoặc mở [game/project.godot](game/project.godot) bằng Godot 4.8 và nhấn **F5**. Chọn một hành tinh, mức Dễ, Vừa hoặc Khó rồi bắt đầu. Bạn chỉ huy phe xanh. Hạ Commander hoặc Titan đỏ để thắng. **Xem AI đấu** cho phép tiếp quản quân xanh giữa trận.

## Chế độ nhẹ cho Web và điện thoại

Web và điện thoại tự bật chế độ nhẹ. Trên PC, chạy `godot --path game -- --lite --script-grid` để xem chế độ này với bộ tìm mục tiêu GDScript. Mô phỏng vẫn chạy bước 0,05 giây và giữ giới hạn 500 quân mỗi phe.

Chế độ nhẹ tắt bóng đổ và MSAA 3D, giới hạn 60 FPS, giảm hiệu ứng và dùng ký hiệu chiến thuật khi có trên 80 thực thể ở góc nhìn xa. Game điều chỉnh độ phân giải cảnh 3D theo tải trong trận. Chữ và vùng chạm giữ nguyên độ phân giải giao diện.

### Tạo bản xuất riêng

Các nền tảng được hỗ trợ là Windows, Web và Android.

Chạy từ thư mục gốc trong PowerShell với Python 3 và Godot 4.8. Thay `godot` bằng đường dẫn đến Godot nếu cần.

```powershell
$project = python tools/stage_portable.py
$output = Split-Path $project
godot --headless --path $project --import
godot --headless --path $project --export-release Web "$output/web/index.html"
godot --headless --path $project --export-debug Android "$output/battle-space.apk"
```

Mỗi lần chạy tạo một bản sao mới trong `.range_work`. Bản sao giới hạn ảnh chân dung và thẻ chọn ở 256 px, bỏ thư viện Windows và giữ nguyên tài nguyên gốc. Tạo lại bản sao sau khi sửa mã hoặc bản đồ. Cần mẫu xuất đúng phiên bản cho từng nền tảng. Android cần SDK, JDK và khóa ký debug đã cấu hình trong Godot.

- **Web** dùng một luồng. Phục vụ toàn bộ thư mục `web` qua HTTP(S), gồm bốn tệp `planet*-*.res` bên cạnh `index.html`. Menu dùng bốn lưới 3D có sẵn. Game tải bản đồ đầy đủ khi chọn điểm hạ cánh, xem AI đấu, mở kho mẫu hoặc vào trận trực tiếp. Game kiểm tra SHA-256 và tái sử dụng bản lưu nếu trình duyệt cho phép. Khi tải lỗi, nhấn lại nút để thử lại. Có thể dùng `--export-pack Web "$output/web/index.pck"` để kiểm tra riêng gói dữ liệu.
- **Android** đóng gói cả bốn bản đồ cho ARMv7 và ARM64. APK debug chỉ dùng thử. Trước khi phát hành cần kiểm tra trên thiết bị đích và thiết lập định danh, chữ ký bản phát hành riêng.

### Đo bản Web trên Chrome

Bản Web dùng `web_spatial.js` để quét va chạm và mục tiêu khi trận có trên 80 thực thể. `tools/stage_portable.py` nhúng mô-đun `tools/web_motion.wasm` vào tệp JavaScript khi chuẩn bị bản xuất. Nếu thiếu JS hoặc dùng `--script-grid`, game chuyển về GDScript.

Chế độ nhẹ dùng lưới quỹ đạo khi máy quay ở độ cao trên 800 m và trở lại lưới chi tiết dưới 720 m. Đất đá, cát ướt và sóng ven bờ dùng chung một texture có mipmap. Chi tiết nhỏ mờ dần khi nhìn xa. Đường đi, bến tàu và chiến đấu luôn lấy mẫu trên bản đồ gốc.

Khi tạo lại bản đồ, `tools/bake.gd` cũng xuất bốn lưới `preview0.res` đến `preview3.res`. Chạy `godot --headless --path game --script ../tools/bake.gd -- --previews-only` để chỉ tạo lại lưới quỹ đạo từ bản đồ hiện có. Chạy `godot --headless --path game --script ../tools/bake_surface.gd` nếu chỉnh công thức tạo `surface_noise.res`.

Khi chỉnh sửa `tools/web_motion.c`, biên dịch lại mô-đun trước khi chạy `stage_portable.py`. Lệnh sau đã được kiểm tra với Zig 0.14.1. Giữ `-ffp-contract=off` để bảo toàn thứ tự làm tròn của phép toán vector.

```powershell
zig cc -target wasm32-freestanding -O3 -ffp-contract=off -fno-builtin -nostdlib '-Wl,--no-entry' '-Wl,--export=__heap_base' '-Wl,--strip-all' '-Wl,-z,stack-size=65536' -o tools/web_motion.wasm tools/web_motion.c
```

Sau khi xuất Web, chạy lệnh sau với Chrome, Python, Playwright và psutil đã cài. Công cụ mở máy chủ tạm tại localhost và tự đóng sau khi đo.

```powershell
python tools/bench_web.py "$output/web" --csv "$output/web.csv"
python tools/bench_web.py "$output/web" --planet 2 --csv "$output/vulkar.csv"
python tools/bench_web.py "$output/web" --compare-wasm --csv "$output/wasm-vs-js.csv"
python tools/bench_web.py "$output/web" --compare-wasm --reverse --csv "$output/wasm-vs-js-reverse.csv"
python tools/bench_web.py "$output/web" --baseline "$previous/web" --csv "$output/before-after.csv"
python tools/bench_web.py "$output/web" --baseline "$previous/web" --reverse --csv "$output/before-after-reverse.csv"
python tools/bench_web.py "$output/web" --compare --csv "$output/paired.csv"
python tools/bench_web.py "$output/web" --script-motion --csv "$output/script-motion.csv"
python tools/bench_web.py "$output/web" --script-grid --csv "$output/script-grid.csv"
```

Khi trận vượt 200 thực thể, Web chuyển địa hình một lần sang WebAssembly. Mô-đun lưu độ cao và độ dốc, dùng lại vùng nhớ tạm cho di chuyển, quét mục tiêu, tách quân, kiểm tra vùng hỗ trợ và xử lý đạn. JavaScript giữ đạn đang bay trong bộ đệm riêng giữa các bước. Mỗi bước Godot gửi vị trí, trạng thái khiên và đạn mới, rồi nhận các va chạm theo lô. Khi không khởi tạo được mô-đun hoặc khi mở `index.html?motion=js`, JavaScript xử lý di chuyển và Godot quản lý đạn. Dùng `--script-motion` để chỉ quét mục tiêu và va chạm bằng JavaScript.

Các cột `moves_applied`, `moves_submitted` và `scans_resolved` đếm số bước đã áp dụng, số bước gửi đi và số lượt xử lý tách quân theo lô từ đầu trận. Các bộ đếm bằng 0 khi chạy toàn bộ bằng GDScript.

Dùng `--compare-wasm` để so sánh WebAssembly với JavaScript hoặc `--compare` để so sánh WebAssembly với `script-motion`. Công cụ chạy hai chế độ trong cùng một phiên Chrome và đảo thứ tự sau mỗi hành tinh. Lượt thứ hai với `--reverse` đổi thứ tự từng cặp để mỗi chế độ có một lần chạy trước trên mỗi bản đồ.

Để so hai bản WebAssembly, đặt `$previous` là thư mục xuất cũ và dùng `--baseline`. Cả hai bản cần hỗ trợ các bộ đếm WebAssembly. Trong CSV, cột `mode` ghi `baseline` cho bản cũ và `wasm` cho bản mới. So sánh theo từng hành tinh và xem cả hai lượt vì tải máy có thể thay đổi trong quá trình đo.

Các cột `wasm_scan`, `wasm_march`, `wasm_settle` đếm số lượt quét, di chuyển và tách quân theo lô. `wasm_bytes` chỉ tính bộ nhớ tuyến tính của mô-đun bổ sung. `wasm_growths` đếm số lần mở rộng vùng nhớ, bao gồm lần cấp phát đầu tiên.

`wasm_steps` đếm số lần tính chung bước di chuyển và lịch nạp. `wasm_platforms` và `wasm_banks` cộng dồn số lượt kiểm tra đơn vị có cụm súng và số lượt kiểm tra từng cụm. Godot vẫn quyết định khai hỏa theo thứ tự đơn vị, kiểm tra lại mục tiêu, tiếp tục loạt đang bắn và tính riêng đồng hồ khi tốc độ bắn thay đổi. Khi so chi phí CPU, cộng thời gian `march` và `units` trong `BREAKDOWN` rồi chia cho số bước mô phỏng vì một phần việc đã chuyển sang `march`.

Wasm nhận lịch nạp mỗi bốn bước. Khi một cụm có thể nạp xong trong khoảng đó, Godot tự kiểm tra lại các mốc. Đơn vị mới không dùng kết quả của đơn vị trước. Các cột `input_bytes_per_step`, `output_bytes_per_step` và `clock_bytes_per_step` đo trung bình dữ liệu qua cầu nối mỗi lần gọi `step`. Đầu vào tính cả mã hóa Base64, lịch nạp là một phần của đầu vào, đầu ra tính theo byte nhị phân. Số liệu bỏ qua lần tải địa hình ban đầu. `mean_draws` và `mean_primitives` là trung bình mỗi khung. Các dòng `ZOOM` chia chi phí theo khoảng cách camera.

Sau khi làm nóng, mỗi lượt đo kéo dài khoảng 18 giây thực. Đọc `fps` cùng `sim_seconds` để biết mô phỏng có theo kịp thời gian thực hay không. `renderer_mean_MiB` và `renderer_peak_MiB` là trung bình và đỉnh của tổng RSS các tiến trình kết xuất. `chrome_peak_MiB` tính toàn bộ tiến trình của phiên Chrome thử nghiệm. RSS có thể tính trùng vùng nhớ dùng chung.

WebAssembly cập nhật thời gian bay, giao điểm với khiên, trạng thái cảnh báo và sát thương vùng. Godot áp dụng hiệu ứng theo thứ tự trúng đích, bao gồm giáp, phản đòn và hạ gục. Khi không đủ bộ đệm, Godot tiếp tục từ trạng thái đầu bước. Các cột `wasm_flights`, `wasm_arrivals` và `wasm_blocked` lần lượt đếm số lô đạn, số viên hết thời gian bay và số viên bị chặn từ đầu trận. Đạn hết thời gian bay có thể đã mất mục tiêu. `wasm_blasts` chỉ đếm các lượt quét vùng nổ riêng, bao gồm bản cũ.

Trong CSV, `frames` là số khung đã đo và `sim_seconds` là số giây trong trận đã trôi qua từ khi kết thúc khởi động. Ở tốc độ 1×, nếu chỉ có 10 giây mô phỏng trong 18 giây thực thì trận đang chạy chậm. Cột `shots` là tổng số đạn đã bắn kể từ đầu trận, gồm cả lúc khởi động.

Mỗi lượt dùng Chrome headless 1280 × 720, WebGL 2, seed 802, xoay và zoom trong trận có phòng thủ và bổ sung quân 500/500. Bỏ 12 khung khởi động, sau đó đo khoảng 18 giây thực. FPS tính theo số khung Godot, P95 là thời gian khung ở phân vị 95. RAM lấy mẫu khoảng 200 ms một lần. RSS của các tiến trình dựng trang và tổng RSS của phiên Chrome được báo riêng vì tổng RSS có thể đếm lặp bộ nhớ dùng chung. Khi mở game thủ công, dùng `python -m http.server 8080 --bind 127.0.0.1 --directory "$output/web"` rồi truy cập `http://127.0.0.1:8080/`.

## Vanguard Trooper · Đột kích cận chiến

Mở [bãi tập Vanguard](Thu%20Vanguard.cmd) để quan sát hai bia bộ binh đỏ, xe chở quân, máy phát điện và tiêm kích. Hai bia đứng yên, không phản công. Trong trận, chọn Nhà máy, mở **Sản xuất** và nhấn **1**. Nhấp phải vào địch mặt đất để đột kích hoặc nhấp phải vào đất trống để rút lui. Khi đứng chờ hay hành quân với lệnh **Đánh**, Vanguard tự truy đuổi trong 32 m.

- Khiên tăng sức chống chịu lên **430 HP**. Tốc độ trên đất bằng tăng từ 10,95 lên 15,55 m/s khi đột kích.
- Tầm chém **2,8 m** tính từ tâm Vanguard đến rìa mục tiêu. Mỗi 0,9 giây, kiếm gây 145 sát thương cơ bản và quét 30% lên tối đa hai bộ binh cạnh đích trong nón 76°. Máy bay, drone và tàu không phải mục tiêu hợp lệ.
- Clip `fire_ground` phát ở tốc độ 0,9×. Điểm chạm 45% ở giây 0,25, đúng 5 bước mô phỏng. Mục tiêu né khỏi tầm hay hướng kiếm sẽ tránh được đòn. Nhịp chân `move_loop` tính theo quãng đường thực đi được.
- Chỉnh [thông số kiếm](game/scripts/roster.gd), [hành vi chiến đấu](game/battle/vanguard.gd), [đồng hồ đòn đánh](game/scripts/sword_motion.gd) và [hoạt ảnh, vệt MeleeTip](game/battle/vanguard_rig.gd). Thêm `-- --vanguard-range --close-up --melee-log` khi chạy Godot để xem thời điểm chạm và số mục tiêu bị quét trong console.

## Xe tăng hạng nặng

Mở [bãi tập xe tăng](Thu%20xe%20tang.cmd) để xem xe bắn ra sau khi đang chạy, bắn sang hai bên và tự đưa tháp về giữa sau 2,5 giây mất mục tiêu. Lăn chuột để xem toàn bãi. Trong trận, nhấp phải để di chuyển. Chỉ định địch trong tầm khi đang di chuyển chỉ đổi mục tiêu của tháp pháo. Nếu ra lệnh tấn công địch ngoài tầm, xe sẽ tiến đến tầm bắn.

Có thể chạy `godot --path game -- --tank-range --planet=2 --hills` để thử trên dốc. Thêm `--close-up` để xem gần hoặc `--turret-log` để ghi góc thân, tháp, độ nâng và tọa độ hai nòng. [tank_aim.gd](game/battle/tank_aim.gd) đặt tốc độ xoay 180°/giây, góc cho phép khai hỏa 8° và giới hạn nâng nòng −8° đến +18°. [tank_rig.gd](game/battle/tank_rig.gd) ghép chuyển động bánh xe với độ giật hai nòng. Cả hai nòng dùng chung một loạt 123 sát thương, nạp 1,6 giây.

## Commander và trạm sửa chữa

[Thử trạm sửa và Zeus](Thu%20tram%20sua.cmd) · [Video từ Godot](art/gameplay/zeus-repair.mp4) · [Chọn Commander](art/gameplay/commander-choice.png)

Dùng hai mũi tên ở góc trên bên phải để xem cặp Commander và Titan. Với tám Titan mới, nhấn **Xem ảnh mô hình Blender** để đổi giữa [ảnh gốc](art/gameplay/commander-zeus.png) và ảnh render mô hình. Trò chơi mặc định dùng Titan gốc. Các mã dòng lệnh 0–7 vẫn chỉ tám Titan có tên, mã 8 chọn bản gốc. Zeus sử dụng trực tiếp bộ mô hình và chân dung từ BattleSpace_CommandHQ và BattleSpace_Zeus. Bảy trụ khác có thiết kế riêng dựa trên bộ khung này.

### Pipeline 3D Titan & Command HQ

Các tệp nguồn Blender nằm trong `art/blender/sources/`:

- **Thư viện lõi:** `titan_core.py` cung cấp khung xương chuẩn dùng chung, hệ 4 vật liệu (`BS_Alloy`, `BS_Team`, `BS_Optic` + vật liệu phụ riêng) và hàm xuất 3 mức LOD (`export_unit`, `run_build`).
- **Tổng Hành Dinh dùng chung:** `commander_hq.py` dựng mô hình HQ đa tầng và nhúng clip hoạt ảnh riêng theo từng Titan (`deploy_<id>`, `fold_<id>`, `fire_<id>`) qua bảng `TITAN_ANIMS` (hiện cấu hình sẵn `zeus`).
- **Biến thể HQ & script gộp:** `command_variants.py` (tạo 7 biến thể trụ `hq_*` và dựng lại `classic`) và `titan.py` (dựng gộp 8 Titan trên pipeline `forge`/`studio`).
- **8 script Titan độc lập:** `titan_achilles.py`, `titan_anubis.py`, `titan_hades.py`, `titan_poseidon.py`, `titan_thor.py`, `titan_vigilante.py`, `titan_wukong.py`, `titan_zeus.py`.

Lệnh chạy Blender CLI (từ thư mục gốc dự án) để xuất 3 mức LOD (`<tên>_lod0.glb` – `<tên>_lod2.glb`) vào `game/assets/robots/<tên>/` và lưu tệp `.blend` tương ứng. Thêm `-- --no-render` để bỏ qua bước render ảnh xem trước khi test nhanh:

```powershell
blender --background --factory-startup --python-exit-code 1 --python art/blender/sources/titan_zeus.py -- --no-render
blender --background --factory-startup --python-exit-code 1 --python art/blender/sources/commander_hq.py -- --no-render
godot --headless --path game --import
```

### Quy chuẩn kích thước & biến hình Commander → Titan

- Toàn bộ tám Titan mới dùng chung khung xương chuẩn từ `titan_core.py`, đồng bộ đường dẫn xuất GLB tại `game/assets/robots/<tên_titan>/<tên_titan>_lod{0,1,2}.glb`.
- Hệ số scale khi hiển thị và chuyển dạng Commander → Titan được đồng nhất qua `TitanArt.default_scale()` trong [titan_art.gd](game/battle/titan_art.gd): nhóm tám Titan mới dùng `1.03` (Commander) → `1.85` (Titan), còn cặp **Titan gốc** (`classic`) dùng `2.06` (Commander) → `2.86` (Titan).

Nhấp trạm sửa để xem vòng xanh ngọc bán kính 38 m. Mỗi trạm làm một việc trong một thời điểm. Chọn trạm rồi **nhấp phải** vào đồng minh bị hỏng để sửa, công trường để phụ xây hoặc công trình đang nâng cấp để tăng tốc. Tia xanh ngọc chỉ sửa chữa, xanh lam chỉ xây dựng và vàng chỉ nâng cấp. Mỗi nhịp hồi máu tốn 4 điện.

**Alt + kéo** để chọn nhiều trạm rồi nhấp phải vào cùng một mục tiêu. Từng trạm trong tầm cộng thêm sức hỗ trợ độc lập với drone. Hai trạm cấp 1 và một drone trong tầm nâng cấp đạt tốc độ ×7 khi đủ điện. Trạm bám mục tiêu tới khi hết việc, bị đổi lệnh hoặc mục tiêu rời tầm, rồi tự chọn việc gần nhất. Lệnh ngoài tầm giữ nguyên việc cũ. Trạm không tự sửa chính nó. Trạm có thể phụ xây ngay cả khi drone chưa đến. Việc thi công phụ thuộc điện khả dụng.

| Cấp | Máu tối đa | HP mỗi nhịp | Nhịp mỗi giây | Tốc độ phụ xây |
|---|---:|---:|---:|---:|
| 1 | 800 | 25 | 1 | ×1 |
| 2 | 1.600 | 30 | 1,1 | ×1,1 |
| 3 | 3.200 | 36 | 1,21 | ×1,21 |

Vòng vàng thể hiện tầm bắn đất và mặt nước, xanh dương cho phòng không, xanh nhạt cho lá chắn. Khi ngắm tên lửa, vòng đỏ quanh nơi phóng đánh dấu vùng cấm. Commander Classic có thêm vòng tầm tối đa. Vòng ở điểm ngắm cho biết bán kính vụ nổ. Chọn nhóm hiển thị tối đa 20 đơn vị có vòng tầm.

### Đo khi có hoạt ảnh

Dùng `godot --path game --rendering-method gl_compatibility --resolution 1280x720 --disable-vsync -- --frontline --mixed --planet=0 --titan=0 --seed=731`. Chế độ đo này duy trì máu hai Commander để tránh đo nhầm màn hình kết thúc. Chỉ chế độ đo dùng quy tắc đó. Mỗi lượt 18 giây với 500 quân mỗi phe lúc đầu, camera xoay và zoom 13–3.700 m, quân số giảm theo giao chiến. Gồm năm robot cơ bản, tăng nặng, chiến cơ nặng, siêu thanh và tàu bay. Các nhóm đông sử dụng lưới gộp và giới hạn khớp động ở gần.

| Bản đồ | FPS trung bình | P95 (ms) | Chậm nhất (ms) |
|---|---:|---:|---:|
| Terra | 40,4 | 52,6 | 207,9 |
| Oceanis | 36,5 | 55,2 | 172,7 |
| Vulkar | 37,7 | 54,2 | 204,8 |
| Cryonis | 39,2 | 51,8 | 200,5 |

Godot 4.8, Intel Iris Xe trên Windows. Thời gian khung hình P95 thể hiện ngưỡng mà 95% khung hình không vượt quá. Các đợt khựng ngắn vẫn còn.

## Bản mở rộng

Mở [Thu mo rong.cmd](Thu%20mo%20rong.cmd) để điều khiển Thor trên Terra với đủ mười công trình và mười phương tiện mới. Nhấn **N** để xem hạm đội. [Thu Titan.cmd](Thu%20Titan.cmd) mở căn cứ mẫu trên Cryonis. Trong trận thường, dùng hai mũi tên bên cạnh ảnh Titan trước trận và biến hình khi Commander đạt cấp 5.

[Chọn Titan](art/gameplay/expansion-menu.png) · [Căn cứ mẫu](art/gameplay/expansion-base.png) · [Hạm đội](art/gameplay/expansion-sea.png)

- **B** mở xây dựng, **T** mở sản xuất. Lăn chuột trên thanh thẻ hoặc nhấn ‹ › để chuyển trang. Rê chuột xem điện, giá, thời gian và máu. Phím **1–6** theo trang sản xuất hiện tại.
- **Kéo chuột trái** ưu tiên drone, sau đó quân chiến đấu, cuối cùng công trình. **Alt + kéo** chỉ chọn công trình. **U** nâng các mục đủ điều kiện theo thứ tự chọn trong phạm vi kim loại hiện có.
- **Kho quặng** và **kho điện** tăng riêng từng trần từ 500. Mỗi kho hoàn thành cộng 100, 150 hoặc 225 ở cấp 1, 2 hoặc 3. Kho bị phá làm mất phần vượt trần. Để trả 675 mỗi loại cho cấp 5, cần hai kho cấp 1 hoặc một kho cấp 3 của mỗi loại.
- **Vận tải**. Chọn lính bộ trong 16 m rồi nhấp phải vào xe hoặc tàu vận tải. Chọn phương tiện và bấm **Thả quân**. Lính trên xe vẫn tính vào quân số. Tàu sân bay có dây chuyền của xưởng bay.
- **Tên lửa chiến lược** bay 10 giây. Sát thương gốc tại tâm nổ là 1.650 lên quân và 1.800 lên công trình, kể cả Commander ở dạng căn cứ. Bệ tên lửa và bệ phóng ICBM cộng 0, 200 hoặc 500 sát thương theo cấp 1, 2 hoặc 3 tại lúc phóng. Sát thương giảm dần khi xa tâm nổ.
  - **Bệ tên lửa, bệ phóng tên lửa (ICBM) và tuần dương** chỉ phóng tới mục tiêu cách hơn 50 m theo mặt cầu, kể cả ở phía đối diện hành tinh. Xoay hành tinh khi đang ngắm rồi nhấp trái để phóng. Tuần dương có thể phóng cả khi tắt radar. Nếu tàu tiến vào vùng cấm trước khi đạn rời hầm, tàu hủy phóng và giữ lại đạn.
  - **Xưởng tên lửa** thêm ba chỗ vào kho chung. Mỗi quả tốn 1.000 kim loại và lần lượt 1.000, 900 hoặc 800 điện theo cấp 1, 2 hoặc 3. Khi đủ điện, xưởng mất 100, 90 hoặc 80 giây mỗi quả. Bệ tên lửa dùng đạn trong kho và hồi sau 45 giây. Bệ phóng ICBM ưu tiên lấy một quả có sẵn. Khi tự chế tạo, bệ mất 120, 110 hoặc 100 giây và tốn 1.000 kim loại cùng 1.000 điện mỗi quả.
  - **Tuần dương tên lửa** tự chế tạo bốn quả trong hầm phóng, mỗi quả 120 giây. Khi đủ bốn quả, tàu làm tiếp bốn quả dự trữ trong 108, 96, 84 và 72 giây. Thời gian mỗi quả được chốt theo số đạn trên tàu lúc bắt đầu chế tạo.
  - **Commander Classic** mở tên lửa riêng ở cấp 3, tầm 100–2.094 m, không tiêu hao đạn trong kho. Khi biến thành Titan, Classic chuyển sang trường sửa chữa và pháo plasma.
- **Titan**. Achilles chắn và phản đòn, Anubis hút điện, Hades đánh diện rộng, Poseidon vượt biển, Vigilante tăng tốc và giáp, Thor đánh sét lan, Wukong phân thân. Zeus có Overcharge Grid và Aegis Overload. Xem [bảng kỹ năng và cách thử](game/battle/skills/BALANCE.md). Để thêm Titan, chép [Titan_Template](Titan_Template) vào `game/assets/titans/` và đổi tên bản sao. Xem [cách thay ảnh, animation và kỹ năng của từng cặp](game/assets/titans/README.md).
- **Đồ họa**. 28 ảnh gốc dùng trên thẻ và màn hình chọn Titan. [Tệp Blender](art/blender/BattleSpace_Expansion.blend) chứa mô hình low-poly dựng theo ảnh bằng [mã nguồn](art/blender/sources/expansion.py). Mỗi mẫu có ba mức chi tiết. Trên 200 thực thể, robot cơ bản dùng chung lưới đơn giản khi hiện gần. Trên 400, giảm tỷ lệ kết xuất 3D xuống 70%, tắt bóng mặt trời và MSAA. Dưới 300, khôi phục thiết lập thường. Giao diện giữ nguyên độ phân giải.
- **Mô phỏng**. Godot 4.8 Windows x64 dùng [BattleSpatial](tools/battle_spatial.cpp) khi đông quân. Thêm `--script-grid` sau `--` để dùng lưới GDScript. Lệnh `godot --path game --headless --script res://battle/broadcast.gd -- 0 2200 --titans` chạy cặp Titan theo bản đồ 0–3. Dùng `godot --path game --resolution 1280x720 --disable-vsync -- --frontline --planet=0 --seed=731` để đo khi camera xoay và zoom.

[Kết quả kiểm tra](art/gameplay/expansion-results.md) · [Đầu trận](art/gameplay/expansion-start.png) · [Xưởng đóng tàu](art/gameplay/harbor.png) · [Titan trên Cryonis](art/gameplay/titan.png) · [Robot mới](art/renders/fleet.png)

## Camera và chế độ xem tự động

Camera bắt đầu ở 68 m và có thể thu phóng từ 13 đến 3.700 m. Để xem hai AI đấu nhanh với camera tự xoay và thu phóng, chạy `godot --path game -- --orbit-tour --planet=0 --seed=731` từ thư mục dự án. Chọn 0 cho Terra, 1 cho Oceanis, 2 cho Vulkar hoặc 3 cho Cryonis. Game ghi kết quả vào console và tự đóng khi có bên thắng.

## Phút đầu tiên

1. Bạn có 3 drone, 1 Vanguard và 1 Gemini, cùng 500 kim loại và 500 điện ban đầu. Khi chưa chọn drone, nhấn **Q** rồi chọn một vỉa vàng. Tiếp theo dùng **W** đặt máy phát điện và **E** đặt nhà máy ở hai vị trí trống. Ba drone rảnh sẽ nhận ba việc riêng.
2. Chọn một hoặc nhiều drone bằng chuột trái, giữ Shift hoặc kéo khung. **D** chọn cả đội xây dựng. Đặt công trình hoặc nhấp phải vào công trình dang dở để hỗ trợ. Một nhà máy cần 10 giây thi công với 1 drone, 5 giây với 2 và khoảng 3,33 giây với 3 khi đủ điện. Thời gian bay tính riêng. Drone xếp việc theo hàng đợi: bấm tiếp việc mới khi drone đang bận thì việc đó chờ tới lượt, xong việc này drone tự chuyển sang việc kế tiếp; mục tiêu bị phá hoặc hết việc thì bỏ qua. Nhấp phải đất trống hoặc **S** xóa hàng đợi.
3. Nhấn **T** để mở sản xuất. Mỗi xưởng nhận 8 lệnh. Chỉ **Xưởng hỗ trợ** (trang 2 của **Xây dựng**) tạo drone xây dựng **[1]** và robot khoan ngầm **[2]**. Nếu mất hết drone và chưa có xưởng này, chọn **Dựng Xưởng hỗ trợ** trên bảng Commander dạng trụ rồi chọn vị trí xây.
   Xưởng mặc định tự xuất quân. Bật **Giữ quân** để cất tối đa 10 đơn vị. Khi đầy, xưởng tạm dừng và giữ hàng đợi. Nhấn **Xuất 1** để đưa quân ra theo thứ tự nhập kho hoặc tắt **Giữ quân** để tự xuất lần lượt. Quân trong kho và trong hàng đợi đều tính vào giới hạn 500 quân mỗi phe.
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

Chọn **C** hoặc nhấp bảng Commander góc trái. Lên cấp gồm hai bước: đồng hồ nạp đủ số giây của cấp hiện tại, rồi trừ một lần kim loại và điện. Thiếu tài nguyên thì nạp xong vẫn phải chờ và game sẽ nhắc số còn thiếu. Có thể tạm dừng nạp. Nạp liên tục không gián đoạn, mốc sớm nhất lên cấp 5 là phút thứ 12.

| Cấp | Thời gian nạp | Kim loại / điện | Mở khóa |
| --- | ---: | ---: | --- |
| 2 | 80 giây | 200 / 200 | Bắt đầu tự hồi mỗi giây 0,2% HP tối đa với người chơi và 0,5% với AI |
| 3 | 120 giây | 300 / 300 | Riêng cặp Classic, chọn Tên lửa rồi nhấp mục tiêu cách 100–2.094 m. Nổ sau 6 giây. Sát thương tối đa 3.000, giảm về 0 ở bán kính 100 m. Hồi 25 giây. |
| 4 | 200 giây | 450 / 450 | Tầm pháo thường tăng 50% |
| 5 | 320 giây | 675 / 675 | Biến Titan và hạ trụ trên đất trống. Hồi đổi dạng 30 giây. |

Commander cấp 1 của cả hai phe không tự hồi máu. Từ cấp 2, AI hồi thêm 0,3 điểm phần trăm HP tối đa mỗi giây, kể cả ở dạng Titan. Hạ trụ sẽ khôi phục tốc độ hồi của Commander cấp 5. Hiệu ứng vết thương giảm một nửa lượng hồi ở cả hai dạng.

| Điều khiển | Cấp 2 | Cấp 3 | Cấp 4 | Cấp 5 | Titan |
| --- | ---: | ---: | ---: | ---: | ---: |
| Người chơi | 0,2% | 0,3% | 0,5% | 0,8% | 0,5% |
| AI | 0,5% | 0,6% | 0,8% | 1,1% | 0,8% |

Commander bắt đầu với 20.000 HP. Mỗi lần lên cấp cộng cùng một lượng vào HP hiện tại và HP tối đa. Titan mở ở cấp 5 với 30.000 HP gốc cộng cả bốn lần tăng cấp. Mỗi nấc khó hơn nhân phần tăng mỗi cấp của AI với 1,5. Khi đổi dạng hoặc tiếp quản phe xanh từ AI, tỉ lệ máu còn lại được giữ nguyên.

| Điều khiển | HP cộng mỗi cấp | Commander cấp 5 | Titan cấp 5 |
| --- | ---: | ---: | ---: |
| Người chơi | 2.000 | 28.000 | 38.000 |
| AI Dễ | 2.500 | 30.000 | 40.000 |
| AI Vừa | 3.750 | 35.000 | 45.000 |
| AI Khó | 5.625 | 42.500 | 52.500 |

Khi có lệnh di chuyển nhưng bị công trình hoặc lính chặn khoảng 3,5 giây, Titan của cả hai phe sẽ tìm chỗ trống phía trước để dịch chuyển và tiếp tục đi. Titan tăng sát thương pháo 50% và bắn tầm ngắn hơn 25%. Tám cặp có tên hồi kỹ năng độc lập. Chọn Titan và nhấn **G** để dùng kỹ năng phụ. Cặp gốc giữ tên lửa cũ và có thêm trường sửa chữa. Nhấp trái để xác nhận điểm ngắm, chuột phải hoặc Esc để hủy.

## Điều khiển

- Nhấp trái, kéo khung hoặc giữ Shift để chọn. **0** chọn quân chiến đấu thông thường, giữ drone ở lại làm việc. Nhấp phải để đi, nhấp vào địch để tấn công, **F** tiến đánh Commander địch, **S** dừng và tự vệ.
- **Tab** mở toàn cảnh, **Home / End** tìm Commander hai phe, **Space** tìm nhóm đã chọn. Kéo chuột phải để đi quanh hành tinh. Kéo chuột giữa theo chiều ngang để xoay quanh tâm nhìn, theo chiều dọc để nghiêng camera khi ở gần. **Home** đặt lại góc nhìn chính diện Commander. Trên màn hình cảm ứng, chạm để chọn hoặc ra lệnh, kéo một ngón để xoay và chụm hai ngón để zoom.
- **P** tạm dừng, **H** hướng dẫn, **M** âm thanh. Đổi tốc độ 1×, 2× hoặc 3× cạnh đồng hồ. **Esc** hủy thao tác, bỏ chọn hoặc tạm dừng.

## Dữ liệu và mô phỏng

[Thông số](game/battle/rules.gd) · [Mô phỏng](game/battle/state.gd) · [AI](game/battle/opponent.gd) · [Mô hình](art/ASSET_CREDITS.md). Bốn tệp `planet0.res` đến `planet3.res` đã chứa lưới, độ cao, tuyến đi, bến và vỉa. Chơi thông thường chỉ cần Godot. Để tạo lại bản đồ, chạy `python tools/planets.py` với NumPy và SciPy, sau đó `godot --headless --path game --script ../tools/bake.gd` từ thư mục dự án.

Chạy `godot --headless --path game --script res://battle/broadcast.gd -- 1 900 1` để xem thông số trận AI trên Oceanis. Các tham số lần lượt là chỉ số hành tinh 0–3, số giây tối đa, độ khó 0–2 và số quân bổ sung tùy chọn mỗi bên. Công cụ [skirmish.gd](tools/skirmish.gd) cho phép nhập lệnh mô phỏng cục bộ, dùng `help` để xem lệnh.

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
| Xoay camera | Kéo giữa ngang để xoay, dọc để nghiêng. Kéo phải hoặc dùng phím mũi tên để đi quanh hành tinh |
| Âm thanh, trợ giúp, đặt lại | M, H và R |

Trên màn hình cảm ứng ngang, chạm robot để chọn, chạm mặt cầu để di chuyển, chạm bia để bắn. Kéo một ngón để xoay và chụm hai ngón để thu phóng. Các nút dưới màn hình thay thế phím tắt.

## Mô hình và cơ chế

- **1 Vanguard** áp sát và chém bia mặt đất. **2 Skyguard** bắn bia bay. **3 Earthbreaker** bắn pháo xa nhất. **4 Gemini** có hai tháp độc lập. **5 Falcon** bay và bắn xuống đất.
- Vị trí đơn vị được lưu bằng pháp tuyến trên mặt cầu bán kính 1.000 m. Sân tập riêng cho năm robot cũ cho phép di chuyển tự do. Nước, đá và đèn hiệu là cảnh trí. Falcon di chuyển trên một lớp cao hơn mặt đất.
- [Thông số](game/scripts/roster.gd) tách khỏi [mô phỏng](game/scripts/simulation.gd) và [hiển thị](game/scripts/actors.gd). Mỗi bộ thông số súng lần lượt gồm tầm bắn theo cung mặt cầu, giây giữa hai lần bắn, sát thương và tốc độ đạn. Kiếm Vanguard dùng ba số đầu. Thay đổi ở đây để cân bằng sân tập.
- [Danh mục robot và nguồn gốc](art/ASSET_CREDITS.md) mô tả các GLB và file Blender. Bản chạy dùng LOD0 của năm robot và ảnh chân dung từ bộ render. Hành tinh, bia, hiệu ứng, âm thanh và HUD được tạo riêng trong dự án. Shader bầu trời và mặt đất nằm trong `game/shaders`.
