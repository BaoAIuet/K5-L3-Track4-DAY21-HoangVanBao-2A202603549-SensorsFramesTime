# Lab Day 21: Vì sao điểm LiDAR không nằm trên người?

AI20K K5, L3–L4, Giai đoạn 2, Track 4, buổi 06: Cảm biến, hệ toạ độ và thời gian. Đây là bài **cá nhân**.

Một robot giao hàng có một camera phía trước và một LiDAR. Khi chiếu điểm LiDAR lên ảnh camera, đội vận hành thấy hai hiện tượng:

1. Robot đứng yên, nhưng cụm điểm LiDAR của một cọc vẫn lệch khỏi cọc trong ảnh khoảng mười pixel.
2. Khi robot chạy, cụm điểm lệch thêm theo hướng chạy. Chạy càng nhanh thì lệch càng nhiều.

Trong lab này, bạn tự viết từng bước của chuỗi xử lý: dữ liệu cảm biến → toạ độ pixel → đổi hệ toạ độ → đồng bộ thời gian. Sau đó bạn dùng chính mã đó để đo xem mỗi hiện tượng do đâu và lệch bao nhiêu. Log được sinh riêng theo MSHV (mã số học viên), nên mỗi người có góc lệch, độ dịch và độ trễ khác nhau.

## Thời lượng và điểm

- 240 phút trên lớp: 10 phút khởi động với demo của buổi giảng, 210 phút làm phần chính (các checkpoint CP0–CP6), 20 phút dự phòng.
- Điểm phần chính gồm 70 điểm máy chấm (D) và 30 điểm giảng viên chấm (J). Phần stretch cộng tối đa 10 điểm. Điểm cuối sau khi cộng bonus tối đa là 100. Chi tiết ở [RUBRIC.md](RUBRIC.md).
- Điểm D chính thức được tính bằng cách chạy lại mã của bạn trên **bộ test ẩn và log ẩn**. Bạn có thể chạy `python evaluate.py` để xem điểm chấm thử trên dữ liệu công khai.

## Ký hiệu dùng trong lab

| Ký hiệu | Nghĩa |
|---|---|
| CP0–CP6 | Các checkpoint (bước) của lab, làm theo thứ tự |
| {W}, {B}, {L}, {C} | Hệ toạ độ thế giới, đế robot (body), LiDAR, camera. Bảng tra ở [docs/FRAMES.md](docs/FRAMES.md) |
| `T_a_b`, ᴮT_L | Ma trận 4×4 đổi toạ độ một điểm từ hệ b sang hệ a. Ví dụ ᴮT_L (trong code là `T_B_L`) đưa điểm từ {L} sang {B} |
| θ, d | Hai sai số lắp đặt LiDAR cần tìm: θ là góc lệch xoay quanh trục đứng, d là độ lệch ngang (theo trục y của {B}) |
| τ | Độ lệch giữa timestamp của LiDAR và thời điểm đo thật |
| S0–S3 | Bốn đoạn của log: S0 đứng yên, S1 chạy thẳng 1,5 m/s, S2 chạy thẳng 0,75 m/s, S3 quay tại chỗ 90°/s |
| B1–B4 | Bốn lỗi được cài sẵn trong các hàm cho sẵn; bạn tìm bằng test rồi sửa |
| R1–R7, J1–J5 | Các dòng tiêu chí chấm trong [RUBRIC.md](RUBRIC.md) |

## Mục tiêu học tập

| # | Sau lab, bạn làm được | Kiểm ở |
|---|---|---|
| LO1 | Tính tần số lấy mẫu, khoảng mất mẫu và độ cũ của mẫu từ timestamp; giải thích vì sao sai số vị trí khi tích phân IMU tăng theo t² | CP1 |
| LO2 | Chiếu điểm 3D lên pixel bằng ma trận K; đổi ngược pixel thành tia nhìn; suy độ sâu Z khi biết mặt đất phẳng | CP2 |
| LO3 | Ghép và nghịch đảo ma trận T 4×4 bằng công thức (không dùng `np.linalg.inv`); đổi trục optical ↔ body; nối chuỗi {L} → {B} → {C} | CP3 |
| LO4 | Dùng test để tìm lỗi quy ước (4 lỗi cài sẵn B1–B4) | CP2, CP3, CP5 |
| LO5 | Phân biệt lệch xoay với lệch tịnh tiến dựa vào khoảng cách tới vật; ước lượng lại extrinsics (vị trí và hướng lắp cảm biến) | CP4 |
| LO6 | Nội suy pose theo timestamp; ước lượng τ; biết loại chuyển động nào thì đo được τ | CP5 |
| LO7 | Lập bảng chẩn đoán có số đo và chỉ ra cần sửa ở đâu | CP6 |

## Đọc theo thứ tự

1. [RULES.md](RULES.md): được sửa tệp nào, dùng AI đến đâu, trường hợp nào bị trượt.
2. [SETUP.md](SETUP.md): tạo fork và cài môi trường.
3. [CHECKPOINTS.md](CHECKPOINTS.md): việc cần làm và lệnh tự kiểm tra của từng CP.
4. [GUIDE.md](GUIDE.md): giải thích và gợi ý khi bị kẹt (in từng mục bằng `python run.py hint CPn`).
5. [docs/FRAMES.md](docs/FRAMES.md): bảng tra hệ toạ độ và cách đặt tên `T_a_b`.
6. [RUBRIC.md](RUBRIC.md) và [SUBMISSION.md](SUBMISSION.md).

## Chuẩn bị trước buổi học

- Cài Python 3.12 (hỗ trợ 3.11–3.13) và chuẩn bị `uv` hoặc `pip` theo [SETUP.md](SETUP.md). Cần khoảng 250 MB đĩa.
- Xem lại slide buổi 06: slide 16–19 (camera pinhole, ma trận K), 31–36 (ma trận T 4×4) và 43–49 (độ trễ, nội suy).

## Bắt đầu nhanh

Khi bắt đầu lab, tạo fork Public, đặt tên và clone theo [Bước 0](SETUP.md#bước-0-tạo-fork-public).
Trên macOS hoặc Linux, chạy từ thư mục vừa clone:

```bash
make setup
source .venv/bin/activate
python run.py gen-data --mshv 20241234   # thay bằng MSHV của bạn
python run.py preflight
python run.py init-report
```

Trên Windows, dùng [các lệnh PowerShell trong SETUP.md](SETUP.md#windows-powershell).
Điền 6 dòng **Dự đoán** trong `submission/REPORT.md` và chạy `python run.py check CP0` trước khi sang CP1.

## Các bước

| CP | Phút | Nội dung | Tệp bạn sửa |
|---|---|---|---|
| CP0 | 10 | Cài môi trường, sinh log, ghi 6 dự đoán | `MSHV.txt`, `submission/REPORT.md` |
| CP1 | 25 | Tần số lấy mẫu, độ cũ của mẫu, trôi IMU, mất GNSS | `starter/sensors.py` |
| CP2 | 30 | Camera pinhole, tia nhìn, mặt đất phẳng, sai số tái chiếu; lỗi B1 | `starter/camera.py` |
| CP3 | 30 | Ma trận T 4×4, nghịch đảo, chuỗi {L} → {C}; lỗi B2, B3 | `starter/frames.py` |
| CP4 | 40 | Lệch khi đứng yên: tách lệch xoay và lệch tịnh tiến, sửa ᴮT_L | `starter/extrinsics.py` |
| CP5 | 50 | Thời gian: nội suy pose, tìm τ, deskew (bù méo do robot chuyển động trong một vòng quét); lỗi B4 | `starter/timing.py` |
| CP6 | 25 | Bảng chẩn đoán, báo cáo | `submission/` |

Sau CP1, CP4 và CP5, chạy `python run.py all` để tính kết quả trên log của bạn. Các tệp JSON và hình trong `results/` là bằng chứng cho báo cáo.

## Sản phẩm cần nộp

- `starter/*.py`: làm xong 21 TODO và sửa 4 lỗi cài sẵn.
- `results/`: các tệp do `python run.py all` sinh ra từ log của chính MSHV của bạn, gồm 8 tệp JSON (6 tệp `cp*.json`, `calib_corrected.json`, `run_status.json`) và 4 hình.
- `submission/REPORT.md` và `submission/REFLECTION.md`.
- `MSHV.txt`.

## Cấu trúc repo

```text
run.py evaluate.py Makefile MSHV.txt      lệnh chạy lab, chấm thử, MSHV
starter/      mã bạn viết: sensors, camera, frames, extrinsics, timing
lib/          mã cho sẵn, không được sửa: đọc log, tìm tâm cọc, vẽ hình
data/         generate.py (không được sửa); my_log/ là log của bạn, không commit
tests/        pytest theo từng CP; fixtures/P1, P2 là log công khai có đáp án
results/      kết quả JSON và hình làm bằng chứng (có commit)
submission/   báo cáo (có commit)
docs/         ARCHITECTURE, CONTRACTS, FRAMES, TROUBLESHOOTING, STRETCH
stretch/      bài làm thêm, không bắt buộc
```

## Quy định

Bài cá nhân. Bạn chỉ sửa các tệp trong `starter/`, `submission/`, `stretch/` và `MSHV.txt`. Các tệp còn lại bị khoá: hash của chúng nằm trong `FROZEN.sha256`. Được dùng AI, nhưng phải khai báo trong `submission/REFLECTION.md` và giải thích được mọi dòng mã đã nộp khi vấn đáp. Chi tiết ở [RULES.md](RULES.md).

## Nộp bài

Push vào fork Public của bạn rồi nộp URL trang chính của fork và SHA đầy đủ của commit trên LMS. Xem [mẫu tên fork và các bước nộp](SUBMISSION.md).

## Xử lý sự cố

Xem [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md). Lỗi hay gặp: chưa sinh log (chạy `python run.py gen-data`), sai phiên bản numpy (cài lại theo [SETUP.md](SETUP.md)), lỡ sửa tệp bị khoá (chạy `git checkout -- <tệp>`).

## Liên kết với các ngày khác

- **Dùng lại từ các buổi trước:** Day 18 (buổi 03) cho khung bao (bounding box) người theo pixel; Day 20 (buổi 05) cung cấp mô hình chạy trên robot giao hàng và phần độ trễ suy luận. Lab này không chạy detector: kết quả phát hiện cọc trên ảnh đã có sẵn trong log.
- **Dùng tiếp ở các buổi sau:** Day 22 (buổi 07, 3D perception) dùng lại K, T và phép chiếu LiDAR lên ảnh. Buổi 09 (ước lượng trạng thái) dùng lại phần trôi IMU và mất GNSS của CP1. Tệp `results/calib_corrected.json` theo định dạng mô tả trong [docs/CONTRACTS.md](docs/CONTRACTS.md).

## Giới hạn

Dữ liệu là mô phỏng. Các cọc phản quang đứng yên thay cho người đi bộ, để mọi sai lệch chỉ đến từ cảm biến. Điểm LiDAR đã được phân đoạn sẵn: mỗi điểm có nhãn thuộc cọc nào hoặc thuộc tường. Odometry được coi là pose chuẩn. Phần stretch ST1 dùng dữ liệu thật nuScenes-mini.

## Góp ý bài lab (30 giây)

- **L3** mở form, chọn **Track 4** và **L3 · Day21**. [Form góp ý K5](https://docs.google.com/forms/d/e/1FAIpQLSd8Mh7YkGEn-hnaePgbli4KqJ8-rkzCrFOIjr3YyCcrDs1UHA/viewform)
- **L4** gửi góp ý qua kênh lớp và ghi **L4 · Day21 · Track 4 · Sensors, Frames & Time**.
