# Tổng hợp đánh giá

| Nhóm | Số câu | Có đáp án | Recall@1 | Recall@3 | Đủ nguồn @1 | Đủ nguồn @3 | Đúng trạng thái | Lỗi thực thi | Lỗi xác minh nguồn |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 40 | 24 | 0.667 | 0.833 | 15 | 19 | 26 | 1 | 0 |
| vi | 20 | 12 | 0.458 | 0.708 | 5 | 8 | 12 | 0 | 0 |
| en | 20 | 12 | 0.875 | 0.958 | 10 | 11 | 14 | 1 | 0 |

Cặp song ngữ có đủ nguồn trong top 3 ở cả hai câu **3/6**.
Khởi động **16.577 giây**. Phí API trực tiếp **0 USD**.

| Bước sau khởi động | Số mẫu | p50 (giây) | p95 (giây) |
|---|---:|---:|---:|
| retrieval | 40 | 0.033 | 0.046 |
| answer | 40 | 7.918 | 16.391 |
| verification | 39 | 0.000 | 0.000 |
| total | 40 | 7.964 | 16.434 |

## Lỗi thực thi

- `answer/write/OllamaError` (1)
