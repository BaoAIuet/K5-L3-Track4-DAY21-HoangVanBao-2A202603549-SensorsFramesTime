# Rubric (100 điểm)

Điểm cuối = `min(100, core + bonus)`, thấp nhất là 0. Core gồm điểm D và điểm J dưới đây; bonus là điểm stretch, tối đa +10. Đây là thang điểm chính thức duy nhất của lab.

## D · Điểm máy chấm (70 điểm)

Máy chấm chạy lại các hàm trong `starter/` của bài nộp. R1–R4 dùng bộ test ẩn. Các phép đo sai số θ, d, τ và RMS tường ở R5–R7 dùng 5 log ẩn H1–H5.

Để tự kiểm tra, chạy `python evaluate.py` trên bộ test và hai log công khai P1, P2. Điểm chấm thử được lưu ở `results/score_public.json`.

| Dòng | Tiêu chí | Điểm | Chấm bằng |
|---|---|---|---|
| R1 | CP1: `stream_stats` (3), `sample_age` (2), `integrate_gyro` (2,5), `dead_reckon` (2,5) | 10 | chạy lại hàm |
| R2 | CP2: `project`, `backproject`, `ray`, `depth_from_ground`, `reprojection_rmse`, mỗi hàm 2 điểm | 10 | chạy lại hàm |
| R3 | CP3: `make_T` và `rot_z` (2), `inv_T` tính bằng công thức (3), `lidar_to_camera_T` (3), các ví dụ trong slide (2) | 10 | chạy lại hàm |
| R4 | Đã sửa 4 lỗi cài sẵn B1, B2, B3, B4, mỗi lỗi 2 điểm | 8 | chạy lại hàm |
| R5 | `refine_extrinsics` tìm lại θ (9) và d (5) trên H1–H5 | 14 | chạy lại hàm trên log ẩn |
| R6 | `estimate_tau` tìm lại τ trên H1–H5 (9); `interp_pose` (2); `world_shift` (2) | 13 | chạy lại hàm trên test và log ẩn |
| R7 | `deskew_scan`: tường thẳng lại sau deskew trên H1–H5 | 5 | chạy lại hàm trên log ẩn |

- Ngưỡng đạt: |Δθ| ≤ 0,1°; |Δd| ≤ 1 cm; |Δτ| ≤ 10 ms; RMS tường ≤ 3 cm. Lý do chọn ngưỡng ở `BENCHMARK.md`.
- Với từng phép đo θ, d, τ và RMS tường, đạt ngưỡng trên 5/5 log được đủ điểm, 4/5 được 75 %, 3/5 được 50 %, dưới 3 được 0.
- R6 dùng calib đúng, để lỗi ở R5 không kéo theo mất điểm R6.
- **Khi chấm chính thức**, máy chấm dùng bản đã sửa của bốn hàm cho sẵn ở R1–R3 và R5–R7. Nếu còn sót một lỗi trong B1–B4, bạn chỉ mất điểm tương ứng ở R4.
- **Khi chấm thử** bằng `python evaluate.py`, chương trình chạy trực tiếp mã của bạn. Một lỗi B1–B4 có thể làm giảm điểm ở cả R4 và các tiêu chí dùng hàm đó.

## J · Điểm giảng viên chấm (30 điểm)

| Dòng | Tiêu chí | Điểm | Đạt (Adequate) | Tốt (Strong) |
|---|---|---|---|---|
| J1 | Dự đoán và đối chiếu | 5 | đủ 6 dự đoán, có ghi đúng hay sai | giải thích được vì sao sai, dẫn số đo trên log của mình |
| J2 | Bảng chẩn đoán | 10 | đủ hai dòng (lệch hình học, lệch thời gian), có số | mỗi dòng có phép thử phân biệt kèm số và hình (cọc gần/xa; 1,5/0,75 m/s; cost ở S0/S3) |
| J3 | Đo được và không đo được | 8 | trả lời đủ 4 câu của mục 4 trong báo cáo | dẫn đường cost của từng đoạn; nêu log cần có những đoạn chuyển động nào để hiệu chuẩn lại |
| J4 | Sửa ở đâu | 4 | nêu nơi cần sửa | phân biệt sửa calib, sửa driver gắn timestamp, sửa bước nội suy; nêu cách kiểm lại sau va chạm |
| J5 | Reflection, khai báo AI | 3 | có khai báo việc dùng AI | mô tả một kết quả đã tự kiểm chứng và cách kiểm tra. Nếu AI từng gợi ý sai, nêu chỗ sai và cách phát hiện |

Mức Đạt được khoảng 60 % điểm của dòng, mức Tốt được đủ điểm.

## Vấn đáp

Giảng viên gọi ngẫu nhiên, mỗi người khoảng 3 phút: giải thích một hàm trong `starter/` và một dòng của bảng chẩn đoán. Nếu bạn không giải thích được mã mình đã nộp, giảng viên xem xét lại điểm D theo `RULES.md`.

## Bonus (tối đa +10)

ST1: nuScenes-mini (+5). ST2: ước lượng τ bằng cross-correlation (+5). ST3: độ phủ bàn cờ khi hiệu chuẩn camera (+3). Mô tả ở `docs/STRETCH.md`; giảng viên chấm dựa trên `submission/STRETCH.md` và `results/stretch_*`.

## Các trường hợp bị trượt (xét riêng, ngoài thang điểm)

- Sửa tệp có trong `FROZEN.sha256`.
- Hard-code đáp án của fixture hoặc của log.
- Số trong báo cáo khác với `results/`.
- Nộp mã của người khác.
- `results/` sinh từ log của một MSHV khác.
