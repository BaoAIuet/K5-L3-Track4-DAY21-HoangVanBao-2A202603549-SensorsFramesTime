# Stretch (bài làm thêm, cộng tối đa 10 điểm)

Chỉ làm sau khi xong phần chính. Ghi kết quả vào `submission/STRETCH.md` và số đo vào `results/stretch_<mã>.json` (ví dụ `results/stretch_ST1.json`). Giảng viên chấm thủ công.

Phần này đánh số ST1–ST3 để khỏi nhầm với các đoạn log S0–S3.

## ST1 · nuScenes-mini (+5)

Chiếu điểm `LIDAR_TOP` lên ảnh `CAM_FRONT` trên 10 sample của nuScenes v1.0-mini. Mỗi sample chiếu hai lần: (a) chỉ dùng ego-pose tại lúc LiDAR đo; (b) đưa điểm về ego-pose tại lúc camera chụp (slide 49). Đo trung vị độ chênh pixel giữa (a) và (b), rồi vẽ độ chênh này theo tốc độ xe.

- Cài thêm: `pip install nuscenes-devkit opencv-python-headless`. Hai gói này không có trong `.venv` của lab và chưa được ghim phiên bản.
- Dữ liệu: tự tải từ trang chính thức của nuScenes, giấy phép CC BY-NC-SA 4.0. Không commit dữ liệu vào repo.
- Khung mã: `stretch/nuscenes_project.py`.

## ST2 · Ước lượng τ bằng cross-correlation (+5)

Ước lượng τ trên log của bạn mà không dùng camera. So tốc độ quay (yaw rate) tính từ odometry với tốc độ quay suy ra từ LiDAR (góc của tường hoặc của các cọc giữa hai vòng quét liên tiếp). Tìm độ dịch thời gian làm hai chuỗi khớp nhau nhất. So kết quả với `estimate_tau` và giải thích vì sao cách này chỉ dùng được khi robot quay. Khung mã: `stretch/xcorr_offset.py`.

## ST3 · RMS tái chiếu thấp chưa chắc calibration đúng (+3)

Mô phỏng hiệu chuẩn camera bằng bàn cờ theo hai cách chụp: bàn cờ chỉ nằm ở vùng giữa ảnh, và bàn cờ phủ đều cả ảnh. So sánh RMS tái chiếu và sai số tiêu cự f của hai cách. Khung mã: `stretch/calib_coverage.py`.
