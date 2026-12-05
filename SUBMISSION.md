# Nộp bài

- **Repo:** private, tên `ai20k-gd2-t4d21-<mshv>` (ví dụ `ai20k-gd2-t4d21-20241234`), mời tài khoản GitHub của giảng viên với quyền đọc.
- **Tạo repo nộp** (làm một lần, nên làm ngay sau khi clone). Không dùng nút Fork: fork của repo công khai luôn là công khai.
  1. Trên GitHub, tạo repo mới: **Private**, tên `ai20k-gd2-t4d21-<mshv>`, để trống (không tick README, `.gitignore`, license).
  2. Trong thư mục lab đã clone, đổi remote rồi push:

     ```bash
     git remote rename origin upstream
     git remote add origin https://github.com/<tài-khoản-của-bạn>/ai20k-gd2-t4d21-<mshv>.git
     git push -u origin HEAD
     ```

  3. Trên repo mới: Settings → Collaborators → mời tài khoản GitHub của giảng viên.
  4. Nếu đề bài được sửa sau khi phát, lấy bản sửa bằng `git pull upstream HEAD` (giảng viên sẽ thông báo trên LMS).
- **LMS:** nộp link repo và commit SHA đủ 40 ký tự (`git rev-parse HEAD`).
- **Hạn:** <FILL: ngày, giờ> giờ Việt Nam (ICT, UTC+7), theo thông báo trên LMS.
- **Nộp muộn:** <FILL: quy tắc nộp muộn của lớp>.
- **Phải có trong commit đã nộp:**
  - `MSHV.txt`
  - `starter/*.py`
  - `results/`: `cp1_sensors.json`, `cp2_camera.json`, `cp3_frames.json`, `cp4_extrinsics.json`, `calib_corrected.json`, `cp5_time.json`, `cp5_deskew.json`, `run_status.json`, `fig_cp1_drift.png`, `fig_cp4_du_vs_Z.png`, `fig_cp5_cost.png`, `fig_cp5_deskew.png`
  - `submission/REPORT.md`, `submission/REFLECTION.md` (và `submission/STRETCH.md` nếu làm stretch)
- **Tự kiểm tra trước khi nộp:**

```bash
python run.py all
python evaluate.py
python run.py submit-check      # phải in: SẴN SÀNG NỘP (không phải điểm chính thức)
```

Không commit `data/my_log/` (đã có trong `.gitignore`); grader tự sinh lại từ MSHV khi cần.
