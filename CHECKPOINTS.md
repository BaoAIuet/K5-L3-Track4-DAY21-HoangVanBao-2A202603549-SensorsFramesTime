# Checkpoints

Lab gồm 7 checkpoint (CP0–CP6), làm theo thứ tự. Mỗi CP ghi: việc cần làm, sản phẩm, điều cần hiểu, lệnh tự kiểm tra và thông điệp commit. Làm xong CP nào thì commit ngay với thông điệp ghi ở cuối mục đó.

**Nếu bị chậm:** sau 120 phút mà chưa xong CP3, chạy `python run.py hint CP3` và hỏi giảng viên. CP4 và CP5 dùng mã của CP2 và CP3, nên hai CP này phải đúng trước. Lab không phát mã mẫu của CP2–CP3. CP4 và CP5 chiếm 32/70 điểm máy chấm, vì vậy hãy ưu tiên làm tới CP5 thay vì cố làm hoàn hảo CP1.

## CP0 · Môi trường và dự đoán (10 phút)

- **Cần làm:**
  1. Chạy `python run.py gen-data --mshv 20241234` với MSHV của bạn.
  2. Chạy `python run.py preflight` rồi `python run.py init-report`.
  3. Điền mục **1. Dự đoán** (6 câu) trong `submission/REPORT.md`. Điền trước khi viết mã.
- **Sản phẩm:** `data/my_log/` (không commit), `results/preflight.json`, mục Dự đoán đã điền.
- **Cần hiểu:** log của mỗi MSHV có tham số riêng. Dự đoán sai vẫn được điểm nếu bạn ghi trung thực.
- **Tự kiểm tra:** `python run.py check CP0`, mọi dòng phải báo `ĐẠT`.
- **Commit:** `CP0: setup and predictions`

## CP1 · Cảm biến (25 phút)

- **Cần làm:** 4 TODO trong `starter/sensors.py`: `stream_stats`, `sample_age`, `integrate_gyro`, `dead_reckon`.
- **Sản phẩm:** qua cả 6 test của CP1. Chạy `python run.py all` để sinh `results/cp1_sensors.json` và `results/fig_cp1_drift.png`. Lúc này các CP sau báo `CHƯA LÀM`, như vậy là bình thường.
- **Cần hiểu:**
  - Log camera có 2 khung ảnh bị mất, và GNSS mất tín hiệu 3 s khi robot đi dưới mái che. `stream_stats` phải phát hiện được cả hai.
  - Khi tích phân hai lần gia tốc có bias, sai số vị trí tăng theo t²: thời gian gấp đôi thì sai số gấp bốn, Δp(2t) = 4·Δp(t).
  - Khi mất GNSS 30 s, nguồn nào đáng tin nhất.
- **Tự kiểm tra:** `python run.py check CP1`.
- **Commit:** `CP1: sensor streams and drift`

## CP2 · Camera → pixel (30 phút)

- **Cần làm:** 5 TODO trong `starter/camera.py`: `project`, `backproject`, `ray`, `depth_from_ground`, `reprojection_rmse`. Hàm cho sẵn `normalize` có **một lỗi cài sẵn (B1)**: chạy test để tìm ra lỗi, sửa lỗi, rồi ghi vào báo cáo.
- **Sản phẩm:** qua cả 8 test của CP2.
- **Cần hiểu:**
  - Một pixel chỉ cho biết một tia nhìn, không cho biết một điểm 3D cụ thể.
  - Z nằm ở mẫu số của phép chiếu.
  - Vì sao test dùng ảnh vuông không phát hiện được lỗi B1.
- **Tự kiểm tra:** `python run.py check CP2`.
- **Commit:** `CP2: pinhole camera`

## CP3 · Hệ toạ độ (30 phút)

- **Cần làm:** 4 TODO trong `starter/frames.py`: `make_T`, `rot_z`, `inv_T` (tính bằng công thức, không dùng `np.linalg.inv`), `lidar_to_camera_T`. Hai hàm cho sẵn `chain` và `R_B_from_C`, mỗi hàm có **một lỗi cài sẵn** (B2 và B3).
- **Sản phẩm:** qua cả 8 test của CP3.
- **Cần hiểu:**
  - `T_a_b` đưa toạ độ của một điểm từ hệ b sang hệ a.
  - Trong một tích nhiều ma trận, phép biến đổi bên phải được áp dụng trước.
  - Trục body (x ra trước, y sang trái, z lên) khác trục optical của camera (x sang phải, y xuống, z ra trước).
- **Tự kiểm tra:** `python run.py check CP3`.
- **Commit:** `CP3: frames and chains`

## CP4 · Lệch khi đứng yên (40 phút)

- **Cần làm:** 3 TODO trong `starter/extrinsics.py`: `pole_residuals`, `classify_offset`, `refine_extrinsics`. Sau đó chạy `python run.py all`.
- **Sản phẩm:** qua cả 5 test của CP4; có `results/cp4_extrinsics.json`, `results/calib_corrected.json`, `results/fig_cp4_du_vs_Z.png`.
- **Cần hiểu:**
  - Ở đoạn S0 robot đứng yên, nên độ trễ thời gian không gây lệch.
  - Lệch xoay làm Δu gần như không đổi theo khoảng cách; lệch tịnh tiến làm Δu giảm theo 1/Z.
  - Từ camera và LiDAR, ta chỉ đo được phép biến đổi giữa hai cảm biến (ᶜT_L). Vì vậy lab quy ước giữ nguyên ᴮT_C và chỉ sửa ᴮT_L.
- **Tự kiểm tra:** `python run.py check CP4`. Sau khi chạy `python run.py all`, trường `rms_after_px` trong `results/cp4_extrinsics.json` phải nhỏ hơn 1 px.
- **Commit:** `CP4: extrinsics diagnosis`

## CP5 · Thời gian (50 phút)

- **Cần làm:** 5 TODO trong `starter/timing.py`: `interp_pose`, `project_center_at_camera_time`, `estimate_tau`, `world_shift`, `deskew_scan`. Hàm cho sẵn `camera_time` có **một lỗi cài sẵn (B4)**. Xong thì chạy lại `python run.py all`.
- **Sản phẩm:** qua cả 7 test của CP5; có `results/cp5_time.json`, `results/cp5_deskew.json`, `results/fig_cp5_cost.png`, `results/fig_cp5_deskew.png`.
- **Cần hiểu:**
  - Khi robot đứng yên thì không đo được τ; khi chạy thẳng chậm thì đo được nhưng kém chính xác; khi quay thì đo rõ nhất.
  - Độ dịch của cọc ở 0,75 m/s chỉ bằng khoảng một nửa ở 1,5 m/s.
  - Deskew chỉ sửa được méo trong phạm vi một vòng quét.
  - Khi CP4 và CP5 đã đạt, dùng đường S0 và hai giá trị τ trong `results/cp5_time.json` để so ảnh hưởng của calib đến phép đo thời gian.
- **Tự kiểm tra:** `python run.py check CP5`.
- **Commit:** `CP5: timing and deskew`

## CP6 · Báo cáo (25 phút)

- **Cần làm:**
  1. Điền `submission/REPORT.md` và `submission/REFLECTION.md`.
  2. Chạy `python evaluate.py` để xem điểm D chấm thử trên dữ liệu công khai (không phải điểm chính thức).
  3. Chạy `python run.py submit-check`.
- **Sản phẩm:** báo cáo không còn ô `_(điền)_`; `results/` đầy đủ và được sinh từ log của chính MSHV của bạn.
- **Tự kiểm tra:** `python run.py submit-check` phải in `SẴN SÀNG NỘP`. Sau đó commit, push và nộp link cùng commit SHA theo [SUBMISSION.md](SUBMISSION.md).
- **Commit:** `CP6: report`
