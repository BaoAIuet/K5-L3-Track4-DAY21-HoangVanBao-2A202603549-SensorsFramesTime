# Quy định

## Làm cá nhân

Mỗi học viên tự làm và nộp bài riêng. Được trao đổi ý tưởng, nhưng không được chép mã, số đo hay báo cáo của người khác. Log của mỗi MSHV khác nhau, và điểm máy chấm được tính bằng cách chạy lại mã của bạn trên log ẩn, nên chép số của người khác cũng không được điểm.

## Tệp được sửa và không được sửa

- **Được sửa:** `starter/*.py` (kể cả 4 hàm cho sẵn có lỗi cài sẵn), `submission/*`, `stretch/*`, `MSHV.txt`.
- **`results/`:** chỉ sinh bằng `python run.py all`, không sửa tay.
- **Không được sửa:** mọi tệp còn lại. Hash của chúng nằm trong `FROZEN.sha256` (gồm `lib/`, `tests/`, `data/generate.py`, `run.py`, `evaluate.py`, các tệp khai báo gói như `pyproject.toml`, và các mẫu báo cáo). Sửa các tệp này là bị trượt.

## Dùng AI

Bạn được dùng trợ lý AI để hỏi khái niệm, đọc thông báo lỗi và gợi ý mã, với các điều kiện sau:

1. Khai báo trong `submission/REFLECTION.md`: dùng công cụ nào, cho việc gì, và chỗ nào AI gợi ý sai.
2. Giải thích được mọi dòng mã đã nộp khi vấn đáp.
3. Không đưa `tests/fixtures/` hay log của người khác cho AI để lấy đáp án.

## Các trường hợp bị trượt

- Sửa tệp bị khoá (có trong `FROZEN.sha256`).
- Hard-code đáp án của fixture hoặc của log.
- Bịa số: số trong báo cáo khác với `results/`.
- Nộp mã của người khác.
- `results/` sinh từ log của một MSHV khác.

Các trường hợp này được xử lý theo quy chế học thuật của chương trình, ngoài thang điểm của lab.
