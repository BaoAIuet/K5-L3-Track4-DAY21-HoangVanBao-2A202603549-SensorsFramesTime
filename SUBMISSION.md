# Nộp bài

## Tạo repo nộp bài (làm một lần, nên làm ngay sau khi clone)

Repo nộp bài phải là repo **private** tên `ai20k-gd2-t4d21-<mshv>` (ví dụ `ai20k-gd2-t4d21-20241234`). Đừng dùng nút Fork: repo fork từ một repo công khai luôn là công khai.

1. Trên GitHub, tạo một repo mới: chọn **Private**, đặt tên `ai20k-gd2-t4d21-<mshv>`, để trống (không tick README, `.gitignore` hay license).
2. Trong thư mục lab đã clone, đổi remote rồi push:

   ```bash
   git remote rename origin upstream
   git remote add origin https://github.com/<tài-khoản-của-bạn>/ai20k-gd2-t4d21-<mshv>.git
   git push -u origin HEAD
   ```

3. Trên repo mới, vào Settings → Collaborators và mời tài khoản GitHub của giảng viên (quyền đọc là đủ).
4. Nếu giảng viên sửa đề sau khi phát (sẽ thông báo trên LMS), lấy bản sửa về bằng `git pull upstream HEAD`.

## Hạn nộp

- **Hạn:** <FILL: ngày, giờ> giờ Việt Nam (ICT, UTC+7), theo thông báo trên LMS.
- **Nộp muộn:** <FILL: quy tắc nộp muộn của lớp>.

## Commit nộp phải có

- `MSHV.txt`
- `starter/*.py`
- `results/`: `cp1_sensors.json`, `cp2_camera.json`, `cp3_frames.json`, `cp4_extrinsics.json`, `calib_corrected.json`, `cp5_time.json`, `cp5_deskew.json`, `run_status.json`, `fig_cp1_drift.png`, `fig_cp4_du_vs_Z.png`, `fig_cp5_cost.png`, `fig_cp5_deskew.png`
- `submission/REPORT.md`, `submission/REFLECTION.md` (thêm `submission/STRETCH.md` nếu làm stretch)

Không commit `data/my_log/` (đã có trong `.gitignore`). Khi cần, máy chấm tự sinh lại log từ MSHV.

## Các bước cuối

```bash
python run.py all
python evaluate.py              # điểm chấm thử, không phải điểm chính thức
python run.py submit-check      # phải in: SẴN SÀNG NỘP
git add -A
git commit -m "CP6: report"
git push
git rev-parse HEAD              # commit SHA 40 ký tự để nộp
```

Trên LMS, nộp link repo và commit SHA vừa in ra.
