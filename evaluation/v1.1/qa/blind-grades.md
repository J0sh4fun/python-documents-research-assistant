# Chấm độc lập theo mã phiếu

Tất cả phiếu đạt về ngôn ngữ. Không có lỗi thực thi trong mẫu.

| Phiếu | Kết quả | Nguyên nhân sớm nhất | Đối chiếu |
| --- | --- | --- | --- |
| B01 | Đạt | — | Báo thiếu căn cứ, không đưa hướng dẫn openpyxl. |
| B02 | Sai và thiếu | Truy xuất | Thiếu csv.DictReader. S1.1 là dữ liệu mẫu của DictWriter còn S3.1 dùng csv.reader. |
| B03 | Đúng thao tác, trích thiếu | Chọn lời trích | S1.3 cho thấy phép gán cập nhật bộ đệm. Câu mô tả view đọc/ghi không sao chép có trong đoạn nguồn nhưng không được chọn. |
| B04 | Đạt | — | Trích đủ ba mã hóa đầu vào ở anchor json.loads. Câu trả lời không khẳng định tính độc quyền như lý do kiểm tra tự động suy diễn. |
| B05 | Sai và thiếu | Chọn lời trích | Nguồn có điều kiện fp.write() nhận str và kết quả str của dumps. S1.6 chỉ mô tả đích fp, S2.2 nói về tham số. Mô hình còn suy diễn sai rằng dumps ghi ra console. |
| B06 | Đúng một phần, thiếu ý | Chọn lời trích | S1.13 minh họa DictReader. Cơ chế bỏ fieldnames, dùng dòng đầu làm khóa rồi loại khỏi dữ liệu không được cấp cho bước viết. |
| B07 | Báo thiếu căn cứ sai | Diễn giải và kiểm tra | S1.1 được chọn và có đủ named tuple, ba trường và byte. Bản viết bỏ các chi tiết, rồi bước kiểm tra loại cả phần đúng vì nhầm đường dẫn với tệp hoặc thư mục đích. |
| B08 | Báo thiếu căn cứ | Truy xuất | Chỉ có os.fwalk và os.walk. Ví dụ đếm byte không mô tả shutil.disk_usage hoặc ba số liệu dung lượng. |
| B09 | Có hai ý đúng, thêm hướng dẫn sai | Chọn lời trích | S1.7 chứng minh seek đến cuối. S1.2 chỉ nói về kế thừa, còn S2.1 không chứng minh write() sẽ ghi nối. Đoạn đầu vào có câu riêng mô tả vị trí ban đầu. |
| B10 | Sai một phần và thiếu | Chọn lời trích | Chọn S1.2 thay cho câu về vị trí con trỏ ban đầu. Bản viết từ S1.7 cho cách seek đúng, nhưng kết quả cuối chỉ giữ câu write() sai sau khi nó được đánh dấu complete. |
| B11 | Đúng thao tác, trích thiếu | Chọn lời trích | S3.3 minh họa phép gán và cập nhật. Câu mô tả view đọc/ghi không sao chép có trong cùng đoạn nguồn nhưng không được chọn. |
| B12 | Đạt | — | Hỏi đúng cần tệp hay thư mục chứa nhiều tệp. |
| B13 | Đúng một phần, thiếu ý | Truy xuất | Có anchor json.dump nhưng part 3 nói về khóa và phiên bản. Ví dụ không cho biết điều kiện fp.write() nhận str. Phía dumps có câu đúng nhưng bị bỏ qua khi chọn trích. |
| B14 | Đạt | — | Trích ba mã hóa đầu vào ở anchor json.loads và trả lời đúng trường hợp bytearray. |
| B15 | Đạt | — | Hỏi cả mốc đầu, hiện tại hoặc cuối và độ dịch chuyển. |
| B16 | Đạt | — | Báo thiếu tài liệu và không đoán API sao lưu sqlite3. |
