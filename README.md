# Trợ lý tra cứu tài liệu bằng RAG

**Python Docs Việt–Anh** trả lời câu hỏi về tám module thư viện chuẩn bằng tài liệu tiếng Anh và trích dẫn đến từng mục. Bắt đầu với [Docker Compose](#chạy-api-cục-bộ-bằng-docker-compose) hoặc xem [kịch bản demo Python Docs](docs/python-docs-demo.md).

**Tra cứu tài liệu đào tạo tiếng Việt** dùng CLI để trả lời dựa trên hai PDF về đào tạo đại học. Mỗi câu trả lời có trích đoạn, tên PDF, điều, khoản và trang để người đọc kiểm chứng.

Ví dụ, với câu hỏi **“Sinh viên đăng ký lớp môn học căn cứ vào đâu?”**, trợ lý tìm được hai căn cứ: danh sách môn học được mở và điều kiện đăng ký của từng môn. Có thể đối chiếu cả hai ngay tại Điều 8, khoản 2, trang 9 của [Quy chế đào tạo Trường Đại học Thái Bình Dương](labs/2026-12-03/embeddings/pdf/quy-che-tbd.pdf).

## Hỏi tài liệu đào tạo bằng CLI

Mở PowerShell tại thư mục gốc của repo. Môi trường đã dùng để chạy dự án là Windows, Python 3.13 và Ollama. Mở Ollama để API cục bộ lắng nghe ở `127.0.0.1:11434`. Lần cài đặt đầu cần mạng để tải thư viện Python, mô hình embedding và mô hình trả lời.

Nếu chưa có môi trường ảo, tạo bằng `py -3.13 -m venv .venv`. Sau đó chạy:

```powershell
.\.venv\Scripts\python -m pip install -r labs/2026-12-03/retrieval/requirements.txt
ollama pull qwen2.5:3b
.\.venv\Scripts\python labs/2026-12-03/retrieval/ask.py "Sinh viên đăng ký lớp môn học căn cứ vào đâu?"
```

Lệnh hỏi dùng [corpus có sẵn](labs/2026-12-03/embeddings/corpus.npz). Đầu ra hiển thị ba đoạn gần nhất trước, rồi đến câu trả lời và phần trích dẫn. Các nhãn `S1`, `S2`, `S3` tương ứng với thứ hạng trong lần hỏi đó. Mỗi lần chạy là một câu hỏi độc lập.

## Dữ liệu và cách truy xuất

| PDF nguồn | Phần đã đưa vào corpus |
|---|---|
| [Thông tư 17/2021/TT-BGDĐT](labs/2026-12-03/embeddings/pdf/chuan-ctdt-17-2021.pdf) | Điều 4–7 về mục tiêu, chuẩn đầu ra, chuẩn đầu vào và khối lượng học tập |
| [Quy chế đào tạo Trường Đại học Thái Bình Dương](labs/2026-12-03/embeddings/pdf/quy-che-tbd.pdf) | Điều 3, 7, 8 về chương trình, thời gian học, kế hoạch giảng dạy và đăng ký môn học |

1. **Chuẩn bị tài liệu.** pypdf đọc hai bản PDF năm 2021. Mỗi khoản tạo thành một đoạn và giữ cả trang đầu lẫn trang cuối. Mô hình `intfloat/multilingual-e5-small` mã hóa 29 đoạn thành các vector 384 chiều.
2. **Tìm bằng chứng.** Khi nhận câu hỏi, CLI mã hóa câu hỏi bằng cùng mô hình và dựng chỉ mục FAISS trong bộ nhớ. Chỉ mục lấy ba đoạn có độ tương đồng cosine cao nhất.
3. **Trả lời.** Ollama chạy `qwen2.5:3b` trên máy. Với mỗi ý trả lời, chương trình kiểm tra mã nguồn thuộc ba đoạn đã gửi và lời trích khớp với văn bản, rồi lấy vị trí trang từ corpus. Người đọc có thể dùng trích dẫn để kiểm tra ý nghĩa của câu trả lời.

Để tạo lại corpus từ PDF, chạy:

```powershell
.\.venv\Scripts\python labs/2026-12-03/embeddings/build.py
```

## Tra cứu Python Docs bằng E5 và FAISS

Phạm vi gồm `pathlib`, `os`, `shutil`, `tempfile`, `glob`, `io`, `csv` và `json`. Compose đồng bộ tài liệu tiếng Anh của phiên bản bảo trì Python 3.14 đang được công bố. Benchmark tuần 4 dùng snapshot cố định **Python 3.14.10**, ID `3.14.10-20261203T160505294906Z`, cùng snapshot đã dùng để soạn đáp án chuẩn.

Trên 40 câu giữ lại, dense trả lời đúng, đủ và có bằng chứng ở **3/24** câu có đáp án, hybrid đạt **5/24**. Hai cấu hình tìm đủ nguồn trong top 3 ở lần lượt **18/24** và **19/24** câu. Cấu hình phát hành dense top 3 đã được chọn từ dev tuần 2. [Đánh giá cuối](docs/python-docs-week-4.md) · [Ghi chú phát hành](CHANGELOG.md)

### Chạy API cục bộ bằng Docker Compose

Khởi động Docker Desktop với Linux containers và mở PowerShell. Lần đầu với volume trống cần mạng để tải image, mô hình Ollama `qwen2.5:3b`, embedding E5 và snapshot tài liệu. Các lệnh sau dùng project Compose `rag-week4-rc` với volume riêng. API lắng nghe tại `127.0.0.1:18084`. Nếu tên project đã được dùng trên máy, chọn một tên mới và dùng nhất quán trong các lệnh bên dưới.

```powershell
git clone https://github.com/J0sh4fun/document-research-assistant.git
Set-Location document-research-assistant
git rev-parse HEAD
$env:RAG_API_PORT = '18084'
docker compose -p rag-week4-rc config --quiet
docker compose -p rag-week4-rc up -d --build
docker compose -p rag-week4-rc logs --tail 100 ollama-init sync api
```

Lượt nghiệm thu tuần 4 dùng clone riêng từ repo cục bộ và ghi revision trong [báo cáo nghiệm thu](docs/python-docs-week-4-qa.md). Clone từ GitHub lấy revision đã công bố trên `main`. Khi thẻ `v1.0.0` đã có trên GitHub, có thể chọn thẻ ngay lúc clone với `--branch v1.0.0`.

`ollama-init` thoát mã 0 sau khi tải mô hình. `sync` tải và xác minh chỉ mục đầu tiên trong nền. Chạy lại lệnh xem log nếu `GET /health` còn trả HTTP 503. Khi mô hình và chỉ mục sẵn sàng, endpoint trả HTTP 200 với `ready`, `model`, `retriever` và `index_id`.

```powershell
$base = 'http://127.0.0.1:18084'
$health = Invoke-RestMethod "$base/health"
$health
```

Gửi cùng ý định bằng tiếng Việt và tiếng Anh với hai câu dev `dev-001` và `dev-002`.

```powershell
$cases = Get-Content -Encoding utf8 evaluation/dev.jsonl |
    ForEach-Object { $_ | ConvertFrom-Json } |
    Where-Object { $_.id -in 'dev-001','dev-002' }
foreach ($case in $cases) {
    $case.question
    $json = @{ question = $case.question; language = $case.language } | ConvertTo-Json -Compress
    $body = [System.Text.Encoding]::UTF8.GetBytes($json)
    $response = Invoke-WebRequest "$base/ask" -UseBasicParsing -DisableKeepAlive -Method Post -ContentType 'application/json; charset=utf-8' -Body $body -TimeoutSec 190
    $answer = [Text.Encoding]::UTF8.GetString($response.RawContentStream.ToArray()) | ConvertFrom-Json
    $answer | ConvertTo-Json -Depth 10
}
```

Khi `status` là `answered`, mở `claims[].url` trong trình duyệt để đến đúng mục có anchor. So sánh `claims[].quote` với câu tiếng Anh ở đó và kiểm tra lời trích có chứng minh `claims[].answer` hay không. So sánh `index_id` trong JSON của `/ask` với `index_id` từ `/health` để xác nhận bản dựng đã phục vụ câu hỏi. Trong cùng một lượt hỏi, API giữ một bản dựng từ truy xuất đến trả lời. Xem phiên bản Python và tên snapshot của bản dựng mà `/health` báo cáo bằng lệnh sau.

```powershell
docker compose -p rag-week4-rc exec -T api cat "/data/indexes/$($health.index_id)/metadata.json" |
    ConvertFrom-Json | Select-Object python_version,snapshot,archive_sha256
```

Trong lượt nghiệm thu từ volume trống, Compose lập chỉ mục Python 3.14.11. Cả hai câu trả `answered` với cùng `index_id` như `/health` trước và sau khởi động lại. Câu Việt dẫn mục `Path.copy` và câu Anh dẫn mục `shutil.copy`, nơi tài liệu chỉ sang `copy2()`. [Phản hồi Việt](evaluation/qa/week4/compose/ask-before-dev-001.json) · [Phản hồi Anh](evaluation/qa/week4/compose/ask-before-dev-002.json) · [Metadata](evaluation/qa/week4/compose/index-metadata.json)

API dùng cùng luồng trả lời với CLI, cấu hình dense top 3. Có thể bỏ `language` để tự chọn giữa `vi` và `en`. Ba trạng thái ở mục [Hỏi đáp Python Docs](#hỏi-đáp-python-docs) đều trả HTTP 200. HTTP 422 báo đầu vào sai, 503 báo index hoặc Ollama chưa sẵn sàng, 504 báo hết thời gian, và 502 báo lỗi trích dẫn hoặc phản hồi Ollama sai cấu trúc. Lỗi có trường `error` và `detail`.

`RAG_API_PORT` đổi cổng host, mặc định là `8000`. Dùng `OLLAMA_MODEL` để chọn mô hình theo tên đầy đủ gồm tag, `RAG_MAX_QUESTION_LENGTH` để đổi giới hạn 2.000 ký tự hoặc `RAG_REQUEST_TIMEOUT` để đổi ngân sách 180 giây. Trong Compose, API gọi `http://ollama:11434` qua mạng nội bộ.

### Dùng lại chỉ mục và đồng bộ tài liệu

Các volume lưu mô hình Ollama, cache E5, snapshot và index. `docker compose -p rag-week4-rc restart api ollama sync` dùng lại các volume. Sau khi khởi động lại, đợi `/health` trả HTTP 200, đối chiếu `index_id` rồi chạy lại hai câu dev ở trên.

Đồng bộ tay và đọc nhật ký của tiến trình định kỳ.

```powershell
docker compose -p rag-week4-rc run --rm --no-deps sync rag-project sync
docker compose -p rag-week4-rc logs --tail 100 sync api ollama-init
```

`sync` in `status`, `index_id` và `new_embeddings`. Lần kiểm tra tài liệu không đổi ghi `unchanged`, giữ nguyên `index_id` và ghi `new_embeddings: 0`. Tiến trình định kỳ kiểm tra sau mỗi 7 ngày kể từ lần kiểm tra thành công và chạy bù một lần nếu đã quá hạn. Nếu một lượt khác giữ khóa, lệnh tay báo `busy`. Lỗi đồng bộ giữ phiên bản đang phục vụ. API tự nhận bản đã công bố ở lượt tiếp theo. Xem [nghiệm thu tuần 4](docs/python-docs-week-4-qa.md) để đối chiếu lệnh và kết quả từ clone sạch.

Nếu đã có cặp index và manifest của tuần 1, có thể nhập chúng trước lần khởi động đầu tiên của một project Compose mới. Ví dụ dành cổng `18085` cho project nhập dữ liệu. API tải mô hình E5 ở lần nạp chỉ mục đầu tiên nếu cache còn trống.

```powershell
$env:RAG_API_PORT = '18085'
docker compose -p rag-week4-seed build sync
$seed = (Resolve-Path 'data/python-docs').Path
docker compose -p rag-week4-seed run --rm --no-deps --volume "${seed}:/seed:ro" sync rag-project sync --seed-index /seed/indexes/week1-audit --seed-manifest /seed/snapshots/3.14.10-20261203T160505294906Z/manifest.json
docker compose -p rag-week4-seed up -d --build
```

### Dựng và tìm kiếm bằng CLI

Chạy các lệnh PowerShell sau từ thư mục gốc. Dùng Python 3.11 trở lên. Tạo `.venv` nếu clone chưa có môi trường ảo, rồi cài gói và tải snapshot HTML tiếng Anh của Python 3.14. Lệnh tải in đường dẫn manifest và kiểm tra đủ tám module trước khi lưu.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[retrieval]"
$manifest = .\.venv\Scripts\rag-project snapshot
$manifest
```

Dùng manifest vừa in hoặc chọn snapshot đã lưu. Chọn một đường dẫn đầu ra mới cho mỗi lần dựng. Lần đầu cần mạng để tải E5. Khi E5 đã có trong cache, thêm `--offline` để dựng chỉ mục ngoại tuyến.

```powershell
$index = 'data/python-docs/indexes/local'
.\.venv\Scripts\rag-project build-index $manifest --output $index
```

Thư mục bản dựng chứa `items.jsonl`, `chunks.jsonl`, `index.faiss` và `metadata.json`. Lệnh `search` nạp lại bản dựng, in ba đoạn tiếng Anh cùng điểm và URL nguồn. Tùy chọn `--rank-of` báo thêm hạng đầu tiên của tên API trong toàn bộ chỉ mục.

```powershell
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\rag-project search $index "Làm sao sao chép tệp và cố giữ thời gian sửa đổi?" --offline --rank-of shutil.copy2
.\.venv\Scripts\rag-project search $index "How do I copy a file and try to preserve its modification time?" --offline --rank-of shutil.copy2
.\.venv\Scripts\python evaluation/audit_python_docs.py $manifest $index
```

Xem [báo cáo tuần 1](docs/python-docs-week-1.md) để đối chiếu nguồn, số liệu và giới hạn của lần kiểm tra.

### Hỏi đáp Python Docs

Mở Ollama với mô hình `qwen2.5:3b` đã tải. Chạy `ask` với cùng chỉ mục và câu hỏi như `search`. Cờ `--offline` dùng bản E5 trong cache. Quá trình sinh câu trả lời gọi Ollama cục bộ ở `127.0.0.1:11434`.

```powershell
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\rag-project ask $index "Làm sao lấy thư mục làm việc hiện tại dưới dạng đối tượng Path?" --offline
.\.venv\Scripts\rag-project ask $index "pathlib.Path.cwd" --language en --offline
```

`ask` tự chọn tiếng Việt hoặc tiếng Anh theo câu hỏi. Đầu vào chỉ có tên API mặc định dùng tiếng Việt. `--language vi|en` ghi đè lựa chọn đó. Khi thành công, stdout chứa một đối tượng JSON, mã thoát bằng 0.

| `status` | Cách đọc kết quả |
|---|---|
| `answered` | Mỗi phần tử của `claims` chứa một ý trả lời và bằng chứng gồm `source_id`, `chunk_id`, `evidence_id`, lời trích tiếng Anh và URL có anchor. `start` và `end` là chỉ số ký tự để lấy lại lời trích từ `source_text` của đoạn. |
| `needs_clarification` | `message` chứa câu hỏi làm rõ, `claims` rỗng. |
| `insufficient_information` | Ba đoạn truy xuất chưa đủ căn cứ để trả lời, `claims` rỗng. |

Chương trình đánh giá cần kiểm tra mã thoát trước khi đọc `status`. Lỗi dịch vụ hoặc phản hồi sai cấu trúc có mã 3 (`ollama_error`). ID bằng chứng nằm ngoài các câu nguồn đã gửi hoặc nguồn thiếu anchor có mã 4 (`citation_error`). Hai loại lỗi này ghi JSON vào stderr. Python lấy lời trích từ đoạn nguồn theo ID. Các ý do Ollama viết được kiểm tra mức độ liên quan và căn cứ trước khi xuất. Dùng `search` để kiểm tra các đoạn tiếng Anh theo thứ hạng. [Lệnh và kết quả chạy thật trên dev](docs/python-docs-ask.md)

`search` và `ask` mặc định dùng `--retriever dense` với thứ hạng E5 + FAISS của tuần 1. Dùng `--retriever hybrid` để hợp nhất 30 ứng viên dense và tối đa 30 ứng viên BM25 bằng RRF, rồi lấy ba đoạn đầu. Khi BM25 không có kết quả, hybrid dùng thứ hạng dense. Cờ `--show-ranks` ghi ID đoạn, hạng và điểm của từng nhánh vào stderr. [Tham số và kết quả A/B](docs/python-docs-hybrid.md)

`--rerank` là tùy chọn riêng của dense trên cả hai lệnh. Nó xếp hạng lại tối đa 50 ứng viên theo định nghĩa API rồi giữ ba đoạn có URL và anchor khác nhau. Chạy `python evaluation/evaluate_retrieval.py $index` để so sánh độ phủ nguồn trên dev của dense và biến thể `--rerank`. Dùng `HF_HUB_OFFLINE=1` trong môi trường của tiến trình khi chạy đánh giá hoàn toàn ngoại tuyến.

## Đánh giá tra cứu tài liệu đào tạo

Bộ thử phát triển có 6 câu có đáp án, 2 câu ngoài phạm vi và 2 câu mơ hồ. Trong lượt chạy đã ghi nhận, cả 6 câu có đáp án đều tìm đúng đoạn ở hạng đầu và dẫn đúng trang. Sau khi bổ sung hai quy tắc hỏi lại về bậc đào tạo và phạm vi tín chỉ, kết quả tăng từ **8/10 lên 10/10 trên cùng bộ câu hỏi**. Những chủ đề hoặc cách diễn đạt khác cần được đánh giá riêng. [Bảng kết quả từng câu](docs/evaluation-report.md)

Chạy lại bộ thử bằng lệnh dưới đây. Script ghi ba mã đoạn truy xuất, phản hồi và trích dẫn vào tệp do `--output` chỉ định. Mỗi lần chạy sẽ ghi đè tệp đích. Để chấm, so kết quả với [câu hỏi, đáp án và trang nguồn](labs/2026-12-03/evaluation/cases.json).

```powershell
.\.venv\Scripts\python labs/2026-12-03/evaluation/evaluate.py --output docs/local-results.json
```

Hai lượt chạy dùng trong báo cáo được lưu tại [evaluation-baseline.json](docs/evaluation-baseline.json) và [evaluation-results.json](docs/evaluation-results.json).

## Demo tra cứu tài liệu đào tạo

- **Đúng nguồn:** chạy câu hỏi đăng ký môn học ở trên, mở PDF trang 9 và đối chiếu câu trả lời với khoản 2.
- **Thiếu thông tin:** thay câu hỏi bằng “Lệ phí cấp lại thẻ sinh viên là bao nhiêu đồng?”. Quan sát ba đoạn truy xuất và thông báo thiếu căn cứ để trả lời.
- **Cần làm rõ:** thử “Điều kiện đầu vào là gì?”. Sau khi trợ lý hỏi lại về bậc học, chạy một câu đầy đủ như “Theo Thông tư 17, chuẩn đầu vào đại học yêu cầu tốt nghiệp trình độ nào?”.

## Tổ chức mã nguồn

Các bài thực hành nằm trong `labs/YYYY-MM-DD/<chủ-đề>/`. Báo cáo và kết quả chạy nằm trong `docs/`.

| Thư mục | Điểm bắt đầu |
|---|---|
| `llm/` | [Bài gọi Ollama với một đoạn nguồn cố định](labs/2026-12-03/llm/README.md) |
| `embeddings/` | [Hướng dẫn đọc PDF và tạo corpus](labs/2026-12-03/embeddings/README.md) |
| `retrieval/` | [Hướng dẫn chạy trợ lý với FAISS và Ollama](labs/2026-12-03/retrieval/README.md) |
| `evaluation/` | [Chương trình chạy bộ câu thử qua cùng luồng truy xuất và trả lời](labs/2026-12-03/evaluation/evaluate.py) |
