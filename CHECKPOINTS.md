# Checkpoints

Mỗi CP: cần làm · sản phẩm · cần hiểu · tự kiểm tra · phút · commit. Hết mỗi CP thì commit với thông điệp ghi ở cuối mục.

**Nếu bị chậm:** sau 120 phút mà chưa xong CP3, chạy `python run.py hint CP3` và hỏi giảng viên. CP4–CP5 cần CP2–CP3 đúng; điểm của CP4–CP5 chiếm 32/70 điểm máy chấm nên ưu tiên đi tới CP5 hơn là làm hoàn hảo CP1. Lab không có bản tham chiếu của CP2–CP3 để mượn.

## CP0 · Môi trường và dự đoán (10 phút)

- **Cần làm:** ghi MSHV vào `MSHV.txt`; `python run.py gen-data`; `python run.py preflight`; `python run.py init-report`; điền mục **1. Dự đoán** trong `submission/REPORT.md` (6 câu) trước khi viết mã.
- **Sản phẩm:** `data/my_log/` (không commit), `results/preflight.json`, mục Dự đoán đã điền.
- **Cần hiểu:** log của mỗi MSHV có tham số riêng; dự đoán sai vẫn được điểm nếu ghi trung thực.
- **Tự kiểm tra:** `python run.py check CP0` → mọi dòng `ĐẠT`.
- **Commit:** `CP0: setup and predictions`

## CP1 · Cảm biến (25 phút)

- **Cần làm:** 4 TODO trong `starter/sensors.py`: `stream_stats`, `sample_age`, `integrate_gyro`, `dead_reckon`.
- **Sản phẩm:** 6 test CP1 qua; sau `python run.py all` có `results/cp1_sensors.json`, `results/fig_cp1_drift.png`.
- **Cần hiểu:** log camera có 2 khung bị rơi và GNSS mất 3 s dưới mái che, `stream_stats` phải thấy cả hai; vì sao Δp(2t) = 4·Δp(t); nguồn nào đáng tin khi mất GNSS 30 s.
- **Tự kiểm tra:** `python run.py check CP1`.
- **Commit:** `CP1: sensor streams and drift`

## CP2 · Camera → pixel (30 phút)

- **Cần làm:** 5 TODO trong `starter/camera.py`: `project`, `backproject`, `ray`, `depth_from_ground`, `reprojection_rmse`. Hàm cho sẵn `normalize` có **một lỗi cài sẵn (B1)**: tìm bằng test, sửa, ghi vào báo cáo.
- **Sản phẩm:** 8 test CP2 qua.
- **Cần hiểu:** một pixel là một tia, không phải một điểm; Z nằm ở mẫu số; vì sao test với ảnh vuông không bắt được B1.
- **Tự kiểm tra:** `python run.py check CP2`.
- **Commit:** `CP2: pinhole camera`

## CP3 · Hệ toạ độ (30 phút)

- **Cần làm:** 4 TODO trong `starter/frames.py`: `make_T`, `rot_z`, `inv_T` (dạng đóng, không dùng `np.linalg.inv`), `lidar_to_camera_T`. Hàm cho sẵn `chain` và `R_B_from_C` có **mỗi hàm một lỗi cài sẵn (B2, B3)**.
- **Sản phẩm:** 9 test CP3 qua.
- **Cần hiểu:** đọc `T_a_b` là "đưa điểm từ b sang a"; nối chuỗi đọc từ phải sang trái; trục body (x trước, y trái, z lên) khác trục optical (x phải, y xuống, z trước).
- **Tự kiểm tra:** `python run.py check CP3`.
- **Commit:** `CP3: frames and chains`

## CP4 · Lệch khi đứng yên (40 phút)

- **Cần làm:** 3 TODO trong `starter/extrinsics.py`: `pole_residuals`, `classify_offset`, `refine_extrinsics`. Chạy `python run.py all`.
- **Sản phẩm:** 5 test CP4 qua; `results/cp4_extrinsics.json`, `results/calib_corrected.json`, `results/fig_cp4_du_vs_Z.png`.
- **Cần hiểu:** ở đoạn S0 robot đứng yên nên độ trễ không gây lệch; lệch xoay cho Δu không đổi theo khoảng cách, lệch dời cho Δu giảm theo 1/Z; chỉ ᶜT_L quan sát được nên lab quy ước sửa ᴮT_L.
- **Tự kiểm tra:** `python run.py check CP4`; trên log riêng, `rms_after_px` trong `results/cp4_extrinsics.json` < 1 px.
- **Commit:** `CP4: extrinsics diagnosis`

## CP5 · Thời gian (50 phút)

- **Cần làm:** 5 TODO trong `starter/timing.py`: `interp_pose`, `project_center_at_camera_time`, `estimate_tau`, `world_shift`, `deskew_scan`. Hàm cho sẵn `camera_time` có **một lỗi cài sẵn (B4)**. Chạy lại `python run.py all`.
- **Sản phẩm:** 7 test CP5 qua; `results/cp5_time.json`, `results/cp5_deskew.json`, `results/fig_cp5_cost.png`, `results/fig_cp5_deskew.png`.
- **Cần hiểu:** τ không quan sát được khi đứng yên, quan sát yếu khi đi thẳng chậm, quan sát rõ khi quay; độ dời ở 0,75 m/s bằng khoảng một nửa ở 1,5 m/s; deskew chỉ sửa méo trong một vòng quét. Nếu CP4 chưa xong, `run.py all` dùng calib khai báo và τ sẽ lệch: giải thích vì sao trong báo cáo.
- **Tự kiểm tra:** `python run.py check CP5`.
- **Commit:** `CP5: timing and deskew`

## CP6 · Báo cáo (25 phút)

- **Cần làm:** điền `submission/REPORT.md` và `submission/REFLECTION.md`; chạy `python evaluate.py` để xem điểm D công khai; `python run.py submit-check`.
- **Sản phẩm:** báo cáo không còn `_(điền)_`; `results/` đầy đủ, sinh từ log của chính MSHV.
- **Tự kiểm tra:** `python run.py submit-check` in `SẴN SÀNG NỘP`.
- **Commit:** `CP6: report`
