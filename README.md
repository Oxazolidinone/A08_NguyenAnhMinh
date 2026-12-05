# Bài thực hành A08 — Bài nộp

Ngôn ngữ: Python 3.8+ (đã chạy thực tế với Python 3.14.6 trên macOS). Chỉ dùng thư viện chuẩn, không cần `pip install`.

## Cấu trúc

Mỗi bài nằm trong một thư mục riêng, có mã nguồn, kiểm thử, dữ liệu, kết quả chạy thực tế và README giải thích.

```
A08_submission/
├── README.md        ← tổng quan (file này)
├── run_all.sh       ← chạy lại cả 3 bài + kiểm thử, ghi kết quả vào bai*/results/
├── bai1/            ← Bài 1: làm sạch orders.csv, sửa báo cáo
│   ├── README.md          giải thích kết quả, sai sót của báo cáo, dữ liệu cần thêm, cách đối chiếu
│   ├── orders_report.py
│   ├── test_orders_report.py
│   ├── clean.csv, excluded.csv, summary.json   ← file nộp theo đề
│   ├── data/              orders.csv
│   └── results/           run_output.txt, test_output.txt
├── bai2/            ← Bài 2: tính thanh toán v1
│   ├── README.md          quy tắc tính, ca biên, so sánh với starter.py
│   ├── checkout_v1.py
│   ├── test_checkout_v1.py
│   ├── data/              sample_v1.json
│   └── results/           sample_v1_output.json, test_output.txt
└── bai3/            ← Bài 3: thanh toán v2 (thêm eligible)
    ├── README.md          phần thay đổi so với v1, kiểm thử hồi quy
    ├── checkout_v2.py
    ├── test_checkout_v2.py   (dùng ../bai2 để so sánh v2 với v1)
    ├── data/              sample_v2.json
    └── results/           sample_v2_output.json, test_output.txt
```

`data/` chỉ chứa dữ liệu đầu vào của đề mà chương trình và kiểm thử cần để chạy. Các ca biên (ngưỡng, trần giảm, dữ liệu sai) nằm trong bộ kiểm thử; log kiểm thử ở `results/test_output.txt`.

## Cách chạy

Chạy tất cả một lần (từ thư mục `A08_submission`):

```bash
./run_all.sh
```

Hoặc chạy từng bài — vào thư mục của bài đó rồi chạy:

```bash
cd bai1 && python3 orders_report.py data/orders.csv --out . && python3 -m unittest discover -s . -v
```

```bash
cd bai2 && python3 checkout_v1.py data/sample_v1.json && python3 -m unittest discover -s . -v
```

```bash
cd bai3 && python3 checkout_v2.py data/sample_v2.json && python3 -m unittest discover -s . -v
```

`checkout_v1.py` / `checkout_v2.py` đọc mảng JSON từ file (tham số dòng lệnh) hoặc từ stdin (`python3 checkout_v1.py < data/sample_v1.json`) và in ra mảng JSON.

## Kết quả tóm tắt

| Bài | Kết quả thực tế | Kiểm thử |
|---|---|---|
| 1 | 50 dòng → 20 đơn hợp lệ + 30 dòng loại; doanh thu **9,844,400 VND** (báo cáo nháp ghi sai 21,160,156); khách cao nhất **C01 – 1,860,000 VND** | 17 OK |
| 2 | sample_v1: S1 → 30,000; S2 → 30,001; S3 → 589,999 | 14 OK |
| 3 | sample_v2: giống v1; v2 trùng 100% với v1 khi eligible = subtotal | 12 OK |

Chi tiết và lập luận nằm trong README của từng bài.

## Cách tôi kiểm tra kết quả

- 43 kiểm thử tự động (`unittest`), log ở `bai*/results/test_output.txt`, gồm cả gọi chương trình qua dòng lệnh với file và stdin.
- Bài 1: tính lại độc lập bằng `awk`, kiểm tra từng số dòng loại khớp file gốc, phân rã con số báo cáo nháp thành từng nhóm lỗi và cộng lại khớp đúng.
- Bài 2: các ca biên được tính tay trước khi chạy; kiểm tra bất biến `total = subtotal − discount − voucher + shipping` và `discount ≤ 105,000` trên một dải giá trị.
- Bài 3: kiểm thử hồi quy v2 so với v1 (bảng biên + 5,000 ca ngẫu nhiên) khi eligible = subtotal.

Giả định và giới hạn của từng bài được ghi ở cuối README của bài đó.

## Sử dụng AI

Bài làm được thực hiện với sự hỗ trợ của trợ lý AI (Claude Code): AI đọc đề, đề xuất cấu trúc, viết mã, kiểm thử và bản nháp README. Tôi đã rà lại các quy tắc nghiệp vụ, các giả định và các con số (tính tay các ca biên, đối chiếu Bài 1 bằng cách tính thứ hai). Không dùng dữ liệu thật hay thông tin cá nhân; chỉ dùng dữ liệu giả lập của đề.

## Phần còn thiếu

Không có — cả ba bài đã hoàn thành và mọi kiểm thử đều chạy đạt.
