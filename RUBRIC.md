# Rubric (100 điểm)

`final = min(100, core + bonus)`, sàn 0, bonus stretch tối đa +10. Đây là nguồn điểm duy nhất của lab.

## D · máy chấm (70 điểm)

Grader chạy lại hàm trong `starter/` của bài nộp: R1–R4 trên bộ ca kiểm ẩn, R5–R7 trên 5 log ẩn H1–H5 (không phải log riêng). `python evaluate.py` chạy cùng các tiêu chí trên dữ liệu công khai (fixture P1, P2) để tự kiểm; điểm đó không phải điểm chính thức.

| Dòng | Tiêu chí | Điểm | Bằng chứng |
|---|---|---|---|
| R1 | CP1: `stream_stats` (3), `sample_age` (2), `integrate_gyro` (2,5), `dead_reckon` (2,5) | 10 | lượt chạy lại |
| R2 | CP2: `project`, `backproject`, `ray`, `depth_from_ground`, `reprojection_rmse`, mỗi hàm 2 | 10 | lượt chạy lại |
| R3 | CP3: `make_T` + `rot_z` (2), `inv_T` dạng đóng (3), `lidar_to_camera_T` (3), ví dụ deck (2) | 10 | lượt chạy lại |
| R4 | Lỗi cài sẵn B1, B2, B3, B4 đã sửa, mỗi lỗi 2 | 8 | lượt chạy lại |
| R5 | `refine_extrinsics` tìm lại θ (9) và d (5) trên H1–H5 | 14 | `grade.json` |
| R6 | `estimate_tau` tìm lại τ trên H1–H5 (9); `interp_pose` (2); `world_shift` (2) | 13 | `grade.json` |
| R7 | `deskew_scan`: tường thẳng sau deskew trên H1–H5 | 5 | `grade.json` |

- Ngưỡng: |Δθ| ≤ 0,1°; |Δd| ≤ 1 cm; |Δτ| ≤ 10 ms; RMS tường ≤ 3 cm. Lý do ở `BENCHMARK.md`.
- R5–R7 tính theo số log đạt: 5/5 đủ điểm, 4/5 được 75 %, 3/5 được 50 %, dưới 3 được 0.
- R6 dùng calib đúng để tách khỏi R5. Mỗi dòng R1–R3, R5–R7 được chấm với bốn hàm cho sẵn đã sửa, nên một lỗi B chưa sửa chỉ mất điểm ở R4.

## J · giảng viên chấm (30 điểm)

| Dòng | Tiêu chí | Điểm | Adequate | Strong |
|---|---|---|---|---|
| J1 | Dự đoán và đối chiếu | 5 | đủ 6 dự đoán, ghi đúng/sai | giải thích được vì sao sai, dẫn số của log riêng |
| J2 | Bảng chẩn đoán | 10 | đủ hai dòng (lệch hình học, lệch thời gian), có số | mỗi dòng có phép thử phân biệt kèm số và hình (cọc gần/xa; 1,5/0,75 m/s; cost S0/S3) |
| J3 | Quan sát được | 8 | trả lời đủ 3 câu của mục 3 | dẫn đường cost từng đoạn; nêu log cần có những đoạn nào để hiệu chuẩn lại |
| J4 | Sửa ở đâu | 4 | nêu nơi sửa | phân biệt sửa calib, sửa driver gắn mốc, sửa pipeline nội suy; nêu cách kiểm lại sau va chạm |
| J5 | Reflection, khai báo AI | 3 | có khai báo | chỉ ra chỗ AI gợi ý sai và cách phát hiện |

Adequate được khoảng 60 % điểm dòng, Strong được đủ điểm.

## Vấn đáp

Giảng viên gọi ngẫu nhiên, 3 phút: giải thích một hàm trong `starter/` và một dòng của bảng chẩn đoán. Không giải thích được mã đã nộp thì giảng viên xem lại điểm D theo `RULES.md`.

## Bonus (tối đa +10)

S1 nuScenes-mini (+5), S2 cross-correlation τ (+5), S3 phủ bàn cờ khi hiệu chuẩn (+3). Mô tả ở `docs/STRETCH.md`; giảng viên chấm từ `submission/STRETCH.md` và `results/stretch_*`.

## Điều kiện trượt (tách khỏi điểm)

Sửa tệp có trong `FROZEN.sha256`; hard-code đáp án fixture hoặc log; số trong báo cáo khác với `results/`; nộp mã của người khác; `results/` sinh từ log của MSHV khác.
