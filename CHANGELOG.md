# Ghi chú phát hành

## v1.0.0

- Trợ lý Python Docs hỗ trợ câu hỏi Việt–Anh qua CLI và API cục bộ. Phạm vi gồm `pathlib`, `os`, `shutil`, `tempfile`, `glob`, `io`, `csv` và `json`. Kết quả có lời trích tiếng Anh và URL đến từng mục. API trả thêm ID chỉ mục để đối chiếu phiên bản tài liệu.
- Cấu hình phát hành dùng dense top 3 với multilingual E5, FAISS và Ollama `qwen2.5:3b`. Quyết định tuần 2 dựa trên 9/24 câu trả lời đúng, đủ và có lời trích chứng minh trên dev, so với 8/24 của hybrid. [Kết quả dev](docs/python-docs-week-2.md)
- Docker Compose lưu mô hình, snapshot và chỉ mục trong các volume. Đồng bộ định kỳ hoặc đồng bộ tay công bố chỉ mục sau khi xác minh, dùng lại embedding tương thích và giữ bản đang phục vụ khi cập nhật lỗi. [Hướng dẫn từ clone sạch](README.md#chạy-api-cục-bộ-bằng-docker-compose)
- Đánh giá cuối chạy dense và hybrid trên cùng 40 câu giữ lại với snapshot Python 3.14.10 đã dùng để soạn đáp án chuẩn. Dense đạt 3/24 và hybrid đạt 5/24 câu đúng, đủ, có bằng chứng. p95 sau làm nóng lần lượt là 19,823 và 16,434 giây, mỗi lượt có 1/40 lỗi thực thi. [Số liệu, phiếu chấm và lệnh tái lập](docs/python-docs-week-4.md)
- CI chạy pytest với fixture và xác thực cấu hình Compose trên pull request và khi push lên `main`. Hồ sơ nghiệm thu ghi revision được thử từ clone riêng của bản ứng viên cục bộ. [Nghiệm thu](docs/python-docs-week-4-qa.md) · [Demo Python Docs](docs/python-docs-demo.md)
