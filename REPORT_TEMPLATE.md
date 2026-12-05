# Báo cáo Lab Day 21 · Cảm biến, hệ toạ độ và thời gian

- MSHV: _(điền)_
- Họ tên: _(điền)_
- Commit nộp: _(điền)_

## 1. Dự đoán

Điền **trước** khi viết mã CP4–CP5. Không sửa mục này sau đó; đối chiếu ở mục 6.

| # | Câu hỏi | Dự đoán và lý do |
|---|---|---|
| 1 | Robot đứng yên mà điểm LiDAR lệch khỏi cọc trong ảnh: nguyên nhân? | _(điền)_ |
| 2 | Robot chạy thì lệch thêm theo hướng chạy: nguyên nhân? | _(điền)_ |
| 3 | Lệch nào đổi theo khoảng cách tới vật, đổi thế nào? | _(điền)_ |
| 4 | Lệch nào đổi theo vận tốc, đổi thế nào? | _(điền)_ |
| 5 | Đoạn nào (S0 đứng yên, S1 1,5 m/s, S2 0,75 m/s, S3 quay 90°/s) đo độ lệch thời gian rõ nhất? | _(điền)_ |
| 6 | Mất GNSS 30 s: IMU, encoder hay giữ mẫu GNSS cuối đáng tin nhất? | _(điền)_ |

## 2. Cảm biến (CP1)

Từ `results/cp1_sensors.json`:

| Luồng | Nhịp đo được (Hz) | Khe (thời điểm, độ dài) | Tuổi p95 khi có ảnh (ms) |
|---|---|---|---|
| camera | _(điền)_ | _(điền)_ | — |
| LiDAR | _(điền)_ | _(điền)_ | _(điền)_ |
| odom | _(điền)_ | _(điền)_ | _(điền)_ |
| GNSS | _(điền)_ | _(điền)_ | _(điền)_ |

Mất GNSS 30 s, sai số cuối (m): IMU _(điền)_ · encoder _(điền)_ · giữ mẫu GNSS _(điền)_. Giải thích vì sao IMU tăng theo t²: _(điền)_

## 3. Bảng chẩn đoán (CP4, CP5)

| Triệu chứng | Nguyên nhân | Phép thử phân biệt | Số đo trên log của mình | Cách sửa | Sửa ở đâu |
|---|---|---|---|---|---|
| Đứng yên: lệch _(điền)_ px | _(điền)_ | _(điền)_ | θ = _(điền)_°, d = _(điền)_ cm; RMS trước/sau _(điền)_ px | _(điền)_ | _(điền)_ |
| Chạy: lệch _(điền)_ m | _(điền)_ | _(điền)_ | τ = _(điền)_ ms; độ dời S1/S2 = _(điền)_ | _(điền)_ | _(điền)_ |

Hình dẫn chứng: `results/fig_cp4_du_vs_Z.png`, `results/fig_cp5_cost.png`.

## 4. Quan sát được

1. Vì sao từ dữ liệu này chỉ xác định được ᶜT_L, không tách được lỗi của ᴮT_L với lỗi của ᴮT_C? _(điền)_
2. Vì sao đường cost theo τ phẳng ở S0, nông ở S2 và sắc ở S3? Dẫn số RMS từng đoạn trong `results/cp5_time.json`. _(điền)_
3. Nếu chỉ có log đứng yên thì tìm được gì, không tìm được gì? Muốn hiệu chuẩn lại sau va chạm thì log cần những đoạn nào? _(điền)_
4. Chạy `estimate_tau` với calib khai báo (chưa sửa CP4) cho τ = _(điền)_ ms, lệch _(điền)_ ms so với khi dùng calib đã sửa. Giải thích: _(điền)_

## 5. Bốn lỗi cài sẵn

| Lỗi | Triệu chứng (thông điệp test trước khi sửa) | Nguyên nhân | Cách sửa |
|---|---|---|---|
| B1 `camera.normalize` | _(điền)_ | _(điền)_ | _(điền)_ |
| B2 `frames.chain` | _(điền)_ | _(điền)_ | _(điền)_ |
| B3 `frames.R_B_from_C` | _(điền)_ | _(điền)_ | _(điền)_ |
| B4 `timing.camera_time` | _(điền)_ | _(điền)_ | _(điền)_ |

## 6. Đối chiếu dự đoán

Với mỗi dự đoán ở mục 1: đúng hay sai, và vì sao (dẫn số). _(điền)_

## 7. Deskew

RMS tường trước/sau deskew: _(điền)_ / _(điền)_ m (`results/cp5_deskew.json`). Deskew sửa được gì và không sửa được gì: _(điền)_

## 8. Giới hạn

Những điểm khác giữa log mô phỏng này và robot thật, ảnh hưởng tới kết luận: _(điền)_
