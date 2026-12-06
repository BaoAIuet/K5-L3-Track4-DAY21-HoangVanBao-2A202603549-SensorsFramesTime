# Nộp bài Day 21 Track 4

## Tên repo và kênh nộp

Nộp cá nhân bằng fork **Public** theo [Bước 0](SETUP.md#bước-0-tạo-fork-public).

- Mẫu tên `K5-<Level>-Track4-DAY21-HoVaTen-MSSV-SensorsFramesTime`. Dùng `L3` hoặc `L4` đúng lớp, viết tên không dấu và liền nhau.
- Ví dụ `K5-L3-Track4-DAY21-NguyenVanAn-20241234-SensorsFramesTime`.
- Nộp URL trang chính của fork và SHA đầy đủ (40 ký tự) của commit chứa bài trên LMS.

Hạn theo thông báo của lớp trên LMS. Nếu chưa có mốc riêng, hạn mặc định là **23:59 giờ Việt Nam (UTC+7) trong ngày lab**. Quy định nộp muộn theo thông báo của lớp.

## Commit nộp phải có

- `MSHV.txt` và `starter/*.py`.
- Tám tệp JSON trong `results/`: `cp1_sensors.json`, `cp2_camera.json`, `cp3_frames.json`, `cp4_extrinsics.json`, `calib_corrected.json`, `cp5_time.json`, `cp5_deskew.json`, `run_status.json`.
- Bốn hình trong `results/`: `fig_cp1_drift.png`, `fig_cp4_du_vs_Z.png`, `fig_cp5_cost.png` và `fig_cp5_deskew.png`.
- `submission/REPORT.md` và `submission/REFLECTION.md`. Nếu làm stretch, thêm mã trong `stretch/`, `submission/STRETCH.md` và các tệp minh chứng tương ứng.

Dữ liệu `data/my_log/`, môi trường ảo và điểm chấm thử được Git bỏ qua. Trong báo cáo, chỉ đưa nội dung cần để đối chiếu thí nghiệm. MSHV dùng cho bộ sinh log nằm ở `MSHV.txt`.

## Kiểm và nộp

Chạy `python run.py all`. Tất cả CP1–CP5 phải báo `ĐẠT`. Điền hai báo cáo và chạy:

```bash
python evaluate.py
python run.py submit-check
git add -- MSHV.txt starter/ results/ submission/
git diff --cached --name-only
```

`evaluate.py` là điểm máy chấm thử. `submit-check` phải in **SẴN SÀNG NỘP**. Nếu bộ kiểm báo JSON hoặc hình bị hỏng hay đã đổi, chạy lại `python run.py all` để tạo bằng chứng mới. Nếu làm stretch, thêm mã đã viết bằng `git add -- stretch/`. Khi danh sách tệp đúng, chạy:

```bash
git commit -m "CP6: report"
git push -u origin HEAD
git rev-parse HEAD
```

Mở fork trong cửa sổ ẩn danh và kiểm thấy báo cáo, hình và commit. Dán URL fork và SHA vừa in ra vào mục Day 21 Track 4 trên LMS.
