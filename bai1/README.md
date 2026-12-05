# Bài 1 — Kiểm tra và sửa báo cáo

## Nội dung thư mục

```
bai1/
├── orders_report.py        ← chương trình làm sạch + tính lại báo cáo
├── test_orders_report.py   ← 17 kiểm thử
├── clean.csv               ← đơn hợp lệ (order_id, customer_id, revenue_vnd)
├── excluded.csv            ← dòng bị loại (row, order_id, reason)
├── summary.json            ← valid_orders, revenue_vnd, revenue_by_customer
├── data/                   ← orders.csv (dữ liệu đề)
└── results/                ← run_output.txt, test_output.txt (kết quả chạy thực tế)
```

## Cách chạy (trong thư mục `bai1`)

```bash
python3 orders_report.py data/orders.csv --out .
python3 -m unittest discover -s . -v
```

Kết quả thực tế: `rows=50 clean=20 excluded=30 revenue_vnd=9,844,400`; `Ran 17 tests ... OK`.

## Kết quả đúng

| Chỉ số | Báo cáo nháp | Kết quả sau khi làm sạch |
|---|---|---|
| Số dòng / số đơn | 50 dòng | **20 đơn hợp lệ** (50 dòng = 20 hợp lệ + 30 bị loại) |
| Doanh thu | 21,160,156 "VND" | **9,844,400 VND** |

Dòng bị loại (30): DUPLICATE 5, STATUS 22 (PENDING 8, CANCELLED 7, REFUNDED 7), MISSING_AMOUNT 1 (O012), NEGATIVE_AMOUNT 1 (O018, −100), CURRENCY 1 (O024, 200 EUR).

Doanh thu theo khách hàng (`summary.json`):

| Khách | Doanh thu (VND) |
|---|---:|
| **C01** | **1,860,000** |
| C02 | 1,690,000 |
| C07 | 1,684,400 |
| C04 | 1,670,000 |
| C03 | 1,300,000 |
| C06 | 950,000 |
| C05 | 690,000 |
| **Tổng** | **9,844,400** |

**Khách hàng có doanh thu cao nhất: C01 (1,860,000 VND, 3 đơn O014, O042, O007).** Khoảng cách với C02 (−170,000) và C07 (−175,600) nhỏ; doanh thu C07 có 694,400 VND đến từ một đơn USD nên phụ thuộc vào tỷ giá cố định 24,800.

## Sai sót trong báo cáo nháp

Con số 21,160,156 đúng là tổng thô cột `amount` của cả 50 dòng (đã tái hiện trong test `test_draft_report_figure_is_raw_column_sum`). Tách ra:

| Thành phần trong 21,160,156 | Số tiền | Vì sao sai |
|---|---:|---|
| 22 đơn không phải COMPLETED | 11,700,000 | PENDING chưa phát sinh doanh thu, CANCELLED/REFUNDED đã hủy/hoàn |
| 5 dòng trùng (O012, O001, O002, O030, O006) | 310,028 | Một đơn bị đếm hai lần |
| O024: 200 EUR | 200 | Cộng EUR như VND; EUR không được hỗ trợ |
| O018: −100 | −100 | Số âm không phải doanh thu hợp lệ |
| O006: 28 USD | 28 | Cộng 28 như 28 VND, đúng phải là 28 × 24,800 = 694,400 |
| 19 đơn hợp lệ còn lại (VND) | 9,150,000 | Đúng |

Đối chiếu: 9,150,000 + 28 + 11,700,000 + 310,028 + 200 − 100 = 21,160,156 (khớp báo cáo nháp). Sửa: bỏ các dòng không hợp lệ và quy đổi USD → 9,150,000 + 694,400 = **9,844,400 VND**.

Tóm lại các lỗi: (1) "số dòng = 50" không phải số đơn — tính cả dòng trùng và đơn chưa/không hoàn tất; (2) cộng lẫn nhiều loại tiền tệ không quy đổi; (3) tính cả đơn PENDING/CANCELLED/REFUNDED; (4) cộng số âm; (5) bản ghi thiếu số tiền bị bỏ qua im lặng thay vì được ghi nhận là lỗi dữ liệu.

**Kết luận của báo cáo cũng sai:**

- *"Khách có doanh thu cao nhất là khách có lợi nhuận cao nhất"* — không suy ra được. Lợi nhuận = doanh thu − giá vốn − chiết khấu/voucher − phí vận chuyển doanh nghiệp chịu − phí thanh toán − chi phí hoàn/hủy… Dữ liệu chỉ có doanh thu, không có chi phí nào, nên **không thể xác định lợi nhuận** của bất kỳ khách nào.
- *"Cấp toàn bộ ngân sách ưu đãi cho khách đó"* — **không có cơ sở**. Với 20 đơn/7 khách, chênh lệch giữa top 3 chỉ ~10%; dồn toàn bộ ngân sách vào một khách tạo rủi ro tập trung, và doanh thu quá khứ cao không có nghĩa là ưu đãi sẽ tạo thêm doanh thu (khách có thể mua dù không có ưu đãi). Phân bổ ngân sách cần đo hiệu quả tăng thêm (uplift), không chỉ xếp hạng doanh thu.

## Dữ liệu cần thêm

- Để tính lợi nhuận: giá vốn/biên lợi nhuận theo sản phẩm hoặc dòng đơn, chiết khấu/voucher đã áp dụng, phí vận chuyển và phí thanh toán, chi phí xử lý hoàn/hủy.
- Để phân bổ ngân sách: lịch sử mua theo thời gian (tần suất, lần mua gần nhất, giá trị vòng đời), kết quả các chiến dịch ưu đãi trước (tỷ lệ phản hồi, nhóm đối chứng), tỷ lệ hoàn/hủy theo khách, tổng ngân sách và mục tiêu (giữ chân / tăng giá trị đơn / kéo khách mới).
- Để dữ liệu đáng tin hơn: ngày đặt/hoàn tất đơn (kỳ báo cáo), tỷ giá theo ngày giao dịch thay vì tỷ giá cố định, nguồn gốc dòng trùng và đơn thiếu tiền (O012) — cần hỏi lại hệ thống nguồn chứ không tự điền.

## Cách đối chiếu kết quả

1. **Mọi dòng được tính đúng một lần:** 20 (clean) + 30 (excluded) = 50 dòng dữ liệu; số dòng trong `excluded.csv` không lặp; `order_id` trong `clean.csv` không lặp.
2. **Số dòng khớp file:** với mỗi dòng trong `excluded.csv`, dòng thứ `row` của `orders.csv` thực sự bắt đầu bằng `order_id` đó (test tự động).
3. **Tổng khớp chi tiết:** tổng `revenue_by_customer` = `revenue_vnd` = tổng cột `revenue_vnd` trong `clean.csv`.
4. **Tính độc lập lần hai:** viết lại quy tắc bằng một dòng `awk` riêng (không dùng mã Python) — ra cùng 20 đơn, 9,844,400 VND, cùng số theo khách và cùng số lượng từng lý do loại.
5. **Đối chiếu ngược về báo cáo nháp:** phân rã 21,160,156 thành từng nhóm lỗi như bảng trên, cộng lại khớp đúng từng đồng.

## Giả định và giới hạn

- Dòng đầu tiên của một `order_id` luôn được "giữ" để xét trùng, kể cả khi chính nó bị loại vì lý do khác (vd O012: dòng 3 → MISSING_AMOUNT, dòng 8 → DUPLICATE).
- `row` là số dòng vật lý trong file (header = dòng 1). File gốc dùng xuống dòng CRLF; `csv` của Python xử lý đúng.
- So khớp `status` và `currency` sau khi bỏ khoảng trắng, phân biệt hoa thường (không tự sửa "usd" → "USD"); dữ liệu đề không có trường hợp này.
- `amount` không phải số nguyên (vd `12.5`, chữ) ở đơn COMPLETED: đề không có mã lý do nên chương trình **dừng và báo lỗi** thay vì tự xếp vào lý do nào đó. Dữ liệu đề không có trường hợp này.
- Tỷ giá cố định 24,800 theo đề, không theo ngày giao dịch.
