"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    cleaned = text.strip()
    if len(cleaned) != 5 or cleaned[2] != ":":
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    hour_str, minute_str = cleaned[:2], cleaned[3:]
    if not (hour_str.isascii() and hour_str.isdigit() and minute_str.isascii() and minute_str.isdigit()):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    hour = int(hour_str)
    minute = int(minute_str)
    if not (8 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    return cleaned


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    normalized_code = code.strip().upper()
    for show in shows:
        if show[0].upper() == normalized_code:
            return show
    raise ValueError(f"Không có suất {normalized_code}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    normalized_code = code.strip().upper()
    if not normalized_code or any(show[0].upper() == normalized_code for show in shows):
        raise ValueError(f"Mã suất trống hoặc đã có: {normalized_code}")

    clean_film = film.strip()
    if not clean_film:
        raise ValueError("Tên phim không được để trống")

    clean_time = check_time(time_text)

    try:
        seats = int(seats_text.strip())
    except ValueError:
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    if not (0 <= seats <= 200):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    shows.append([normalized_code, clean_film, clean_time, seats])
    return normalized_code


def _should_swap(first, second, mode):
    """Trả về True nếu suất first phải đứng sau suất second theo chế độ mode."""
    if mode == "gio":
        return (first[2], first[0]) > (second[2], second[0])
    # mode == "ghe": số ghế trống giảm dần, cùng số ghế thì mã tăng dần
    return (-first[3], first[0]) > (-second[3], second[0])


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    if mode not in ("gio", "ghe"):
        raise ValueError("Chế độ xếp phải là gio hoặc ghe")

    # Tạo bản chép để không làm thay đổi lịch gốc
    result = [show[:] for show in shows]
    n = len(result)
    if n <= 1:
        return result, 0

    passes = 0
    for i in range(n - 1):
        swapped = False
        passes += 1
        for j in range(n - 1 - i):
            if _should_swap(result[j], result[j + 1], mode):
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break
    return result, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)
    try:
        qty = int(qty_text.strip())
    except ValueError:
        raise ValueError("Số vé phải từ 1 đến 10")
    if not (1 <= qty <= 10):
        raise ValueError("Số vé phải từ 1 đến 10")

    if qty > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")

    show[3] -= qty
    return show[3]
