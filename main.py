"""Chương trình menu dòng lệnh chốt ca KiotViet. Chạy: python main.py"""
from chot_ca import make_catalog, make_sales, close_fast, add_sale, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """In menu chính."""
    print()
    print("===== KIOTVIET - CHỐT CA BÁN HÀNG =====")
    print("1. Xem danh mục đầu ca")
    print("2. Ghi giao dịch bán")
    print("3. Chốt ca")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def main():
    """Vòng lặp menu; thao tác sai được báo lỗi và chương trình tiếp tục."""
    catalog = make_catalog()
    sales = make_sales()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            for code, name, stock in catalog:
                print(f"{code:04d} | {name} | tồn {stock}")

        elif choice == "2":
            code_text = input("Mã hàng: ")
            quantity_text = input("Số lượng: ")
            try:
                code, quantity = add_sale(sales, code_text, quantity_text)
                print(f"Đã ghi giao dịch {len(sales)}: {code:04d} x {quantity}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            stocks, rejected = close_fast(catalog, sales)
            for item, remaining in zip(catalog, stocks):
                code, name, _ = item
                print(f"{code:04d} | {name} | còn {remaining}")
            if rejected:
                print("Giao dịch bị từ chối: " + ", ".join(str(number) for number in rejected))
            else:
                print("Giao dịch bị từ chối: không có")

        elif choice == "4":
            print("n | bản cũ (ms) | bản mới (ms)")
            for n, old_ms, new_ms in benchmark(SIZES):
                print(f"{n} | {old_ms:.3f} | {new_ms:.3f}")

        elif choice == "5":
            print("Đã chốt sổ. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
