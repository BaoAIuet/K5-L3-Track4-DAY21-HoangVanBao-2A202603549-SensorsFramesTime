# Dữ liệu

- `generate.py` (frozen): sinh log mô phỏng từ MSHV. Gọi qua `python run.py gen-data`.
- `my_log/`: log riêng của bạn, do `gen-data` sinh ra, không commit. Định dạng các tệp ở `docs/CONTRACTS.md`.
- Log công khai có đáp án nằm ở `tests/fixtures/P1`, `tests/fixtures/P2`; tham số ở `tests/fixtures/params_public.json`. P1 dùng đúng các con số ví dụ trong slide: θ = 1°, d = 5 cm, τ = 100 ms.

Toàn bộ dữ liệu là mô phỏng do lab tự sinh, không chứa dữ liệu thật hay dữ liệu cá nhân. Giấy phép: `data/LICENSE`.
