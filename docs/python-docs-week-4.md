# Tuần 4 · Đánh giá cuối trên Python Docs 3.14.10

**Cấu hình v1.0.0 là dense top 3.** Quyết định trên dev ở tuần 2 ưu tiên số câu đúng, đủ và có lời trích chứng minh, đạt 9/24 với dense và 8/24 với hybrid. Trên tập cuối, thứ tự đảo chiều, với **3/24 cho dense và 5/24 cho hybrid**. Cả hai cấu hình dùng luồng hỏi đáp mặc định tại mốc bàn giao tuần 3 cho lần đo cuối. [So sánh trên dev](python-docs-week-2.md) · [Nghiệm thu API tuần 3](python-docs-week-3.md)

## Phép đo

Mỗi cấu hình trả lời cùng 40 câu theo thứ tự trong `evaluation/test.jsonl`. Mỗi ngôn ngữ có 12 câu có đáp án, 4 câu mơ hồ và 4 câu ngoài phạm vi. Tập có 30 nhóm ý định, trong đó 10 nhóm là cặp Việt–Anh và 6 cặp có đáp án. Chọn cấu hình trên dev đã hoàn tất trước khi khóa đầu vào tuần 4. Thư mục cục bộ có một lượt `test-dense` từ 05/12/2026. Lượt đó đứng ngoài số liệu và lần chấm dưới đây. [Cách chia tập và rubric](../evaluation/README.md)

Hai lượt dùng cùng bản FAISS `week1-audit` với 595 vector 384 chiều, dựng từ snapshot `3.14.10-20261203T160505294906Z` dùng để soạn đáp án chuẩn. Snapshot gồm `pathlib`, `os`, `shutil`, `tempfile`, `glob`, `io`, `csv` và `json`. Cả hai lượt dùng cùng E5, Ollama và prompt, giữ ba đoạn đầu cho bước trả lời. Hybrid hợp nhất 30 ứng viên mỗi nhánh với BM25 và RRF. [Bản khóa đủ digest và tham số](../evaluation/week4-freeze.json)

| Thành phần | Giá trị |
| --- | --- |
| Mã đã chạy | `e64eaa9cf87e4590b383e1b349d2ff678d86d624` trên `main`, đúng mốc bàn giao tuần 3 |
| SHA-256 của test | `bf343e16101e3b96adbb5b52fbaff7d9494760a913590c1046b032515b3d8eb0` |
| Máy | Windows 11 build `26300` amd64, Intel Core i7-9850H, 6 lõi và 12 luồng logic |
| Python và thư viện | Python `3.13.5`, `sentence-transformers 5.7.0`, `faiss-cpu 1.16.0`, `torch 2.15.0`, `transformers 5.25.1`, `numpy 2.5.5`, `huggingface-hub 2.5.0` |
| E5 | `intfloat/multilingual-e5-small` tại `614241f622f53c4eeff9890bdc4f31cfecc418b3`, chạy từ cache |
| Ollama | `0.40.21` ở `127.0.0.1:11434`, `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` |
| Sinh | Các bước mặc định `select`, `write`, `check` cùng dùng `temperature=0`, `seed=42`, `num_ctx=8192`, `num_predict=768` và timeout 180 giây mỗi lời gọi. Tắt `--strict-evidence` và `--rerank`. |
| Prompt | `src/rag_project/answer.py`, Git blob `8bb94b33bbb8894f410812c25c403621db4f502c`, SHA-256 bản làm việc `1c8f015fea2bd76e21b8135174daccbd1130a6056b44fb08d47d3cc45fe11d23` |
| Phí API trực tiếp | **0 USD** mỗi lượt và **0 USD** cho cả hai lượt qua Ollama cục bộ |

## Cách đọc số liệu

- Recall@1 và Recall@3 gộp các cặp trang–anchor trùng trong lần lượt một và ba đoạn đầu. Mỗi câu có đáp án nhận tỷ lệ nguồn bắt buộc được tìm thấy cao nhất trong các phương án nguồn chuẩn. Tử số là tổng điểm qua các câu, có thể lẻ khi tìm được một phần phương án. Đủ nguồn đếm câu đạt hết ít nhất một phương án. Một cặp Việt–Anh đạt khi cả hai câu đều đủ nguồn ở top 3.
- Câu đúng, đủ và có bằng chứng cần `answered` cùng điểm đạt về độ đúng, độ đủ và khả năng trích đoạn chứng minh. Theo rubric, lời giải đạt cần dùng một phương án nguồn chuẩn. Ngôn ngữ được chấm riêng. Câu trả lời thiếu căn cứ là phản hồi `answered` có ý quan trọng chỉ được trích đoạn hỗ trợ một phần hoặc hoàn toàn thiếu hỗ trợ, hoặc trả lời một câu ngoài phạm vi. Mẫu số của tỷ lệ này là số phản hồi `answered`.
- Hỏi lại đúng yêu cầu `needs_clarification` và nêu đủ thông tin còn thiếu. Báo thiếu căn cứ đúng yêu cầu `insufficient_information` và nêu giới hạn bằng chứng phù hợp với câu ngoài phạm vi. Mẫu số lần lượt là số câu mơ hồ và số câu ngoài phạm vi.
- Lỗi kiểm tra trích dẫn tự động liên quan đến ID nguồn, URL, đoạn và vị trí ký tự. Chấm lời trích chứng minh ý trả lời dựa trên nội dung câu trả lời và chính đoạn được dẫn. p50 và p95 dùng hạng gần nhất trên các mẫu đã chạy sau khi làm nóng.

## Kết quả trên 40 câu

| Cấu hình | Nhóm | Recall@1 | Recall@3 | Đủ nguồn @1 | Đủ nguồn @3 | Đúng, đủ, có bằng chứng | Thiếu bằng chứng | Hỏi lại đúng | Báo thiếu căn cứ đúng |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dense | Việt | 6/12 (50,0%) | 8/12 (66,7%) | 6/12 | 8/12 | 1/12 | 8/10 | 0/4 | 4/4 |
| Dense | Anh | 9,5/12 (79,2%) | 10,5/12 (87,5%) | 9/12 | 10/12 | 2/12 | 11/14 | 0/4 | 3/4 |
| **Dense** | **Tổng** | **15,5/24 (64,6%)** | **18,5/24 (77,1%)** | **15/24** | **18/24** | **3/24** | **19/24** | **0/8** | **7/8** |
| Hybrid | Việt | 5,5/12 (45,8%) | 8,5/12 (70,8%) | 5/12 | 8/12 | 1/12 | 6/10 | 0/4 | 3/4 |
| Hybrid | Anh | 10,5/12 (87,5%) | 11,5/12 (95,8%) | 10/12 | 11/12 | 4/12 | 10/16 | 0/4 | 3/4 |
| **Hybrid** | **Tổng** | **16/24 (66,7%)** | **20/24 (83,3%)** | **15/24** | **19/24** | **5/24** | **16/26** | **0/8** | **6/8** |

Hai cấu hình cùng đủ nguồn top 3 cho hai cặp Việt–Anh về khóa thừa của `csv.DictWriter` và đường dẫn tương đối của `glob.glob`. Hybrid đạt thêm cặp về dọn tài nguyên sau `tempfile.mkstemp`. Tổng là **2/6** cặp với dense và **3/6** với hybrid.

| Cấu hình | Nhóm | Đúng trạng thái | Ngôn ngữ đạt | Đạt mọi tiêu chí áp dụng | Lỗi thực thi | Lỗi kiểm tra trích dẫn |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Dense | Việt | 13/20 | 14/20 | 5/20 | 0/20 | 0/20 |
| Dense | Anh | 14/20 | 18/20 | 5/20 | 1/20 | 0/20 |
| **Dense** | **Tổng** | **27/40** | **32/40** | **10/40** | **1/40** | **0/40** |
| Hybrid | Việt | 12/20 | 14/20 | 4/20 | 0/20 | 0/20 |
| Hybrid | Anh | 14/20 | 19/20 | 7/20 | 1/20 | 0/20 |
| **Hybrid** | **Tổng** | **26/40** | **33/40** | **11/40** | **1/40** | **0/40** |

Mẫu số ở bảng trên là tổng số câu của nhóm. Một lỗi thực thi ở mỗi cấu hình xảy ra tại `test-006`. Ollama hết ngân sách đầu ra tại bước `write` trước khi hoàn tất JSON. Evaluator giữ nguyên lỗi trong dòng kết quả và hoàn tất cả 40 câu, mã thoát 0 cho mỗi tiến trình. Kiểm tra trích dẫn không chạy cho dòng lỗi.

| Bước sau làm nóng | Mẫu mỗi cấu hình | Dense p50 (s) | Dense p95 (s) | Hybrid p50 (s) | Hybrid p95 (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Toàn lượt, Việt | 20 | 5,739 | 17,688 | 4,996 | 13,970 |
| Toàn lượt, Anh | 20 | 9,105 | 19,823 | 9,346 | 16,434 |
| **Toàn lượt, tổng** | **40** | **7,672** | **19,823** | **7,964** | **16,434** |
| Truy xuất, tổng | 40 | 0,029 | 0,072 | 0,033 | 0,046 |
| Trả lời, tổng | 40 | 7,651 | 19,761 | 7,918 | 16,391 |
| Kiểm tra trích dẫn, tổng | 39 | <0,001 | <0,001 | <0,001 | <0,001 |

Dense chạy từ **16:05:29 đến 16:11:59 UTC** ngày 10/12/2026, hybrid từ **16:11:59 đến 16:18:00 UTC**. Mỗi lượt nạp index vào một tiến trình evaluator mới, mã hóa `query: warmup` bằng E5 và gửi cùng một prompt rỗng tới `/api/generate` để làm nóng Ollama. Thời gian làm nóng là **23,982 s** với dense và **16,577 s** với hybrid. Ollama giữ model từ lượt dense khi hybrid bắt đầu. Vì vậy số đo làm nóng mô tả thứ tự thực tế của hai lượt. QA với Ollama thật bắt đầu sau khung đo. SHA-256 của test khớp khóa ở cả bốn lần kiểm tra trước/sau theo cấu hình. [Mốc thời gian và dấu kiểm từng lượt](../evaluation/week4/run-02/execution.json)

## Phân tích lỗi và backlog sau v1.0.0

Thứ hạng hoặc thành phần ba đoạn đầu khác nhau ở **30/40** câu. Ba câu dense đạt gồm `test-003`, `test-004` và `test-030`. Hai câu hybrid đạt thêm là `test-008` và `test-028`, đều bằng tiếng Anh. Trong `test-008`, dense tìm mục dọn `TemporaryDirectory` nhưng bỏ lỡ `tempfile.mkstemp` và nhầm thao tác dọn thư mục với trách nhiệm sau khi tạo tệp. Hybrid lấy hai đoạn cùng anchor `tempfile.mkstemp` ở hạng 2 và 3. Đoạn được dẫn ở hạng 3 mô tả cả `os.close()` lẫn `os.remove()`. Trong `test-028`, cả hai đều tìm `mkdtemp` ở hạng 1. Dense thêm suy luận sai rằng `PurePosixPath('a/b')` là đường dẫn tuyệt đối dù ví dụ được trích trả `False`. Hybrid chỉ dùng mô tả trả đường dẫn tuyệt đối từ `mkdtemp`. Hai trường hợp lần lượt cho thấy lỗi truy xuất và lỗi sinh câu trả lời.

| Hạng mục cải tiến sau phát hành | Bằng chứng từ tập cuối |
| --- | --- |
| Độ phủ anchor cho câu tiếng Việt và câu cần hai nguồn | Dense thiếu ít nhất một anchor ở `test-005`, `test-006`, `test-008`, `test-009`, `test-011`, `test-025`. Hybrid cải thiện `test-008` và tìm được một nửa nguồn cho `test-005`. Cả hai còn thiếu `Path.unlink` ở `test-006` và bỏ sót `os.makedirs` ở `test-025`. |
| Chọn trích đoạn và kiểm chứng đủ từng ý khi top 3 đã đủ nguồn | Dense còn **15/18** câu có đủ nguồn top 3 nhưng chưa đạt chất lượng trả lời, hybrid **14/19**. Ở `test-001` và `test-002`, các đoạn dẫn `DictWriter` thiếu chính câu giải thích `extrasaction`. Với `test-031`, cả hai nói đúng kết luận nhưng dẫn nhầm câu về giá trị mặc định hoặc chuyển đổi `dict` thay vì câu về JSON không có cơ chế đóng khung. `test-026` cho thấy cả hai có thể nói ngược điều viết ngay trong lời trích về `.` và `..`. |
| Xử lý câu mơ hồ và phân biệt câu ngoài corpus | Cả hai hỏi lại đúng **0/8**. Dense báo thiếu căn cứ ở 4/8 và tự chọn lời giải ở 4/8. Hybrid lần lượt 3/8 và 5/8. Với câu ngoài phạm vi, dense hỏi lại sai về `PyArrow` ở `test-034`. Hybrid hỏi lại sai về `NTFS` ở `test-035` và gán nhầm kiểm tra JSON Schema cho `JSONDecoder` ở `test-014`. |
| Ổn định văn bản tiếng Việt | Mỗi cấu hình đạt ngôn ngữ ở **14/20** câu Việt. Các lỗi gồm từ lẫn ngôn ngữ trong `test-027` và câu hỏi lại lặp nguyên văn trong `test-009`, `test-011`. Cần kiểm tra cả những câu viết đúng ngôn ngữ nhưng thiếu thao tác cần thiết, như `test-021` chỉ nêu cách đặt giới hạn CSV và bỏ cách đọc giới hạn hiện tại. |
| Theo dõi lỗi hết ngân sách đầu ra | `test-006` trả `answer/write/OllamaError` ở cả hai cấu hình với cùng top 3. Lưu tỷ lệ lỗi bước sinh và thử lại trên bộ phát triển với bài nhiều vế có cùng đặc tính. |

Các mục trên là backlog hậu phát hành. Điểm chấm và ghi chú từng câu nằm trong các tệp theo cấu hình. Thử nghiệm sửa đổi nên dùng câu dev hoặc probe mới. Đánh giá hướng cải tiến cần thêm tập độc lập. Hai cách hỏi cùng ý định có liên quan với nhau, điểm thủ công đến từ một lượt chấm ẩn và độ trễ đo một lần theo thứ tự cố định trên một máy.

## Tái lập

Từ gốc repo, dùng Python trong `.venv`, các dependency của dự án, cache E5 revision đã khóa và Ollama cục bộ. Bản sao bàn giao của đầu vào nằm tại `data/python-docs/evaluation/week4-reproduction-inputs.zip` trên máy thực hiện, SHA-256 `6d6b4cac4b147900034dc3f516490b5f32085cef4322252ceb5a936a57fa881d`. Giải nén gói vào thư mục gốc repo để giữ đúng đường dẫn snapshot và index nếu các tệp khóa chưa có. Các bản ZIP xuất bản vào thời điểm khác có thể mang cùng phiên bản Python nhưng khác SHA-256. [Đối chiếu hai ZIP trong tuần 1](python-docs-week-1.md)

```powershell
Get-FileHash 'data/python-docs/evaluation/week4-reproduction-inputs.zip' -Algorithm SHA256
Expand-Archive -LiteralPath 'data/python-docs/evaluation/week4-reproduction-inputs.zip' -DestinationPath '.'
& .\evaluation\week4\run.ps1 -RunId repro-01
```

Script xác nhận SHA-256 của bộ câu hỏi, snapshot và index, cùng Git blob của mã trước mỗi phiên benchmark. Nó chạy dense trước và hybrid sau, gọi cùng cơ chế làm nóng tích hợp trong evaluator ở mỗi lượt, rồi kiểm tra lại các đầu vào. Cần chọn `RunId` mới cho mỗi lần chạy. Lệnh evaluator cụ thể, thời gian UTC, môi trường, số câu đã xử lý và mã thoát được ghi vào `execution.json`. [Script chạy tuần tự](../evaluation/week4/run.ps1)

Hai lệnh evaluator đã chạy trong lượt lưu kết quả.

```powershell
.\.venv\Scripts\python.exe evaluation/evaluate.py data/python-docs/indexes/week1-audit --questions evaluation/test.jsonl --offline --retriever dense --output evaluation/week4/run-02/dense
.\.venv\Scripts\python.exe evaluation/evaluate.py data/python-docs/indexes/week1-audit --questions evaluation/test.jsonl --offline --retriever hybrid --output evaluation/week4/run-02/hybrid
```

Lượt `run-01` dừng ở bước đọc phiên bản thư viện do PowerShell bỏ dấu nháy trong đối số Python. Dense và hybrid đều xử lý 0/40 câu ở lượt đó. Sau khi chuyển mã đọc phiên bản sang stdin, thư mục `run-02` lưu riêng hai lượt đo. [Log lỗi preflight](../evaluation/week4/run-01/preflight.log)

## Tệp kết quả

| Tệp | Dense | Hybrid |
| --- | --- | --- |
| Từng câu theo thứ tự chạy | [results.jsonl](../evaluation/week4/run-02/dense/results.jsonl) | [results.jsonl](../evaluation/week4/run-02/hybrid/results.jsonl) |
| Phiếu đã chấm | [Phiếu dense](../evaluation/week4/run-02/dense/manual-grading-graded.md) | [Phiếu hybrid](../evaluation/week4/run-02/hybrid/manual-grading-graded.md) |
| Số liệu tự động và metadata | [JSON](../evaluation/week4/run-02/dense/summary.json) · [bảng](../evaluation/week4/run-02/dense/summary.md) | [JSON](../evaluation/week4/run-02/hybrid/summary.json) · [bảng](../evaluation/week4/run-02/hybrid/summary.md) |
| Số liệu chấm tay và ghi chú từng câu | [manual-summary.json](../evaluation/week4/run-02/dense/manual-summary.json) | [manual-summary.json](../evaluation/week4/run-02/hybrid/manual-summary.json) |
| Log tiến độ | [dense.log](../evaluation/week4/run-02/dense.log) | [hybrid.log](../evaluation/week4/run-02/hybrid.log) |

Phiếu gốc của evaluator được trộn ngẫu nhiên vào một phiếu 80 mục chỉ có mã `R001`–`R080`. Mỗi mục có câu hỏi, rubric, lời đáp và lời trích. Ghép kết quả với tên cấu hình qua khóa đối chiếu sau khi lưu đủ 80 điểm chấm. Bốn ký tự điểm theo thứ tự độ đúng, độ đủ, ngôn ngữ và bằng chứng. Mã `D` là đạt, `P` một phần, `F` không đạt và `X` không áp dụng. [Phiếu trộn đã chấm](../evaluation/week4/run-02/blind-review-graded.md) · [Điểm gốc theo mã ẩn](../evaluation/week4/run-02/blind-grades.jsonl) · [Khóa đối chiếu](../evaluation/week4/run-02/blind-key.json) · [Metadata chung và SHA-256 trước/sau](../evaluation/week4/run-02/execution.json)

Lệnh sau tái tạo phiếu đã chấm và các số liệu chấm tay từ điểm đã lưu. Với lượt mới, chạy cùng script với `prepare` và thư mục mới, sau đó chấm phiếu trộn và lưu điểm trước khi chạy `finalize`. [Script trộn phiếu và tổng hợp](../evaluation/week4/review.py)

```powershell
.\.venv\Scripts\python.exe evaluation/week4/review.py finalize evaluation/week4/run-02
```
