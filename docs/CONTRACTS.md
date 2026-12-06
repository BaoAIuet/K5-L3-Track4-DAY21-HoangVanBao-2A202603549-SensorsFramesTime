# Đặc tả: dữ liệu, hàm, mã thoát

## Tệp bạn được sửa

- `starter/sensors.py`, `starter/camera.py`, `starter/frames.py`, `starter/extrinsics.py`, `starter/timing.py`
- `submission/*`, `stretch/*`, `MSHV.txt`
- `results/*`: chỉ sinh bằng `python run.py all`

Mọi tệp còn lại bị khoá, hash nằm trong `FROZEN.sha256`.

## Log (`data/my_log/`, `tests/fixtures/P*/`)

| Tệp | Nội dung |
|---|---|
| `meta.json` | `lab`, `generator_version`, `mshv`, `seed`, `segments` {S0..S3: [t0, t1]}, `poles` [{id, x, y}], `wall_y`, `files` {tên: sha256} |
| `calib.json` | `K` (3×3), `dist` (5, toàn 0), `width`, `height`, `T_B_L` (giá trị ban đầu, chưa sửa, 4×4), `T_B_C` (4×4), `cam_height`, `pole_radius`, `ref_height` |
| `camera.csv` | `t_meas, t_recv, pole_id, u, v, v_foot`: một dòng cho mỗi cọc thấy được trong mỗi khung ảnh; (u, v) là toạ độ pixel của điểm trên trục cọc ở độ cao 0,9 m; `v_foot` là hàng pixel của chân cọc, NaN nếu chân cọc nằm ngoài ảnh |
| `camera_frames.csv` | `t_meas, t_recv` của mọi khung ảnh (kể cả khung không thấy cọc) |
| `lidar.npz` | `points` (N, 4) x, y, z trong {L} và t_rel (s từ đầu vòng quét); `label` (N) 0 = tường, k = cọc k; `scan_id` (N); `scan_stamp` (S) |
| `odom.csv` | `t, x, y, yaw`: pose {B} trong {W}, 100 Hz |
| `imu.csv` | `t, gyro_z, acc_x`, 200 Hz, có bias |
| `gnss.csv` | `t, x, y`, 10 Hz, độ lệch chuẩn 1,5 m, mất tín hiệu từ giây 12 đến giây 15 |
| `outage.npz` | log phụ 30 s, robot đi thẳng 1,5 m/s, mất GNSS từ t = 0: `t_imu, acc_x, t_enc, enc_dist, v0, p0, gnss_last, true_final` |

## Hàm: đầu vào và đầu ra

| Hàm | Vào | Ra |
|---|---|---|
| `sensors.stream_stats(t)` | (N,) | dict `n, rate_hz, period_ms_median, jitter_ms_p95, gaps` |
| `sensors.sample_age(t_stream, t_query)` | (N,), (M,) | (M,), NaN nếu chưa có mẫu |
| `sensors.integrate_gyro(t, w)` | (N,), (N,) | (N,), bắt đầu 0 |
| `sensors.dead_reckon(t, a, v0=0, p0=0)` | (N,), (N,) | (N,) |
| `camera.project(K, P_C)` | (3, 3), (N, 3) | (uv (N, 2), valid (N,)) |
| `camera.backproject(K, uv, Z)` | (N, 2), (N,) | (N, 3) |
| `camera.ray(K, uv)` | (N, 2) | (N, 3) đơn vị |
| `camera.depth_from_ground(K, v, h)` | (N,), float | (N,), NaN khi v ≤ cy |
| `camera.reprojection_rmse(uv, uv_hat)` | (N, 2), (N, 2) | float |
| `frames.make_T(R, t)`, `frames.rot_z(psi)`, `frames.inv_T(T)` | | 4×4, 3×3, 4×4 |
| `frames.lidar_to_camera_T(T_B_L, T_B_C)` | 4×4, 4×4 | ᶜT_L |
| `extrinsics.pole_residuals(log, calib, segment)` | | dict `pole_id, Z, du, dv, c_L, uv_cam` |
| `extrinsics.classify_offset(Z, du, f)` | | dict `a_px, b_px_m, theta_deg, d_m, kind` |
| `extrinsics.refine_extrinsics(log, calib, init=None, …)` | | (calib_mới, dict `theta_deg, d_m, rms_before_px, rms_after_px`) |
| `timing.interp_pose(t, odom)` | | (x, y, yaw); `ExtrapolationError` khi ngoài khoảng |
| `timing.project_center_at_camera_time(c_L, t_point, t_cam, calib, odom)` | (N, 3), (N,), (N,) | (N, 2) |
| `timing.estimate_tau(log, calib, grid_ms=None, segments=…)` | | (tau_s, curves) |
| `timing.world_shift(log, calib, tau)` | | dict `dx_S1_m, dx_S2_m, v_S1, v_S2, ratio, tau_S1_ms, tau_S2_ms` |
| `timing.deskew_scan(points_L, t_rel, t0, calib, odom)` | (N, 3), (N,) | (N, 3) trong {B} tại t0 |

## `results/cp5_time.json`

- `tau_ms` dùng calib đã sửa khi CP4 đạt. `tau_initial_calib_ms` luôn dùng calib ban đầu.
- `tau_delta_initial_minus_corrected_ms` lấy τ theo calib ban đầu trừ τ theo calib đã sửa. Giá trị là `null` nếu CP4 chưa đạt.
- `curves.S0` chứa RMS pixel tại các giá trị `grid_ms` để đối chiếu với S1–S3. `s0_curve_n_pairs` là số cặp có pose hợp lệ trên toàn dải. Đường S0 được dùng để phân tích, còn cực tiểu τ dựa trên S1–S3.

## `results/calib_corrected.json` (dùng tiếp ở Day 22)

Cùng định dạng với `calib.json`, chỉ khác `T_B_L` đã được sửa theo quy ước trong `docs/FRAMES.md`.

## Mã thoát

| Lệnh | 0 | 1 | 2 |
|---|---|---|---|
| `run.py preflight` | mọi kiểm tra đạt | thiếu điều kiện | lỗi dùng lệnh |
| `run.py check CPn` | test của CP qua | có test fail | CP không tồn tại |
| `run.py all` | CP1–CP5 chạy xong | có CP chưa làm hoặc lỗi | — |
| `run.py gen-data` | đã sinh log | — | MSHV không hợp lệ |
| `run.py submit-check` | sẵn sàng nộp | còn vấn đề | — |
| `evaluate.py` | chạy xong (dù điểm thấp) | có tiêu chí lỗi thực thi | lỗi môi trường, tham số |
