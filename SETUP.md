# Cài đặt (làm trước buổi học)

## Yêu cầu

- Python 3.12 (dùng được 3.11–3.13). Laptop chỉ có CPU là đủ; không cần GPU, Docker hay ROS.
- Khoảng 250 MB đĩa trống: môi trường `.venv` chiếm 90–200 MB tuỳ hệ điều hành, log của bạn khoảng 5 MB.
- Cài xong thì không cần mạng nữa.

## Cài môi trường

Nếu máy có `uv` (khuyến nghị):

```bash
make setup            # tương đương uv sync --locked (Windows không có make: gõ thẳng uv sync --locked)
```

Nếu không có `uv`, dùng `venv` và `pip` có sẵn của Python:

```bash
python -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.lock
```

Trên Windows, thay `.venv/bin/python` bằng `.venv\Scripts\python`.

## Sinh log và kiểm tra

Trước khi chạy, kích hoạt môi trường: `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`). Nếu không muốn kích hoạt, thay `python` trong các lệnh dưới bằng `uv run python` hoặc `.venv/bin/python` (Windows: `.venv\Scripts\python`).

```bash
echo <MSHV> > MSHV.txt
python run.py gen-data
python run.py preflight
```

`preflight` kiểm tra phiên bản Python và các gói, tệp `MSHV.txt`, hash của `data/my_log/` và quyền ghi vào `results/`, rồi lưu kết quả vào `results/preflight.json`. Mọi dòng phải báo `ĐẠT`. Dòng nào báo `CHƯA ĐẠT` thì làm theo gợi ý in ngay bên cạnh, hoặc xem [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

Trên Windows, tạo `MSHV.txt` bằng Notepad hoặc VS Code thay cho lệnh `echo` (PowerShell ghi tệp sai bảng mã). Trong tệp chỉ ghi MSHV, không có dấu cách.
