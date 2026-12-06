# Hướng dẫn và gợi ý

In từng mục ra terminal bằng `python run.py hint CPn`. Gợi ý chỉ nêu hướng làm, không có lời giải.

## CP0

- `MSHV.txt` chỉ chứa mã số, không có dấu cách. Nếu đổi MSHV, phải chạy lại `python run.py gen-data`.
- Sáu câu dự đoán (bảng ở mục 1 của báo cáo):
  1. Vì sao robot đứng yên mà điểm LiDAR vẫn lệch?
  2. Vì sao khi chạy thì lệch thêm?
  3. Loại lệch nào thay đổi theo khoảng cách tới vật?
  4. Loại lệch nào thay đổi theo vận tốc?
  5. Đoạn log nào đo τ (độ lệch thời gian của LiDAR) rõ nhất: S0 đứng yên, S1 chạy 1,5 m/s, S2 chạy 0,75 m/s hay S3 quay tại chỗ?
  6. Khi mất GNSS 30 s, nguồn nào đáng tin nhất?

## CP1

- `stream_stats` chỉ cần `np.diff`, `np.median` và `np.percentile`. Gọi dt là khoảng thời gian giữa hai mẫu liên tiếp. Một khoảng mất mẫu (gap) là chỗ dt lớn hơn 1,5 lần chu kỳ trung vị. Danh sách `gaps` ghi thời điểm bắt đầu và độ dài của từng khoảng mất mẫu.
- `sample_age`: `np.searchsorted(..., side="right") - 1` cho chỉ số của mẫu mới nhất có thời điểm ≤ t_query. Chỉ số âm nghĩa là lúc đó chưa có mẫu nào.
- Tích phân hình thang: tính `0.5 * (w[1:] + w[:-1]) * np.diff(t)` rồi `np.cumsum`. Kết quả ngắn hơn đầu vào một phần tử, nên chèn 0 vào đầu mảng rồi cộng giá trị ban đầu (0 với yaw, v0 với vận tốc, p0 với vị trí) cho cả mảng. `dead_reckon` tích phân hai lần: gia tốc → vận tốc (bắt đầu từ v0), rồi vận tốc → vị trí (bắt đầu từ p0).
- Trong `results/cp1_sensors.json`, trường `age_at_camera_p95_ms` cho biết độ cũ của mẫu LiDAR, odom và GNSS tại thời điểm camera đo (`t_meas`), theo phân vị 95 và đơn vị ms.

## CP2

- `project`: chia X và Y cho Z, nhân với tiêu cự f, rồi cộng toạ độ tâm ảnh (slide 19). Điểm có Z ≤ 0 là không hợp lệ, gán toạ độ pixel bằng NaN.
- `backproject` và `ray` gọi `normalize`. Nếu test của hai hàm này không qua dù công thức của bạn đúng, hãy kiểm tra `normalize` với ma trận K của ảnh 1280 × 720: cx và cy nằm ở vị trí nào trong K?
- `depth_from_ground`: nếu v − cy ≤ 0 thì điểm nằm ngang hoặc cao hơn đường chân trời, tia nhìn không cắt mặt đất phía trước.

## CP3

- `inv_T`: phần xoay là Rᵀ, phần tịnh tiến là −Rᵀ·t (slide 34). Trong test, `np.linalg.inv` bị thay bằng một hàm báo lỗi, để chắc chắn bạn dùng công thức này.
- `lidar_to_camera_T` = (ᴮT_C)⁻¹ · ᴮT_L. Nếu ví dụ ở slide 36 cho kết quả sai trong khi `inv_T` đã đúng, hãy xem lại `chain`: `chain(A, B)` phải bằng `A @ B`.
- Bảng đổi trục ở slide 29: x_B = z_C, y_B = −x_C, z_B = −y_C. Mỗi hàng của `R_B_from_C` ứng với một trục của {B}. Ma trận xoay phải có định thức bằng +1.

## CP4

- `pole_residuals`:
  1. Gọi `lib.poles.scan_centers(log.lidar, calib["pole_radius"])` để lấy tâm của từng cọc trong từng vòng quét.
  2. Giữ các vòng quét có `scan_stamp` thuộc đoạn S0 (`log.segment("S0")`), rồi lấy trung bình theo `pole_id`.
  3. Làm tương tự với `log.camera`, lọc theo `t_meas`.
  Ở S0 robot đứng yên, nên chỉ cần ghép LiDAR với camera theo `pole_id`, chưa cần quan tâm đến thời gian.
- `classify_offset`: du là độ lệch theo phương ngang (Δu, LiDAR trừ camera). Khớp du = a + b/Z bằng `np.linalg.lstsq` với ma trận có hai cột [1, 1/Z]. Xem hình `results/fig_cp4_du_vs_Z.png` (do `python run.py all` vẽ): nếu du không đổi theo 1/Z (đường nằm ngang) thì là lệch xoay; nếu du tỉ lệ với 1/Z (đường đi qua gốc) thì là lệch tịnh tiến.
- `refine_extrinsics`: viết một hàm `cost(theta_deg, d)`. Hàm này dựng ᴮT_L mới theo quy ước ở đầu tệp, chiếu tâm cọc lên ảnh và trả về RMS pixel. Quét lưới thô quanh kết quả của `classify_offset`, rồi quét lưới mịn quanh điểm tốt nhất. `classify_offset` chỉ là ước lượng gần đúng: nó bỏ qua khoảng cách 0,3 m giữa camera và LiDAR theo trục x, nên d của nó lệch vài mm.

## CP5

- Sửa B4 trước. Dữ liệu camera phải được ghép theo thời điểm đo (`t_meas`). Nếu ghép theo thời điểm driver nhận ảnh (`t_recv`), τ tìm được sẽ lệch thêm đúng bằng độ trễ truyền.
- `interp_pose`: trước hết kiểm tra `t_query` có nằm ngoài khoảng thời gian của odom không; nếu có thì ném `ExtrapolationError`. Sau đó áp `np.unwrap` cho yaw và dùng `np.interp` cho từng thành phần x, y, yaw.
- `project_center_at_camera_time`: làm đúng theo slide 49, từng bước:
  1. {L} → {B} bằng `calib["T_B_L"]`.
  2. {B} → {W} bằng pose tại lúc LiDAR đo.
  3. {W} → {B} bằng nghịch đảo của pose tại lúc camera chụp.
  4. {B} → {C} bằng (ᴮT_C)⁻¹.
  5. Chiếu lên ảnh.
  Để xử lý nhiều điểm một lúc: `lib_rot_z_batch(yaw)` trả về mảng (N, 3, 3), còn `np.einsum("nij,nj->ni", R, p)` nhân từng ma trận với từng điểm tương ứng.
- `estimate_tau`: với mỗi giá trị τ thử, gọi `tau_cost(log, calib, tau, seg)` (cho sẵn) trên từng đoạn để lấy RMS và số điểm n, rồi cộng `rms² · n` của các đoạn. Chọn τ có tổng nhỏ nhất. Hình `results/fig_cp5_cost.png` có thêm đường S0 để đối chiếu với các đoạn chuyển động. Luồng `all` dùng cùng các cặp S0 có pose hợp lệ cho toàn dải τ; đường S0 chỉ dùng để phân tích. JSON lưu cả τ theo calib ban đầu và τ theo calib đã sửa.
- `world_shift`: cọc đứng yên trong {W}. Nếu τ sai, tâm cọc bị đẩy theo hướng chạy một đoạn v·Δτ. Lấy tốc độ bằng quãng đường từ đầu đến cuối đoạn chia cho thời gian của đoạn.
- `deskew_scan`: giống `project_center_at_camera_time`, nhưng đích đến là {B} tại thời điểm t0, và không chiếu lên ảnh.

## CP6

- Mỗi dòng của bảng chẩn đoán cần một phép thử có số để phân biệt nguyên nhân. Ví dụ: so Δu ở cọc gần và cọc xa; so độ dịch ở 1,5 m/s và 0,75 m/s; so đường cost ở S0 và S3.
- Ghi cụ thể cần sửa ở đâu: tệp calib, driver gắn timestamp, hay bước nội suy trong pipeline.
