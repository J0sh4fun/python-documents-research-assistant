# Baseline v1.0.0 trên dev

Runner giải nén mã nguồn từ tag `v1.0.0`, commit `9ecf8ee7bdb287f26732099a35981c92c78cdf25`, vào thư mục tạm. Nó kiểm tra các Git blob trong `evaluation/week4-freeze.json` và ghi SHA-256 của các tệp đã giải nén. Bốn SHA-256 mã nguồn đã khóa đều khớp trên máy chạy `run-01`. Runner chạy hai tiến trình đo tuần tự trên cùng host và cùng Ollama, mỗi tiến trình làm nóng encoder bằng `query: warmup` và gọi `warm_answer_model()` của tag trước khi đo.

## Chạy lại

Dùng môi trường `.venv` với Python 3.13.5, FAISS 1.16.0, PyTorch 2.15.0, sentence-transformers 5.7.0 và encoder E5 có sẵn trong cache. Chuẩn bị snapshot, index và Ollama theo `evaluation/week4-freeze.json`. SHA-256 của các đầu vào đã ghim được kiểm trước và sau hai lượt.

Lượt `run-01` dùng bản Ollama portable 0.40.21 trên `127.0.0.1:11435` vì server thường dùng trên cổng `11434` đang là 0.40.22. Tệp ZIP `ollama-windows-amd64.zip` chính thức có SHA-256 `fa72024c5efea1161a595d09838e045f2a100feb8ab0c01f4d5b3c9d92c64130`. Khởi động bản giải nén với `$env:OLLAMA_HOST = '127.0.0.1:11435'` và `ollama.exe serve`, dùng thư mục model cục bộ đã có. Runner xác minh phiên bản và digest model ở cả hai lượt. [Tài sản bản phát hành Ollama 0.40.21](https://github.com/ollama/ollama/releases/expanded_assets/v0.40.21)

```powershell
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe evaluation/v1.1/baseline/run.py `
  --output data/python-docs/evaluation/v1.1-baseline/run-02 `
  --oracle-sha256 16f69531bf1cf1639cacdf0a29053f86bd7986686d623ad59206e6c1e50c0482 `
  --ollama-endpoint http://127.0.0.1:11435
```

Chọn thư mục đầu ra mới cho mỗi lượt chạy. `top3` chạy 40 câu theo thứ tự `evaluation/dev.jsonl`, dùng dense top 3 và tắt rerank lẫn strict evidence. `oracle` chạy lại 24 câu có đáp án, dùng nguyên văn các đoạn trong `evaluation/v1.1/oracle-contexts.jsonl`. Cả hai gọi `ask` của tag. Rubric chỉ được dùng để đánh giá bên ngoài luồng trả lời. Trace ghi các request và response Ollama của từng bước model, gồm cả các lựa chọn lời trích không xuất hiện trong câu trả lời cuối.

## Đầu ra

- `execution.json` ghi lệnh, revision, SHA-256, môi trường và phiên bản Ollama trước/sau mỗi lượt.
- `top3/results.jsonl` và `oracle/results.jsonl` lưu từng câu, thứ hạng, context thực sự đã cấp, câu trả lời, trace model, lỗi thực thi và thời gian từng bước.
- `startup.json` ghi thời gian làm nóng. `summary.json` và `summary.md` ghi số mẫu và p95 theo hạng gần nhất `ceil(0.95 × N)` trên các lượt đo sau làm nóng. `top3.log` và `oracle.log` lưu tiến độ và lỗi tiến trình.

Trong `run-01`, cả 40 dòng top 3 và hai tệp tổng hợp đã được lưu trước khi tiến trình điều phối gặp `UnicodeEncodeError` khi in tiêu đề tiếng Việt ra console Windows. Oracle tiếp tục bằng `--resume-oracle` trên đúng tiến trình Ollama, giữ nguyên số liệu top 3. `execution-interrupted.json` và `top3-executor/` giữ manifest ban đầu và mã công cụ chính xác theo SHA-256. `execution.json` ghi thêm lệnh khôi phục, mã băm công cụ sau sửa và xác minh lại các đầu vào.
