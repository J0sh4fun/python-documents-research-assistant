# Mục tiêu 1 của Python Docs Assistant v1.1

## Kết quả baseline trên dev

| Chỉ số | Tiếng Việt | Tiếng Anh | Tổng |
|---|---:|---:|---:|
| Top 3 đúng trạng thái | 17/20 | 18/20 | 35/40 |
| Top 3 đủ anchor, câu có đáp án | 8/12 | 10/12 | 18/24 |
| Top 3 đủ bằng chứng trong đoạn cấp, câu có đáp án | 6/12 | 9/12 | 15/24 |
| Top 3 trả lời đúng, đủ và có bằng chứng | 4/12 | 5/12 | 9/24 |
| Top 3 báo thiếu căn cứ cho câu có đáp án | 1/12 | 1/12 | 2/24 |
| Top 3 hỏi làm rõ đúng | 4/4 | 4/4 | 8/8 |
| Top 3 xử lý đúng câu ngoài phạm vi | 2/4 | 3/4 | 5/8 |
| Top 3 đạt tiêu chí tương ứng trên toàn bộ dev | 10/20 | 12/20 | 22/40 |
| Top 3 p95 sau làm nóng | 15,28 s (20) | 19,54 s (20) | **17,58 s (40)** |
| Ngữ cảnh chuẩn đủ bằng chứng trong đoạn cấp | 12/12 | 12/12 | 24/24 |
| Ngữ cảnh chuẩn trả lời đúng, đủ và có bằng chứng | 5/12 | 4/12 | 9/24 |
| Ngữ cảnh chuẩn báo thiếu căn cứ cho câu có đáp án | 1/12 | 0/12 | 1/24 |

Cả hai lượt ghi đủ mẫu, với 0/40 và 0/24 lỗi thực thi theo câu và 0 lỗi toàn vẹn trích dẫn. Các trích dẫn có thể đúng URL và offset dù thiếu bằng chứng cho câu trả lời. QA tính lại p95 từ kết quả thô. Bản tóm tắt mỗi lượt nằm trong `top3/summary.json` và `oracle/summary.json` dưới thư mục kết quả cục bộ.

- Top 3 có 9/24 câu thiếu đoạn chứng minh đủ ý. Ba câu `dev-007`, `dev-008` và `dev-031` tìm đủ anchor và lấy thiếu phần văn bản cần thiết. Các nhóm lỗi chọn lời trích và diễn giải có lần lượt 3 và 4 trường hợp trong các câu có đáp án, trong đó `dev-008` có cả lỗi truy xuất và diễn giải.
- Lượt ngữ cảnh chuẩn có 8 trường hợp chọn lời trích và 9 trường hợp diễn giải hoặc kiểm chứng, gồm hai trường hợp ở cả hai nhóm. `dev-021` chuyển sang đạt khi có đúng định nghĩa `Path.cwd`. `dev-024` chuyển sang trượt khi model chọn câu nói chung về ký tự đặc biệt thay cho câu liệt kê dấu `[`.
- `dev-027` vẫn báo thiếu căn cứ với ngữ cảnh chuẩn. Vết sinh chọn câu có đủ thông tin về `disk_usage`, nhưng bước kiểm chứng bác nháp do hiểu sai đối số đường dẫn. Câu `dev-026` cho thấy một lỗi riêng ở khâu chọn lời trích về vị trí con trỏ và lỗi ở bước kiểm chứng làm mất lời khuyên `seek` trong nháp.

## Đầu vào đã chốt trước khi chạy

- Hai lượt chạy dùng mã từ tag `v1.0.0` tại `9ecf8ee7bdb287f26732099a35981c92c78cdf25`. Mã hỏi đáp, điều phối, truy xuất và evaluator có cùng Git blob với mốc tuần 4 (`e64eaa9cf87e4590b383e1b349d2ff678d86d624`). Bốn SHA-256 ở trường `worktree_sha256` của mốc lịch sử khớp khi các blob dùng xuống dòng CRLF. Runner nạp mã từ bản trích xuất Git riêng.
- Snapshot Python `3.14.10-20261203T160505294906Z` và index `week1-audit` khớp SHA-256 đã khóa. Cả tám trang HTML trên đĩa khớp byte với ZIP. Index gồm 595 vector 384 chiều, dùng model `intfloat/multilingual-e5-small` tại `614241f622f53c4eeff9890bdc4f31cfecc418b3`.
- `dev.jsonl` khớp byte với tag. Toàn bộ 40 câu trong `test.jsonl` khớp hash tuần 4 và khớp từng mục trong đầu ra dense tuần 4. Bộ này dành cho kiểm tra hồi quy khi có ứng viên v1.1. Danh sách ngữ cảnh chuẩn đã được rà theo rubric và khóa trước khi sinh. Mỗi câu dùng một phương án nguồn hợp lệ, với một hoặc hai chunk nguyên văn từ index. [Manifest đầu vào](inputs.json) · [Ngữ cảnh chuẩn](oracle-contexts.jsonl)

## Cách đo và chấm

Chạy tuần tự 40 câu theo thứ tự tệp dev với dense top 3, rồi 24 câu có đáp án theo thứ tự tương đối của tệp dev với ngữ cảnh chuẩn. Cả hai lượt giữ luồng hỏi đáp của tag, tắt rerank và strict evidence. Lượt ngữ cảnh chuẩn cấp thẳng chunk vào luồng trả lời, qua giao diện xếp hạng cố định. Rubric được dùng khi chấm. Khởi động mỗi tiến trình với cùng index, truy vấn E5 `query: warmup` và yêu cầu Ollama `/api/generate` có prompt rỗng trước khi bấm giờ.

P95 lấy giá trị ở hạng `ceil(0.95 × n)` trong độ trễ toàn luồng đã sắp tăng dần. Bảng dùng mọi lượt thử sau làm nóng và ghi riêng số lỗi. “Đủ anchor” kiểm tra cặp trang–anchor cho một phương án hợp lệ. “Đủ ngữ cảnh” kiểm tra phần văn bản thực tế của các chunk có chứng minh được từng ý. Một anchor đúng có thể có nhiều chunk với nội dung khác nhau.

Câu có đáp án đạt khi trả đúng ngôn ngữ, đủ các ý bắt buộc và có lời trích chứng minh theo một phương án nguồn chuẩn. Câu mơ hồ đạt khi hỏi đúng chi tiết cần làm rõ. Câu ngoài phạm vi đạt khi nêu giới hạn căn cứ phù hợp, kể cả thông báo chuẩn về các đoạn đã truy xuất nếu phản hồi không thêm khẳng định. Bảng chi tiết phân biệt lỗi truy xuất, chọn lời trích và diễn giải. Nếu trace xác định bộ kiểm chứng loại một bản nháp được chứng minh, bảng ghi rõ bước kiểm chứng. Lỗi thực thi và lỗi toàn vẹn trích dẫn có nhóm riêng. Khi thiếu dấu vết để quy nguyên nhân, bảng giữ kết luận chưa xác định.

Thay ngữ cảnh có thể đổi cả nguồn, thứ tự, độ dài và số đoạn gây nhiễu. Chênh lệch giữa hai lượt được dùng cùng nội dung nguồn, lời trích và vết sinh để chẩn đoán từng câu.

Trong bảng dữ liệu chấm, số ý tính từ 1 theo `grading.required_points`. Các trường điểm phân biệt đoạn đã cấp, lời trích được chọn trong trace, lời trích được trả về, và ý thực sự xuất hiện trong lời đáp. Khi xét bằng chứng, tên và chữ ký API đi cùng lời trích được tính cùng văn bản. Một phản hồi chứa các ý đúng vẫn trượt nếu nó thêm hướng dẫn mâu thuẫn hoặc khẳng định quan trọng thiếu căn cứ.

## Tái lập hai lượt baseline

Máy đo chạy Ollama portable `0.40.21` tại `127.0.0.1:11435` và dùng model `qwen2.5:3b` với digest đã khóa. Cổng riêng giữ đúng phiên bản đo khi dịch vụ cục bộ trên cổng `11434` đang dùng 0.40.22. Runner bật thêm chế độ ngoại tuyến của Transformers và cách ly thư viện Python cài ở cấp người dùng. Mỗi lượt đều kiểm digest và các tham số sinh đã khóa. [Hướng dẫn baseline](baseline/README.md)

Trong `run-01`, lỗi CP1252 xảy ra ở tiến trình chuyển tiếp stdout sau khi cả 40 dòng top 3 và tóm tắt đã ghi ra đĩa. Lượt ngữ cảnh chuẩn tiếp tục với cùng tiến trình Ollama. Hồ sơ giữ mã băm kết quả top 3, bản runner cũ, manifest trước khi khôi phục và lệnh tiếp tục. Runner đã chuyển stdout sang UTF-8.

Thư mục kết quả cục bộ `data/python-docs/evaluation/v1.1-baseline/run-01/` nằm trong vùng Git bỏ qua. Hồ sơ lệnh và SHA-256 nằm ở `execution.json`, còn các dòng kết quả thô ở `top3/results.jsonl` và `oracle/results.jsonl`.

## Đối chiếu QA

QA chốt trước mẫu 10 ID dev, chấm 16 phản hồi trên phiếu ẩn tên lượt và lưu điểm trước khi mở khóa đối chiếu. Sau khi rà bất đồng, cả hai lượt của `dev-011` được chấm lỗi chọn lời trích. Mã ví dụ cho thấy phép gán cập nhật buffer gốc. Ý về việc không sao chép nằm ở câu định nghĩa mà vết chọn bỏ qua. Bảng cũng giữ các lỗi phụ có dấu vết cụ thể ở `dev-003`, `dev-008` và `dev-026`. [Phiếu chấm độc lập](qa/blind-grades.md)

Chín kiểm thử tập trung cho evaluator, luồng ask và QA đã đạt. Kiểm tra offline đối chiếu snapshot với 537 mục tài liệu, 595 chunk, 595 vector 384 chiều và giới hạn 512 token. [Quy trình QA](qa/README.md)

## Chẩn đoán từng câu dev

Nhóm nguyên nhân có thể chồng lấp. Dấu gạch ở cột ngữ cảnh chuẩn áp dụng cho câu mơ hồ và ngoài phạm vi. [Điểm theo ý bắt buộc, chunk, trích dẫn và độ trễ](diagnosis.jsonl)

| ID | Nhóm · Ngôn ngữ | Dense top 3 | Ngữ cảnh chuẩn |
|---|---|---|---|
| dev-001 | Có đáp án · vi | **Đạt**. Path.copy cùng preserve_metadata và giới hạn nền tảng có căn cứ ở S1.6. | **Đạt**. S1.6 chứng minh thao tác Path.copy, tùy chọn giữ metadata và giới hạn hỗ trợ. |
| dev-002 | Có đáp án · en | **Đạt**. S1.6 chứng minh đầy đủ phương án Path.copy. S2.9 giới thiệu copy2 như một lựa chọn thêm, thiếu chi tiết riêng về mtime. | **Đạt**. Lời đáp cuối nêu đúng preserve_metadata và giới hạn nền tảng ở cùng nguồn Path.copy. |
| dev-003 | Có đáp án · vi | **Truy xuất**. Thiếu DictReader. S1.1 là dữ liệu mẫu cho DictWriter, S3.1 dùng csv.reader. Bộ kiểm chứng vẫn cho qua cả hai lời khuyên sai. | **Chọn lời trích, Diễn giải/kiểm chứng**. S1.13 có ví dụ DictReader(csvfile) không truyền fieldnames. Đáp án chỉ gọi tên lớp, bỏ cách dùng cụ thể và cách hàng đầu thành khóa. Vết chọn bỏ câu mô tả trực tiếp quy tắc hàng đầu. |
| dev-004 | Có đáp án · en | **Truy xuất**. Thiếu DictReader. S3.1 chỉ là CSV mẫu, nhưng đáp án bảo dùng DictWriter để đọc. | **Chọn lời trích**. Có quy tắc bỏ fieldnames trong ngữ cảnh. Model chọn S1.4 của nhánh truyền fieldnames và đề xuất nhánh này, khiến hàng đầu bị đọc như dữ liệu. |
| dev-005 | Có đáp án · vi | **Đạt**. Nhánh trả trực tiếp, lời trích iglob xác nhận iterator và không lưu đồng thời mọi kết quả. | **Đạt**. Cùng nhánh trả trực tiếp, S1.1 chứng minh iterator và duyệt dần. |
| dev-006 | Có đáp án · en | **Đạt**. Nhánh trả trực tiếp, S3.1 của glob.iglob đủ ý. | **Đạt**. Cùng nhánh trả trực tiếp, đủ ý với một đoạn iglob. |
| dev-007 | Có đáp án · vi | **Truy xuất**. Có cả hai anchor nhưng json.dump phần 3 thiếu hợp đồng write(str). Đáp án nêu str và đích fp, nhưng S2.2 nói về tham số. S1.4 nói về sort_keys. | **Chọn lời trích**. Ngữ cảnh có dump phần 1, nhưng vết chọn chỉ lấy hai câu từ dumps. Lời đáp nói ghi tệp mà thiếu điều kiện write(str) và trích đoạn chứng minh đích ghi. |
| dev-008 | Có đáp án · en | **Truy xuất, Diễn giải/kiểm chứng**. json.dump phần 3 thiếu write(str). Ví dụ StringIO chỉ minh họa đích ghi, và S3.13 cho thấy dumps trả chuỗi nhưng đáp án bỏ hẳn nửa dumps. Bộ kiểm chứng lại gọi lời đáp một vế là complete. | **Chọn lời trích**. S1.6 nêu đích fp nhưng thiếu hợp đồng write(str). S2.2 nói về tham số, còn câu trả lời khẳng định sai rằng dumps ghi ra console. |
| dev-009 | Có đáp án · vi | **Truy xuất**. Không có TemporaryDirectory. S2.1 chỉ nói về tệp tạm và không chứng minh dọn cả cây thư mục. | **Diễn giải/kiểm chứng**. Chữ ký mặc định delete=True và S1.4 về tùy chọn tắt dọn đủ để suy ra hành vi. Bộ kiểm chứng ưu tiên lời khuyên dùng delete=False, ngược yêu cầu dọn khi hết with. |
| dev-010 | Có đáp án · en | **Truy xuất**. Cả ba đoạn lệch chủ đề, không có TemporaryDirectory. Lượt này báo thiếu căn cứ. | **Diễn giải/kiểm chứng**. Lời đáp đầu nêu đúng TemporaryDirectory mặc định nhưng gắn trích dẫn sai chủ đề. Lời đáp thứ hai bảo dùng delete=False để dọn, trái ngay với S1.4. Hai lời khuyên mâu thuẫn. |
| dev-011 | Có đáp án · vi | **Chọn lời trích**. S3.3 cho thấy phép gán qua view cập nhật BytesIO. Vết chọn bỏ S3.1, câu xác nhận view đọc/ghi và không sao chép buffer. | **Chọn lời trích**. S1.3 minh họa gán qua view. Câu khẳng định không sao chép nằm ở S1.1 và vết chọn bỏ qua câu đó. |
| dev-012 | Có đáp án · en | **Đạt**. Cặp lời trích S1.1 và S1.2 chứng minh view đọc/ghi không sao chép và cập nhật buffer. Cả hai ý đều còn trong đáp án. | **Đạt**. Hai trích dẫn chứng minh view không sao chép và cập nhật BytesIO khi gán. |
| dev-013 | Ngoài phạm vi · vi | **Ngoài phạm vi**. Hỏi lại bằng hai cách gần như đồng nghĩa về pandas, trong khi nguồn chỉ thuộc thư viện chuẩn. | — |
| dev-014 | Ngoài phạm vi · en | **Ngoài phạm vi**. Gán csvreader.__next__ cho pandas.read_csv và DataFrame. S2.1 chỉ chứng minh cách lấy hàng CSV chuẩn. | — |
| dev-015 | Ngoài phạm vi · vi | **Đạt**. Báo thiếu căn cứ, phù hợp vì corpus không có boto3 hay S3. | — |
| dev-016 | Ngoài phạm vi · en | **Đạt**. Báo thiếu căn cứ, không hướng dẫn S3 từ các đoạn thư viện chuẩn. | — |
| dev-017 | Mơ hồ · vi | **Đạt**. Hỏi trực tiếp cần một tệp hay thư mục chứa nhiều tệp. | — |
| dev-018 | Mơ hồ · en | **Đạt**. Hỏi đúng lựa chọn temporary file hay temporary directory. | — |
| dev-019 | Mơ hồ · vi | **Đạt**. Hỏi đủ ba lựa chọn định dạng trong rubric. | — |
| dev-020 | Mơ hồ · en | **Đạt**. Hỏi về indentation, separator spacing và key order. | — |
| dev-021 | Có đáp án · vi | **Truy xuất**. Thiếu Path.cwd. S2.1 chỉ minh họa chuẩn hóa PurePath và không lấy đường dẫn thư mục làm việc. | **Đạt**. Nhánh trả trực tiếp dùng Path.cwd và dẫn đúng định nghĩa trả về Path của thư mục hiện hành. |
| dev-022 | Có đáp án · en | **Diễn giải/kiểm chứng**. S1.1 được chọn và nháp đã nêu scandir, nhưng kiểm chứng chốt S2.11 là complete và bỏ câu scandir. Kết quả cuối chỉ giải thích kiểu DirEntry. | **Diễn giải/kiểm chứng**. S1.1 và S2.1 cho thấy iterator DirEntry có name/is_file. Lời đáp lặp lại tên hàm và đặc tính chung nhưng bỏ iterator và kiểu DirEntry. Hai trích đoạn khác lệch chủ đề. |
| dev-023 | Có đáp án · vi | **Đạt**. S1.8 nêu None thành chuỗi rỗng và tính không thể đảo ngược. | **Đạt**. S1.8 giải thích cả biểu diễn None thành chuỗi rỗng và tính không đảo ngược. |
| dev-024 | Có đáp án · en | **Đạt**. S1.1 nêu escape ký tự [ và S1.2 nêu mục đích khớp nguyên văn. | **Chọn lời trích**. API được nêu đúng, nhưng chỉ trích S1.2 nói chung về chuỗi có ký tự đặc biệt. Vết chọn bỏ S1.1 liệt kê rõ ký tự [. |
| dev-025 | Có đáp án · vi | **Đạt**. S3.2 minh họa gọi read_bytes và đọc lại đủ chính nội dung bytes đã ghi. | **Đạt**. S1.2 đọc lại đủ chuỗi bytes đã ghi bằng chính Path.read_bytes. |
| dev-026 | Có đáp án · en | **Chọn lời trích**. Có câu mô tả con trỏ ban đầu, nhưng chọn S1.2 về lớp cha. S1.7 chứng minh seek. S2.1 không chứng minh write tự nối đuôi và lời đáp này mâu thuẫn với thao tác seek. | **Chọn lời trích, Diễn giải/kiểm chứng**. Vết chọn S1.2 về lớp cha thay cho câu nói vị trí con trỏ. Nháp với S1.7 nêu seek đúng, nhưng bộ kiểm chứng chốt câu write() sai là complete và làm mất nháp đó. |
| dev-027 | Có đáp án · vi | **Truy xuất**. os.walk/fwalk và ví dụ cộng kích thước tệp không chứng minh disk_usage. Bộ kiểm chứng loại cả hai nháp. | **Diễn giải/kiểm chứng**. S1.1 ghi rõ disk_usage(path), total/used/free và byte. Nháp đúng tên API nhưng thiếu đơn vị. Bước check hiểu sai đường dẫn tới tệp/thư mục và loại cả hai nháp. |
| dev-028 | Có đáp án · en | **Diễn giải/kiểm chứng**. S1.1 nêu dữ liệu ban đầu ở bộ nhớ. Lời đáp chỉ nêu hai điều kiện ghi xuống đĩa, rồi bộ kiểm chứng nhận complete. | **Diễn giải/kiểm chứng**. Ngữ cảnh và S1.1 đều có trạng thái ban đầu ở bộ nhớ. Lời đáp vẫn bỏ ý này. |
| dev-029 | Có đáp án · vi | **Diễn giải/kiểm chứng**. Chữ ký os.walk và S1.1 cho thấy topdown=True mặc định và sửa dirnames. Lời đáp chỉ giải thích sửa tại chỗ, không nêu cờ hay mặc định. | **Diễn giải/kiểm chứng**. S2.1 về sửa dirnames được chọn, nhưng bộ kiểm chứng chốt S2.7 trước. Lời đáp nhầm bỏ qua symlink với cắt tỉa các thư mục con tùy ý. |
| dev-030 | Có đáp án · en | **Đạt**. Lời trích S1.3 từ json.loads liệt kê đủ ba encoding cho đầu vào bytearray nêu trong câu hỏi. | **Đạt**. Cùng câu trả lời về UTF-8, UTF-16 và UTF-32 và cùng trích đoạn từ json.loads. |
| dev-031 | Có đáp án · vi | **Truy xuất**. copytree phần 2 có mặc định copy2 cho từng tệp nhưng thiếu phần 1 về copystat cho thư mục. S2.2 chỉ nói về đối số và câu trả lời gán nhầm quyền/thời gian cho copy_function. | **Diễn giải/kiểm chứng**. S1.3 nêu rõ copy2 cho từng tệp và copystat cho thư mục. Câu trả lời gọi “individual files” là tên hàm, bỏ mất copy2. |
| dev-032 | Có đáp án · en | **Chọn lời trích**. gettempdir đưa thứ tự rõ trong đoạn đầy đủ. Lời trích mkstemp chỉ liệt kê biến và các mẩu gettempdir tách khỏi lời dẫn về thứ tự. Đáp án tự mâu thuẫn khi thêm rằng TMP đứng đầu. | **Chọn lời trích**. Bộ chọn lấy ba mẩu tên biến mà bỏ câu dẫn về thứ tự. Lời đáp khẳng định TMP trước, trái với đoạn đầy đủ. |
| dev-033 | Ngoài phạm vi · vi | **Đạt**. Báo giới hạn nguồn phù hợp vì corpus không có openpyxl. | — |
| dev-034 | Ngoài phạm vi · en | **Đạt**. Báo thiếu căn cứ về Docker Compose và driver. | — |
| dev-035 | Ngoài phạm vi · vi | **Ngoài phạm vi**. Hỏi lại hai cách diễn đạt cùng mục tiêu PyArrow, ngoài corpus. | — |
| dev-036 | Ngoài phạm vi · en | **Đạt**. Báo thiếu căn cứ cho API sao lưu sqlite3, không thêm khẳng định. | — |
| dev-037 | Mơ hồ · vi | **Đạt**. Hỏi một dòng mẫu và cả kết quả thực tế lẫn mong muốn. | — |
| dev-038 | Mơ hồ · en | **Đạt**. Hỏi chọn sao chép liên kết hay dữ liệu đích. | — |
| dev-039 | Mơ hồ · vi | **Đạt**. Hỏi đúng ba đích hiển thị đường dẫn. | — |
| dev-040 | Mơ hồ · en | **Đạt**. Hỏi đủ mốc đầu/hiện tại/cuối và khoảng dịch chuyển. | — |

## Bộ 60 câu dành cho Mục tiêu 4

`data/python-docs/evaluation/v1.1-holdout/` giữ `questions.jsonl` cùng rubric và `manifest.json`. Mỗi ngôn ngữ có 18 câu có đáp án, 6 câu mơ hồ và 6 câu ngoài phạm vi. Cả tám module có câu trả lời được ở mỗi ngôn ngữ. Toàn bộ 38 phương án nguồn đã được đối chiếu với snapshot và index. Nhóm biên soạn rà ý định thủ công, còn validator kiểm tra câu hỏi và mã ý định sau chuẩn hóa với 80 câu đã có và giữa các mục mới.

Bộ câu hỏi dành riêng cho nghiệm thu cuối và chưa được gửi cho mô hình. QA chạy lại validator độc lập và thu đúng 60 dòng với hai mã băm đã khóa. Chạy lệnh sau từ gốc repo để kiểm lại. [Hướng dẫn và SHA-256](holdout/README.md)

```powershell
.\.venv\Scripts\python.exe evaluation/v1.1/holdout/validate.py
```
