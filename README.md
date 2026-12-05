# Lab Day 21 · Vì sao điểm LiDAR không nằm trên người?

AI20K GĐ2 · Track 4 · Buổi 06: Cảm biến, hệ toạ độ và thời gian. Bài **cá nhân**.

Robot giao hàng có camera trước và LiDAR. Khi chiếu điểm LiDAR lên ảnh, tổ vận hành thấy hai lỗi:

1. Robot đứng yên mà chùm điểm của cọc vẫn lệch khỏi cọc trong ảnh khoảng một chục pixel.
2. Khi robot chạy, chùm điểm lệch thêm theo hướng chạy; chạy nhanh lệch nhiều, chạy chậm lệch ít.

Lab này viết lại các mảnh của chuỗi cảm biến → pixel → hệ toạ độ → thời gian, rồi dùng chính mã đó để tìm ra nguyên nhân bằng số trên log riêng của mỗi học viên. Log sinh từ MSHV (mã số học viên), nên mỗi người có góc lệch, độ dời và độ lệch thời gian khác nhau.

## Thời lượng và điểm

- 240 phút trên lớp: 10 phút warm-up với demo của buổi giảng, 210 phút core (CP0–CP6), 20 phút đệm.
- 100 điểm: 70 điểm máy chấm (D) và 30 điểm giảng viên chấm (J), cộng tối đa +10 điểm stretch. Chi tiết ở [RUBRIC.md](RUBRIC.md).
- Điểm máy chấm chính thức lấy từ lượt chạy lại hàm của học viên trên **log ẩn**, không lấy từ số trong báo cáo.

## Mục tiêu học tập

| # | Sau lab làm được | Đo bằng |
|---|---|---|
| LO1 | Tính nhịp, khe rơi mẫu, tuổi số đo từ timestamp; giải thích vì sao IMU trôi theo t² | CP1 |
| LO2 | Chiếu điểm 3D lên pixel bằng K, back-project pixel thành tia, suy Z từ đất phẳng | CP2 |
| LO3 | Ghép, nghịch đảo T 4×4 ở dạng đóng; đổi trục optical ↔ body; nối {L} → {B} → {C} | CP3 |
| LO4 | Tìm lỗi quy ước bằng test (4 lỗi cài sẵn B1–B4) | CP2, CP3, CP5 |
| LO5 | Phân biệt lệch xoay với lệch dời theo khoảng cách; ước lượng lại extrinsics | CP4 |
| LO6 | Nội suy pose theo timestamp; ước lượng độ lệch thời gian; biết khi nào nó quan sát được | CP5 |
| LO7 | Lập bảng chẩn đoán có số đo và nêu chỗ sửa | CP6 |

## Đọc theo thứ tự

1. [RULES.md](RULES.md): được sửa tệp nào, mức dùng AI, điều kiện trượt.
2. [SETUP.md](SETUP.md): cài đặt trước buổi học.
3. [CHECKPOINTS.md](CHECKPOINTS.md): việc cần làm và lệnh tự kiểm tra từng CP.
4. [GUIDE.md](GUIDE.md): giải thích và gợi ý khi kẹt (cũng in được bằng `python run.py hint CPn`).
5. [docs/FRAMES.md](docs/FRAMES.md): bảng tra quy ước hệ toạ độ, tên biến `T_a_b`.
6. [RUBRIC.md](RUBRIC.md), [SUBMISSION.md](SUBMISSION.md).

## Chuẩn bị trước buổi học

- Cài Python 3.12 và `uv` (hoặc `pip`), clone repo, chạy `make setup` (khoảng 200 MB, xem [SETUP.md](SETUP.md)).
- Ghi MSHV vào `MSHV.txt`, chạy `python run.py gen-data` và `python run.py preflight`: mọi dòng phải `ĐẠT`.
- Xem lại slide 16–19 (pinhole, K), 31–36 (T 4×4) và 43–49 (độ trễ, nội suy) của deck buổi 06.

## Bắt đầu nhanh

```bash
make setup
echo 20241234 > MSHV.txt          # thay bằng MSHV của mình
python run.py gen-data
python run.py preflight
python run.py init-report         # tạo submission/REPORT.md, điền mục Dự đoán trước khi code
python run.py check CP1
```

Trên Windows, dùng `python run.py …` thay cho `make`; tạo `MSHV.txt` bằng trình soạn thảo.

## Các bước

| CP | Phút | Việc | Tệp sửa |
|---|---|---|---|
| CP0 | 10 | Môi trường, sinh log, ghi 6 dự đoán | `MSHV.txt`, `submission/REPORT.md` |
| CP1 | 25 | Nhịp, tuổi số đo, trôi IMU, mất GNSS | `starter/sensors.py` |
| CP2 | 30 | Pinhole, tia, đất phẳng, sai số tái chiếu; lỗi B1 | `starter/camera.py` |
| CP3 | 30 | T 4×4, nghịch đảo, chuỗi {L} → {C}; lỗi B2, B3 | `starter/frames.py` |
| CP4 | 40 | Lệch khi đứng yên: tách xoay và dời, sửa ᴮT_L | `starter/extrinsics.py` |
| CP5 | 50 | Thời gian: nội suy, tìm τ, deskew; lỗi B4 | `starter/timing.py` |
| CP6 | 25 | Bảng chẩn đoán, báo cáo | `submission/` |

Sau CP4 và CP5, chạy `python run.py all` để ghi `results/` từ log riêng. Kết quả và hình trong `results/` là bằng chứng cho báo cáo.

## Sản phẩm cần nộp

- `starter/*.py` đã hoàn thành (21 TODO, 4 lỗi đã sửa).
- `results/`: các tệp do `python run.py all` sinh ra từ log của chính MSHV, gồm 6 JSON, `calib_corrected.json` và 4 hình.
- `submission/REPORT.md`, `submission/REFLECTION.md`.
- `MSHV.txt`.

## Cấu trúc repo

```text
run.py evaluate.py Makefile MSHV.txt      CLI, chấm công khai, MSHV
starter/      mã học viên sửa: sensors, camera, frames, extrinsics, timing
lib/          mã cho sẵn (frozen): đọc log, fit tâm cọc, vẽ hình
data/         generate.py (frozen); my_log/ sinh ra, không commit
tests/        pytest theo CP; fixtures/P1, P2 là log công khai có đáp án
results/      bằng chứng máy đọc (commit)
submission/   báo cáo (commit)
docs/         ARCHITECTURE, CONTRACTS, FRAMES, TROUBLESHOOTING, STRETCH
stretch/      bài thêm (tuỳ chọn)
```

## Quy định

Bài cá nhân. Chỉ sửa các tệp trong `starter/`, `submission/`, `stretch/` và `MSHV.txt`; mọi tệp khác có trong `FROZEN.sha256`. Dùng AI được, nhưng phải khai báo trong `submission/REFLECTION.md` và giải thích được mọi dòng mã đã nộp khi vấn đáp. Chi tiết ở [RULES.md](RULES.md).

## Nộp bài

Repo private `ai20k-gd2-t4d21-<mshv>` (tạo bằng cách đổi remote, không fork; các bước ở [SUBMISSION.md](SUBMISSION.md)), mời giảng viên, nộp link và commit SHA 40 ký tự trên LMS. Trước khi nộp chạy `python run.py submit-check`. Chi tiết ở [SUBMISSION.md](SUBMISSION.md).

## Xử lý sự cố

Xem [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md). Lỗi thường gặp: chưa sinh log (`python run.py gen-data`), sai phiên bản numpy (`make setup`), sửa nhầm tệp frozen (`git checkout -- <tệp>`).

## Liên kết với các ngày khác

- **Nhận từ trước:** Day 18 (buổi 03) cho box người bằng pixel; Day 20 (buổi 05) cho mô hình chạy trên robot giao hàng và độ trễ suy luận. Lab này không chạy detector: phát hiện camera có sẵn trong log.
- **Bàn giao cho sau:** Day 22 (buổi 07, 3D perception) dùng lại K, T và phép chiếu LiDAR → ảnh. Buổi 09 (ước lượng trạng thái) dùng lại phần trôi IMU và mất GNSS của CP1. `results/calib_corrected.json` theo schema trong [docs/CONTRACTS.md](docs/CONTRACTS.md).

## Giới hạn

Dữ liệu là mô phỏng: cọc phản quang đứng yên thay cho người đi bộ (để mọi lệch đến từ cảm biến), LiDAR đã được phân đoạn sẵn (mỗi điểm có nhãn cọc hoặc tường), odometry coi là pose tham chiếu. Phần stretch S1 dùng dữ liệu thật nuScenes-mini.
