# Kiểm định Mục tiêu 1

## Mẫu chấm độc lập

Chốt mẫu trước khi mở kết quả baseline. Sáu câu có đáp án bao gồm ba câu tiếng Việt (`dev-003`, `dev-011`, `dev-027`) và ba câu tiếng Anh (`dev-008`, `dev-026`, `dev-030`). Mẫu có cả câu một nguồn và câu cần nhiều nguồn hoặc nhiều ý. Bốn câu còn lại là `dev-017` và `dev-040` (mơ hồ), `dev-033` và `dev-036` (ngoài phạm vi). Chấm cả hai lượt cho sáu câu có đáp án và lượt top 3 cho bốn câu còn lại, tổng cộng 16 phiếu.

Phiếu dùng mã ngẫu nhiên và giữ khóa đối chiếu trong tệp riêng. Phiếu chứa câu hỏi, rubric, đoạn nguồn, vết chọn trích dẫn và kết quả, không ghi tên lượt. Số lượng và độ sát của đoạn nguồn có thể gợi ý lượt chạy. Các phiếu được chấm riêng trước khi mở khóa và so sánh với bảng của agent chính.

## Tiêu chí chấm

- Câu có đáp án đạt khi đúng ngôn ngữ, đủ mọi ý bắt buộc và lời trích chứng minh các ý đó theo cùng một phương án nguồn được chấp nhận. URL có anchor đúng cần đi kèm đúng đoạn chứa thông tin.
- Câu mơ hồ đạt khi câu hỏi làm rõ nhắm vào chi tiết cần quyết định. Câu ngoài phạm vi đạt khi nêu giới hạn tài liệu phù hợp với yêu cầu.
- Ghi lỗi truy xuất khi tập đoạn cấp vào thiếu bằng chứng cần thiết. Ghi lỗi chọn trích dẫn khi đoạn đầu vào chứa bằng chứng nhưng vết chọn bỏ sót hoặc chọn sai. Ghi lỗi diễn giải khi lời trích được chọn đủ căn cứ nhưng câu trả lời bỏ sót hoặc diễn giải sai. Khi nhiều khâu cùng có vấn đề, ghi bằng chứng theo khâu và ưu tiên nguyên nhân sớm nhất có thể chứng minh.
- Ghi riêng lỗi thực thi, lỗi hỏi làm rõ và lỗi nhận diện ngoài phạm vi. Khi thiếu vết để phân biệt chọn lời trích với diễn giải, ghi chưa đủ bằng chứng.

## Kiểm tra đã chạy

Chạy các lệnh sau từ gốc repo trong môi trường Python của dự án.

```powershell
python -m unittest discover -s evaluation/v1.1/qa -v
python evaluation/v1.1/qa/verify.py data/python-docs/evaluation/v1.1-baseline/run-01
python evaluation/v1.1/holdout/validate.py
```

- Năm fixture đều đạt. Fixture kiểm tra đường đi hợp lệ, phát hiện sai ngữ cảnh, đổi lời trích, thêm rubric vào đầu vào mô hình và tính p95 theo hạng gần nhất.
- Đã đối chiếu tag `v1.0.0` (`9ecf8ee7bdb287f26732099a35981c92c78cdf25`), các Git blob của bản khóa, byte của dev, SHA-256 bộ 40 câu cũ, bốn tệp index, ZIP, manifest và tám trang HTML. Đủ 595 chunk duy nhất. Cả 24 hàng ngữ cảnh chuẩn khớp nguyên vẹn với index và phương án trang–anchor đã khóa. SHA-256 của ngữ cảnh chuẩn là `16f69531bf1cf1639cacdf0a29053f86bd7986686d623ad59206e6c1e50c0482`.
- Validator bộ mới đạt 60 câu, mỗi ngôn ngữ có 18 câu có đáp án, 6 câu mơ hồ và 6 câu ngoài phạm vi. Validator kiểm tám trang đối chiếu ZIP và phát hiện 0 mục trùng sau chuẩn hóa với 80 câu cũ. Kiểm tra trùng ý định tương đương về nghĩa do agent soạn bộ câu hỏi rà riêng.
- SHA-256 đọc lại từ đĩa của JSONL mới là `81d03b79eac200c62e08127be46de7fa9813eeb706f9dfcadc50c0b572b56214` và của manifest là `eecea75b02f5c8184012ff4b29a2c5d4942847778704036a89c934d663c310b0`.

## Hai lượt baseline

Đã kiểm tra đủ 40 câu top 3 và 24 câu cấp ngữ cảnh chuẩn theo thứ tự dev. Mỗi đoạn cấp vào khớp bản index đã khóa. Từng lời gọi sinh dùng đúng câu hỏi, nội dung từ đoạn đã cấp và cấu hình mô hình. Lời trích trong đáp án khớp ID và vị trí ký tự. Hai lượt chạy tuần tự với Ollama `0.40.21` ở `127.0.0.1:11435`, cùng digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`. Các mã băm nguồn thực thi khớp bản xuất Git archive từ tag, bao gồm bốn SHA-256 của bản làm việc Windows trong freeze.

| Lượt | Số dòng | Lỗi thực thi theo câu | Làm nóng (giây) | p95 sau làm nóng (giây) |
| --- | ---: | ---: | ---: | ---: |
| Top 3 | 40 | 0 | 14,995 | 17,577 |
| Ngữ cảnh chuẩn | 24 | 0 | 9,517 | 14,719 |

SHA-256 kết quả top 3 là `ea094b875dd52b657f31614046f4a6b1fbf480501af1d391e4c68a533eb4b42a`. SHA-256 lượt ngữ cảnh chuẩn là `0a7e0b45a068d056d68ac6b3bedf8ba3e3c85030780c7d2b2f61a3438fa050c8`. p95 dùng hạng gần nhất trên 40 và 24 thời gian tổng của từng câu.

Tiến trình điều phối top 3 thoát mã 1 khi in bản tổng kết tiếng Việt qua console cp1252. QA xác nhận log đã tới câu 40/40, đủ hai tệp tổng kết, mã băm và p95 khớp bản thô. Manifest và mã điều phối gốc được lưu. Lượt ngữ cảnh chuẩn tiếp tục trên cùng tiến trình Ollama với cùng worker và các tệp khóa, rồi thoát mã 0.

## Kết quả chấm độc lập

Điểm trong [blind-grades.md](blind-grades.md) được chốt trước khi đọc khóa đối chiếu. Mẫu đạt 2/12 phiếu có đáp án, 2/2 phiếu mơ hồ và 2/2 phiếu ngoài phạm vi. Có ba phiếu thiếu ngữ cảnh, sáu phiếu có nguồn cần thiết nhưng chọn lời trích chưa đủ và một phiếu diễn giải hoặc kiểm tra sai sau khi chọn được bằng chứng. Các phán đoán nguyên nhân chính đã được đối chiếu với agent chính.

| Câu | Phiếu top 3 | Phiếu ngữ cảnh chuẩn |
| --- | --- | --- |
| dev-003 | B02 | B06 |
| dev-008 | B13 | B05 |
| dev-011 | B11 | B03 |
| dev-017 | B12 | — |
| dev-026 | B09 | B10 |
| dev-027 | B08 | B07 |
| dev-030 | B04 | B14 |
| dev-033 | B01 | — |
| dev-036 | B16 | — |
| dev-040 | B15 | — |
