# Xử lý sự cố

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `Không thấy log ở data/my_log` | chưa sinh log | `python run.py gen-data` |
| `MSHV trống hoặc không hợp lệ` | `MSHV.txt` rỗng hoặc có dấu cách | ghi đúng mã số, 4–20 ký tự chữ/số |
| `preflight`: numpy khác bản ghim | cài ngoài venv | `make setup`, rồi dùng `.venv/bin/python` hoặc `uv run python` |
| `ModuleNotFoundError: starter` | chạy lệnh ngoài thư mục gốc repo | `cd` vào thư mục chứa `run.py` |
| test CP2 `backproject` fail dù công thức đúng | lỗi B1 trong `normalize` | xem `python run.py hint CP2` |
| ví dụ slide 36 sai dù `inv_T` đúng | lỗi B2 trong `chain` hoặc B3 | xem `python run.py hint CP3` |
| τ lệch khoảng 30 ms | lỗi B4 | ghép camera theo `t_meas` |
| τ lệch 10–20 ms trên log riêng | CP4 chưa xong, `run.py all` dùng calib khai báo | xong CP4 rồi chạy lại `run.py all` |
| `ExtrapolationError` trong CP5 | truy vấn pose ngoài khoảng odom | đó là hành vi đúng; kiểm thời điểm truy vấn |
| `submit-check`: tệp frozen bị sửa | sửa nhầm tệp trong `lib/`, `tests/`… | `git checkout -- <tệp>` |
| `submit-check`: results từ MSHV khác | đổi MSHV sau khi chạy | `python run.py gen-data && python run.py all` |
| Windows: `make` không có | | dùng `python run.py <lệnh>` |
