# Tổng hợp đánh giá

| Nhóm | Số câu | Có đáp án | Recall@1 | Recall@3 | Đủ nguồn @1 | Đủ nguồn @3 | Đúng trạng thái | Lỗi thực thi | Lỗi xác minh nguồn |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 40 | 24 | 0.646 | 0.771 | 15 | 18 | 27 | 1 | 0 |
| vi | 20 | 12 | 0.500 | 0.667 | 6 | 8 | 13 | 0 | 0 |
| en | 20 | 12 | 0.792 | 0.875 | 9 | 10 | 14 | 1 | 0 |

Cặp song ngữ có đủ nguồn trong top 3 ở cả hai câu **2/6**.
Khởi động **23.982 giây**. Phí API trực tiếp **0 USD**.

| Bước sau khởi động | Số mẫu | p50 (giây) | p95 (giây) |
|---|---:|---:|---:|
| retrieval | 40 | 0.029 | 0.072 |
| answer | 40 | 7.651 | 19.761 |
| verification | 39 | 0.000 | 0.000 |
| total | 40 | 7.672 | 19.823 |

## Lỗi thực thi

- `answer/write/OllamaError` (1)
