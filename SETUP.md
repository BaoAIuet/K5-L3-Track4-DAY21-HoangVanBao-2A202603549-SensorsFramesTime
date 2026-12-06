# Cài đặt Day 21

## Bước 0. Tạo fork Public

1. Đăng nhập GitHub, mở [repo đề Day 21](https://github.com/VinUni-AI20k/K5-L3L4-Track4-Day21-Sensors-Frames-Time) và bấm **Fork**.
2. Chọn tài khoản của bạn ở **Owner** và đặt tên theo [mẫu K5 L3–L4](SUBMISSION.md#tên-repo-và-kênh-nộp).
3. Bấm **Create fork** và kiểm tra fork hiển thị **Public**.
4. Trên fork, chọn **Code → HTTPS**. Thay URL ví dụ dưới đây bằng URL của fork rồi chạy:

```bash
git clone https://github.com/TAI-KHOAN/K5-L3-Track4-DAY21-NguyenVanAn-20241234-SensorsFramesTime.git
cd K5-L3-Track4-DAY21-NguyenVanAn-20241234-SensorsFramesTime
git remote -v
```

Đổi cả tên thư mục trong lệnh `cd` theo tên fork của bạn. `origin` phải trỏ đến fork để push bài đúng repo.

## Yêu cầu

- Python 3.12 (dùng được 3.11–3.13). Laptop có CPU là đủ.
- Khoảng 250 MB đĩa trống. Hãy cài các gói khi còn kết nối mạng.

## Windows PowerShell

Dùng `uv` để cài và chạy CP0. Thay `20241234` bằng MSHV của bạn:

```powershell
uv sync --locked
.\.venv\Scripts\python.exe run.py gen-data --mshv 20241234
.\.venv\Scripts\python.exe run.py preflight
.\.venv\Scripts\python.exe run.py init-report
```

Nếu dùng `pip`, chạy `py -0p` để xem phiên bản đã cài. Thay dòng `uv sync --locked` bằng hai lệnh dưới. Nếu máy dùng Python 3.11 hoặc 3.13, đổi `-3.12` thành `-3.11` hoặc `-3.13` tương ứng.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.lock
```

Trong các checkpoint sau, dùng `.\.venv\Scripts\python.exe` thay cho `python` nếu chưa kích hoạt môi trường.

## macOS và Linux

```bash
uv sync --locked
source .venv/bin/activate
python run.py gen-data --mshv 20241234
python run.py preflight
python run.py init-report
```

Thay `20241234` bằng MSHV của bạn. Nếu dùng `pip`, thay dòng `uv sync --locked` bằng hai lệnh:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.lock
```

## Xác nhận CP0

Lệnh `gen-data --mshv` ghi đúng mã vào `MSHV.txt` và sinh log riêng. Nếu đổi MSHV, chạy lại lệnh với mã đúng.

`preflight` phải báo `ĐẠT` ở mọi dòng. Kết quả lưu trong `results/preflight.json`. Điền đủ sáu dòng **Dự đoán** trong `submission/REPORT.md` rồi chạy `python run.py check CP0`. Xem [xử lý sự cố](docs/TROUBLESHOOTING.md) nếu có dòng chưa đạt.
