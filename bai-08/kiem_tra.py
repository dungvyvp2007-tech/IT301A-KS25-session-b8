"""Script kiểm thử tự động 8 mục cho Lazada Voucher Check CLI."""

from __future__ import annotations

import subprocess
import sys
import time

from voucher import (
    benchmark,
    find_duplicates_v1,
    find_duplicates_v2,
    format_duplicates,
    get_batch_summary,
    get_recent_vouchers,
    issue,
    make_big_vouchers,
    make_vouchers,
)


def test_1_sample_data_and_duplicates() -> None:
    vouchers = make_vouchers()
    assert len(vouchers) == 7
    d1 = find_duplicates_v1(vouchers)
    d2 = find_duplicates_v2(vouchers)
    assert d1 == [["LZ3M9P0B", 2], ["LZ8K2Q1A", 3]]
    assert d1 == d2
    assert format_duplicates(d1) == "Mã trùng: LZ3M9P0B (2 lần), LZ8K2Q1A (3 lần)"


def test_2_issue_allows_duplicate_and_normalizes() -> None:
    vouchers = make_vouchers()
    created = issue(vouchers, "lz1x5w6d", 10)
    assert created == ["LZ1X5W6D", 10]
    assert len(vouchers) == 8
    d2 = find_duplicates_v2(vouchers)
    assert ["LZ1X5W6D", 2] in d2


def test_3_trap_2_empty_single_no_dupes() -> None:
    assert find_duplicates_v1([]) == []
    assert find_duplicates_v2([]) == []
    assert format_duplicates([]) == "Không có mã trùng."
    assert get_batch_summary([]) == (0, 0)

    single = [["LZ9A1B2C", 50]]
    assert find_duplicates_v1(single) == []
    assert find_duplicates_v2(single) == []

    no_dupe = [["LZ111111", 10], ["LZ222222", 20], ["LZ333333", 50]]
    assert find_duplicates_v1(no_dupe) == []
    assert find_duplicates_v2(no_dupe) == []


def test_4_trap_3_invalid_issue_inputs() -> None:
    vouchers = make_vouchers()
    snapshot = [row[:] for row in vouchers]

    bad_codes = ["", "LZ123", "AB123456", "LZ12345!", "LZ1234567"]
    for bad in bad_codes:
        try:
            issue(vouchers, bad, 50)
            assert False, f"Phải báo lỗi với mã {bad!r}"
        except ValueError:
            pass

    bad_values = [0, 5, 15, 200, -10, "30", True]
    for val in bad_values:
        try:
            issue(vouchers, "LZ555555", val)
            assert False, f"Phải báo lỗi với giá trị {val!r}"
        except ValueError:
            pass

    assert vouchers == snapshot


def test_5_trap_4_does_not_mutate_order() -> None:
    vouchers = make_vouchers()
    original = [row[:] for row in vouchers]
    _ = find_duplicates_v1(vouchers)
    _ = find_duplicates_v2(vouchers)
    _ = get_recent_vouchers(vouchers, 3)
    assert vouchers == original


def test_6_recent_vouchers_and_invalid_k() -> None:
    vouchers = make_vouchers()
    recent_2 = get_recent_vouchers(vouchers, 2)
    assert recent_2 == [["LZ8K2Q1A", 50], ["LZ1X5W6D", 10]]

    for bad_k in [0, -2, "2", True]:
        try:
            get_recent_vouchers(vouchers, bad_k)  # type: ignore[arg-type]
            assert False, "Phải báo lỗi k không hợp lệ"
        except ValueError as exc:
            assert str(exc) == "Lỗi: Số voucher phải là số nguyên dương"


def test_7_scale_200k_and_benchmark() -> None:
    big_200k = make_big_vouchers(200_000)
    start = time.perf_counter()
    dupes_200k = find_duplicates_v2(big_200k)
    elapsed = time.perf_counter() - start
    assert len(dupes_200k) == 500
    assert elapsed < 2.0, f"Giải pháp 2 với 200.000 mã chạy quá lâu: {elapsed:.3f}s"

    bench_rows = benchmark()
    assert [r[0] for r in bench_rows] == [1_000, 2_000, 4_000]


def test_8_cli_end_to_end() -> None:
    scripted_input = (
        "\n".join(
            [
                "8",          # Menu chính sai (Bẫy 5)
                "1",          # Xem lô voucher
                "9",          # Menu phụ sai (Bẫy 5)
                "1",          # Xem toàn bộ
                "1",          # Xem lô voucher
                "2",          # k voucher gần nhất
                "0",          # k sai (Bẫy 5)
                "2",          # Phát thêm voucher
                "SAI",        # Mã sai (Bẫy 3)
                "50",
                "2",          # Phát thêm voucher
                "lz1x5w6d",   # Mã trùng viết thường -> hợp lệ
                "10",
                "3",          # Kiểm tra mã trùng
                "2",          # Giải pháp 2
                "5",          # Thoát
            ]
        )
        + "\n"
    )

    proc = subprocess.run(
        [sys.executable, "main.py"],
        input=scripted_input,
        text=True,
        capture_output=True,
        check=True,
    )
    out = proc.stdout
    assert "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5." in out
    assert "Lựa chọn không hợp lệ." in out
    assert "Lỗi: Số voucher phải là số nguyên dương" in out
    assert (
        "Lỗi: Mã voucher phải gồm 8 ký tự chữ hoặc số và bắt đầu bằng LZ." in out
    )
    assert "Đã phát LZ1X5W6D trị giá 10k. Lô có 8 voucher." in out
    assert "Mã trùng: LZ1X5W6D (2 lần), LZ3M9P0B (2 lần), LZ8K2Q1A (3 lần)" in out
    assert "Đã khóa lô voucher. Tạm biệt!" in out


def main() -> None:
    test_1_sample_data_and_duplicates()
    test_2_issue_allows_duplicate_and_normalizes()
    test_3_trap_2_empty_single_no_dupes()
    test_4_trap_3_invalid_issue_inputs()
    test_5_trap_4_does_not_mutate_order()
    test_6_recent_vouchers_and_invalid_k()
    test_7_scale_200k_and_benchmark()
    test_8_cli_end_to_end()
    print("Tất cả 8 mục kiểm thử đều đạt!")


if __name__ == "__main__":
    main()