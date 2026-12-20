"""Giỏ hàng Hasaki: gộp sản phẩm trùng, giữ thứ tự thêm, đo bộ nhớ list, set, dict."""
import re
import sys


def parse_line(text):
    """(SKU in hoa, số lượng) từ chuỗi "SKU xSỐ"; SKU 4 đến 10 chữ cái hoặc chữ số, số lượng 1 đến 50."""
    # Chỉ chấp nhận SKU chữ/số và số lượng nguyên trong định dạng SKU xSỐ.
    match = re.fullmatch(r"\s*([A-Za-z0-9]{4,10})\s+x\s*(\d+)\s*", text)
    if match is None:
        raise ValueError(f"Dòng sản phẩm sai dạng: {text.strip()}")

    sku = match.group(1).upper()
    quantity_text = match.group(2).lstrip("0") or "0"
    if len(quantity_text) > 2:
        raise ValueError(f"Dòng sản phẩm sai dạng: {text.strip()}")
    quantity = int(quantity_text)
    if not 1 <= quantity <= 50:
        raise ValueError(f"Dòng sản phẩm sai dạng: {text.strip()}")
    return sku, quantity


def add_item(cart, text):
    """Thêm vào giỏ (dict SKU -> số lượng, giữ thứ tự thêm lần đầu); trả (SKU, số lượng mới)."""
    sku, quantity = parse_line(text)
    total = cart.get(sku, 0) + quantity
    if total > 50:
        raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")

    cart[sku] = total
    return sku, total


def remove_item(cart, sku_text):
    """Bỏ sản phẩm khỏi giỏ; trả số lượng đã bỏ."""
    sku = sku_text.strip().upper()
    if sku not in cart:
        raise ValueError(f"Giỏ không có {sku}")
    return cart.pop(sku)


def merge_lines(cart, pasted):
    """Gộp nhiều dòng cách nhau dấu chấm phẩy vào giỏ; kiểm tra hết trước khi thêm (lỗi thì giỏ không đổi). Trả số dòng."""
    parsed_lines = [parse_line(line.strip()) for line in pasted.split(";")]

    # Tính tổng tạm trước, bảo đảm mọi lỗi đều để nguyên giỏ ban đầu.
    pending_totals = {}
    for sku, quantity in parsed_lines:
        total = pending_totals.get(sku, cart.get(sku, 0)) + quantity
        if total > 50:
            raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")
        pending_totals[sku] = total

    cart.update(pending_totals)
    return len(parsed_lines)


def memory_report(sizes):
    """Mỗi n: (n, byte list, byte set, byte dict) của riêng vùng chứa với n SKU khác nhau (sys.getsizeof)."""
    rows = []
    for size in sizes:
        # Cùng một nhóm khóa được dùng cho ba vùng chứa; chỉ đo chính container.
        skus = [f"HS{index:06d}" for index in range(size)]
        sku_set = set(skus)
        sku_dict = dict.fromkeys(skus, 1)
        rows.append((size, sys.getsizeof(skus), sys.getsizeof(sku_set), sys.getsizeof(sku_dict)))
    return rows
