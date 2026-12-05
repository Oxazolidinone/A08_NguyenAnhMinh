# Bài 3 — Thanh toán v2 (thêm `eligible`)

## Nội dung thư mục

```
bai3/
├── checkout_v2.py          ← chương trình v2 (độc lập, không sửa v1)
├── test_checkout_v2.py     ← 12 kiểm thử, gồm kiểm thử hồi quy so với ../bai2/checkout_v1.py
├── data/                   ← sample_v2.json (dữ liệu đề)
└── results/                ← sample_v2_output.json, test_output.txt
```

Kiểm thử hồi quy cần thư mục `bai2` nằm cạnh `bai3` (giữ nguyên cấu trúc bài nộp).

## Cách chạy (trong thư mục `bai3`)

```bash
python3 checkout_v2.py data/sample_v2.json     # đọc từ file
python3 checkout_v2.py < data/sample_v2.json   # đọc từ stdin
python3 -m unittest discover -s . -v
```

Kết quả thực tế với `data/sample_v2.json` (giống v1 vì eligible = subtotal):

```json
[
  {"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000},
  {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001},
  {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 589999}
]
```

## Phần thay đổi so với v1

Các dòng thay đổi được đánh dấu `# v2` trong mã.

1. Đọc thêm `eligible`; bắt buộc là số nguyên trong [0, subtotal]. Thiếu, sai kiểu, âm hoặc lớn hơn subtotal → `INVALID_INPUT`.
2. Điều kiện giảm (> 560,000), mức giảm 11% (làm tròn xuống) và trần 105,000 tính trên **eligible**.
3. Không đổi: miễn phí ship vẫn xét `subtotal >= 1,140,000`; `total` vẫn = `subtotal − discount − voucher + shipping`; voucher vẫn = 0; giao diện JSON và mã lỗi giữ nguyên.
4. "Trần kết hợp nếu có": đề hiện chỉ có một khoản giảm (voucher = 0), nên trần 105,000 cũng là trần tổng giảm; tổng giảm không bao giờ vượt eligible (11% × eligible ≤ eligible).

Ví dụ: subtotal 1,200,000, eligible 500,000 → không giảm (eligible chưa qua ngưỡng) nhưng vẫn miễn ship (subtotal đủ ngưỡng) → total 1,200,000.

**Kiểm thử thêm** (`test_checkout_v2.py`): bảng ca biên theo eligible, kiểm tra kiểu/khoảng của eligible, mức giảm chỉ phụ thuộc eligible, và **kiểm thử hồi quy**: chạy toàn bộ bảng ca biên của v1 và 5,000 đầu vào ngẫu nhiên (seed cố định, gồm cả các ngưỡng) qua v2 với `eligible = subtotal` — kết quả trùng khớp 100% với v1; các đầu vào lỗi của v1 vẫn lỗi ở v2. v1 để nguyên trong file riêng để làm mốc so sánh.

## Giả định và giới hạn

Giống Bài 2 (xem `../bai2/README.md`), cộng thêm: thiếu `eligible` → `INVALID_INPUT` vì đề ghi "bắt buộc"; `eligible` chỉ được kiểm khi `subtotal` đã hợp lệ (cần subtotal làm cận trên).
