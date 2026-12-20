"""Chương trình menu dòng lệnh giỏ hàng Hasaki. Chạy: python main.py"""
from gio_hang import add_item, remove_item, merge_lines, memory_report

SIZES = (1000, 10000, 100000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== HASAKI - GIỎ HÀNG =====")
    print("1. Xem giỏ")
    print("2. Thêm sản phẩm")
    print("3. Bỏ sản phẩm")
    print("4. Dán nhiều dòng từ bảng tính")
    print("5. Đo bộ nhớ list, set, dict")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    cart = {"SRM0101": 2, "TONER22": 1}

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
        except EOFError:
            print("Đã lưu giỏ hàng. Tạm biệt!")
            return

        if choice not in {"1", "2", "3", "4", "5", "6"}:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        elif choice == "1":
            if cart:
                print(", ".join(f"{sku} x{quantity}" for sku, quantity in cart.items()))
            else:
                print("Giỏ hàng trống.")
        elif choice == "2":
            try:
                item_text = input("Sản phẩm: ")
                sku, quantity = add_item(cart, item_text)
                print(f"Giỏ có {sku} x{quantity}.")
            except ValueError as error:
                print(f"Lỗi: {error}")
            except EOFError:
                print("Lỗi: Chưa nhập sản phẩm.")
        elif choice == "3":
            try:
                sku_text = input("SKU cần bỏ: ")
                remove_item(cart, sku_text)
                print("Đã bỏ 1 sản phẩm.")
            except ValueError as error:
                print(f"Lỗi: {error}")
            except EOFError:
                print("Lỗi: Chưa nhập SKU.")
        elif choice == "4":
            try:
                pasted = input("Các dòng sản phẩm (cách nhau bằng dấu ;): ")
                line_count = merge_lines(cart, pasted)
                print(f"Đã gộp {line_count} dòng. Giỏ có {len(cart)} sản phẩm.")
            except ValueError as error:
                print(f"Lỗi: {error}")
            except EOFError:
                print("Lỗi: Chưa nhập các dòng sản phẩm.")
        elif choice == "5":
            print("n | list (byte) | set (byte) | dict (byte)")
            for size, list_bytes, set_bytes, dict_bytes in memory_report(SIZES):
                print(f"{size} | {list_bytes} | {set_bytes} | {dict_bytes}")
        else:
            print("Đã lưu giỏ hàng. Tạm biệt!")
            return


if __name__ == "__main__":
    main()
