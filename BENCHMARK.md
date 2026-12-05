# Benchmark: chỉ số, ngưỡng, số đo tham chiếu

## Chỉ số

| Chỉ số | Định nghĩa | Ngưỡng |
|---|---|---|
| Δθ | θ ước lượng − θ thật (độ). θ là góc yaw cần xoay thêm cho ᴮT_L ban đầu | ≤ 0,1° |
| Δd | d ước lượng − d thật (m). d là độ dịch theo trục y của {B} | ≤ 1 cm |
| Δτ | τ ước lượng − τ thật. τ = scan_stamp − thời điểm bắt đầu thật của vòng quét | ≤ 10 ms |
| RMS tường | Sau deskew, với mỗi vòng quét ở S3, tính RMS khoảng cách từ điểm tường tới đường thẳng khớp nhất; lấy trung vị trên các vòng quét | ≤ 3 cm |

## Lý do chọn ngưỡng

- 0,1°: ứng với 1,4 px ở mọi khoảng cách (f = 800 px), gấp khoảng 3 lần nhiễu camera (0,5 px).
- 1 cm: ở khoảng cách 6 m ứng với 1,3 px.
- 10 ms: khi robot quay 90°/s, lệch 10 ms ứng với khoảng 12,6 px gần tâm ảnh, thấy rõ trên đường cost. Ngưỡng này nhỏ hơn mức lệch 30 ms do lỗi B4 và mức lệch 11–22 ms khi quên sửa extrinsics, nên bắt được cả hai lỗi.
- 3 cm: nhiễu khoảng cách của LiDAR mô phỏng là 2 cm, còn tường chưa deskew bị cong khoảng 14 cm.

## Số đo tham chiếu (lời giải tham chiếu, 50 seed ngẫu nhiên)

Lời giải tham chiếu của giảng viên chạy trên 50 log sinh với seed ngẫu nhiên, ngày 2026-12-05, numpy 2.4.6. Đo trên macOS arm64 (Python 3.12.15) và Linux x86_64 (Python 3.12.16): hai máy cho cùng số tới 1e-14.

| Sai số tuyệt đối | p50 | p95 | p99 | max |
|---|---|---|---|---|
| Δθ (°) | 0,0023 | 0,0061 | 0,0072 | 0,0078 |
| Δd (cm) | 0,05 | 0,12 | 0,13 | 0,13 |
| Δτ, calib đúng (ms) | 0,11 | 0,28 | 0,31 | 0,32 |
| Δτ, calib do CP4 sửa (ms) | 0,11 | 0,30 | 0,33 | 0,35 |
| Δτ, calib ban đầu chưa sửa (ms) | 10,9 | 17,6 | 20,0 | 21,8 |
| RMS tường sau deskew (cm) | 1,66 | 1,68 | 1,68 | 1,68 |
| RMS tường trước deskew (cm) | 14,0 | 14,2 | 14,2 | 14,2 |

Phân vị 99 của lời giải tham chiếu đều dưới một nửa ngưỡng, nên giữ nguyên các ngưỡng. Riêng d: chỉ dùng `classify_offset` (không quét lưới) thì sai số thường đã dưới 1 cm, nên R5 không phân biệt được hai cách làm này. Với θ thì vẫn phải dùng mô hình đúng mới đạt.

## Thời gian chạy (laptop tham chiếu)

| Lệnh | Thời gian |
|---|---|
| `python run.py gen-data` | khoảng 2,5 s |
| `python run.py all` | khoảng 1,5 s |
| `python run.py test` (lời giải đầy đủ) | khoảng 1 s |
| `python evaluate.py` | khoảng 3 s |

Laptop yếu mô phỏng (container Linux 2 CPU, 2 GB RAM, không mạng):

| Lệnh | Thời gian |
|---|---|
| `python run.py gen-data` | 3,5 s |
| `python run.py all` | 2,2 s |
| `python run.py test` (lời giải đầy đủ) | 2,4 s |
| `python evaluate.py` | 1,9 s |

Đĩa: venv khoảng 200 MB, log khoảng 4 MB.
