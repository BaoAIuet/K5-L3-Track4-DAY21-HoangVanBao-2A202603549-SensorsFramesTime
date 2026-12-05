# Cài đặt (làm trước buổi học)

## Yêu cầu

- Python 3.12 (chấp nhận 3.11–3.13). Laptop CPU là đủ; không cần GPU, Docker hay ROS.
- Khoảng 250 MB đĩa: venv 90–200 MB tuỳ hệ điều hành, log riêng khoảng 5 MB.
- Không cần mạng sau khi cài.

## Cài

Có `uv` (khuyến nghị):

```bash
make setup            # = uv sync --locked
```

Không có `uv`:

```bash
python -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.lock      # Windows: .venv\Scripts\python
```

## Sinh log và kiểm tra

```bash
echo <MSHV> > MSHV.txt
python run.py gen-data
python run.py preflight
```

`preflight` kiểm phiên bản Python và gói, `MSHV.txt`, hash của `data/my_log/`, quyền ghi `results/`, rồi ghi `results/preflight.json`. Mọi dòng phải `ĐẠT`.

Nếu dùng `uv` mà không kích hoạt venv, thay `python` bằng `uv run python` hoặc `.venv/bin/python`.
