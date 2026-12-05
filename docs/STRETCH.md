# Stretch (bonus, tối đa +10)

Làm sau khi xong core. Ghi kết quả vào `submission/STRETCH.md`, số đo vào `results/stretch_<id>.json`. Giảng viên chấm thủ công.

## S1 · nuScenes-mini (+5)

Chiếu `LIDAR_TOP` lên `CAM_FRONT` trên 10 sample của nuScenes v1.0-mini, mỗi sample hai lần: (a) chỉ dùng ego-pose lúc LiDAR đo; (b) đưa điểm về ego-pose lúc camera chụp (slide 49). Đo chênh lệch pixel trung vị giữa (a) và (b), vẽ theo tốc độ xe.

- Cài: `pip install nuscenes-devkit opencv-python-headless` (phiên bản CHƯA XÁC NHẬN, không nằm trong venv core).
- Dữ liệu: tự tải từ trang chính thức của nuScenes, giấy phép CC BY-NC-SA 4.0. Không commit dữ liệu vào repo.
- Khung mã: `stretch/nuscenes_project.py`.

## S2 · Ước lượng τ bằng cross-correlation (+5)

Ước lượng τ trên log riêng mà không dùng camera: so yaw-rate từ odometry với yaw-rate suy từ LiDAR (góc của tường hoặc của các cọc giữa hai vòng quét liên tiếp), tìm độ dịch làm hai chuỗi khớp nhau nhất. So với `estimate_tau` và giải thích vì sao cách này chỉ dùng được khi robot quay. Khung mã: `stretch/xcorr_offset.py`.

## S3 · RMS tái chiếu thấp chưa chắc calibration đúng (+3)

Mô phỏng hiệu chuẩn camera bằng bàn cờ ở hai cách chụp: bàn cờ chỉ phủ vùng giữa ảnh và bàn cờ phủ đều cả ảnh. So RMS tái chiếu và sai số f ở hai cách. Khung mã: `stretch/calib_coverage.py`.
