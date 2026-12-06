# Môi trường

| Mục | Giá trị |
|---|---|
| Python | 3.12 (`.python-version`); `requires-python = ">=3.11,<3.14"` |
| numpy | 2.4.6 |
| matplotlib | 3.11.2 (backend Agg, không mở cửa sổ) |
| pytest | 8.4.2 |
| Phiên bản gói lấy từ | `pyproject.toml` + `uv.lock`; `requirements.lock` sinh bằng `uv export --hashes` |
| Dịch vụ, cổng, Docker | không có |
| LLM, key | không dùng |
| Biến môi trường | không cần |

Phiên bản đã cài và chạy ngày 2026-12-05 trên macOS arm64 (Python 3.12.15) và Linux x86_64 (Python 3.12.16 và 3.11.18, cài bằng cả `uv` và `pip --require-hashes`). QA Windows đã kiểm `uv sync --locked` với Python 3.12 và `pip --require-hashes` với Python 3.11. Thời gian chạy xem `BENCHMARK.md`.
