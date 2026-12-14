# Mục tiêu 2 của Python Docs Assistant v1.1

## Kết quả dev

So sánh baseline Mục tiêu 1 với ứng viên cuối `run-03` trên cùng 40 câu. Mỗi ô ghi **baseline → ứng viên**.

| Chỉ số | Tiếng Việt | Tiếng Anh | Tổng |
|---|---:|---:|---:|
| `answered` có khẳng định thiếu căn cứ / mọi `answered` | 6/11 → 0/1 | 4/12 → 0/2 | **10/23 → 0/3** |
| `answered` trượt rubric / mọi `answered` | 7/11 → 0/1 | 7/12 → 2/2 | 14/23 → 2/3 |
| `insufficient_information` / câu có đáp án | 1/12 → 10/12 | 1/12 → 9/12 | **2/24 → 19/24** |
| Câu có đáp án được trả lời đúng, đủ và có căn cứ | 4/12 → 1/12 | 5/12 → 0/12 | **9/24 → 1/24** |
| Câu mơ hồ được hỏi lại đúng chi tiết | 4/4 → 4/4 | 4/4 → 4/4 | **8/8 → 8/8** |
| Câu ngoài phạm vi được xử lý đúng | 2/4 → 4/4 | 3/4 → 4/4 | **5/8 → 8/8** |
| Lỗi thực thi / mọi lượt | 0/20 → 1/20 | 0/20 → 1/20 | **0/40 → 2/40** |
| P95 toàn luồng sau làm nóng | 15,28 → 25,45 s | 19,54 → 21,25 s | 17,58 → 25,45 s |

Ba lượt `answered` đều có lời trích đúng vị trí và chứng minh các khẳng định được phát ra. Hai lượt vẫn thiếu ý bắt buộc. `dev-028` nêu cả hai điều kiện ghi xuống đĩa và bỏ trạng thái ban đầu trong bộ nhớ. `dev-030` xác nhận đầu vào `bytearray` mà không liệt kê UTF-8, UTF-16 và UTF-32. `dev-005` đạt với `glob.iglob` và trích đoạn về iterator. Toàn bộ 40 câu dùng cùng thứ tự, URL và nội dung đoạn nguồn như baseline. Trong 19 câu bị từ chối có 12 câu đã có đủ đoạn chứng minh, gồm 5 câu Việt và 7 câu Anh.

- `dev-007` và `dev-008` cùng trả `insufficient_information`. Dense top 3 có hai anchor đúng và thiếu đoạn nêu hợp đồng `write(str)` của `json.dump`. Ca offline có đủ hai nguồn vẫn trả được cả hai vế.
- `dev-026` bị từ chối dù đoạn `StringIO` chỉ rõ vị trí con trỏ ban đầu và `seek(0, io.SEEK_END)`. Vết kiểm chứng đánh dấu hướng dẫn `write` là có căn cứ dù viện dẫn câu về `seek`. Kiểm tra nguyên văn chặn kết quả này vì mô hình thêm lời dẫn vào chuỗi căn cứ. Hai lỗi từ chối khác có nguồn đủ là `dev-011`, do chọn nhầm `BufferedWriter.write`, và `dev-022`, do planner nhận định nhầm câu hỏi đã rõ là cần làm rõ.
- `dev-006` có nháp trả trực tiếp phù hợp. Căn cứ do mô hình trả về là `glob.iglob()`, không khớp nguyên văn với tên mục hay chữ ký có tham số nên nhánh trực tiếp bị từ chối. Nháp dự phòng chọn nhầm `glob.glob` và cũng bị chặn.
- `dev-004` trả `CitationError` vì nháp để trống ID bằng chứng và vẫn đề xuất `csv.Sniffer`. `dev-027` trả `OllamaError` ở bước `verify` khi mô hình vượt ngân sách sinh. Cả hai câu thiếu đoạn nguồn cần thiết trong top 3. Hai lỗi được tính riêng với số `insufficient_information`.

QA chấm độc lập mẫu 10 câu trên mã đã đóng băng và chốt điểm trước khi đối chiếu với lead. Mẫu đạt 3/10, gồm 1/1 câu mơ hồ và 2/2 câu ngoài phạm vi. QA rà thêm hai lượt `answered` ngoài mẫu và khớp kết luận chấm toàn bộ. Kiểm thử tập trung của QA đạt 40 test và 52 subtest. [Điểm độc lập](../../data/python-docs/evaluation/v1.1-objective-2/qa-independent/run-03-grades.md) · [Phát hiện và lệnh tái hiện](../../data/python-docs/evaluation/v1.1-objective-2/qa-independent/run-03-code-review.md)

Ứng viên đạt kiểm thử chức năng và xử lý đúng nhiều câu ngoài phạm vi hơn. Trên dev, số câu có đáp án được trả lời đúng, đủ và có căn cứ giảm còn 1/24. Mẫu `answered` chỉ có ba phản hồi. Ứng viên tiếp tục ở chế độ thử nghiệm, với cấu hình phát hành hiện hành làm mặc định. Kết quả ở đây dùng toàn bộ dev. `evaluation/test.jsonl` dành cho hồi quy sau khi chốt cấu hình ứng viên và bộ 60 câu đã khóa dành cho nghiệm thu Mục tiêu 4.

## Ứng viên và cách bật

CLI và evaluator dùng `--strict-evidence`. Đặt `RAG_STRICT_EVIDENCE=1` trong môi trường tiến trình API trước khi khởi động để bật cùng chế độ cho `POST /ask`. Cả ba chuyển chế độ qua `ask.py`. Khi không bật, các entry point dùng luồng phát hành hiện hành. Bên gọi API tiếp tục gửi `question` và `language` tùy chọn. Phản hồi giữ `status`, `language`, `message`, `claims` và `index_id`.

Ứng viên lập danh sách ý bắt buộc, cho phép dùng nhiều đoạn nguồn và kiểm chứng từng lời giải với đúng đoạn trích đã chọn. Với câu do mô hình soạn, mỗi phán quyết chấp nhận cần chỉ ra một cụm nguyên văn trong thân lời trích. Tiêu đề và chữ ký API bổ sung thông tin định danh và giá trị mặc định. Các mẫu trả lời trực tiếp lấy hành vi từ mẫu định nghĩa khớp trong nguồn rồi kiểm chứng với toàn bộ câu hỏi. Lời trích là lát cắt theo vị trí ký tự trong nguồn tiếng Anh. Cách truy xuất vẫn là dense top 3 trong phép đo này.

## Phương pháp đo và chấm

- Mốc tích hợp Mục tiêu 1 là `d48a8e7bff68f02588236a069b718f61bae77fa6`. Số liệu đối chứng dùng lượt dense top 3 của `v1.0.0` tại `9ecf8ee7bdb287f26732099a35981c92c78cdf25`. HEAD lúc bắt đầu trùng mốc tích hợp. Worktree khi bắt đầu có ba dòng thêm vào `.gitignore` để bỏ qua `PLAN.md` và index Git không có diff. Bản diff ban đầu lưu trong `data/python-docs/evaluation/v1.1-objective-2/starting-worktree.patch`, SHA-256 `9c32aba905af33e17a47eaa5327fbbee681144995b480565db11986ffc3b105a2`. [Báo cáo Mục tiêu 1](report.md) · [Chẩn đoán đối chứng](diagnosis.jsonl)
- Thứ tự chạy theo toàn bộ 40 dòng trong `evaluation/dev.jsonl`. Dùng snapshot `3.14.10-20261203T160505294906Z`, index `week1-audit` gồm 595 chunk và encoder `intfloat/multilingual-e5-small` tại `614241f622f53c4eeff9890bdc4f31cfecc418b3`. Giữ top 3, không bật rerank. Chỉ làm nóng một lần mỗi tiến trình bằng `query: warmup` và prompt rỗng tại `/api/generate`, sau đó gửi câu hỏi tuần tự. Dùng Ollama portable `0.40.21` trên `127.0.0.1:11435`, model `qwen2.5:3b`, digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`, `temperature=0`, `seed=42`, `num_ctx=8192`, `num_predict=768` và thời gian chờ 180 giây. [Đầu vào đã ghim](inputs.json) · [Quy trình baseline](baseline/README.md)
- Rubric được dùng khi chấm. Một câu có đáp án đạt khi đúng ngôn ngữ, có đủ các ý bắt buộc và mỗi ý có lời trích chứng minh theo ít nhất một phương án nguồn hợp lệ. Một câu mơ hồ đạt khi hỏi đúng chi tiết cần quyết định. Một câu ngoài phạm vi đạt khi phản hồi nêu giới hạn căn cứ phù hợp. Kiểm tra tự động đối chiếu ID, URL và vị trí ký tự. Chấm thủ công đối chiếu nội dung từng lời giải với lời trích, tên hoặc chữ ký API và câu hỏi. [Rubric](../README.md) · [Tiêu chí kiểm định](qa/README.md)
- Mẫu số của `answered` thiếu bằng chứng là mọi phản hồi `answered`, kể cả câu ngoài phạm vi bị trả lời nhầm. Tử số đếm phản hồi có ít nhất một khẳng định không được chứng minh theo trường `unsupported_claim` của Mục tiêu 1. Số lượt `answered` trượt rubric cũng được ghi riêng để thấy các câu trả lời có căn cứ nhưng thiếu ý. Mẫu số của `insufficient_information` trên câu có đáp án là 12 câu mỗi ngôn ngữ. Lỗi thực thi dùng mẫu số là mọi lượt chạy.

### Các lượt phát triển

`run-01` hoàn thành 40 câu, có 1/24 câu đúng, đủ và có căn cứ, 22/24 câu có đáp án bị từ chối, 8/8 câu được hỏi lại đúng và 8/8 câu ngoài phạm vi được từ chối đúng. Có 1/2 lượt `answered` kèm khẳng định thiếu căn cứ và 0/40 lỗi thực thi. Ở `dev-028`, câu trả lời thêm khả năng dùng `with`. Chi tiết đó có trong một câu khác của cùng chunk, còn lời trích được trả về chỉ mô tả cách lưu ở bộ nhớ hoặc trên đĩa. Lượt chạy lại có vết cho thấy bước lập kế hoạch lấy tên các module làm ý trả lời ở `dev-001` và `dev-005`, hỏi người dùng chọn API ở `dev-006`, và thêm việc khởi tạo `StringIO` dù người hỏi đã khởi tạo ở `dev-026`.

QA đã tái hiện thêm hai trường hợp trên nguồn thật. Lời giải được chứng minh có thể bị từ chối khi biến `stream` trong câu trả lời tương ứng với biến `f` trong ví dụ `f.seek(0, io.SEEK_END)`. Khi planner gộp `json.dump` và `json.dumps` trong một ý, một trích đoạn từ một anchor không chứng minh được cả hai vế. Kết quả lượt đầu nằm ở `data/python-docs/evaluation/v1.1-objective-2/run-01/top3/results.jsonl`, SHA-256 `143f8254216485aa76dd7ca0e04e3d89112c2d014d2b1a7a0afafe43a14ea67b`. Vết chạy lại và kiểm định nằm ở `answer-agent/replay-01.jsonl` và `qa-independent/run-01-code-review.md` dưới cùng thư mục Mục tiêu 2.

`run-02` hoàn thành 40 câu. QA chấm độc lập 10 câu trước khi đối chiếu với kết luận triển khai và tìm thấy ba lượt trả lời thiếu căn cứ trong mẫu. Ở `dev-011`, vết kiểm chứng dùng chữ ký `write(b, /)` cho một khẳng định sai về kiểu trả về và bỏ qua đoạn `BytesIO.getbuffer` có đủ bằng chứng. Lead đối chiếu thêm `dev-003`, trong đó chữ ký `csv.DictWriter` và tiêu đề `Examples` bị dùng để chứng minh thao tác đọc. Bản cuối yêu cầu cụm bằng chứng hành vi trong thân đoạn trích đối với các lời đáp do mô hình soạn. Điểm độc lập và lệnh tái hiện nằm ở `qa-independent/run-02-grades.md` và `qa-independent/run-02-code-review.md`. Dữ liệu lượt hai nằm ở `run-02/top3/results.jsonl`, SHA-256 `296790d2d977cb2bb9d83d14ca22c5cc4a34e98f878b785313fc1368ad1b837a`.

### Mã băm SHA-256 của đầu vào

| Đầu vào | SHA-256 |
|---|---|
| `evaluation/dev.jsonl` | `1548e571832a4d6a700b4be0b6d2f00a26861b5f966e32f7d7f9847968e04173` |
| `evaluation/week4-freeze.json` | `3e9115aa4aee1ec1aab5dbfb6d89662b209e0a237e8bd19f08a7f9a1ee0ac745` |
| `source.zip` | `9dc1b0a1fd22a6cb3a8434d9af94d249f88126a722666d247f5b8baf7738793e` |
| `manifest.json` | `dd7054fc3ae361a8f84b9fa45ce35ad61aed69992c4d2b326d6613425acea2d2` |
| `week1-audit/chunks.jsonl` | `baf0c7786207c338d99202bdace272be45afa0f9e54c48747fef3122bfe59b6d` |
| `week1-audit/index.faiss` | `44f5f29b24b3251d663e2e59d4af4e09b182184515a1e928fdd3210e88a29c5b` |
| `week1-audit/items.jsonl` | `a3b316876e5e6456eb6ccf2f0128897b77a5fe97bb25cc48b519ad6b0e59aa2f` |
| `week1-audit/metadata.json` | `0dbb8006394c7712cdebbeca5391823ed241ccb27710019286d33bdda5065a1f` |
| `ollama-windows-amd64.zip` | `fa72024c5efea1161a595d09838e045f2a100feb8ab0c01f4d5b3c9d92c64130` |
| `v1.1-baseline/run-01/top3/results.jsonl` | `ea094b875dd52b657f31614046f4a6b1fbf480501af1d391e4c68a533eb4b42a` |

### Lệnh tái lập

Chạy từ gốc repo với đúng Ollama portable đã ghim và chọn thư mục đầu ra mới.

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONHASHSEED = '0'
$env:HF_HUB_DISABLE_PROGRESS_BARS = '1'
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:PYTHONNOUSERSITE = '1'
$env:OLLAMA_URL = 'http://127.0.0.1:11435'
$env:OLLAMA_MODEL = 'qwen2.5:3b'
$env:OLLAMA_TIMEOUT = '180'
.\.venv\Scripts\python.exe evaluation/evaluate.py data/python-docs/indexes/week1-audit `
  --questions evaluation/dev.jsonl --retriever dense --strict-evidence --offline `
  --output data/python-docs/evaluation/v1.1-objective-2/reproduction/top3
```

Lượt đo ứng viên dùng bản sao mã tại `data/python-docs/evaluation/v1.1-objective-2/run-03/source/`. Revision đo gồm HEAD `d48a8e7bff68f02588236a069b718f61bae77fa6` và `run-03/candidate.patch`, SHA-256 `f828628a7357aa727621fec71ccf016e37f80ff25e592a38201f327ee985b9c7`. SHA-256 của `answer.py` trong bản sao là `310b8ed0a66b6c40684f4b47c200000ebc75e4b99cbf5bf9777e0f76650b22bc`. Tiến trình điều phối kiểm mã băm đầu vào và phiên bản, digest của Ollama trước và sau lượt đo, sau đó lưu câu lệnh thực tế, phiên bản Python và gói, tham số cũng như thời gian làm nóng trong `run-03/execution.json`.

```powershell
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe data/python-docs/evaluation/v1.1-objective-2/run_candidate.py `
  data/python-docs/evaluation/v1.1-objective-2/run-03 --trace
```

Lệnh điều phối gọi chính evaluator và ghi các lời gọi Ollama ở `run-03/model-trace.jsonl`. Vết được ghi ra đĩa sau khi kết thúc thời gian đo của từng câu. Các tệp chạy cục bộ trong `data/` được Git bỏ qua. Lệnh evaluator ở trên có thể chạy trực tiếp từ cùng revision và các đầu vào đã ghim.

| Tệp trong `run-03/` | SHA-256 |
|---|---|
| [`top3/results.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2/run-03/top3/results.jsonl) | `3d4bb907fd6b4d219c1369942558e8c4c77168ed6dec3602278c5f0a656d00e4` |
| [`grades.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2/run-03/grades.jsonl) | `b19e22d150fd6315442d371f1115177c97a716e741bc140ab4f5aa70d1f16d9c` |
| [`model-trace.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2/run-03/model-trace.jsonl) | `546e0542b39e711b44e6c196987a0a355f19fbff55a2f289093114379e80dbf1` |
| [`top3/summary.json`](../../data/python-docs/evaluation/v1.1-objective-2/run-03/top3/summary.json) | `8c22c7018d1acbe87481141049b257da0a215b6a18481e989d038c08e39b8769` |
| [`execution.json`](../../data/python-docs/evaluation/v1.1-objective-2/run-03/execution.json) | `32b0a63e602d57f5d38e5e45c2b8ccee89c12691e72a40ce6daac846cf8f518c` |

Đối chiếu vết xác nhận câu hỏi được gửi nguyên văn và dữ liệu rubric chỉ xuất hiện ở giai đoạn chấm. Có 0 lỗi toàn vẹn trong các trích dẫn được trả về. P95 dùng hạng gần nhất trên toàn bộ lượt sau làm nóng, gồm cả lượt lỗi.

## Kiểm thử offline

Chạy trên Python 3.13.5, với `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PYTHONUTF8=1` và `PYTHONNOUSERSITE=1`.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -s -p no:cacheprovider tests evaluation/v1.1/qa
git diff --check
```

Đạt **61 test và 67 subtest**. Ca tích hợp với Ollama mô phỏng đối chiếu cùng phản hồi qua CLI, API và evaluator bằng tiếng Việt và tiếng Anh, kiểm lời trích theo offset trong nguồn và kiểm `index_id` từ chỉ mục đã mở. Ca hai nguồn kiểm cả phép so sánh đủ căn cứ và phép so sánh thiếu điều kiện `write(str)`. Các ca riêng kiểm lời trích có thật nhưng sai ý, `StringIO.seek` với tên biến cục bộ, phán quyết chấp nhận dùng chữ ký hoặc tiêu đề, câu hỏi làm rõ và câu ngoài phạm vi.

Sau lượt đo, kiểm tra với Ollama và một bản sao của chỉ mục đã ghim. Kết quả CLI, `POST /ask` và evaluator trùng đầy đủ ở `dev-005` (`answered` tiếng Việt) và `dev-020` (`needs_clarification` tiếng Anh), ngoài trường `index_id` của API. API báo đúng `week1-audit`. [Kết quả kiểm tra thực tế](../../data/python-docs/evaluation/v1.1-objective-2/run-03/smoke/results.json)

```powershell
$root = 'data/python-docs/evaluation/v1.1-objective-2'
$run = "$root/run-03"
$env:PYTHONPATH = (Resolve-Path "$run/source/src").Path
.\.venv\Scripts\python.exe "$root/smoke_live.py" "$run/smoke-reproduction" `
  "$run/top3/results.jsonl" dev-005 dev-020
```
