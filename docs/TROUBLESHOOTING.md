# Xử lý sự cố

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `Không thấy log ở data/my_log` | Chưa sinh log | Chạy `python run.py gen-data` |
| `MSHV trống hoặc không hợp lệ` | `MSHV.txt` rỗng hoặc có dấu cách | Ghi đúng mã số, 4–20 ký tự chữ hoặc số |
| `preflight` báo numpy khác phiên bản yêu cầu | Đang chạy bằng Python ngoài `.venv` | Cài lại theo [SETUP.md](../SETUP.md), rồi dùng Python của `.venv` |
| `ModuleNotFoundError: starter` | Chạy lệnh ở ngoài thư mục gốc của repo | `cd` vào thư mục chứa `run.py` |
| Test `backproject` của CP2 không qua dù công thức đúng | Lỗi B1 trong `normalize` | Xem `python run.py hint CP2` |
| Ví dụ ở slide 36 cho kết quả sai dù `inv_T` đúng | Lỗi B2 trong `chain`, hoặc lỗi B3 | Xem `python run.py hint CP3` |
| τ lệch khoảng 30 ms | Lỗi B4 | Ghép dữ liệu camera theo `t_meas` |
| τ thay đổi khi thay calib | Sai số lắp cảm biến có thể ảnh hưởng phép đo thời gian | Chạy xong CP4 và CP5. So `tau_initial_calib_ms` với `tau_ms` trên log của bạn |
| `ExtrapolationError` trong test CP5 | Test cố ý hỏi pose ngoài khoảng thời gian của odom | Đây là hành vi đúng, hàm phải báo lỗi |
| `ExtrapolationError` khi chạy `run.py all` | Mã của bạn hỏi pose ở thời điểm không có dữ liệu odom | Kiểm tra lại công thức tính thời điểm truy vấn |
| `submit-check` báo tệp bị khoá đã bị sửa | Lỡ sửa tệp trong `lib/`, `tests/`… | `git checkout -- <tệp>` |
| `submit-check` báo `results/` từ MSHV khác | Đổi MSHV sau khi đã chạy | `python run.py gen-data`, rồi `python run.py all` |
| Windows không có lệnh `make` | | Dùng các lệnh [PowerShell](../SETUP.md#windows-powershell) |
