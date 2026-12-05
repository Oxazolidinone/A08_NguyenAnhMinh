# Bài 2 — Tính thanh toán v1

## Nội dung thư mục

```
bai2/
├── checkout_v1.py          ← chương trình v1
├── test_checkout_v1.py     ← 14 kiểm thử
├── data/                   ← sample_v1.json (dữ liệu đề)
└── results/                ← sample_v1_output.json, test_output.txt
```

## Cách chạy (trong thư mục `bai2`)

```bash
python3 checkout_v1.py data/sample_v1.json     # đọc từ file
python3 checkout_v1.py < data/sample_v1.json   # đọc từ stdin
python3 -m unittest discover -s . -v
```

Chương trình in ra một mảng JSON. Nếu toàn bộ đầu vào không phải JSON hợp lệ hoặc không phải mảng, chương trình ghi lỗi ra stderr và thoát với mã 2 (không có phần tử nào để giữ id).

Kết quả thực tế với `data/sample_v1.json`:

```json
[
  {"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000},
  {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001},
  {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 589999}
]
```

## Quy tắc tính

Công thức (mọi phép tính bằng số nguyên, không dùng float):

```
automatic_discount = min(subtotal * 11 // 100, 105000)   nếu subtotal > 560000, ngược lại 0
voucher_discount   = 0
shipping_out       = 0 nếu subtotal >= 1140000, ngược lại shipping
total              = subtotal - automatic_discount - voucher_discount + shipping_out
```

Các ca biên đã kiểm (xem `test_checkout_v1.py`, log ở `results/test_output.txt`):

| subtotal | discount | shipping (vào 30,000) | total | Ghi chú |
|---:|---:|---:|---:|---|
| 560,000 | 0 | 30,000 | 590,000 | đúng ngưỡng: chưa giảm (điều kiện `>`) |
| 560,001 | 61,600 | 30,000 | 528,401 | 61,600.11 làm tròn xuống |
| 954,545 | 104,999 | 30,000 | 879,546 | ngay dưới trần |
| 954,546 | 105,000 | 30,000 | 879,546 | chạm trần |
| 1,139,999 | 105,000 | 30,000 | 1,064,999 | chưa miễn ship |
| 1,140,000 | 105,000 | 0 | 1,035,000 | miễn ship (`>=`, theo subtotal trước giảm) |

Kiểm tra đầu vào: `subtotal`, `shipping` phải là số nguyên JSON trong [0, 1,000,000,000]. Bị từ chối: `true/false` (Python coi bool là int nên phải loại riêng bằng `type(v) is int`), chuỗi, `null`, số thập phân (kể cả `600000.0`), số âm, > 1e9, thiếu trường. Trường dư bị bỏ qua. Một phần tử lỗi chỉ trả `{id, error: "INVALID_INPUT"}`, các phần tử khác vẫn được xử lý, thứ tự đầu ra giữ nguyên thứ tự đầu vào.

Thay đổi so với `starter.py` của đề: starter cộng ship vào trước rồi giảm 10% trên cả tổng khi ≥ 500,000 (sai ngưỡng, sai tỷ lệ, giảm cả phí ship, không có trần, không miễn ship, dùng float), không kiểm tra đầu vào, và trả thiếu các trường bắt buộc. v1 được viết lại hoàn toàn.

## Giả định và giới hạn

- Số thập phân bị từ chối theo cách nó xuất hiện trong JSON: `600000.0` là số thập phân nên `INVALID_INPUT`, dù giá trị bằng số nguyên.
- `id` phải là chuỗi khác rỗng và duy nhất trong mảng. Nếu `id` lặp, **mọi** phần tử mang id đó trả `INVALID_INPUT` (vì không thể ghép kết quả theo id một cách rõ ràng). Phần tử không phải object hoặc thiếu id trả `{"id": null, "error": "INVALID_INPUT"}` (hoặc giữ nguyên id gốc nếu id có nhưng sai kiểu).
- Toàn bộ đầu vào không phải JSON / không phải mảng: thoát mã 2, ghi lỗi ra stderr.
- `NaN`/`Infinity` (Python json chấp nhận) bị coi là số thập phân → `INVALID_INPUT`.
