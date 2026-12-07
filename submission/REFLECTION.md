# Tự đánh giá (Reflection)

## Dùng AI

| Công cụ | Dùng cho việc gì | Chỗ AI gợi ý sai và cách bạn phát hiện |
|---|---|---|
| Trợ lý lập trình AI trong VS Code | Gợi ý mã cho các TODO (vector hoá numpy, quét lưới, nội suy pose), đọc thông báo lỗi của test để khoanh vùng 4 lỗi cài sẵn, góp ý câu chữ báo cáo | Chưa phát hiện gợi ý sai trong mã cuối cùng; mình không tin ngay mà kiểm bằng test từng CP, `evaluate.py` và đối chiếu mọi con số trong báo cáo với `results/*.json`. Chỗ cần soát kỹ nhất là chiều nhân ma trận với mảng (N, 3): `(p_W − t0) @ R0` tương đương áp R0ᵀ lên từng điểm (đi từ {W} về {B}) |

Kết quả tự kiểm chứng: dấu của (θ, d). Mình kiểm bằng tay rằng `classify_offset` trên S0 cho θ = 0,769°, d = 6,3 cm, và `refine_extrinsics` tìm ra θ = 0,771°, d = 5,63 cm, gần nhau và cùng dấu; sau khi sửa ᴮT_L thì RMS giảm từ 14,62 px xuống 0,069 px. Nếu dấu sai thì RMS sẽ tăng chứ không giảm. Ngoài ra, khi đặt lại từng lỗi B1–B4 vào mã, test tương ứng báo đúng thông báo lỗi ghi trong báo cáo.

## Việc tốn nhiều thời gian nhất

CP5: viết chuỗi {L} → {B} → {W} (pose lúc t_point) → {B} (pose lúc t_cam) → {C} cho N điểm cùng lúc mà không nhầm chiều xoay (rot_z(yaw) khi đi B → W, rot_z(yaw)ᵀ khi đi W → B), và hiểu vì sao τ đo bằng calib ban đầu lệch 14 ms so với calib đã sửa (lỗi yaw cố định trông giống lỗi thời gian khi robot quay).

## Một điều bạn sẽ kiểm tra ngay khi làm với robot thật

Kiểm tra timestamp của driver LiDAR và camera: timestamp là lúc đo hay lúc nhận, đồng hồ các cảm biến có đồng bộ (PTP/GPS) không. Cách kiểm nhanh: cho robot quay tại chỗ trước một vật thẳng đứng và quét τ như CP5. Đồng thời ghi một đoạn đứng yên để kiểm extrinsics bằng phép thử Δu = a + b/Z trước khi đo τ.
