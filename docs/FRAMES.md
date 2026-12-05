# Bảng tra quy ước hệ toạ độ

## Tên biến

`T_a_b` (4×4) đưa điểm viết trong hệ b sang hệ a: `p_a = R·p_b + t`, với R là hướng của b nhìn trong a và t là gốc của b viết trong a. Đọc tích từ phải sang trái: `T_W_C = T_W_B @ T_B_C` đưa điểm từ {C} sang {B} trước, rồi sang {W}. Nghịch đảo: `T_b_a = inv_T(T_a_b)`.

## Các hệ

| Hệ | Gốc | x | y | z | Ghi chú |
|---|---|---|---|---|---|
| {W} thế giới | điểm xuất phát của robot trên mặt đất | hướng ban đầu | trái | lên | cọc và tường cố định trong {W} |
| {B} đế robot | trên mặt đất, dưới tâm robot | ra trước | sang trái | lên | REP 103 body |
| {L} LiDAR | tâm LiDAR, cao 0,9 m | ra trước | sang trái | lên | azimuth đo từ x, ngược kim đồng hồ |
| {C} camera | tâm chiếu, x_B = 0,3 m, cao 0,6 m | sang phải | xuống | ra trước | optical, như OpenCV |

## Đổi trục {C} → {B} (slide 29)

x_B = z_C · y_B = −x_C · z_B = −y_C. Ví dụ (1; 0,5; 10) trong {C} = (10; −1; −0,5) trong {B}.

## Extrinsics khai báo trong `calib.json`

| | R | t (m) |
|---|---|---|
| ᴮT_L | I | (0; 0; 0,9) |
| ᴮT_C | bảng đổi trục ở trên | (0,3; 0; 0,6) |

ᶜT_L = (ᴮT_C)⁻¹ · ᴮT_L. Ví dụ slide 36: ᴸp = (6; −1; −0,6) → ᴮp = (6; −1; 0,3) → ᶜp = (1; 0,3; 5,7).

## Quy ước sửa extrinsics của lab

Chỉ phép biến đổi tương đối ᶜT_L quan sát được từ camera và LiDAR. Lab quy ước ᴮT_C đúng và sửa ᴮT_L:

    ᴮT_L_mới = make_T(rot_z(θ) @ R_cũ, t_cũ + (0, d, 0))

θ dương là quay ngược kim đồng hồ nhìn từ trên; d dương là dời sang trái.

## Thời gian

- Camera: `t_meas` là giữa thời gian phơi sáng; `t_recv` là lúc driver nhận, trễ hơn 30 ms.
- LiDAR: mỗi vòng quét 100 ms, bắt đầu từ phía sau (azimuth −180°), quay ngược kim đồng hồ; phía trước được quét ở khoảng 50 ms. Điểm i đo lúc `scan_stamp − τ + t_rel[i]`.
- Odometry: pose của {B} trong {W} ở 100 Hz, coi là đúng (nhiễu 2 mm, 0,03°).
