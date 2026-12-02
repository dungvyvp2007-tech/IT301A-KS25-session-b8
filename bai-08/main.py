"""Chương trình CLI kiểm tra lô voucher Lazada đợt 11.11."""

from __future__ import annotations

from voucher import (
    benchmark,
    find_duplicates_v1,
    find_duplicates_v2,
    format_duplicates,
    get_batch_summary,
    get_recent_vouchers,
    issue,
    make_vouchers,
)

MAIN_MENU = (
    "===== LAZADA - KIỂM TRA VOUCHER ĐỢT 11.11 =====\n"
    "1. Xem lô voucher\n"
    "2. Phát thêm voucher\n"
    "3. Kiểm tra mã trùng\n"
    "4. Đo so sánh hai giải pháp\n"
    "5. Thoát"
)


def _handle_view(vouchers: list[list]) -> None:
    """Xử lý chức năng 1: Xem lô voucher."""
    print("1. Toàn bộ  2. k voucher gần nhất")
    sub = input("Chọn cách xem: ").strip()

    if sub == "1":
        if not vouchers:
            print("Lô voucher đang trống.")
            return
        for idx, (code, value) in enumerate(vouchers, start=1):
            print(f"{idx}. {code} | {value}k")
        total_count, total_value = get_batch_summary(vouchers)
        print(f"Tổng: {total_count} voucher, giá trị {total_value}k")
    elif sub == "2":
        raw_k = input("Số voucher: ").strip()
        try:
            k = int(raw_k)
            if k <= 0:
                raise ValueError
        except ValueError:
            print("Lỗi: Số voucher phải là số nguyên dương")
            return

        recent = get_recent_vouchers(vouchers, k)
        for code, value in recent:
            print(f"{code} | {value}k")
    else:
        print("Lựa chọn không hợp lệ.")


def _handle_issue(vouchers: list[list]) -> None:
    """Xử lý chức năng 2: Phát thêm voucher."""
    raw_code = input("Mã voucher: ")
    raw_value = input("Giá trị (nghìn đồng): ")
    try:
        created = issue(vouchers, raw_code, raw_value)
    except ValueError as exc:
        print(str(exc))
        return

    print(
        f"Đã phát {created[0]} trị giá {created[1]}k. Lô có {len(vouchers)} voucher."
    )


def _handle_duplicates(vouchers: list[list]) -> None:
    """Xử lý chức năng 3: Kiểm tra mã trùng."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    sol = input("Chọn giải pháp: ").strip()

    if sol == "1":
        dupes = find_duplicates_v1(vouchers)
    elif sol == "2":
        dupes = find_duplicates_v2(vouchers)
    else:
        print("Lựa chọn không hợp lệ.")
        return

    print(format_duplicates(dupes))


def run() -> None:
    """Chạy vòng lặp menu chính của ứng dụng."""
    vouchers = make_vouchers()

    while True:
        print(MAIN_MENU)
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            _handle_view(vouchers)
        elif choice == "2":
            _handle_issue(vouchers)
        elif choice == "3":
            _handle_duplicates(vouchers)
        elif choice == "4":
            benchmark()
        elif choice == "5":
            print("Đã khóa lô voucher. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    run()