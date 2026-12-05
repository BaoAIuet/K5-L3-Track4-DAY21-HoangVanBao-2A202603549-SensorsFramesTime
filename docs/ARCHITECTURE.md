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

1. `lib.poles.scan_centers` fit tâm từng cọc (hình trụ bán kính 0,10 m) ở từng vòng quét, trong {L}, ở z = 0 (độ cao LiDAR).
2. `pole_residuals` lấy trung bình tâm theo cọc trong đoạn S0, đưa sang {C} bằng ᶜT_L, chiếu, trừ (u, v) camera.
3. `classify_offset` fit du = a + b/Z; `refine_extrinsics` quét lưới (θ, d).

## Luồng dữ liệu của CP5 (slide 49)

Với mỗi phát hiện camera ở thời điểm t_cam và tâm cọc cùng id ở vòng quét gần nhất (`pair_frames`, cho sẵn):

    c_L ─(ᴮT_L)→ p_B ─(pose lúc t_point = scan_stamp − τ + t_rel)→ p_W ─(pose lúc t_cam)⁻¹→ p_B' ─(ᴮT_C)⁻¹→ p_C ─K→ uv

`tau_cost` (cho sẵn) tính RMS pixel cho một τ; `estimate_tau` quét τ.

## Đoạn của log

| Đoạn | Thời gian | Chuyển động |
|---|---|---|
| S0 | 0,2–4,8 s | đứng yên |
| S1 | 5,6–10,7 s | thẳng 1,5 m/s |
| S2 | 11,3–16,4 s | thẳng 0,75 m/s |
| S3 | 17,35–20,65 s | quay tại chỗ 90°/s |

`log.segment("S1")` trả (t0, t1). Ranh giới có thời gian tăng/giảm tốc được bỏ ra ngoài các đoạn.
