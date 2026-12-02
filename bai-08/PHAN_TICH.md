# PHÂN TÍCH & THIẾT KẾ — LAZADA VOUCHER CHECK CLI (ĐỢT 11.11)

## 1. Input / Output từng chức năng (Trường hợp thường & Bẫy dữ liệu)

Mỗi voucher trong lô có dạng `[ma_voucher, gia_tri]`, với `ma_voucher` là chuỗi 8 ký tự chữ hoặc số bắt đầu bằng `LZ` (chuẩn hóa chữ hoa) và `gia_tri` thuộc `{10, 20, 50, 100}` (nghìn đồng). Lưu ý ràng buộc: **không dùng `dict`, `set`, hay `collections`** trong giải pháp nghiệp vụ, và **không làm đổi thứ tự/nội dung lô đầu vào**.

### Chức năng 1 — Xem lô voucher
* **1.1. Toàn bộ (`1`)**:
  * **Input:** Chọn `1` trên menu phụ; danh sách lô hiện tại.
  * **Output (thường):** Liệt kê từng voucher đánh số `1..n` dạng `<stt>. <mã> | <giá_tri>k`, cuối cùng in:
    `Tổng: <n> voucher, giá trị <tổng>k`
  * **Bẫy 2 (lô rỗng):** Lô không có phần tử nào -> In `Lô voucher đang trống.`
* **1.2. `k` voucher phát gần nhất (`2`)**:
  * **Input:** Chọn `2` trên menu phụ; số nguyên dương `k`. Nếu `k > len(vouchers)`, lấy toàn bộ lô theo chiều mới nhất trước.
  * **Output (thường):** Liệt kê tối đa `k` voucher cuối lô theo thứ tự **mới nhất trước** (`<mã> | <giá_tri>k`).
  * **Bẫy 5 (`k` không hợp lệ):** `k` không phải số nguyên dương (`0`, `-1`, `1.5`, chữ...) -> In `Lỗi: Số voucher phải là số nguyên dương` và quay lại menu chính.

### Chức năng 2 — Phát thêm voucher
* **Input:** Mã voucher (ví dụ `lz1x5w6d` -> chuẩn hóa `LZ1X5W6D`) và giá trị (`10`, `20`, `50`, `100`).
* **Output (thường):** Mã trùng vẫn được thêm vào cuối lô; in:
  `Đã phát <mã> trị giá <giá_tri>k. Lô có <tổng_so_voucher> voucher.`
* **Bẫy 3 (dữ liệu phát sai):** Mã không đủ 8 ký tự chữ/số, không bắt đầu bằng `LZ`, hoặc giá trị không thuộc `10, 20, 50, 100` -> Không thêm vào lô, in thông báo lỗi đúng theo docstring của `issue`.

### Chức năng 3 — Kiểm tra mã trùng
* **Input:** Chọn `1` (Giải pháp 1) hoặc `2` (Giải pháp 2) trên menu phụ.
* **Output (thường):** In theo mã tăng dần:
  `Mã trùng: <mã1> (<k1> lần), <mã2> (<k2> lần)`
* **Bẫy 1 & Bẫy 4:** Mỗi mã trùng chỉ liệt kê một lần kèm đúng số lần xuất hiện; thứ tự lô gốc giữ nguyên.
* **Bẫy 2:** Lô rỗng, 1 voucher, hoặc không có mã trùng -> In `Không có mã trùng.`

### Chức năng 4 — Đo so sánh hai giải pháp
* **Input:** Gọi `benchmark()` với `make_big_vouchers(n)` tại `n = 1000, 2000, 4000`.
* **Output:** Bảng đo thời gian bằng `timeit`:
  `n | giải pháp 1 (ms) | giải pháp 2 (ms)` kèm hệ số tăng `(x...)`.

### Chức năng 5 — Thoát
* **Input:** Chọn `5` trên menu chính.
* **Output:** In `Đã khóa lô voucher. Tạm biệt!` và dừng chương trình.

### Bẫy 5 — Menu sai
* Sai ở menu phụ -> In `Lựa chọn không hợp lệ.`
* Sai ở menu chính -> In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`

---

## 2. Luồng chương trình (Mã giả)

```text
vouchers = make_vouchers()
Vòng lặp chính:
  In menu chính (1..5)
  Đọc choice = input("Chọn chức năng (1-5): ").strip()
  Nếu choice == "1":
    In menu phụ ("1. Toàn bộ  2. k voucher gần nhất")
    Đọc sub = input("Chọn cách xem: ").strip()
    Nếu sub == "1":
      Nếu vouchers rỗng -> In "Lô voucher đang trống."
      Ngược lại -> In từng dòng "<i+1>. <ma> | <gia>k" và "Tổng: <n> voucher, giá trị <tong>k"
    Ngược lại nếu sub == "2":
      Đọc raw_k = input("Số voucher: ").strip()
      Kiểm tra k là số nguyên dương (> 0):
        Nếu sai -> In "Lỗi: Số voucher phải là số nguyên dương", quay lại menu chính
      Lấy tối đa k phần tử cuối đảo ngược (mới nhất trước) và in "<ma> | <gia>k"
    Ngược lại:
      In "Lựa chọn không hợp lệ."
  Ngược lại nếu choice == "2":
    Đọc raw_code, raw_val
    Gọi issue(vouchers, raw_code, raw_val)
    Nếu hợp lệ -> In "Đã phát <ma> trị giá <gia>k. Lô có <len(vouchers)> voucher."
    Nếu lỗi -> In thông báo lỗi từ issue, không sửa vouchers
  Ngược lại nếu choice == "3":
    In menu phụ ("1. Giải pháp 1  2. Giải pháp 2")
    Đọc sol = input("Chọn giải pháp: ").strip()
    Nếu sol == "1": dupes = find_duplicates_v1(vouchers)
    Ngược lại nếu sol == "2": dupes = find_duplicates_v2(vouchers)
    Ngược lại: In "Lựa chọn không hợp lệ."; tiếp tục vòng lặp chính
    Nếu dupes rỗng -> In "Không có mã trùng."
    Ngược lại -> In "Mã trùng: " + nối các "<ma> (<lan> lần)" theo mã tăng dần
  Ngược lại nếu choice == "4":
    Gọi benchmark()
  Ngược lại nếu choice == "5":
    In "Đã khóa lô voucher. Tạm biệt!"
    Thoát vòng lặp
  Ngược lại:
    In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
3. Hai giải pháp tìm mã trùng (không dùng dict, set, collections)
Giải pháp 1 (find_duplicates_v1): Dò tuyến tính đếm trực tiếp trên danh sách
Ý tưởng: Lấy danh sách các mã duy nhất (theo thứ tự xuất hiện), với mỗi mã duyệt lại toàn bộ lô để đếm số lần xuất hiện; giữ các mã có count > 1, sau đó sắp xếp kết quả theo mã tăng dần.

Mã giả:

Plaintext
seen_codes = []
For [code, _] in vouchers:
  If code not in seen_codes:
    seen_codes.append(code)
duplicates = []
For code in seen_codes:
  count = 0
  For [c, _] in vouchers:
    If c == code:
      count += 1
  If count > 1:
    duplicates.append([code, count])
Sắp xếp duplicates theo code tăng dần
Return duplicates
Giải pháp 2 (find_duplicates_v2): Sắp xếp bản sao mã rồi gom nhóm một lượt
Ý tưởng: Sao chép toàn bộ mã voucher ra một list mới và sắp xếp tăng dần (O(n log n)), sau đó duyệt một lượt qua danh sách đã sắp xếp để đếm số lần liên tiếp của từng mã (O(n)). Các mã giống nhau nằm cạnh nhau nên chỉ cần một pass duy nhất.

Mã giả:

Plaintext
If vouchers rỗng: Return []
sorted_codes = sorted([row[0] for row in vouchers])
duplicates = []
cur_code = sorted_codes[0]
cur_count = 1
For i from 1 to len(sorted_codes) - 1:
  If sorted_codes[i] == cur_code:
    cur_count += 1
  Else:
    If cur_count > 1:
      duplicates.append([cur_code, cur_count])
    cur_code = sorted_codes[i]
    cur_count = 1
If cur_count > 1:
  duplicates.append([cur_code, cur_count])
Return duplicates  # đã tự động theo mã tăng dần
Minh họa trên lô mẫu 7 voucher
Lô mẫu:

LZ8K2Q1A | 50k

LZ3M9P0B | 20k

LZ8K2Q1A | 50k

LZ7T4R2C | 100k

LZ3M9P0B | 20k

LZ1X5W6D | 10k

LZ8K2Q1A | 50k

Với Giải pháp 1: Các mã duy nhất là LZ8K2Q1A (đếm cả 7 phần tử -> 3), LZ3M9P0B (đếm cả 7 phần tử -> 2), LZ7T4R2C (1), LZ1X5W6D (1). Lọc count > 1 và sắp xếp theo mã tăng dần -> [["LZ3M9P0B", 2], ["LZ8K2Q1A", 3]].

Với Giải pháp 2: sorted_codes = ["LZ1X5W6D", "LZ3M9P0B", "LZ3M9P0B", "LZ7T4R2C", "LZ8K2Q1A", "LZ8K2Q1A", "LZ8K2Q1A"]. Gom nhóm liên tiếp: LZ3M9P0B xuất hiện 2 lần, LZ8K2Q1A xuất hiện 3 lần -> [["LZ3M9P0B", 2], ["LZ8K2Q1A", 3]].

Lựa chọn cho lô 200.000 mãChọn Giải pháp 2 (find_duplicates_v2). Với $n = 200.000$, giải pháp 1 có số bước bậc hai nên mất hàng chục giây đến hàng phút, không kịp trước giờ mở bán; trong khi giải pháp 2 chạy $O(n \log n)$ trên Python list (Timsort cài đặt bằng C), hoàn thành dưới 2 giây và chỉ tốn thêm bộ nhớ phụ cỡ vài megabyte cho mảng mã sao chép.