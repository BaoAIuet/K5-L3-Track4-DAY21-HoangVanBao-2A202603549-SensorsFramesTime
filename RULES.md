# Quy định

## Làm cá nhân

Mỗi học viên làm và nộp riêng. Được trao đổi ý tưởng; không được chép mã, số đo hay báo cáo của người khác. Log của mỗi MSHV khác nhau, và điểm máy chấm lấy từ lượt chạy lại trên log ẩn, nên chép số không giúp được gì.

## Tệp được sửa

- `starter/*.py` (kể cả bốn hàm cho sẵn có lỗi cài sẵn), `submission/*`, `stretch/*`, `MSHV.txt`.
- `results/`: chỉ ghi bằng `python run.py all`, không sửa tay.
- Mọi tệp khác có trong `FROZEN.sha256` (`lib/`, `tests/`, `data/generate.py`, `run.py`, `evaluate.py`, tệp phụ thuộc, template báo cáo). Sửa các tệp này là điều kiện trượt.

## Dùng AI

Được dùng trợ lý AI để hỏi khái niệm, đọc lỗi, gợi ý mã. Điều kiện:

1. Khai báo trong `submission/REFLECTION.md`: dùng công cụ nào, cho việc gì, chỗ nào AI gợi ý sai.
2. Giải thích được mọi dòng mã đã nộp khi vấn đáp.
3. Không đưa `tests/fixtures/` hoặc log của người khác cho AI để lấy đáp án.

## Điều kiện trượt

Sửa tệp frozen; hard-code đáp án fixture hoặc log; bịa số (báo cáo khác `results/`); nộp mã của người khác; `results/` sinh từ log của MSHV khác. Các trường hợp này xử lý theo quy chế học thuật của chương trình, tách khỏi thang điểm.
