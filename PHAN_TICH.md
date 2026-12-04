# Phân tích và thiết kế: chốt ca KiotViet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Trường hợp lỗi / bẫy |
|---|---|---|---|
| 1. Xem danh mục đầu ca | Không nhập; dùng `catalog` là list tuple `(mã, tên, tồn)` | In từng mặt hàng theo thứ tự danh mục, mã đủ 4 chữ số: `mã | tên | tồn số` | Danh mục rỗng thì không có dòng mặt hàng; không làm thay đổi danh mục |
| 2. Ghi giao dịch bán | `code_text`, `quantity_text` là chuỗi | Thêm tuple `(mã, số lượng)` vào cuối `sales`; in số thứ tự giao dịch, mã và số lượng | Mã không đúng 4 chữ số: `Mã hàng phải gồm 4 chữ số`; số lượng không phải số nguyên dương: `Số lượng phải là số nguyên dương`; dữ liệu sai không làm đổi `sales` |
| 3. Chốt ca | `catalog`, `sales` là hai list | Trả về `(stocks, rejected)`; in tồn cuối từng mặt hàng và số thứ tự giao dịch bị từ chối | Mã không có trong danh mục hoặc lượng bán lớn hơn tồn hiện tại thì từ chối; bán đúng bằng tồn là hợp lệ; danh mục rỗng thì mọi giao dịch bị từ chối |
| 4. Đo bản cũ và bản mới | `SIZES = (500, 1000, 2000)` | In thời gian `close_slow` và `close_fast` theo mili giây | Không thay đổi dữ liệu mẫu; phép đo phụ thuộc máy và phiên bản Python |
| 5. Thoát | Lựa chọn menu `"5"` | In `Đã chốt sổ. Tạm biệt!` và kết thúc | Lựa chọn khác 1–5 in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình

1. Tạo bản sao danh mục bằng `make_catalog()` và giao dịch bằng `make_sales()`.
2. Hiển thị menu, nhận lựa chọn.
3. Nếu chọn 1: duyệt danh mục và in mã, tên, tồn đầu ca.
4. Nếu chọn 2: nhập mã và số lượng; gọi `add_sale`. Nếu hợp lệ thì thêm giao dịch; nếu lỗi thì in `Lỗi: ...` và quay lại menu.
5. Nếu chọn 3: gọi `close_fast`; in tồn cuối ca và danh sách giao dịch bị từ chối.
6. Nếu chọn 4: gọi `benchmark(SIZES)` và in bảng thời gian.
7. Nếu chọn 5: in lời chào kết thúc và dừng vòng lặp.

## 2. Phân tích `close_slow`

Gọi `n` là số mặt hàng trong danh mục và `m` là số giao dịch.

| Nội dung | Kết quả theo n, m | Lý do |
|---|---|---|
| Số lần so sánh mã | Chính xác `n × m` lần trong phần dò danh mục (nếu n > 0) | Với mỗi giao dịch, vòng `for i` luôn duyệt hết danh mục; không `break` khi tìm thấy |
| Big-O thời gian | Phần dò mã là `O(nm)`; cộng thêm cách nối list lặp có thể làm tổng thời gian tới `O(n² + nm + m²)` trong trường hợp nhiều giao dịch bị từ chối | `stocks = stocks + [...]` và `rejected = rejected + [...]` tạo list mới và sao chép phần tử mỗi lần nối |
| Bộ nhớ phụ | `O(n + m)` cho `stocks` và `rejected` | Tồn cuối ca có tối đa n phần tử, danh sách từ chối có tối đa m phần tử |

Với 10.000 mặt hàng và 200.000 giao dịch, riêng phần dò mã có thể thực hiện `10.000 × 200.000 = 2.000.000.000` phép so sánh. Đây là nguyên nhân bản cũ chậm.

## 3. Thiết kế `close_fast` và số đo

### Dựa vào điều gì của mã hàng?

Mã hàng là số nguyên nằm trong miền cố định từ `0000` đến `9999`, không trùng nhau. Vì miền mã nhỏ và liên tục, có thể dùng **địa chỉ trực tiếp**: tạo list `positions` có 10.000 ô; `positions[code]` lưu vị trí của mặt hàng trong danh mục. Giá trị `-1` biểu thị mã không tồn tại.

Khi xử lý giao dịch, tra `positions[code]` bằng truy cập chỉ số list, không phải duyệt lại toàn bộ danh mục. Sau đó kiểm tra số lượng với tồn hiện tại. Các giao dịch vẫn được xử lý theo thứ tự thời gian để bảo đảm kết quả khớp `close_slow`.

### Các bước của thuật toán

1. Tạo `positions = [-1] * 10000`.
2. Tạo `stocks` là bản sao tồn đầu ca theo thứ tự danh mục.
3. Duyệt danh mục một lần: gán `positions[mã] = vị_trí`.
4. Duyệt giao dịch theo thứ tự:
   - Mã ngoài miền hoặc `positions[mã] == -1`: từ chối.
   - Số lượng lớn hơn tồn hiện tại: từ chối, tồn giữ nguyên.
   - Ngược lại: trừ số lượng khỏi tồn.
5. Trả về `stocks` và `rejected`; không sửa `catalog` hoặc `sales`.

### Độ phức tạp

- Khởi tạo và lập bảng vị trí: `O(10000 + n)`.
- Xử lý m giao dịch: `O(m)`, vì mỗi giao dịch chỉ tra một chỉ số và cập nhật tồn.
- Tổng thời gian: `O(10000 + n + m)`, hay `O(n + m)` khi miền mã 10.000 là hằng số.
- Bộ nhớ phụ: `O(10000 + n + m)` nếu tính cả hai danh sách kết quả; riêng bảng tra cứu có 10.000 ô. Không dùng `dict`, `set` và không gọi `close_slow`.

### Số đo trên máy thực hiện

Phiên bản Python: **Python 3.13.5**, Linux x86_64. Mỗi cấu hình đo một lần bằng `timeit`; thời gian có thể khác trên máy khác.

| n | Bản cũ (ms) | Bản mới (ms) |
|---:|---:|---:|
| 500 | 8.709 | 0.277 |
| 1000 | 38.419 | 0.431 |
| 2000 | 141.424 | 1.225 |

Ngoài bảng đo, chương trình kiểm tra tải lớn đã chạy đạt yêu cầu: 10.000 mặt hàng và 200.000 giao dịch trong giới hạn 1 giây. Kết quả kiểm thử kỳ vọng là 44.000 giao dịch bị từ chối và tổng tồn cuối ca bằng 88.000.

## 4. Nghiên cứu mở rộng

### Địa chỉ trực tiếp dùng được khi nào?

Dùng được khi khóa/mã là số nguyên trong một miền nhỏ, đã biết trước và có thể dùng trực tiếp làm chỉ số mảng/list. Ưu điểm là tra cứu theo chỉ số rất nhanh, thời gian gần `O(1)`. Nhược điểm là phải dành chỗ cho toàn bộ miền mã, kể cả những mã chưa xuất hiện; vì vậy sẽ lãng phí nếu miền mã rất lớn nhưng số mã thực tế ít.

### Nếu mã hàng là mã vạch 13 chữ số thì cần bao nhiêu bộ nhớ?

Mã vạch 13 chữ số có thể có từ `0000000000000` đến `9999999999999`, tức cần tối đa `10^13` vị trí nếu dùng địa chỉ trực tiếp. Trên máy 64-bit, một list Python thường cần xấp xỉ 8 byte cho mỗi ô tham chiếu, nên riêng vùng tham chiếu ước lượng khoảng:

`10^13 × 8 = 80.000.000.000.000 bytes ≈ 80 TB`.

Đây là ước lượng theo số byte cho các ô tham chiếu; chưa tính chi phí phụ của đối tượng và cấu trúc list. Không nên tạo list lớn như vậy. Kết quả `sys.getsizeof` cụ thể trong `nghien_cuu.py` phụ thuộc phiên bản Python và nền tảng.

### Bảng băm giải quyết thế nào? (ý tưởng)

Bảng băm không cấp một ô cho mọi mã có thể có. Nó tính hàm băm từ mã để đưa mã về một chỉ số trong bảng nhỏ hơn. Hai mã khác nhau đôi khi có thể rơi vào cùng vị trí (va chạm), nên cấu trúc phải có cách xử lý va chạm và vẫn so sánh khóa gốc để xác nhận đúng mã. Nhờ vậy, bộ nhớ chủ yếu phụ thuộc số phần tử thực tế thay vì toàn bộ miền `10^13`. Python mô tả `dict` của CPython là bảng băm có thể thay đổi kích thước; tra cứu thường có thời gian trung bình `O(1)` khi phân bố băm phù hợp.

### Kết quả `nghien_cuu.py`

Khi chạy trên Python 3.13.5, Linux x86_64:

- `sys.getsizeof([-1] * 10**4)` = **80.056 bytes**.
- `sys.getsizeof([-1] * 10**6)` = **8.000.056 bytes**.
- Ước lượng cho `10^13` ô = **80.000.560.000.000 bytes**, xấp xỉ **80 TB**.
- Sáu mã vạch được thử và phần dư khi chia cho 10.007:
  - `8934567890123` → 7481
  - `8934567900130` → 7481
  - `6901234567890` → 2934
  - `4712345678901` → 4363
  - `8809876543210` → 3452
  - `9551234567894` → 528
- Có va chạm: `8934567890123` và `8934567900130` cùng phần dư **7481**.

Lưu ý: `sys.getsizeof` đo kích thước trực tiếp của list, không cộng kích thước các đối tượng được list tham chiếu. Trong phép thử `[-1] * n`, các ô cùng tham chiếu đến giá trị `-1`, vì vậy kết quả phù hợp để ước lượng vùng chứa tham chiếu của list.

### Nguồn đã đọc

1. Python Documentation – Built-in Types, mục Bytearray Objects: https://docs.python.org/3/library/stdtypes.html#bytearray-objects
2. Python Documentation – Design and History FAQ, mục “How are dictionaries implemented in CPython?”: https://docs.python.org/3/faq/design.html#how-are-dictionaries-implemented
