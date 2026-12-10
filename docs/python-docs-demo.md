# Demo trợ lý Python Docs Việt–Anh

**Thời lượng 4 phút 20 giây.** Video có chú thích trên màn hình, dựng từ phản hồi và lần đồng bộ của bản ứng viên `403c5c0`, cùng kết quả A/B đã ghi ở tuần 2. [Video MP4](python-docs-demo.mp4)

Chuẩn bị PowerShell trong clone đã khởi động theo [README](../README.md#chạy-api-cục-bộ-bằng-docker-compose). Project demo dùng `rag-week4-rc` và `127.0.0.1:18084`. Trước khi bắt đầu, đợi `/health` trả HTTP 200 và chạy đoạn chuẩn bị để có sẵn hai phản hồi thật. Việc tải image, mô hình và snapshot nằm ngoài thời lượng demo.

```powershell
$base = 'http://127.0.0.1:18084'
$health = Invoke-RestMethod "$base/health"
$cases = Get-Content -Encoding utf8 evaluation/dev.jsonl |
    ForEach-Object { $_ | ConvertFrom-Json } |
    Where-Object { $_.id -in 'dev-001','dev-002' }
$answers = @{}
foreach ($case in $cases) {
    $json = @{ question = $case.question; language = $case.language } | ConvertTo-Json -Compress
    $body = [Text.Encoding]::UTF8.GetBytes($json)
    $response = Invoke-WebRequest "$base/ask" -UseBasicParsing -DisableKeepAlive -Method Post -ContentType 'application/json; charset=utf-8' -Body $body -TimeoutSec 190
    $answer = [Text.Encoding]::UTF8.GetString($response.RawContentStream.ToArray()) | ConvertFrom-Json
    if ($answer.status -ne 'answered' -or $answer.language -ne $case.language -or $answer.index_id -ne $health.index_id) {
        throw "Kiểm tra phản hồi và index_id của $($case.id) trước khi demo."
    }
    $answers[$case.id] = $answer
}
```

## 0:00–1:35 · Hai cách hỏi và trích dẫn

1. **0:00–0:25.** Hiện và đọc hai câu cùng ý định. `dev-001` hỏi “Làm sao sao chép tệp và cố giữ thời gian sửa đổi?” `dev-002` hỏi “How do I copy a file and try to preserve its modification time?”
2. **0:25–1:09.** Hiện phản hồi đã nhận cho từng câu. Chỉ `language`, `status`, `index_id` và mục `claims`.
3. **1:09–1:35.** Bấm URL của một claim, nhìn phần sau `#` trên thanh địa chỉ và đối chiếu lời trích với đoạn văn tại mục vừa mở. Nếu phản hồi dẫn `pathlib.Path.copy`, cụm “where supported” trong tài liệu cho biết khả năng giữ thời gian sửa đổi phụ thuộc nền tảng.

```powershell
$cases | Format-Table id,language,question -AutoSize
$answers['dev-001'] | ConvertTo-Json -Depth 10
$answers['dev-002'] | ConvertTo-Json -Depth 10
$answers['dev-001'].claims | Format-List answer,quote,url
Start-Process ($answers['dev-001'].claims[0].url)
```

Lượt nghiệm thu trả `Path.copy` cho câu Việt và `shutil.copy` cho câu Anh, cùng `index_id` với `/health`. Nguồn tiếng Anh nêu `copy2()` cho thao tác giữ metadata. [JSON câu Việt](../evaluation/qa/week4/compose/ask-before-dev-001.json) · [JSON câu Anh](../evaluation/qa/week4/compose/ask-before-dev-002.json) · [Mục Path.copy](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.copy) · [Mục shutil.copy](https://docs.python.org/3.14/library/shutil.html#shutil.copy)

## 1:35–2:45 · Đồng bộ khi nguồn giữ nguyên

1. **1:35–1:58.** Hiện ID trong `/health` và ghi lại giá trị để so sánh.
2. **1:58–2:23.** Chạy đồng bộ tay. Với tài liệu giữ nguyên, chỉ `status: unchanged`, `new_embeddings: 0` và `index_id` trong JSON. Nếu tải ZIP chậm, chiếu JSON từ lần đã chạy trước demo và nêu thời điểm thực hiện.
3. **2:23–2:45.** Hỏi lại `/health` để thấy ID giữ nguyên. Hiện phiên bản Python, snapshot và mã băm ZIP từ metadata của chỉ mục. Compose đồng bộ theo nguồn Python 3.14 hiện hành. Benchmark dùng snapshot cố định Python 3.14.10.

```powershell
Invoke-RestMethod "$base/health"
docker compose -p rag-week4-rc run --rm --no-deps sync rag-project sync
Invoke-RestMethod "$base/health"
```

```powershell
$health = Invoke-RestMethod "$base/health"
docker compose -p rag-week4-rc exec -T api cat "/data/indexes/$($health.index_id)/metadata.json" |
    ConvertFrom-Json | Select-Object python_version,snapshot,archive_sha256
```

Lượt nghiệm thu ghi `unchanged` với `new_embeddings: 0`. Health sau lệnh vẫn trả `f00c8e3dac24407c85ee0a32a04530ba`. [JSON đồng bộ](../evaluation/qa/week4/compose/manual-sync.json) · [Health sau đồng bộ](../evaluation/qa/week4/compose/health-after-sync.json)

## 2:45–4:20 · So sánh dense và hybrid

1. **2:45–3:16.** Hiện câu `dev-025`, “Tôi đã có Path trỏ tới một ảnh. Phương thức nào đọc toàn bộ tệp, và trả kiểu gì?” So sánh top 3 trong lượt A/B tuần 2. Dense đưa `Path.read_bytes` lên hạng 3. Hybrid lấy `Path.open` ở hạng 3. [Lượt A/B tuần 2](python-docs-week-2.md#các-khác-biệt-giữa-hai-cấu-hình)
2. **3:16–3:48.** Hiện hai ý trả lời đã chấm. Dense nêu `Path.read_bytes()` và kiểu `bytes`. Hybrid đề xuất `Path.open()`, vốn trả đối tượng tệp. Nêu vì sao câu hỏi yêu cầu nội dung đã đọc và kiểu trả về của phương thức là `bytes`.
3. **3:48–4:20.** Hiện kết quả giữ lại của tuần 4, với 3/24 câu đúng, đủ và có bằng chứng cho dense và 5/24 cho hybrid. Kết thúc bằng quyết định đã chốt từ dev tuần 2. Dense đạt 9/24 câu và hybrid đạt 8/24. Tiêu chí chất lượng trên dev được ưu tiên trước độ trễ, nên bản phát hành dùng dense top 3. [Đánh giá cuối trên 40 câu giữ lại](python-docs-week-4.md)

Nếu đã chuẩn bị chỉ mục benchmark và E5 trong cache, dùng các lệnh truy xuất sau để xem ba đoạn và thứ hạng trên cùng truy vấn. Kết quả trả lời đã chấm của ví dụ nằm trong báo cáo tuần 2.

```powershell
$case = Get-Content -Encoding utf8 evaluation/dev.jsonl |
    ForEach-Object { $_ | ConvertFrom-Json } |
    Where-Object id -eq 'dev-025'
$index = 'data/python-docs/indexes/week1-audit'
foreach ($mode in 'dense','hybrid') {
    .\.venv\Scripts\rag-project search $index $case.question --retriever $mode --offline --show-ranks
}
```
