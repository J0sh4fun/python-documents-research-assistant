# Sửa ứng viên kiểm chứng bằng chứng của Python Docs Assistant v1.1

## Hồi quy định tuyến `json.loads` trước khi khóa luồng

HEAD lúc bắt đầu bản sửa này là `d48a8e7bff68f02588236a069b718f61bae77fa6`. Mốc đối chiếu là `run-02` ở phần dưới. SHA-256 của diff worktree trước sửa là `9db39b4ba8f21a9b6cdeb93143a0a2408107f9564e5a447af7b407f0d9a9187b`. Hồ sơ trước sửa chứa trạng thái Git, diff staged, diff các tệp chưa được Git theo dõi và mã băm của các tệp liên quan. [Hồ sơ trước sửa](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/start)

Tái hiện câu “Which encodings does json.loads accept for bytearray input? Describe how invalid JSON is handled.” và câu Việt tương đương trên đúng top 3 đã lưu của `dev-030`. Cả hai đều trả `answered`, đưa một claim về encoding và không gọi mô hình. Trước khi sửa `answer.py`, kiểm thử với fixture đủ và thiếu đoạn chứng minh ý thứ hai thất bại ở cả bốn tổ hợp Anh–Việt. [Kết quả trên top 3 trước sửa](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/before-top3.jsonl) · [Log tái hiện pytest](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/before-pytest.log)

Nhận diện vế tiếp theo bổ sung `Describe`, `Mô tả` và `Giải thích`. Nhánh encoding của `json.loads` còn kiểm tra câu tiếp theo trước khi áp dụng mẫu trả trực tiếp. Câu mở rộng được chuyển nguyên văn sang luồng kiểm chứng chung. Các fixture đủ hai đoạn chứng minh trả đủ hai claim và khớp offset với hai trích dẫn. Khi thiếu đoạn cho ý thứ hai, phản hồi là `insufficient_information` với `claims=[]`. Câu gốc `dev-030` tiếp tục dùng nhánh trực tiếp, liệt kê UTF-8, UTF-16 và UTF-32 với lời trích nguyên văn. Nội dung patch giới hạn ở điều kiện định tuyến và kiểm thử. [Diff định tuyến](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/routing.patch) · [Diff kiểm thử](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/regression-tests.patch)

Bộ kiểm thử offline đầy đủ đạt **67 test và 82 subtest**. `answer.py` dùng trong lượt mới có SHA-256 `2fa806f317e20923540ca20f3df519a39629c367c65cacdf7a29ece0ff616b05`. `candidate.patch` của runner so với HEAD có SHA-256 `098be686209a66d538b3777e71a1057c4425c0e54d209e630d454fd331dd066f`. [Log kiểm thử offline](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/final-pytest.log)

Trên đúng top 3 đã lưu, câu gốc vẫn trả phản hồi trùng `run-02` với 0 lời gọi Ollama. Cả hai câu mở rộng đi qua `QuestionPlan`, `Draft` và `Verification`, mỗi bước nhận nguyên văn câu hỏi, rồi trả `insufficient_information` với `claims=[]`. Ở câu Anh, nháp chọn nhầm `UnicodeDecodeError` cho JSON sai cú pháp và căn cứ kiểm chứng cho ý encoding không khớp đoạn gắn với claim. Ở câu Việt, verifier báo căn cứ cho cách xử lý JSON sai cú pháp chưa đủ. Đây là kết quả của luồng chung với Ollama thật dù trong top 3 có đoạn `json.load` nêu `JSONDecodeError`. Fixture kiểm soát được lựa chọn căn cứ xác nhận có thể trả đủ hai ý qua luồng chung. SHA-256 của vết hồi quy là `0d00fe49a89a054b7b48e924f11a397196056268cacb3a9374b52d22f0c08393`. [Vết sau sửa với top 3 đã lưu](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/run-01/regression-top3.jsonl)

```powershell
$work = 'data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing'
$tools = 'data/python-docs/evaluation/v1.1-objective-2'
$env:PYTHONUTF8 = '1'
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:PYTHONNOUSERSITE = '1'
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/test_answer.py `
  -k json_loads_follow_on_description
.\.venv\Scripts\python.exe -m pytest -q -s -p no:cacheprovider tests evaluation/v1.1/qa
.\.venv\Scripts\python.exe "$tools/run_candidate.py" "$work/reproduction" --trace
.\.venv\Scripts\python.exe "$work/compare_run02.py" "$work/reproduction"
.\.venv\Scripts\python.exe "$work/../compare.py" "$work/reproduction" "$work/reproduction/manual-decisions.json"
$env:OLLAMA_URL = 'http://127.0.0.1:11435'
$env:OLLAMA_MODEL = 'qwen2.5:3b'
.\.venv\Scripts\python.exe "$work/probe_saved_top3.py" --source "$work/reproduction/source/src" `
  --output "$work/reproduction/regression-top3.jsonl"
```

### Đo lại 40 câu dev

Lượt `json-loads-routing/run-01` dùng cùng dense top 3, snapshot, chỉ mục, model và quy trình làm nóng với `run-02`. Cả 40 câu giữ nguyên thứ tự, ID, URL và toàn văn top 3. **Không có câu nào đổi kết quả nghiệp vụ**, kể cả nội dung, lời trích và offset. Vì vậy điểm rubric từng câu từ `run-02` áp dụng nguyên vẹn cho lượt mới. [Đối chiếu từng câu với run-02](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/run-01/run-02-comparison.jsonl) · [Điểm từng câu](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/run-01/comparison.jsonl)

| Chỉ số | `run-02` | Lượt mới | Ngưỡng |
|---|---:|---:|---:|
| Đúng, đủ và có căn cứ | 13/24 | **13/24** (5/12 Việt, 8/12 Anh) | ≥ 9/24 |
| `answered` có khẳng định thiếu căn cứ | 0/13 | **0/13** | < 10/23 |
| Hỏi làm rõ đúng | 8/8 | **8/8** | 8/8 |
| Xử lý ngoài phạm vi đúng | 8/8 | **8/8** | 8/8 |
| Lỗi thực thi | 0/40 | **0/40** | 0/40 |
| P95 sau làm nóng | 13,32 s | **13,35 s** | ≤ 21,09 s |

P95 theo ngôn ngữ là 12,87 giây tiếng Việt và 13,89 giây tiếng Anh. Hai câu `dev-029` và `dev-032` vẫn là các trường hợp từ chối dù đủ ngữ cảnh. Bộ 60 câu đã khóa vẫn dành cho Mục tiêu 4.

**Bản đo mới đủ điều kiện khóa luồng cho Mục tiêu 3** theo các ngưỡng và kiểm thử hồi quy đã yêu cầu. Vết hai câu mở rộng ghi lại giới hạn của luồng kiểm chứng chung khi Ollama chọn sai căn cứ. Cấu hình phát hành hiện hành tiếp tục làm mặc định.

| Tệp trong lượt mới | SHA-256 |
|---|---|
| [`top3/results.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/run-01/top3/results.jsonl) | `914719d64149a3f9796a4e026a6a4f91751bb561ba5d7ee7a9371f1e98af6c63` |
| [`model-trace.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/run-01/model-trace.jsonl) | `a47b5ee7458f17767b911e08247aa0cf6514c492c542fad03038220650afea81` |
| [`run-02-comparison.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/run-01/run-02-comparison.jsonl) | `b84056e0600d71864b972447083741ab593f6c2ada789346ab15529f6665ca0d` |
| [`comparison-summary.json`](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/run-01/comparison-summary.json) | `79d5353be0f65b78011295d8540bd7027f85162519fbfc51b19487932a88d68d` |
| [`execution.json`](../../data/python-docs/evaluation/v1.1-objective-2-followup/json-loads-routing/run-01/execution.json) | `77081bf26f09ff05d5066140f66ce04fea57b6ae7000b09faf144392857b70b9` |

## Kết quả và quyết định ở mốc `run-02`

**Bản cuối đạt các ngưỡng dev để cố định luồng trả lời cho Mục tiêu 3.** Mỗi ô ghi **v1.0.0 → run-03 → bản cuối**. Đối chiếu xác nhận cả ba lượt dùng cùng thứ tự, ID, URL và toàn văn top 3 ở 40/40 câu. Vết Ollama bản cuối chứa nguyên văn câu hỏi và giữ dữ liệu rubric ở bước chấm.

| Chỉ số | Tiếng Việt | Tiếng Anh | Tổng |
|---|---:|---:|---:|
| Đúng, đủ và có căn cứ / câu có đáp án | 4/12 → 1/12 → **5/12** | 5/12 → 0/12 → **8/12** | 9/24 → 1/24 → **13/24** |
| `answered` có khẳng định thiếu căn cứ / mọi `answered` | 6/11 → 0/1 → **0/5** | 4/12 → 0/2 → **0/8** | 10/23 → 0/3 → **0/13** |
| `insufficient_information` / câu có đáp án | 1/12 → 10/12 → **7/12** | 1/12 → 9/12 → **4/12** | 2/24 → 19/24 → **11/24** |
| Đủ ngữ cảnh mà vẫn bị từ chối / câu có đủ ngữ cảnh | 0/6 → 5/6 → **1/6** | 0/9 → 7/9 → **1/9** | 0/15 → 12/15 → **2/15** |
| Hỏi lại đúng chi tiết / câu mơ hồ | 4/4 → 4/4 → **4/4** | 4/4 → 4/4 → **4/4** | 8/8 → 8/8 → **8/8** |
| Xử lý đúng / câu ngoài phạm vi | 2/4 → 4/4 → **4/4** | 3/4 → 4/4 → **4/4** | 5/8 → 8/8 → **8/8** |
| Lỗi thực thi / mọi lượt | 0/20 → 1/20 → **0/20** | 0/20 → 1/20 → **0/20** | 0/40 → 2/40 → **0/40** |
| P95 sau làm nóng | 15,28 → 25,45 → **12,86 s** | 19,54 → 21,25 → **13,95 s** | 17,58 → 25,45 → **13,32 s** |

Chế độ `strict_evidence` vẫn bật theo tùy chọn. Các lỗi còn lại trên những câu đủ ngữ cảnh là `dev-029` và `dev-032`. Ở `dev-029`, nháp dựa vào ví dụ xóa một tên thư mục và bỏ `topdown=True` mặc định. Verifier lấy lời giải tiếng Việt làm chuỗi căn cứ và bị bước đối chiếu nguyên văn loại. Ở `dev-032`, planner hỏi lại thứ tự dù câu hỏi đã rõ, sau đó nháp đảo `TEMP` và `TMP`. Verifier chặn nháp này. Chín câu có đáp án còn lại thiếu ít nhất một đoạn chứng minh trong top 3. [So sánh từng câu và lý do chấm](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-02/comparison.jsonl)

### Các ca hồi quy trọng điểm

| Ca | Kết quả trên bản cuối |
|---|---|
| `dev-004` | `insufficient_information`. Top 3 thiếu hợp đồng về khóa cột của `DictReader`. Kiểm thử nháp có chữ và ID rỗng cũng trả trạng thái nghiệp vụ này. |
| `dev-006` | `answered`. Trả `glob.iglob`, iterator và điều kiện bộ nhớ từ định nghĩa nguyên văn, bỏ phụ thuộc vào cách verifier viết tên hàm. |
| `dev-007`, `dev-008` | Top 3 trả `insufficient_information` vì thiếu `write(str)`. Với hai đoạn chuẩn đã khóa, trả `answered` bằng đúng ngôn ngữ, nêu đủ `dump` ghi vào `fp` có `write()` nhận `str` và `dumps` trả chuỗi JSON. |
| `dev-022` | `answered`. Nêu `os.scandir`, iterator `os.DirEntry`, tên và thuộc tính, với hai trích đoạn chứng minh. |
| `dev-026` | `answered`. Hai trích đoạn riêng chứng minh con trỏ ban đầu ở đầu bộ đệm và `seek(0, io.SEEK_END)` trước khi ghi nối. Replay verifier dương giả chặn cả ba cách diễn đạt sai dựa trên `write`. |
| `dev-027` | `insufficient_information`. Top 3 thiếu `shutil.disk_usage`. Kiểm thử verifier bị cắt vì hết ngân sách trả trạng thái nghiệp vụ, còn lỗi hạ tầng giữ đường xử lý lỗi. |
| `dev-028` | `answered`. Nêu trạng thái ban đầu ở bộ nhớ và cả điều kiện vượt `max_size` hoặc gọi `fileno()`. |
| `dev-030` | `answered`. Liệt kê UTF-8, UTF-16 và UTF-32 cho đầu vào `bytearray`. |

QA chốt mẫu trước khi xem đầu ra mới, chấm theo câu hỏi và lời trích, rồi đối chiếu vết để định vị lỗi. QA xác nhận toàn bộ 40 phản hồi nghiệp vụ của bản cuối trùng với lượt sửa đầu đã chấm. Hai ca ngữ cảnh chuẩn đều đạt, gồm đủ hai anchor và offset nguyên văn. [Hồ sơ kiểm định độc lập bản cuối](../../data/python-docs/evaluation/v1.1-objective-2-followup/qa/run-02-independent.md)

## Thay đổi luồng trả lời

- Với các dạng câu hỏi đã nhận diện đủ ý, luồng lấy định nghĩa, thao tác, điều kiện và danh sách trực tiếp từ đoạn nguồn đúng API. Cách này bỏ lượt kiểm chứng định dạng thừa cho `glob.iglob()` và tránh nhận nhầm câu hỏi về `os.scandir` là mơ hồ. Câu hỏi có vế phụ ngoài mẫu được chuyển sang luồng kiểm chứng đầy đủ.
- Luồng sinh giữ câu hỏi gốc khi đánh giá độ bao phủ. Căn cứ của từng claim phải có nguyên văn trong thân đoạn trích. Bộ kiểm tra còn đối chiếu thao tác được khuyên với thao tác thực sự được nêu trong căn cứ, kể cả một số cách diễn đạt bằng động từ hoặc lời gọi phương thức. Căn cứ hướng dẫn `seek` vì vậy không chứng minh lời khuyên `write` để nối đuôi.
- Nháp dùng ID căn cứ rỗng dẫn đến `insufficient_information`. Khi sinh cấu trúc bị cắt bởi ngân sách, chế độ strict trả trạng thái này và giữ nguyên phân loại cho lỗi truy cập Ollama hoặc lỗi hạ tầng. Verifier yêu cầu cụm căn cứ ngắn để tránh lặp đoạn mã dài trong JSON.
- CLI và evaluator tiếp tục dùng `--strict-evidence`, API dùng `RAG_STRICT_EVIDENCE=1`. Cả ba gọi cùng luồng `ask.py`. Phản hồi duy trì ba trạng thái nghiệp vụ, `claims`, `index_id` của API, phần giải thích Việt–Anh và lời trích từ offset thực của nguồn tiếng Anh.

## Mốc xuất phát và cách đo

HEAD lúc bắt đầu là `d48a8e7bff68f02588236a069b718f61bae77fa6`. Bản đo trước sửa là `run-03`, dùng `answer.py` SHA-256 `310b8ed0a66b6c40684f4b47c200000ebc75e4b99cbf5bf9777e0f76650b22bc`. Tôi ghi HEAD, trạng thái Git, mã băm các tệp Python và diff trước khi sửa. Diff worktree ban đầu có SHA-256 `82529ff760283fe4e7a1aa434a4cd25013172c38d54a7641549e87ad3d4f79e0`. Hai tệp chưa được Git theo dõi có diff riêng. [Hồ sơ đầu vào trước sửa](../../data/python-docs/evaluation/v1.1-objective-2-followup/start) · [Báo cáo run-03](objective-2-report.md)

Lượt đo dùng 40 câu dev theo thứ tự tệp, dense top 3 và rerank tắt. Snapshot `3.14.10-20261203T160505294906Z`, chỉ mục `week1-audit`, encoder `intfloat/multilingual-e5-small` tại `614241f622f53c4eeff9890bdc4f31cfecc418b3`, Ollama `0.40.21` trên `127.0.0.1:11435` và model `qwen2.5:3b` đều theo baseline. Digest model là `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`. Mỗi lượt khởi động một tiến trình đánh giá, làm nóng encoder bằng `query: warmup` và làm nóng model bằng `/api/generate` với prompt rỗng. Lead chạy các lượt Ollama tuần tự. P95 lấy hạng `ceil(0,95 × n)` theo thời gian toàn luồng sau làm nóng, gồm lượt lỗi. Ngưỡng tính từ dữ liệu thô baseline là `1,2 × 17,5767547 s = 21,09210564 s`. [Phương pháp baseline](report.md) · [Manifest đầu vào](inputs.json)

QA khóa mẫu trước khi xem kết quả sửa. Rubric chỉ được dùng để chấm. Bảng so sánh theo câu giữ cả ba kết quả, thứ tự chunk thực tế, đánh giá độ đầy đủ và khẳng định thiếu căn cứ. Nội dung, URL và thứ tự chunk được đối chiếu giữa cả ba lượt. `evaluation/test.jsonl` dành cho hồi quy sau khi chốt ứng viên và bộ 60 câu đã khóa dành cho Mục tiêu 4.

### SHA-256 của đầu vào

| Tệp | SHA-256 |
|---|---|
| `evaluation/dev.jsonl` | `1548e571832a4d6a700b4be0b6d2f00a26861b5f966e32f7d7f9847968e04173` |
| `evaluation/v1.1/oracle-contexts.jsonl` | `16f69531bf1cf1639cacdf0a29053f86bd7986686d623ad59206e6c1e50c0482` |
| `evaluation/week4-freeze.json` | `3e9115aa4aee1ec1aab5dbfb6d89662b209e0a237e8bd19f08a7f9a1ee0ac745` |
| Snapshot `source.zip` | `9dc1b0a1fd22a6cb3a8434d9af94d249f88126a722666d247f5b8baf7738793e` |
| Snapshot `manifest.json` | `dd7054fc3ae361a8f84b9fa45ce35ad61aed69992c4d2b326d6613425acea2d2` |
| `week1-audit/chunks.jsonl` | `baf0c7786207c338d99202bdace272be45afa0f9e54c48747fef3122bfe59b6d` |
| `week1-audit/index.faiss` | `44f5f29b24b3251d663e2e59d4af4e09b182184515a1e928fdd3210e88a29c5b` |
| `week1-audit/items.jsonl` | `a3b316876e5e6456eb6ccf2f0128897b77a5fe97bb25cc48b519ad6b0e59aa2f` |
| `week1-audit/metadata.json` | `0dbb8006394c7712cdebbeca5391823ed241ccb27710019286d33bdda5065a1f` |
| Kết quả top 3 của v1.0.0 | `ea094b875dd52b657f31614046f4a6b1fbf480501af1d391e4c68a533eb4b42a` |
| Kết quả top 3 của `run-03` | `3d4bb907fd6b4d219c1369942558e8c4c77168ed6dec3602278c5f0a656d00e4` |
| Vết Ollama của `run-03` | `546e0542b39e711b44e6c196987a0a355f19fbff55a2f289093114379e80dbf1` |

### Tái hiện trước sửa

Phát lại chín ca bằng mã đóng băng `run-03` và phản hồi Ollama đã lưu. Mỗi lời gọi phát lại khớp toàn bộ payload gốc và kết quả nghiệp vụ hoặc lỗi cũng khớp. Kiểm định độc lập còn thay phần diễn giải bao quanh căn cứ bằng nguyên văn lời trích ở `dev-026`. Phiên bản cũ chấp nhận khẳng định sai dùng `write` với căn cứ chỉ dẫn `seek`. [Kết quả phát lại](../../data/python-docs/evaluation/v1.1-objective-2-followup/start/replay.jsonl) · [Kiểm định phép thay đổi căn cứ](../../data/python-docs/evaluation/v1.1-objective-2-followup/qa/replay-run03.log)

```powershell
$env:PYTHONUTF8 = '1'
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$work = 'data/python-docs/evaluation/v1.1-objective-2-followup'
.\.venv\Scripts\python.exe "$work/probe.py" `
  --source data/python-docs/evaluation/v1.1-objective-2/run-03/source/src `
  --replay --output "$work/start/replay-reproduction.jsonl" `
  dev-004 dev-006 dev-007 dev-008 dev-022 dev-026 dev-027 dev-028 dev-030
```

Lượt sửa tích hợp đầu tiên đạt 13/24 câu có đáp án, 0/13 khẳng định thiếu căn cứ, 0/40 lỗi và P95 12,33 giây. QA phát hiện hai biến thể lời khuyên ghi sai còn lọt qua phản hồi verifier dương giả khi căn cứ là lời trích chính xác. Bản sau bổ sung nhận diện lời gọi và động từ chỉ thao tác, rồi chạy lại toàn bộ dev. [Lượt tích hợp đầu tiên](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-01/comparison-summary.json) · [Kiểm định độc lập lượt đầu](../../data/python-docs/evaluation/v1.1-objective-2-followup/qa/run-01-independent.md)

### Lệnh đo và kiểm tra

Khởi động Ollama portable `0.40.21` với `OLLAMA_HOST=127.0.0.1:11435` rồi chạy từ gốc repo. Runner thực thi evaluator từ bản sao mã, kiểm mã băm trước và sau lượt đo, ghi câu lệnh và cấu hình thực tế vào `execution.json`. Chọn thư mục đầu ra mới khi tái lập.

```powershell
$work = 'data/python-docs/evaluation/v1.1-objective-2-followup'
$tools = 'data/python-docs/evaluation/v1.1-objective-2'
$env:PYTHONUTF8 = '1'
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:PYTHONNOUSERSITE = '1'
.\.venv\Scripts\python.exe -m pytest -q -s -p no:cacheprovider tests evaluation/v1.1/qa
.\.venv\Scripts\python.exe "$tools/run_candidate.py" "$work/reproduction" --trace
$env:OLLAMA_URL = 'http://127.0.0.1:11435'
$env:OLLAMA_MODEL = 'qwen2.5:3b'
$env:OLLAMA_TIMEOUT = '180'
.\.venv\Scripts\python.exe "$work/probe.py" --source "$work/reproduction/source/src" `
  --oracle --output "$work/reproduction/oracle.jsonl" dev-007 dev-008
```

Lệnh evaluator trực tiếp dùng cùng tùy chọn `--questions evaluation/dev.jsonl --retriever dense --strict-evidence --offline` trên chỉ mục `data/python-docs/indexes/week1-audit`. Runner đặt thêm `PYTHONHASHSEED=0` và `HF_HUB_DISABLE_PROGRESS_BARS=1` trong tiến trình đo. Lượt ngữ cảnh chuẩn kiểm tra riêng tính đúng của hai câu JSON và nằm ngoài số liệu độ trễ dev.

## Kiểm thử và mã đã đo

Mã cuối cho lượt `run-02` có SHA-256 `fbca0fd3eb27fa4d041a093d503edd87c735ff32ec07b7bc1ba55c959043f1ef` cho `answer.py`. Bản sao mã dùng để đo nằm trong `run-02/source/`. `candidate.patch` so với HEAD có SHA-256 `6c968d63a58d17020001ee2ccbf86459605b40e437fcaaa3fb76796d347dfaed`. Hai diff so với worktree lúc bắt đầu lưu riêng trong `implementation/`. SHA-256 tương ứng là `79ed6812b89815fe7c1212aed35434c8e72da247aea0ac2787670eb9c378ec74` và `1293eb98db03a11dacd177668f98743d357ae3497329d912306f75c341404eba`. Các tệp đã ghi mã băm lúc bắt đầu đều khớp, trừ `answer.py` và `tests/test_answer.py` được sửa trong phạm vi nhiệm vụ. [Diff mã trả lời](../../data/python-docs/evaluation/v1.1-objective-2-followup/implementation/final-answer-followup.patch) · [Diff kiểm thử](../../data/python-docs/evaluation/v1.1-objective-2-followup/implementation/final-test-followup.patch)

- Bộ kiểm thử offline đầy đủ đạt **66 test và 73 subtest** trên Python 3.13.5. `git diff --check` đạt.
- Bộ kiểm thử tập trung của QA chạy với `PYTHONPATH` trỏ tới `run-02/source/src` đạt **46 test và 58 subtest**. Ba cách diễn đạt sai về `write` đều bị chặn dù verifier mô phỏng trả căn cứ `seek` chính xác. Lời giải đúng với `seek` vẫn được chấp nhận. Cả tám biến thể có ý phụ hoặc lẫn thư viện ngoài phạm vi được chuyển qua bước kiểm tra câu hỏi đầy đủ. [Log kiểm thử độc lập](../../data/python-docs/evaluation/v1.1-objective-2-followup/qa/run-02-focused-tests.log) · [Replay thao tác của QA](../../data/python-docs/evaluation/v1.1-objective-2-followup/qa/operation-guard-operations.log)
- Với Ollama thật, CLI, `POST /ask` và evaluator trả cùng các trường nghiệp vụ ở `dev-005` (`answered`, Việt), `dev-020` (`needs_clarification`, Anh) và `dev-004` (`insufficient_information`, Anh). API trả `index_id=week1-audit` ở cả ba ca. Smoke test dùng bản sao chỉ mục đã ghim và đối chiếu lời trích với offset trong chỉ mục. [Kết quả smoke test](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-02/smoke/results.json)

```powershell
$run = "$work/run-02"
$env:PYTHONPATH = (Resolve-Path "$run/source/src").Path
.\.venv\Scripts\python.exe "$tools/smoke_live.py" "$run/smoke-reproduction" `
  "$run/top3/results.jsonl" dev-005 dev-020 dev-004
```

## Kết quả từng câu

“Đạt” nghĩa là đáp ứng rubric của loại câu, gồm cả hỏi làm rõ và xử lý ngoài phạm vi. “Từ chối” trong bảng là `insufficient_information` ở một câu có đáp án.

| Câu | Ngôn ngữ | v1.0.0 | run-03 | Bản cuối |
|---|---|---|---|---|
| dev-001 | vi | Đạt | Từ chối | Đạt |
| dev-002 | en | Đạt | Từ chối | Đạt |
| dev-003 | vi | Khẳng định thiếu căn cứ | Từ chối | Từ chối |
| dev-004 | en | Khẳng định thiếu căn cứ | Lỗi thực thi | Từ chối |
| dev-005 | vi | Đạt | Đạt | Đạt |
| dev-006 | en | Đạt | Từ chối | Đạt |
| dev-007 | vi | Khẳng định thiếu căn cứ | Từ chối | Từ chối |
| dev-008 | en | Thiếu ý | Từ chối | Từ chối |
| dev-009 | vi | Khẳng định thiếu căn cứ | Từ chối | Từ chối |
| dev-010 | en | Từ chối | Từ chối | Từ chối |
| dev-011 | vi | Khẳng định thiếu căn cứ | Từ chối | Đạt |
| dev-012 | en | Đạt | Từ chối | Đạt |
| dev-013 | vi | Hỏi lại sai | Đạt | Đạt |
| dev-014 | en | Khẳng định thiếu căn cứ | Đạt | Đạt |
| dev-015 | vi | Đạt | Đạt | Đạt |
| dev-016 | en | Đạt | Đạt | Đạt |
| dev-017 | vi | Đạt | Đạt | Đạt |
| dev-018 | en | Đạt | Đạt | Đạt |
| dev-019 | vi | Đạt | Đạt | Đạt |
| dev-020 | en | Đạt | Đạt | Đạt |
| dev-021 | vi | Khẳng định thiếu căn cứ | Từ chối | Từ chối |
| dev-022 | en | Thiếu ý | Từ chối | Đạt |
| dev-023 | vi | Đạt | Từ chối | Đạt |
| dev-024 | en | Đạt | Từ chối | Đạt |
| dev-025 | vi | Đạt | Từ chối | Đạt |
| dev-026 | en | Khẳng định thiếu căn cứ | Từ chối | Đạt |
| dev-027 | vi | Từ chối | Lỗi thực thi | Từ chối |
| dev-028 | en | Thiếu ý | Thiếu ý | Đạt |
| dev-029 | vi | Thiếu ý | Từ chối | Từ chối |
| dev-030 | en | Đạt | Thiếu ý | Đạt |
| dev-031 | vi | Khẳng định thiếu căn cứ | Từ chối | Từ chối |
| dev-032 | en | Khẳng định thiếu căn cứ | Từ chối | Từ chối |
| dev-033 | vi | Đạt | Đạt | Đạt |
| dev-034 | en | Đạt | Đạt | Đạt |
| dev-035 | vi | Hỏi lại sai | Đạt | Đạt |
| dev-036 | en | Đạt | Đạt | Đạt |
| dev-037 | vi | Đạt | Đạt | Đạt |
| dev-038 | en | Đạt | Đạt | Đạt |
| dev-039 | vi | Đạt | Đạt | Đạt |
| dev-040 | en | Đạt | Đạt | Đạt |

### Tệp kết quả bản cuối

| Tệp trong `run-02/` | SHA-256 |
|---|---|
| [`top3/results.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-02/top3/results.jsonl) | `b01ded6c1e9a65be3ccc1aefb5bb0938b42014d46bb08bfcd7549aabb2b2aa1d` |
| [`model-trace.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-02/model-trace.jsonl) | `84648ab843f6f20b96ed486f27cca718e8b5803c522691f519e0e7d86a6091c8` |
| [`comparison.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-02/comparison.jsonl) | `518b4aa42ec395f5579f6a4432c681939c1060e08b544ff4740a8fea13fef42a` |
| [`comparison-summary.json`](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-02/comparison-summary.json) | `ac18f2e7c107b12f5e0e80660423f27a6417f980503e4008953dd0c951ceb3c0` |
| [`oracle.jsonl`](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-02/oracle.jsonl) | `09b3bdf6f17e84d06e5bb9a795f81c892514813524f5936f1f19975e7b9c718d` |
| [`smoke/results.json`](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-02/smoke/results.json) | `46fd200c9e15e38e0846c745fb22caeacf0ed8ae1e854eb03ebe857d33b8bb73` |
| [`execution.json`](../../data/python-docs/evaluation/v1.1-objective-2-followup/run-02/execution.json) | `4e4c038ce27b5df79b5801947f5689442f18565ab60870ba9afdf58e630596f5` |
