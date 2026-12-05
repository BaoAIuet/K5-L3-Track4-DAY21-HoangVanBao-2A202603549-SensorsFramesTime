# Hướng dẫn và gợi ý

Mỗi mục in được bằng `python run.py hint CPn`. Gợi ý chỉ chỉ hướng, không có lời giải.

## CP0

- `MSHV.txt` chỉ chứa mã số, không dấu cách. Đổi MSHV thì phải chạy lại `gen-data`.
- Sáu dự đoán cần trả lời: (1) nguyên nhân của lệch khi đứng yên; (2) nguyên nhân của lệch khi chạy; (3) lệch nào đổi theo khoảng cách tới vật; (4) lệch nào đổi theo vận tốc; (5) đoạn S0, S1, S2 hay S3 đo τ rõ nhất; (6) nguồn nào tin được nhất khi mất GNSS 30 s.

## CP1

- `np.diff`, `np.median`, `np.percentile` là đủ cho `stream_stats`. Khe là chỗ dt lớn hơn 1,5 lần chu kỳ trung vị; `gaps` ghi thời điểm bắt đầu khe và độ dài khe.
- `sample_age`: `np.searchsorted(..., side="right") - 1` cho chỉ số của mẫu mới nhất ≤ t_query; chỉ số âm nghĩa là chưa có mẫu.
- Tích phân hình thang: `0.5 * (w[1:] + w[:-1]) * np.diff(t)`, rồi `np.cumsum`. `dead_reckon` làm hai lần: gia tốc → vận tốc (bắt đầu từ v0) → vị trí (bắt đầu từ p0).
- Đọc `results/cp1_sensors.json`: `age_at_camera_p95_ms` cho biết khi có ảnh thì số đo LiDAR và odom mới nhất đã cũ bao lâu.

## CP2

- `project`: chia cho Z trước, rồi nhân f, cộng tâm ảnh (slide 19). Đánh dấu Z ≤ 0 là không hợp lệ và gán NaN.
- `backproject` và `ray` dùng `normalize`. Nếu test của hai hàm này fail dù công thức đúng, kiểm `normalize` với K của ảnh 1280 × 720: cx và cy nằm ở đâu trong K.
- `depth_from_ground`: v − cy ≤ 0 nghĩa là điểm ở trên đường chân trời, không có giao điểm với đất phía trước.

## CP3

- `inv_T`: Rᵀ và −Rᵀ·t (slide 34). Test thay `np.linalg.inv` bằng hàm ném lỗi để chắc chắn dùng dạng đóng.
- `lidar_to_camera_T` là (ᴮT_C)⁻¹ · ᴮT_L. Nếu ví dụ slide 36 sai mà `inv_T` đúng, xem lại `chain`: chain(A, B) phải là A @ B.
- Bảng đổi trục slide 29: x_B = z_C, y_B = −x_C, z_B = −y_C. Mỗi hàng của R_B_from_C cho một trục của {B}. Định thức của ma trận xoay phải bằng +1.

## CP4

- `pole_residuals`: `lib.poles.scan_centers(log.lidar, calib["pole_radius"])` cho tâm từng cọc ở từng vòng quét; lọc vòng quét có `scan_stamp` trong đoạn S0 (`log.segment("S0")`), trung bình theo `pole_id`. Làm tương tự với `log.camera` (lọc theo `t_meas`). Đứng yên nên ghép theo cọc là đủ, chưa cần thời gian.
- `classify_offset`: `np.linalg.lstsq` với ma trận cột [1, 1/Z]. Vẽ du theo 1/Z (`results/fig_cp4_du_vs_Z.png`): đường nằm ngang là lệch xoay, đường qua gốc là lệch dời.
- `refine_extrinsics`: viết một hàm `cost(theta_deg, d)` dựng ᴮT_L mới theo quy ước ở đầu tệp, chiếu tâm cọc, trả RMS pixel. Quét lưới quanh kết quả của `classify_offset` rồi quét mịn. `classify_offset` chỉ là phép xấp xỉ (bỏ qua 0,3 m giữa camera và LiDAR theo trục x), nên d của nó lệch vài mm.

## CP5

- Sửa B4 trước: số đo camera phải ghép theo thời điểm đo. Nếu dùng lúc nhận thì τ lệch thêm đúng độ trễ truyền.
- `interp_pose`: `np.unwrap` cho yaw rồi `np.interp` cho từng thành phần; kiểm ngoại suy trước.
- `project_center_at_camera_time`: viết theo slide 49, từng bước một: {L} → {B} bằng `calib["T_B_L"]`; {B} → {W} bằng pose lúc LiDAR đo; {W} → {B} bằng nghịch đảo của pose lúc camera đo; {B} → {C} bằng (ᴮT_C)⁻¹; chiếu. `lib_rot_z_batch(yaw)` cho (N, 3, 3); `np.einsum("nij,nj->ni", R, p)` nhân từng ma trận với từng điểm.
- `estimate_tau`: gọi `tau_cost(log, calib, tau, seg)` (cho sẵn) cho từng đoạn, cộng `rms² · n`. Vẽ đường cost (`results/fig_cp5_cost.png`) để thấy đoạn nào phẳng, đoạn nào sắc.
- `world_shift`: tâm cọc đứng yên trong {W}; nếu τ sai thì tâm bị đẩy theo hướng chạy một đoạn v·Δτ. Tốc độ lấy bằng quãng đường đầu–cuối chia thời gian của đoạn.
- `deskew_scan`: giống `project_center_at_camera_time` nhưng đích là {B} tại t0 và không chiếu lên ảnh.

## CP6

- Mỗi dòng của bảng chẩn đoán cần một phép thử phân biệt có số: ví dụ Δu ở cọc gần và cọc xa; độ dời ở 1,5 và 0,75 m/s; đường cost ở S0 và S3.
- Viết "sửa ở đâu" cụ thể: tệp calib, driver gắn mốc thời gian, hay bước nội suy trong pipeline.
