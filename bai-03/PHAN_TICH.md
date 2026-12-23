# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem suất chiếu | `sub_choice` (`str`): `1` (theo giờ) hoặc `2` (theo ghế trống) | Danh sách `<mã> \| <giờ> \| <tên phim> \| <k ghế trống / Hết vé>` và dòng `(xếp xong sau <k> lượt)` | Menu phụ khác `1`/`2`: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.`<br>Suất 0 ghế: in `Hết vé`<br>Cùng khóa (`S1` và `S5` cùng 42 ghế): `S1` đứng trước `S5`<br>Không làm đổi danh sách gốc |
| 2. Thêm suất chiếu | `code` (`str`), `film` (`str`), `time_text` (`str`: `HH:MM`), `seats_text` (`str`: `0..200`) | `Đã thêm suất <MÃ>` | Mã trống hoặc trùng (không phân biệt hoa/thường): `Lỗi: Mã suất trống hoặc đã có: <mã>`<br>Tên phim trống: `Lỗi: Tên phim không được để trống`<br>Giờ sai (`07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ): `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`<br>Số ghế sai: `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| 3. Đặt vé | `code` (`str`), `qty_text` (`str`: `1..10`) | `Đặt vé thành công. Còn <k> ghế` | Không tìm thấy suất: `Lỗi: Không có suất <mã>`<br>Số vé ngoài `1..10` hoặc không phải số nguyên: `Lỗi: Số vé phải từ 1 đến 10`<br>Đặt quá số ghế còn lại (kể cả suất hết vé): `Lỗi: Suất <mã> chỉ còn <k> ghế` (không đổi số ghế) |
| 4. Thoát | Lựa chọn `4` (`str`) | `Tạm biệt!` | Chọn menu chính ngoài `1..4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

1. Khởi tạo lịch mẫu `shows = make_shows()` (5 suất theo thứ tự nhập).
2. Lặp vô hạn:
   - In menu chính (1–4) và đọc `choice`.
   - Nếu `choice == "1"`:
     - In menu phụ (`1. Theo giờ chiếu`, `2. Theo ghế trống`) và đọc `sub_choice`.
     - Nếu khác `"1"` và `"2"` → in `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` rồi quay lại menu chính.
     - Gọi `sort_shows(shows, "gio" hoặc "ghe")` để nhận `(rows, passes)` trên bản chép.
     - In từng suất (nếu `seats == 0` thì in `Hết vé`) và in `(xếp xong sau <passes> lượt)`.
   - Nếu `choice == "2"`: đọc mã suất, tên phim, giờ chiếu, số ghế → gọi `add_show` trong `try...except ValueError`.
   - Nếu `choice == "3"`: đọc mã suất, số vé → gọi `book` trong `try...except ValueError`.
   - Nếu `choice == "4"`: in `Tạm biệt!` và thoát vòng lặp.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`

## 3. Hàm so sánh cho hai cách xếp

Mỗi suất có dạng `[mã, tên_phim, giờ, ghế_trống]`. Để xét suất `a` có đứng trước suất `b` không:
- **Theo giờ chiếu (`mode == "gio"`):** giờ tăng dần, cùng giờ thì mã tăng dần:
  - `a` đứng trước `b` khi `(a[2], a[0]) < (b[2], b[0])` (vì giờ chuẩn `HH:MM` có đủ 2 chữ số nên so chuỗi trực tiếp tương đương so thời gian).
  - Cần hoán đổi cặp kề `(a, b)` khi `(a[2], a[0]) > (b[2], b[0])`.
- **Theo ghế trống (`mode == "ghe"`):** ghế trống giảm dần, cùng số ghế thì mã tăng dần:
  - `a` đứng trước `b` khi `(-a[3], a[0]) < (-b[3], b[0])` (tức `a[3] > b[3]`, hoặc `a[3] == b[3]` và `a[0] < b[0]`).
  - Cần hoán đổi cặp kề `(a, b)` khi `(-a[3], a[0]) > (-b[3], b[0])`.

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước
- **B1:** Tạo bản chép `result = [show[:] for show in shows]` để giữ nguyên lịch gốc; đặt `n = len(result)`. Nếu `n <= 1` trả `(result, 0)`.
- **B2:** Đặt `passes = 0`. Lặp `i` từ `0` đến `n - 2`:
  - Đặt `swapped = False`, tăng `passes += 1`.
  - Lặp `j` từ `0` đến `n - 2 - i`:
    - Nếu `_should_swap(result[j], result[j + 1], mode)` thì đổi chỗ `result[j]` và `result[j + 1]`, đặt `swapped = True`.
  - Nếu `not swapped` thì `break` (dừng sớm).
- **B3:** Trả về `(result, passes)`.

### Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu sort_shows(shows, mode)"] --> B["result = chép shows; n = len(result)"]
    B --> C{"n <= 1?"}
    C -- Có --> D["Trả (result, 0)"]
    C -- Không --> E["passes = 0; i = 0"]
    E --> F{"i < n - 1?"}
    F -- Không --> M["Trả (result, passes)"]
    F -- Có --> G["swapped = False; passes += 1; j = 0"]
    G --> H{"j < n - 1 - i?"}
    H -- Có --> I{"result[j] sau result[j+1]?"}
    I -- Có --> J["Đổi chỗ; swapped = True"] --> K["j += 1"] --> H
    I -- Không --> K
    H -- Hết --> L{"swapped == False?"}
    L -- Có --> M
    L -- Không --> N["i += 1"] --> F
```

### Chạy tay xếp theo giờ trên 5 suất mẫu

Ban đầu: `[S1 (19:30), S2 (09:15), S3 (14:00), S4 (10:45), S5 (21:50)]`

| Lượt | Các cặp đổi chỗ | Danh sách sau lượt | `swapped` |
|---|---|---|---|
| 1 (`i=0`, `j=0..3`) | `(S1, S2)`, `(S1, S3)`, `(S1, S4)` | `[S2 (09:15), S3 (14:00), S4 (10:45), S1 (19:30), S5 (21:50)]` | `True` |
| 2 (`i=1`, `j=0..2`) | `(S3, S4)` | `[S2 (09:15), S4 (10:45), S3 (14:00), S1 (19:30), S5 (21:50)]` | `True` |
| 3 (`i=2`, `j=0..1`) | Không có | `[S2 (09:15), S4 (10:45), S3 (14:00), S1 (19:30), S5 (21:50)]` | `False` → dừng |

- **Vì sao lượt cuối (lượt 3) không đổi chỗ mà vẫn phải chạy?** Ở cuối lượt 2, thuật toán chỉ biết là *có đổi chỗ xảy ra* (`swapped = True`) và phần tử lớn thứ hai đã về đúng vị trí, nhưng chưa thể chắc chắn phần còn lại phía trước (`[S2, S4, S3]`) đã hoàn toàn có thứ tự hay chưa. Vì vậy phải chạy thêm lượt 3 để xác nhận không còn cặp nào sai thứ tự (`swapped = False`) rồi mới dừng sớm.
