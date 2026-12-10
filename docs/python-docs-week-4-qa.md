# Tuần 4 · Nghiệm thu phát hành Python Docs

## CI và fixture cục bộ

[Workflow CI](../.github/workflows/ci.yml) chạy trên pull request và khi push lên `main`. Runner Ubuntu 24.04 dùng Python 3.12, cài Torch CPU và `.[test]`, chạy pytest với Hugging Face ở chế độ ngoại tuyến rồi kiểm tra cấu hình Compose. Các bài thử thay dữ liệu tải từ Python Docs, tokenizer, encoder E5 và Ollama bằng fixture. Bài thử HTTP dùng Uvicorn và stub Ollama trên loopback. [Phần mềm có sẵn trên runner Ubuntu 24.04](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md)

Lượt ban đầu trên Windows đạt **49 kiểm thử và 50 subtest** trong 15,68 giây từ worktree dựa trên `e64eaa9cf87e4590b383e1b349d2ff678d86d624`. Lượt chạy lại từ clone sạch của ứng viên `403c5c083c85affbffcd4a57a64b953504cc7aaf` cũng đạt **49 kiểm thử và 50 subtest**, trong 18,55 giây. Cả hai dùng dependency đã cài trong `.venv` Python 3.13.5, mỗi lượt có `HF_HOME` mới và hai biến chế độ ngoại tuyến. `pip check`, pytest và `docker compose config --quiet` thoát mã 0. Lượt ứng viên xác nhận mô-đun Python được nạp từ `src/` của clone qua `PYTHONPATH`. [Log ban đầu](../evaluation/qa/week4/local-ci.log) · [Log ứng viên](../evaluation/qa/week4/candidate-ci.log)

```powershell
$env:HF_HOME = Join-Path $env:TEMP ('rag-week4-ci-hf-' + [Guid]::NewGuid().ToString('N'))
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m pytest -q -s -p no:cacheprovider
$env:RAG_API_PORT = '18084'
docker compose -p rag-week4-rc config --quiet
```

| Phép thử fixture | Kết quả |
| --- | --- |
| Công bố bản A | `74b784b2d9ea47bea47e660b5368dd73`, 9 embedding mới. `/ask` trả đúng ID và anchor `shutil.copy2` cho hai câu dev Việt–Anh. |
| Đồng bộ lại A | `unchanged`, cùng ID và 0 embedding mới. |
| Công bố bản B | `e365c1e559474a9093d5c54a5a1fca73`, 1 embedding mới. Lượt hỏi mới dùng anchor `shutil.copy2-revised`. Lượt đang xử lý trên A hoàn tất với ID và anchor của A. |
| ZIP lỗi và restart | Sync trả `sync_failed`. Con trỏ và tệp của bản B giữ nguyên. Sau khi restart, health và câu hỏi Việt vẫn dùng ID và anchor B. |

Các ID ở bảng trên thuộc lượt fixture từ clone ứng viên. Anchor `shutil.copy2-revised` nằm trong HTML fixture.

### Tái lập các lệnh CI trên Linux cục bộ

Image QA cục bộ kế thừa image API Python 3.12 của bản ứng viên. Dockerfile QA chạy hai lệnh cài dependency của workflow. Sau đó `--network none` tắt kết nối ra ngoài và container gắn clone ở chế độ chỉ đọc, dùng `HF_HOME` trống. API và stub Ollama giao tiếp qua loopback trong container. Build và pytest đều thoát mã 0, với **49 kiểm thử và 50 subtest trong 13,25 giây**. [Log CI Linux cục bộ](../evaluation/qa/week4/candidate-ci-linux.log)

```powershell
# Chạy trong clone ứng viên sau khi build image API theo mục bên dưới.
$clone = (Get-Location).Path
$qaDockerfile = Join-Path $env:TEMP 'rag-week4-ci.Dockerfile'
@'
FROM rag-week4-rc-api:latest
WORKDIR /ci
COPY pyproject.toml ./
COPY src/ ./src/
RUN python -m pip install --index-url https://download.pytorch.org/whl/cpu torch
RUN python -m pip install -e '.[test]'
'@ | Set-Content -Encoding ascii $qaDockerfile
docker build --file $qaDockerfile --progress plain --tag rag-week4-ci:403c5c0 $clone
$mount = "type=bind,source=$clone,target=/checkout,readonly"
docker run --rm --network none --mount $mount --workdir /checkout --env HF_HOME=/tmp/rag-ci-hf --env HF_HUB_OFFLINE=1 --env TRANSFORMERS_OFFLINE=1 --env PYTHONPATH=/checkout/src --env PYTHONDONTWRITEBYTECODE=1 rag-week4-ci:403c5c0 python -m pytest -q -s -p no:cacheprovider
docker compose config --quiet
```

**GitHub Actions.** Chưa có lượt chạy trên GitHub cho revision ứng viên chỉ có trong repo cục bộ. Các kết quả trên đến từ hai môi trường QA cục bộ.

## Nghiệm thu Docker Compose từ clone sạch

Ứng viên `403c5c083c85affbffcd4a57a64b953504cc7aaf` được lấy từ repo cục bộ và checkout ở chế độ detached HEAD trong clone riêng. `git status --porcelain=v1` trống trước startup. Lượt đầu dùng Ollama thật bắt đầu lúc 16:19:37 UTC, sau hai lượt benchmark. Docker Client và Engine `29.0.1`, Compose `v2.40.3-desktop.1`, container `linux/amd64`.

```powershell
$revision = '403c5c083c85affbffcd4a57a64b953504cc7aaf'
git clone --no-local --no-tags . data/qa/week4-clean-415443ec
git -C data/qa/week4-clean-415443ec fetch --no-tags origin $revision
git -C data/qa/week4-clean-415443ec checkout --detach $revision
Set-Location data/qa/week4-clean-415443ec
git status --porcelain=v1
$env:RAG_API_PORT = '18084'
docker compose -p rag-week4-rc config --quiet
docker compose -p rag-week4-rc up -d --build
docker compose -p rag-week4-rc logs --tail 100 ollama-init sync api
```

Compose xác nhận cổng host `127.0.0.1:18084` và tạo ba volume mới `rag-week4-rc_python-docs`, `rag-week4-rc_e5-cache` và `rag-week4-rc_ollama-models`. `ollama-init` kéo model thành công, mã thoát 0. App trong container báo `1.0.0`. Image API có digest `sha256:2caa2ad5125f9f339d9024318afcd580259a8ff4e207f30fa0a218afa0e20506`. Image Ollama có digest `sha256:8079c3b9ed3c128e1eb2f5f59157f5ad895b7050eb8a9fcd4c06f496b282c3fd`. Ollama `0.40.21` báo model `qwen2.5:3b` với digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`. [Log Compose](../evaluation/qa/week4/compose/commands.log) · [Danh sách model](../evaluation/qa/week4/compose/ollama-tags.json)

API chuyển sang HTTP 200 lúc 16:24:18 UTC, với `ready: true` và `retriever: dense`. Index `f00c8e3dac24407c85ee0a32a04530ba` có 595 vector 384 chiều và snapshot Python `3.14.11-20261210T162233817983Z` từ luồng đồng bộ live. Benchmark dùng snapshot Python 3.14.10 đã khóa riêng. [Health trước restart](../evaluation/qa/week4/compose/health-before.json) · [Metadata index](../evaluation/qa/week4/compose/index-metadata.json)

Gửi `dev-001` và `dev-002` theo [khối lệnh POST trong README](../README.md#chạy-api-cục-bộ-bằng-docker-compose). Cả bốn phản hồi trước và sau restart trả HTTP 200, `answered`, đúng ngôn ngữ và cùng `index_id` với `/health`. Thời gian dưới đây thuộc smoke test Compose.

| Câu dev | Ngôn ngữ | Trước restart | Sau restart | Trích dẫn được kiểm tra |
| --- | --- | --- | --- | --- |
| `dev-001` | `vi` | [58,31 s](../evaluation/qa/week4/compose/ask-before-dev-001.json) | [59,59 s](../evaluation/qa/week4/compose/ask-after-dev-001.json) | [`pathlib.Path.copy`](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.copy) |
| `dev-002` | `en` | [75,30 s](../evaluation/qa/week4/compose/ask-before-dev-002.json) | [71,78 s](../evaluation/qa/week4/compose/ask-after-dev-002.json) | [`shutil.copy`](https://docs.python.org/3.14/library/shutil.html#shutil.copy) |

Restart `api`, `ollama`, `sync` thoát mã 0. `/health` khôi phục HTTP 200 lúc 16:26:59 UTC và giữ cùng ID. Hai trang trích dẫn trả HTTP 200 và chứa đúng thuộc tính `id` của anchor. Đồng bộ tay thoát mã 0, báo `unchanged`, `new_embeddings: 0` và giữ nguyên ID. Lượt GET theo README sau đồng bộ tiếp tục trả HTTP 200 với cùng ID. [Health sau restart](../evaluation/qa/week4/compose/health-after.json) · [Kết quả kiểm tra anchor](../evaluation/qa/week4/compose/citations.json) · [Đồng bộ tay](../evaluation/qa/week4/compose/manual-sync.json) · [Health sau đồng bộ](../evaluation/qa/week4/compose/health-after-sync.json)

```powershell
$base = 'http://127.0.0.1:18084'
$health = Invoke-RestMethod "$base/health"
docker compose -p rag-week4-rc exec -T api cat "/data/indexes/$($health.index_id)/metadata.json"
# Gửi lần lượt dev-001 và dev-002 như README.
docker compose -p rag-week4-rc restart api ollama sync
# Đợi health 200 rồi gửi lại hai câu dev.
Invoke-RestMethod "$base/health"
docker compose -p rag-week4-rc run --rm --no-deps sync rag-project sync
Invoke-RestMethod "$base/health"
```

Tiến trình QA dùng tài khoản sandbox để tạo clone và tài khoản Windows để truy cập Docker Engine. Hai lần kiểm tra trước startup gặp kiểm tra ownership của Git, rồi khóa tệp log tạm thời. Lượt thành công dùng `git -c safe.directory=<đường-dẫn-clone>` riêng cho lệnh xác minh và thử ghi lại tệp log khi khóa được nhả. Hai lần đầu kết thúc trước khi build hoặc tạo volume. [Kiểm tra ban đầu](../evaluation/qa/week4/compose/preflight-attempt-1.log) · [Kiểm tra ghi log](../evaluation/qa/week4/compose/preflight-attempt-2.log)
