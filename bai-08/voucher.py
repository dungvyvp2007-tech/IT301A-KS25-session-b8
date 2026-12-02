from __future__ import annotations

import re
import timeit
from typing import Any

VALID_VALUES: tuple[int, ...] = (10, 20, 50, 100)
CODE_PATTERN = re.compile(r"^LZ[A-Z0-9]{6}$")

VoucherItem = list[Any]  # [ma_voucher: str, gia_tri: int]


def make_vouchers() -> list[VoucherItem]:
    """Trả về bản sao 7 voucher mẫu (LZ8K2Q1A xuất hiện 3 lần, LZ3M9P0B 2 lần)."""
    sample: list[VoucherItem] = [
        ["LZ8K2Q1A", 50],
        ["LZ3M9P0B", 20],
        ["LZ8K2Q1A", 50],
        ["LZ7T4R2C", 100],
        ["LZ3M9P0B", 20],
        ["LZ1X5W6D", 10],
        ["LZ8K2Q1A", 50],
    ]
    return [row[:] for row in sample]


def make_big_vouchers(n: int) -> list[VoucherItem]:
    """Tạo lô voucher giả lập gồm n phần tử để đo hiệu năng."""
    if n < 0:
        raise ValueError("n phải >= 0")
    result: list[VoucherItem] = []
    for i in range(n):
        # Tạo một số mã lặp lại theo chu kỳ để có cả mã trùng và mã riêng lẻ
        bucket = i % 500
        code = f"LZ{bucket:06d}"
        value = VALID_VALUES[i % len(VALID_VALUES)]
        result.append([code, value])
    return result


def normalize_code(raw_code: Any) -> str:
    """Chuẩn hóa mã voucher (loại bỏ khoảng trắng đầu/cuối và chuyển chữ hoa)."""
    if not isinstance(raw_code, str):
        raise ValueError(
            "Lỗi: Mã voucher phải gồm 8 ký tự chữ hoặc số và bắt đầu bằng LZ."
        )
    cleaned = raw_code.strip().upper()
    if not CODE_PATTERN.match(cleaned):
        raise ValueError(
            "Lỗi: Mã voucher phải gồm 8 ký tự chữ hoặc số và bắt đầu bằng LZ."
        )
    return cleaned


def _parse_voucher_value(raw_value: Any) -> int:
    """Kiểm tra giá trị voucher phải thuộc 10, 20, 50, 100."""
    if isinstance(raw_value, bool):
        raise ValueError("Lỗi: Giá trị voucher phải là một trong các mức: 10, 20, 50, 100.")
    if isinstance(raw_value, int):
        val = raw_value
    elif isinstance(raw_value, str):
        text = raw_value.strip()
        if not text:
            raise ValueError(
                "Lỗi: Giá trị voucher phải là một trong các mức: 10, 20, 50, 100."
            )
        try:
            val = int(text)
        except ValueError as exc:
            raise ValueError(
                "Lỗi: Giá trị voucher phải là một trong các mức: 10, 20, 50, 100."
            ) from exc
    else:
        raise ValueError(
            "Lỗi: Giá trị voucher phải là một trong các mức: 10, 20, 50, 100."
        )

    if val not in VALID_VALUES:
        raise ValueError("Lỗi: Giá trị voucher phải là một trong các mức: 10, 20, 50, 100.")
    return val


def issue(vouchers: list[VoucherItem], ma_voucher: Any, gia_tri: Any) -> VoucherItem:
    """Phát thêm voucher vào lô (cho phép trùng mã) và trả về voucher vừa tạo.

    Quy tắc kiểm tra dữ liệu:
    - `ma_voucher`: chuẩn hóa chữ hoa, phải đủ 8 ký tự chữ hoặc số (A-Z, 0-9) và
      bắt đầu bằng `LZ`. Nếu sai, raise ValueError(
      "Lỗi: Mã voucher phải gồm 8 ký tự chữ hoặc số và bắt đầu bằng LZ."
      ).
    - `gia_tri`: phải là số nguyên thuộc {10, 20, 50, 100} (nghìn đồng).
      Nếu sai, raise ValueError(
      "Lỗi: Giá trị voucher phải là một trong các mức: 10, 20, 50, 100."
      ).
    """
    code = normalize_code(ma_voucher)
    value = _parse_voucher_value(gia_tri)
    item: VoucherItem = [code, value]
    vouchers.append(item)
    return item


def get_recent_vouchers(vouchers: list[VoucherItem], k: int) -> list[VoucherItem]:
    """Trả về tối đa k voucher gần nhất theo thứ tự mới nhất trước (không đổi lô)."""
    if not isinstance(k, int) or isinstance(k, bool) or k <= 0:
        raise ValueError("Lỗi: Số voucher phải là số nguyên dương")
    recent_slice = vouchers[-k:]
    return [row[:] for row in reversed(recent_slice)]


def get_batch_summary(vouchers: list[VoucherItem]) -> tuple[int, int]:
    """Trả về (tổng_số_voucher, tổng_giá_trị_k) mà không làm đổi lô."""
    total_count = 0
    total_value = 0
    for _, gia_tri in vouchers:
        total_count += 1
        total_value += gia_tri
    return total_count, total_value


def find_duplicates_v1(vouchers: list[VoucherItem]) -> list[list[Any]]:
    """Giải pháp 1: Dò danh sách mã duy nhất rồi đếm từng mã trên toàn lô."""
    unique_codes: list[str] = []
    for row in vouchers:
        code = row[0]
        if code not in unique_codes:
            unique_codes.append(code)

    duplicates: list[list[Any]] = []
    for code in unique_codes:
        count = 0
        for row in vouchers:
            if row[0] == code:
                count += 1
        if count > 1:
            duplicates.append([code, count])

    # Sắp xếp theo mã voucher tăng dần
    duplicates.sort(key=lambda pair: pair[0])
    return duplicates


def find_duplicates_v2(vouchers: list[VoucherItem]) -> list[list[Any]]:
    """Giải pháp 2: Sắp xếp bản sao danh sách mã rồi đếm dải liên tiếp trong 1 lượt."""
    if not vouchers:
        return []

    copied_codes: list[str] = [row[0] for row in vouchers]
    copied_codes.sort()

    duplicates: list[list[Any]] = []
    current_code = copied_codes[0]
    current_count = 1

    for idx in range(1, len(copied_codes)):
        code = copied_codes[idx]
        if code == current_code:
            current_count += 1
        else:
            if current_count > 1:
                duplicates.append([current_code, current_count])
            current_code = code
            current_count = 1

    if current_count > 1:
        duplicates.append([current_code, current_count])

    return duplicates


def format_duplicates(duplicates: list[list[Any]]) -> str:
    """Định dạng danh sách mã trùng theo mẫu 'Mã trùng: <mã> (<k> lần), ...'."""
    if not duplicates:
        return "Không có mã trùng."
    parts = [f"{code} ({count} lần)" for code, count in duplicates]
    return "Mã trùng: " + ", ".join(parts)


def benchmark() -> list[tuple[int, float, float]]:
    """Đo so sánh thời gian chạy find_duplicates_v1 và find_duplicates_v2 bằng timeit."""
    sizes = [1_000, 2_000, 4_000]
    rows: list[tuple[int, float, float]] = []
    prev_v1: float | None = None
    prev_v2: float | None = None

    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n in sizes:
        batch = make_big_vouchers(n)
        repeat_v1 = 10
        repeat_v2 = 200

        t1 = (timeit.timeit(lambda b=batch: find_duplicates_v1(b), number=repeat_v1) / repeat_v1) * 1000.0
        t2 = (timeit.timeit(lambda b=batch: find_duplicates_v2(b), number=repeat_v2) / repeat_v2) * 1000.0

        if prev_v1 is None or prev_v1 == 0:
            col1 = f"{t1:.1f}"
        else:
            col1 = f"{t1:.1f} (x{t1 / prev_v1:.1f})"

        if prev_v2 is None or prev_v2 == 0:
            col2 = f"{t2:.1f}"
        else:
            col2 = f"{t2:.1f} (x{t2 / prev_v2:.1f})"

        print(f"{n} | {col1} | {col2}")
        rows.append((n, t1, t2))
        prev_v1 = t1
        prev_v2 = t2

    return rows