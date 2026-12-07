# Báo cáo Lab Day 21: Cảm biến, hệ toạ độ và thời gian

MSHV: 2A202603549

## 1. Dự đoán

Điền mục này **trước** khi viết mã, và không sửa lại sau đó. Bạn sẽ đối chiếu dự đoán với kết quả ở mục 6.

| # | Câu hỏi | Dự đoán và lý do |
|---|---|---|
| 1 | Robot đứng yên mà điểm LiDAR vẫn lệch khỏi cọc trong ảnh. Nguyên nhân là gì? | Sai extrinsics (ᴮT_L lắp lệch: góc yaw nhỏ và/hoặc dịch ngang). Khi đứng yên thì độ trễ thời gian không gây lệch, nên chỉ còn sai số hình học. |
| 2 | Khi robot chạy, điểm LiDAR lệch thêm theo hướng chạy. Nguyên nhân là gì? | Độ lệch thời gian τ giữa timestamp LiDAR và thời điểm đo thật: dùng pose ở sai thời điểm nên điểm bị dời một đoạn v·τ theo hướng chạy. |
| 3 | Loại lệch nào thay đổi theo khoảng cách tới vật, và thay đổi thế nào? | Lệch tịnh tiến d: Δu ≈ f·d/Z, giảm theo 1/Z (vật càng xa càng ít lệch). Lệch xoay θ cho Δu ≈ f·tanθ gần như không đổi. |
| 4 | Loại lệch nào thay đổi theo vận tốc, và thay đổi thế nào? | Lệch do thời gian: độ dời ≈ v·τ khi chạy thẳng, ω·τ (góc) khi quay; tỉ lệ thuận với vận tốc, giảm nửa vận tốc thì giảm nửa độ dời. |
| 5 | Đoạn nào (S0 đứng yên, S1 chạy 1,5 m/s, S2 chạy 0,75 m/s, S3 quay 90°/s) đo độ lệch thời gian rõ nhất? | S3 (quay tại chỗ): quay làm mọi cọc dịch ngang trong ảnh rất nhanh, nên τ sai một chút là lệch nhiều pixel. S0 không đo được τ. |
| 6 | Khi mất GNSS 30 s, nguồn nào đáng tin nhất: IMU, encoder hay giữ nguyên mẫu GNSS cuối? | Encoder: sai số tăng tuyến tính theo quãng đường và nhỏ; IMU trôi theo t²; giữ mẫu GNSS cuối thì sai cả quãng đường đã đi. |

## 2. Cảm biến (CP1)

Lấy số từ `results/cp1_sensors.json`:

| Luồng | Tần số đo được (Hz) | Khoảng mất mẫu (thời điểm, độ dài) | Độ cũ p95 của mẫu khi có ảnh (ms) |
|---|---|---|---|
| camera | 30,00 | 2 khoảng: t = 2,141 s dài 0,066 s; t = 10,474 s dài 0,066 s (mỗi lần mất 1 khung) | — |
| LiDAR | 10,00 | không có | 83,2 |
| odom | 100,00 | không có | 9,9 |
| GNSS | 10,00 | t = 11,95 s dài 3,10 s (đi dưới mái che) | 2051,7 |

Sai số vị trí sau 30 s mất GNSS (m): IMU 24,76, encoder 0,65, giữ mẫu GNSS cuối 45,00.

Vì sao sai số vị trí của IMU tăng theo t²: gia tốc đo được có bias b không đổi. Tích phân một lần cho sai số vận tốc b·t, tích phân lần nữa cho sai số vị trí ½·b·t². Vì vậy thời gian gấp đôi thì sai số gấp bốn (test `dead_reckon` kiểm p(60 s)/p(30 s) = 4). Tương tự, gyro có bias 0,0063 rad/s nên yaw trôi 0,029 rad trong 4,6 s đứng yên, ngoại suy ra 21,7° sau 60 s.

## 3. Bảng chẩn đoán (CP4, CP5)

| Triệu chứng | Nguyên nhân | Phép thử để phân biệt | Số đo trên log của bạn | Cách sửa | Sửa ở đâu |
|---|---|---|---|---|---|
| Đứng yên: lệch 12,1–19,6 px (theo u; dv < 0,1 px) | Sai extrinsics LiDAR: lắp lệch cả góc yaw θ lẫn dịch ngang d (kind = "both") | Fit Δu = a + b/Z trên đoạn S0: a ≠ 0 là lệch xoay, b ≠ 0 là lệch tịnh tiến. Ở đây a = 10,74 px, b = 50,45 px·m | θ = 0,771°, d = 5,63 cm; RMS tái chiếu trước/sau khi sửa: 14,62 / 0,069 px | Quét lưới (θ, d) cực tiểu RMS pixel trên S0, cập nhật ᴮT_L = make_T(rot_z(θ)·R, t + (0, d, 0)) | `results/calib_corrected.json` (ᴮT_L), giữ nguyên ᴮT_C |
| Khi chạy: lệch 0,167 m (S1, τ = 0) | Timestamp LiDAR trễ hơn thời điểm đo thật một khoảng τ, nên ghép với pose sai thời điểm | So độ dời ở hai vận tốc: nếu do thời gian thì độ dời tỉ lệ với v (S1/S2 ≈ 2); quét τ để cực tiểu RMS trên S1–S3 | τ = 111,25 ms; độ dịch ở S1/S2 = 0,167 / 0,084 m (tỉ số 1,99) | Trừ τ khỏi scan_stamp: t_point = scan_stamp − τ + t_rel, nội suy pose theo t_point; deskew từng vòng quét | Driver/bộ ghép thời gian của LiDAR (bù offset τ), ghép camera theo t_meas |

Hình dẫn chứng: `results/fig_cp4_du_vs_Z.png`, `results/fig_cp5_cost.png`.

## 4. Đo được và không đo được

1. Camera và LiDAR chỉ cùng quan sát các cọc, nên phép đo chỉ ràng buộc phép biến đổi giữa hai cảm biến ᶜT_L = (ᴮT_C)⁻¹·ᴮT_L. Mọi cặp (ᴮT_L, ᴮT_C) cùng nhân thêm một phép biến đổi G (ᴮT_L → G·ᴮT_L, ᴮT_C → G·ᴮT_C) cho cùng ᶜT_L và cùng pixel, nên dữ liệu không phân biệt được lỗi nằm ở ᴮT_L hay ᴮT_C. Muốn tách cần một tham chiếu ngoài gắn với {B} (ví dụ odometry khi chạy, hoặc đo cơ khí).
2. Theo `curves` trong `results/cp5_time.json`: S0 gần như phẳng (0,82–1,00 px trên cả dải −50…250 ms) vì robot đứng yên, pose không đổi theo t nên τ không ảnh hưởng gì. S2 có đáy thoải: nhỏ nhất 0,91 px tại 104 ms, chỉ lên 0,94–0,96 px khi lệch ±20 ms và tối đa 1,6 px, vì ở 0,75 m/s robot chạy dọc trục quang, dời theo Z ít làm đổi u. S1 (1,5 m/s) dốc hơn: 1,04 px tại 112 ms, 2,3–2,4 px ở ±20 ms. S3 có đáy nhọn: 1,72 px tại 112 ms nhưng 31–34 px ở ±20 ms và 183 px ở τ = 0, vì quay 90°/s làm mọi cọc trượt ngang trong ảnh (lệch 1 ms ≈ 0,09° ≈ 1,3 px).
3. Chỉ có log đứng yên thì tìm được extrinsics hình học (θ, d qua ᶜT_L) và bias của gyro/gia tốc, nhưng không tìm được τ (cost phẳng) và không tách được ᴮT_L với ᴮT_C. Muốn hiệu chuẩn lại sau va chạm, log nên có: một đoạn đứng yên (calib hình học, bias), một đoạn quay tại chỗ (đo τ rõ nhất), và các đoạn chạy thẳng ở ít nhất hai vận tốc khác nhau (kiểm độ dời tỉ lệ với v).
4. Trong `results/cp5_time.json`, τ theo calib ban đầu (`tau_initial_calib_ms`) là 97,0 ms. Chênh lệch ban đầu trừ đã sửa (`tau_delta_initial_minus_corrected_ms`) là −14,25 ms. Giải thích kết quả: với calib ban đầu, LiDAR còn lệch yaw khoảng 0,77° và lệch ngang 5,6 cm. Khi quay ở S3, một lệch góc cố định trông giống hệt một độ lệch thời gian (Δψ = ω·Δτ), nên bộ ước lượng τ "hấp thụ" một phần lỗi calib và cho τ sai hơn 14 ms. Vì vậy phải sửa extrinsics (CP4) trước, rồi mới đo τ.

## 5. Bốn lỗi cài sẵn

| Lỗi | Triệu chứng (thông báo của test trước khi sửa) | Nguyên nhân | Cách sửa |
|---|---|---|---|
| B1 `camera.normalize` | "normalize sai với ảnh 1280×720: kiểm lại cx, cy lấy từ đâu trong K (lỗi cài sẵn B1)"; ra (0,45; −0,3) thay vì (0,1; 0,05) | Lấy nhầm cx = K[1,2] và cy = K[0,2]. Với ảnh vuông cx = cy nên test ảnh vuông không phát hiện được | Dùng cx = K[0,2], cy = K[1,2] |
| B2 `frames.chain` | "chain(A, B) phải bằng A @ B: phép bên phải (B) được áp dụng trước (lỗi cài sẵn B2)" | Vòng lặp nhân `out = T @ out`, nên chain(A, B) = B @ A (đảo thứ tự) | Đổi thành `out = out @ T`, cho chain(A, B, C) = A @ B @ C |
| B3 `frames.R_B_from_C` | "(1; 0,5; 10) trong {C} = (10; −1; −0,5) trong {B}: kiểm lại bảng đổi trục (lỗi cài sẵn B3)"; ra y_B = +1 | Hàng thứ hai là [1, 0, 0], tức y_B = +x_C, sai dấu (x_C sang phải, y_B sang trái) | Hàng thứ hai thành [−1, 0, 0]: y_B = −x_C |
| B4 `timing.camera_time` | "ghép theo thời điểm đo, không theo lúc nhận (lỗi cài sẵn B4)"; ra (1,03; 2,03) thay vì (1,0; 2,0) | Dùng `t_recv` (lúc driver nhận ảnh, trễ 30 ms) thay vì thời điểm đo | Trả `cam["t_meas"]` (giữa lúc phơi sáng) |

## 6. Đối chiếu dự đoán

1. Đúng. Ở S0, lệch hoàn toàn do extrinsics: Δu = 12,1–19,6 px, dv < 0,1 px; sửa ᴮT_L với θ = 0,771°, d = 5,63 cm thì RMS giảm từ 14,62 px còn 0,069 px.
2. Đúng. Với τ = 0, tâm cọc trong {W} dời 0,167 m ở S1; dùng τ = 111,25 ms thì độ dời còn 0,00003 m.
3. Đúng. Fit Δu = a + b/Z cho a = 10,74 px (phần không đổi, do θ) và b = 50,45 px·m (phần giảm theo 1/Z, do d): cọc gần (Z = 5,7 m) lệch 19,6 px, cọc xa (Z = 34,7 m) lệch 12,1 px.
4. Đúng. Độ dời S1/S2 = 0,167/0,084 = 1,99 ≈ tỉ số vận tốc 1,50/0,75; τ suy ra từ hai đoạn là 111,1 và 112,0 ms.
5. Đúng. S3 có đáy nhọn nhất (183 px ở τ = 0, 31–34 px ở ±20 ms quanh cực tiểu), S0 phẳng. Điều mình chưa đoán trước: S2 thoải hơn nhiều so với dự đoán, vì chuyển động dọc trục quang chủ yếu làm đổi Z chứ ít làm đổi u.
6. Đúng. Encoder sai 0,65 m, IMU 24,76 m, giữ mẫu GNSS cuối 45,00 m (cả quãng đường 45 m).

## 7. Deskew

RMS khoảng cách từ điểm tường tới đường thẳng, trước/sau deskew: 0,141 / 0,017 m (`results/cp5_deskew.json`, đoạn S3, 32 vòng quét).

Deskew sửa được gì, không sửa được gì: deskew sửa méo bên trong một vòng quét do robot chuyển động (đặc biệt khi quay 90°/s, trong 100 ms robot quay 9°), bằng cách đưa mỗi điểm về {B} tại thời điểm đầu vòng quét theo pose nội suy. Nó không sửa được sai extrinsics (lỗi cố định ᴮT_L), không sửa được τ sai (nếu τ sai thì cả vòng quét dùng pose sai thời điểm), không sửa được sai số của chính odometry, và không bù được chuyển động của vật thể khác trong cảnh hay lệch giữa các vòng quét với nhau.

## 8. Giới hạn

- Dữ liệu là mô phỏng: odometry được coi là đúng (nhiễu 2 mm, 0,03°). Trên robot thật odometry trượt bánh và trôi, nên sai số pose sẽ lẫn vào ước lượng τ và deskew.
- Cọc là trụ phản quang đứng yên, điểm LiDAR đã được phân đoạn sẵn, camera đã có sẵn vị trí cọc. Thực tế phải tự phát hiện và ghép cặp, sẽ có nhiễu và ghép nhầm, làm RMS sau sửa lớn hơn 0,07 px nhiều.
- Lab chỉ mô hình hai sai số lắp đặt (yaw θ, dịch ngang d) và một τ không đổi. Robot thật có thể lệch cả pitch/roll, dịch theo x/z, méo ống kính (dist ở đây toàn 0), τ thay đổi theo thời gian (jitter, trôi đồng hồ), và camera rolling shutter.
- Mặt đất phẳng và chuyển động đơn giản (chạy thẳng, quay tại chỗ). Vì vậy kết luận "quay đo τ rõ nhất" và cách tách θ/d bằng fit a + b/Z vẫn đúng về nguyên lý, nhưng con số cụ thể (θ, d, τ) chỉ đúng cho log mô phỏng này.
