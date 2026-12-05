# Bảng tra quy ước hệ toạ độ

## Tên biến

`T_a_b` (4×4) đổi toạ độ của một điểm từ hệ b sang hệ a: `p_a = R·p_b + t`. Trong đó R là hướng các trục của hệ b, biểu diễn trong hệ a; t là gốc của hệ b, biểu diễn trong hệ a.

Trong một tích, phép biến đổi bên phải áp dụng trước: `T_W_C = T_W_B @ T_B_C` đưa điểm từ {C} sang {B}, rồi từ {B} sang {W}. Nghịch đảo: `T_b_a = inv_T(T_a_b)`.

## Các hệ

| Hệ | Gốc | x | y | z | Ghi chú |
|---|---|---|---|---|---|
| {W} thế giới | điểm xuất phát của robot trên mặt đất | hướng ban đầu | trái | lên | cọc và tường cố định trong {W} |
| {B} đế robot | trên mặt đất, dưới tâm robot | ra trước | sang trái | lên | REP 103 body |
| {L} LiDAR | tâm LiDAR, cao 0,9 m | ra trước | sang trái | lên | azimuth đo từ x, ngược kim đồng hồ |
| {C} camera | tâm quang học, tại x_B = 0,3 m, cao 0,6 m | sang phải | xuống | ra trước | optical, như OpenCV |

## Đổi trục {C} → {B} (slide 29)

x_B = z_C, y_B = −x_C, z_B = −y_C.

Ví dụ: điểm (1; 0,5; 10) trong {C} là điểm (10; −1; −0,5) trong {B}.

## Extrinsics ban đầu trong `calib.json`

| | R | t (m) |
|---|---|---|
| ᴮT_L | I | (0; 0; 0,9) |
| ᴮT_C | bảng đổi trục ở trên | (0,3; 0; 0,6) |

ᶜT_L = (ᴮT_C)⁻¹ · ᴮT_L. Ví dụ ở slide 36: ᴸp = (6; −1; −0,6) → ᴮp = (6; −1; 0,3) → ᶜp = (1; 0,3; 5,7).

## Quy ước sửa extrinsics của lab

Từ dữ liệu camera và LiDAR, ta chỉ đo được phép biến đổi giữa hai cảm biến (ᶜT_L), không tách được sai số nằm ở ᴮT_L hay ᴮT_C. Vì vậy lab quy ước coi ᴮT_C là đúng và chỉ sửa ᴮT_L:

    ᴮT_L_mới = make_T(rot_z(θ) @ R_cũ, t_cũ + (0, d, 0))

θ > 0: quay ngược chiều kim đồng hồ khi nhìn từ trên xuống. d > 0: dịch theo chiều +y của {B}, tức sang trái robot.

## Thời gian

- Camera: `t_meas` là thời điểm giữa lúc phơi sáng; `t_recv` là lúc driver nhận được ảnh, trễ hơn `t_meas` 30 ms.
- LiDAR: mỗi vòng quét kéo dài 100 ms, bắt đầu từ phía sau robot (azimuth −180°) và quay ngược chiều kim đồng hồ, nên phía trước được quét ở khoảng giữa vòng (50 ms). Điểm thứ i được đo lúc `scan_stamp − τ + t_rel[i]`.
- Odometry: pose của {B} trong {W}, 100 Hz, được coi là đúng (nhiễu 2 mm và 0,03°).
