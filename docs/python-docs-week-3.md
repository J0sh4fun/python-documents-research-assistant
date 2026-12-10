# Tuần 3 · Trợ lý Python Docs cục bộ

API FastAPI và lệnh `rag-project ask` dùng cùng luồng hỏi đáp. API phục vụ dense top 3 theo [kết quả tuần 2](python-docs-week-2.md), với `qwen2.5:3b` và E5 `intfloat/multilingual-e5-small` revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`. [Các lệnh chạy Compose](../README.md#chạy-api-cục-bộ-bằng-docker-compose) dùng hai câu smoke từ tập dev.

## Hợp đồng và vận hành

| Thành phần | Hành vi |
|---|---|
| `POST /ask` | Nhận `question` và `language` tùy chọn (`vi` hoặc `en`). HTTP 200 trả `status`, `language`, `message`, `claims` và `index_id`. Mỗi claim có lời trích tiếng Anh, URL có anchor, ID đoạn và vị trí ký tự trong đoạn. |
| `GET /health` | Trả `ready`, `model`, `retriever` và `index_id`. HTTP 200 khi nạp được chỉ mục và Ollama có mô hình đã cấu hình. HTTP 503 khi chưa sẵn sàng. |
| Lỗi hỏi đáp | HTTP 422 cho đầu vào không hợp lệ, 503 cho Ollama hoặc index chưa sẵn sàng, 504 khi hết thời gian, 502 khi trích dẫn không hợp lệ hoặc Ollama trả dữ liệu sai cấu trúc. JSON lỗi có `error` và `detail`. |
| Giới hạn | Mặc định 2.000 ký tự và 180 giây cho một lượt hỏi. Tối đa một lần thử lại khi gặp lỗi kết nối tạm thời, dùng thời gian còn lại trong cùng lượt. |
| Công bố | Mỗi bản dựng có một thư mục bất biến dưới `indexes/<index_id>/`. Tiến trình sync dựng riêng, xác minh và nạp thử rồi thay `active.json` nguyên tử. API giữ `RetrievalSession` theo ID. Lượt đang xử lý tiếp tục dùng session đã chọn, kể cả khi con trỏ đổi. |
| Đồng bộ | Dùng lại các vector có đầu vào và cấu hình encoder tương thích. Chạy lại bước trích xuất để cập nhật anchor và bỏ mục bị xóa. Khóa liên tiến trình dùng chung cho lệnh tay và tiến trình định kỳ. `active.json` lưu thời điểm kiểm tra thành công, kể cả khi nguồn giữ nguyên. |
| Lịch | Kiểm tra sau 7 ngày kể từ lần kiểm tra thành công. Khi khởi động quá hạn, chạy bù một lượt. Tiến trình định kỳ chờ 60 giây sau lỗi hoặc khi đang có lượt đồng bộ khác. |
| Compose | Ollama có volume mô hình, API và đồng bộ dùng chung volume dữ liệu và cache E5. Chỉ cổng API được công bố trên loopback. |

## Tái lập kiểm thử

Bản tích hợp dựa trên commit `19bbd322d5ac3a545cd7d58279abedb914c87aa2` của nhánh `feat/python-docs-api`. Tập dev có SHA-256 `1548e571832a4d6a700b4be0b6d2f00a26861b5f966e32f7d7f9847968e04173`. Tập test dành cho tuần 4 chỉ được đọc để đối chiếu SHA-256, vẫn là `bf343e16101e3b96adbb5b52fbaff7d9494760a913590c1046b032515b3d8eb0`.

```powershell
.\.venv\Scripts\python -m pip install -e '.[test]'
.\.venv\Scripts\python -m pytest -q -s -p no:cacheprovider
```

### Demo fixture A/B

Lượt nghiệm thu cuối đạt **49 kiểm thử và 50 subtest** trong 16,61 giây. Để chạy riêng API, đồng bộ và tải snapshot tuần 3:

```powershell
.\.venv\Scripts\python -m pytest -q -s -p no:cacheprovider tests/test_api.py tests/test_sync.py tests/test_snapshot.py
```

Bài thử dùng CLI, Uvicorn qua HTTP loopback và FAISS. ZIP tám module, tokenizer, E5 và phản hồi Ollama được kiểm soát bằng fixture. URL bên dưới là URL quan sát được trong JSON của API. Anchor bản B thuộc fixture.

| Bước | ID quan sát được | Embedding mới | URL quan sát được |
|---|---|---:|---|
| Công bố A | `e1607b60bf0047a9b7274046dae7dd7d` | 9 | `https://docs.python.org/3.14/library/shutil.html#shutil.copy2` |
| Kiểm tra lại A | `e1607b60bf0047a9b7274046dae7dd7d` | 0 | Cùng anchor |
| Công bố B khi API đang chạy | `9825a711a7464aa4bb4c5101e32730b2` | 1 | `https://docs.python.org/3.14/library/shutil.html#shutil.copy2-revised` |
| Lượt đã bắt đầu trên A hoàn tất | `e1607b60bf0047a9b7274046dae7dd7d` | — | `https://docs.python.org/3.14/library/shutil.html#shutil.copy2` |
| ZIP lỗi, rồi khởi động lại API | `9825a711a7464aa4bb4c5101e32730b2` | — | `https://docs.python.org/3.14/library/shutil.html#shutil.copy2-revised` |

Các kiểm thử đạt bao gồm ba trạng thái nghiệp vụ, hai ngôn ngữ, lỗi đầu vào, lỗi Ollama, timeout, trích dẫn sai, thêm/sửa/xóa mục, đổi anchor, khóa liên tiến trình, hạn 7 ngày, chạy bù và chờ thử lại. Kiểm thử lịch dùng đồng hồ giả.

Trên Windows, lệnh nhập cặp index và manifest thật của tuần 1 với `--offline` tạo ID `8e788abb8ec4452dba35c18587b3dcd5` và 0 embedding mới. Lặp lại lệnh cho `unchanged` và giữ ID. Bản nhập nạp được 595 vector, 384 chiều, thuộc đủ tám module. Thử nhập với manifest không khớp hoặc nội dung mục bị sửa đều thoát mã 1 và giữ nguyên con trỏ.

### Smoke CLI trên Windows

```powershell
$env:PYTHONUTF8 = '1'
$dev = Get-Content -Encoding utf8 evaluation/dev.jsonl | ForEach-Object { $_ | ConvertFrom-Json }
foreach ($case in ($dev | Where-Object { $_.id -in 'dev-001','dev-002' })) {
    .\.venv\Scripts\rag-project ask data/python-docs/indexes/week1-audit $case.question --language $case.language --offline
}
```

Hai câu chạy với Ollama cục bộ, chỉ mục tuần 1 và cache E5. Cả hai kết thúc với mã 0 và `answered`.

| Câu dev | Ngôn ngữ trả về | URL trích dẫn quan sát được |
|---|---|---|
| dev-001 | `vi` | [`pathlib.Path.copy`](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.copy) |
| dev-002 | `en` | [`pathlib.Path.copy`](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.copy), [`shutil.copy`](https://docs.python.org/3.14/library/shutil.html#shutil.copy) |

### Compose với Ollama và E5 thật

Dùng Docker Desktop 4.52.0, Engine 29.0.1 trên Windows, container Linux amd64. Image Ollama trong lượt nghiệm thu là `ollama/ollama@sha256:8079c3b9ed3c128e1eb2f5f59157f5ad895b7050eb8a9fcd4c06f496b282c3fd`, mô hình `qwen2.5:3b` có ID `357c53fb659c`.

Lượt khởi tạo đầu phát hiện trang tải Python 3.14 báo 3.14.11 trong khi ZIP từ địa chỉ theo series chứa 3.14.10. Đồng bộ từ chối công bố và health trả 503. Bản cuối dùng ZIP phát hành theo phiên bản khi gặp đúng lỗi lệch phiên bản và xác minh lại cả tám trang. Lượt tải thật trên Windows xác nhận đủ tám module của 3.14.11, SHA-256 `d039477dbe68fe7c90f8a3300a98efbadcb62f30241d7965564b892f5a49339e`. [Trang tải Python 3.14](https://docs.python.org/3.14/download.html) · [ZIP phát hành 3.14.11](https://www.python.org/ftp/python/doc/3.14.11/python-3.14.11-docs-html.zip)

```powershell
$env:RAG_API_PORT = '18083'
docker compose -p rag-week3-verify config --quiet
docker compose -p rag-week3-verify up -d --build
docker compose -p rag-week3-verify logs --tail 100 sync api ollama-init
$base = 'http://127.0.0.1:18083'
Invoke-RestMethod "$base/health"
$dev = Get-Content -Encoding utf8 evaluation/dev.jsonl | ForEach-Object { $_ | ConvertFrom-Json }
foreach ($case in ($dev | Where-Object { $_.id -in 'dev-001','dev-002' })) {
    $json = @{ question = $case.question; language = $case.language } | ConvertTo-Json -Compress
    $response = Invoke-WebRequest "$base/ask" -UseBasicParsing -DisableKeepAlive -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($json)) -TimeoutSec 190
    [Text.Encoding]::UTF8.GetString($response.RawContentStream.ToArray()) | ConvertFrom-Json |
        ConvertTo-Json -Depth 10
}
docker compose -p rag-week3-verify run --rm --no-deps sync rag-project sync
docker run --rm --network none --mount source=rag-week3-verify_python-docs,target=/data --env RAG_STATE_DIR=/data rag-week3-verify-sync rag-project sync
Invoke-RestMethod "$base/health"
docker compose -p rag-week3-verify restart api ollama sync
```

Sau khi khởi động lại, đợi health trả HTTP 200, so sánh `index_id` với lượt trước và hỏi lại hai câu dev.

Project `rag-week3-verify` dùng các volume riêng và chỉ công bố API tại `127.0.0.1:18083`. Khi volume dữ liệu chưa có chỉ mục, tiến trình định kỳ công bố Python 3.14.11 với 595 embedding mới, 384 chiều và index ID `b69ae8cad2544ae78353a2fcf01ac92a`. Đồng bộ tay trả `unchanged`, giữ nguyên ID và tạo 0 embedding mới.

Lượt đồng bộ trong container tắt mạng trả `sync_failed` và mã thoát 1 như dự kiến. So sánh `active.json` trước và sau lỗi cho cùng ID và thời điểm thành công. Health tiếp tục trả HTTP 200.

Hai câu dev đều trả HTTP 200, `answered`, đúng ngôn ngữ và cùng ID `b69ae8cad2544ae78353a2fcf01ac92a` trước và sau restart. Lượt kiểm tra ngay sau restart gặp một kết nối PowerShell đóng. Khi lặp lại với kết nối mới và đọc JSON dưới dạng UTF-8, cả hai câu đạt.

| Câu dev | Ngôn ngữ | Trước restart | Sau restart | URL trích dẫn ở cả hai lượt |
|---|---|---:|---:|---|
| dev-001 | `vi` | 49,08 s | 54,52 s | [`pathlib.Path.copy`](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.copy) |
| dev-002 | `en` | 55,14 s | 59,93 s | [`shutil.copy`](https://docs.python.org/3.14/library/shutil.html#shutil.copy) |

Sau restart, lệnh bên dưới trả ba đoạn có URL kèm anchor và thoát mã 0, xác nhận cache E5 và chỉ mục còn dùng được ở chế độ offline.

```powershell
docker compose -p rag-week3-verify exec -T api rag-project search /data/indexes/b69ae8cad2544ae78353a2fcf01ac92a shutil.copy --offline
```

Project `rag-week3-qa` kiểm tra nhập index tuần 1 bằng lệnh trong [README](../README.md#dùng-lại-chỉ-mục-và-đồng-bộ-tài-liệu), thêm `-p rag-week3-qa` sau `docker compose`. Hai lượt đầu trả `updated` rồi `unchanged` trên ID `5eb7cd0c48494ab9a65291fd021c94ce`, mỗi lượt tạo 0 embedding mới. Image cuối chạy lại cùng lệnh và trả `unchanged` với đúng ID đó.

## Phạm vi nghiệm thu

Lịch 7 ngày, chạy bù và thời gian chờ được kiểm tra bằng đồng hồ giả. Lượt Compose thật xác minh khởi tạo tự động khi chưa có index và nạp lại dữ liệu sau restart. Việc thay đổi anchor khi API đang phục vụ được tái lập bằng fixture A/B. Smoke trên nguồn thật dùng hai câu dev và tập đánh giá tuần 4 được giữ nguyên.
