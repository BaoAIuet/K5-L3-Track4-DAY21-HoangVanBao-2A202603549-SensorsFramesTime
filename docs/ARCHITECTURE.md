# Kiến trúc

```text
data/generate.py ──► data/my_log/ ──► lib/io.py: load_log() → Log
                                         │
   starter/sensors.py    (CP1) ◄─────────┤  camera_frames, imu, gnss, outage
   starter/camera.py     (CP2)           │
   starter/frames.py     (CP3)           │
   starter/extrinsics.py (CP4) ◄─────────┤  camera + lidar (lib/poles.py) + camera + frames
   starter/timing.py     (CP5) ◄─────────┘  + odom + extrinsics
                                         │
            run.py all ──► results/*.json, results/fig_*.png
            evaluate.py ──► results/score_public.json
```

## Luồng dữ liệu của CP4

1. `lib.poles.scan_centers` tìm tâm của từng cọc (hình trụ bán kính 0,10 m) trong mỗi vòng quét. Tâm tính trong hệ {L}, ở z = 0 (độ cao của LiDAR).
2. `pole_residuals` lấy trung bình tâm của mỗi cọc trong đoạn S0, chuyển sang hệ {C} bằng ᶜT_L, chiếu lên ảnh, rồi trừ đi toạ độ (u, v) mà camera phát hiện.
3. `classify_offset` khớp mô hình du = a + b/Z để ước lượng nhanh θ và d; `refine_extrinsics` quét lưới (θ, d) để tinh chỉnh.

## Luồng dữ liệu của CP5 (slide 49)

Với mỗi cọc camera phát hiện ở thời điểm t_cam, hàm `pair_frames` (cho sẵn) ghép nó với tâm của cùng cọc đó ở vòng quét LiDAR gần nhất. Sau đó điểm đi qua chuỗi sau:

    c_L ─(ᴮT_L)→ p_B ─(pose lúc t_point = scan_stamp − τ + t_rel)→ p_W ─(pose lúc t_cam)⁻¹→ p_B' ─(ᴮT_C)⁻¹→ p_C ─K→ uv

`tau_cost` (cho sẵn) tính RMS pixel ứng với một giá trị τ; `estimate_tau` thử nhiều giá trị τ và chọn giá trị tốt nhất.

## Đoạn của log

| Đoạn | Thời gian | Chuyển động |
|---|---|---|
| S0 | 0,2–4,8 s | đứng yên |
| S1 | 5,6–10,7 s | thẳng 1,5 m/s |
| S2 | 11,3–16,4 s | thẳng 0,75 m/s |
| S3 | 17,35–20,65 s | quay tại chỗ 90°/s |

`log.segment("S1")` trả về (t0, t1). Các khoảng robot đang tăng tốc hoặc giảm tốc giữa hai đoạn không thuộc đoạn nào.
