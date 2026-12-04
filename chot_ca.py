"""Nghiệp vụ chốt ca bán hàng của cửa hàng dùng KiotViet.

Mặt hàng là tuple (mã, tên, tồn đầu ca); mã hàng là số nguyên 0..9999.
Giao dịch bán là tuple (mã, số lượng), theo thứ tự thời gian.
"""
import timeit

MAX_CODE = 9999
CATALOG = [
    (1001, "Mì Hảo Hảo", 50), (1002, "Sữa TH 180ml", 24), (2005, "Nước mắm Nam Ngư", 10),
    (3010, "Gạo ST25 5kg", 5), (4500, "Dầu ăn Neptune 1L", 8),
]
SALES = [(1001, 3), (2005, 10), (3010, 6), (9999, 1), (2005, 1), (1002, 24), (3010, 5)]


def make_catalog():
    """Có sẵn. Trả về bản sao danh mục mẫu."""
    return CATALOG[:]


def make_sales():
    """Có sẵn. Trả về bản sao các giao dịch mẫu."""
    return SALES[:]


def make_big_catalog(n):
    """Có sẵn. n mặt hàng (n <= 10000), mã rải khắp 0..9999, tồn 50."""
    return [(k * 7 % 10000, "Hàng %d" % k, 50) for k in range(n)]


def make_big_sales(m):
    """Có sẵn. m giao dịch giả lập."""
    return [(k * 13 % 10000, 1 + k % 5) for k in range(m)]


def close_slow(catalog, sales):
    """Có sẵn. Bản cũ đang chạy, KHÔNG sửa. Áp lần lượt các giao dịch: mã không có trong danh mục, hoặc số lượng
    lớn hơn tồn hiện tại, thì từ chối (tồn giữ nguyên). Trả về (list tồn cuối ca theo thứ tự danh mục,
    list số thứ tự giao dịch bị từ chối, đánh số từ 1)."""
    stocks = []
    for item in catalog:
        stocks = stocks + [item[2]]
    rejected = []
    for k in range(len(sales)):
        code, quantity = sales[k]
        position = -1
        for i in range(len(catalog)):
            if catalog[i][0] == code:
                position = i
        if position == -1 or quantity > stocks[position]:
            rejected = rejected + [k + 1]
        else:
            stocks[position] = stocks[position] - quantity
    return stocks, rejected


def close_fast(catalog, sales):
    """Tối ưu bằng địa chỉ trực tiếp: mã hàng 0..9999 là chỉ số của bảng vị trí."""
    # positions[code] lưu vị trí mặt hàng trong danh mục; -1 nghĩa là không tồn tại.
    positions = [-1] * (MAX_CODE + 1)
    stocks = [item[2] for item in catalog]

    for index, item in enumerate(catalog):
        code = item[0]
        if 0 <= code <= MAX_CODE:
            positions[code] = index

    rejected = []
    # Duyệt giao dịch đúng thứ tự thời gian để giữ nguyên nghiệp vụ của bản cũ.
    for sale_number, sale in enumerate(sales, start=1):
        code, quantity = sale
        if not 0 <= code <= MAX_CODE:
            rejected.append(sale_number)
            continue

        position = positions[code]
        if position == -1 or quantity > stocks[position]:
            rejected.append(sale_number)
        else:
            stocks[position] -= quantity

    return stocks, rejected


def add_sale(sales, code_text, quantity_text):
    """Thêm giao dịch hợp lệ, trả về (mã, số lượng); lỗi không làm đổi danh sách."""
    code_string = code_text.strip() if isinstance(code_text, str) else ""
    quantity_string = quantity_text.strip() if isinstance(quantity_text, str) else ""

    if len(code_string) != 4 or not code_string.isdigit():
        raise ValueError("Mã hàng phải gồm 4 chữ số")

    if not quantity_string.isdigit():
        raise ValueError("Số lượng phải là số nguyên dương")

    code = int(code_string)
    quantity = int(quantity_string)
    if quantity <= 0:
        raise ValueError("Số lượng phải là số nguyên dương")

    sale = (code, quantity)
    sales.append(sale)
    return sale


def benchmark(sizes, number=1):
    """Đo close_slow và close_fast trên n mặt hàng, n giao dịch; thời gian tính bằng ms."""
    results = []
    for n in sizes:
        catalog = make_big_catalog(n)
        sales = make_big_sales(n)
        old_ms = timeit.timeit(lambda: close_slow(catalog, sales), number=number) * 1000
        new_ms = timeit.timeit(lambda: close_fast(catalog, sales), number=number) * 1000
        results.append((n, old_ms, new_ms))
    return results
