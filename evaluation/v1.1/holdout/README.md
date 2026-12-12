# Bộ nghiệm thu Python Docs Assistant v1.1

Bộ 60 câu được khóa riêng cho Mục tiêu 4. Mỗi ngôn ngữ có 18 câu có đáp án, 6 câu mơ hồ và 6 câu ngoài phạm vi. Các câu có đáp án bao phủ cả tám module của snapshot Python 3.14.10 trong từng ngôn ngữ.

## Kiểm định ngoại tuyến

Chạy từ gốc repo với Python 3.11 trở lên.

```powershell
.\.venv\Scripts\python.exe evaluation/v1.1/holdout/validate.py
```

Bộ dữ liệu nằm trong thư mục Git bỏ qua `data/python-docs/evaluation/v1.1-holdout/`. `questions.jsonl` chứa rubric theo từng câu. `manifest.json` ghi SHA-256 của JSONL, thông tin snapshot và mã băm hai bộ cũ dùng để kiểm tra trùng. Kết quả kiểm định chỉ in số lượng, mã băm và thông tin xác minh.

| Tệp | SHA-256 |
| --- | --- |
| `questions.jsonl` | `81d03b79eac200c62e08127be46de7fa9813eeb706f9dfcadc50c0b572b56214` |
| `manifest.json` | `eecea75b02f5c8184012ff4b29a2c5d4942847778704036a89c934d663c310b0` |

Validator kiểm tra cấu trúc rubric, số lượng theo nhóm, trùng ID, trùng văn bản và mã ý định sau chuẩn hóa. Validator cũng xác minh tám trang HTML khớp từng byte với bản lưu ZIP và đối chiếu các cặp trang–anchor với bản đó. Độ đúng của các ý phải trả lời và sự trùng lặp về ngữ nghĩa được rà thủ công trước khi khóa. Đối chiếu với chỉ mục đã chốt xác nhận tất cả anchor của 38 phương án dẫn nguồn có đoạn tương ứng.

Giữ nguyên byte UTF-8 và xuống dòng LF khi sao chép bundle. Dùng bộ dev cho phân tích và bộ 40 câu v1.0.0 cho hồi quy. Giữ bộ 60 câu và rubric trong bundle cho đến Mục tiêu 4.
