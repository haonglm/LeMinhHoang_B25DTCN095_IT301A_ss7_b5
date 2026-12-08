"""Nghiệp vụ sao kê tài khoản trên ứng dụng MB Bank.

Lịch sử giao dịch là list, cũ trước mới sau; mỗi giao dịch là [mã, nội dung, số tiền] (số tiền âm là tiền ra).
Sao kê hiển thị mới nhất trước.
"""
import re
import sys
import timeit

SAMPLE = [
    ["MB001", "Lương tháng 10", 15000000], ["MB002", "Tiền điện", -650000], ["MB003", "Chuyển khoản cho mẹ", -2000000],
    ["MB004", "Hoàn tiền Shopee", 120000], ["MB005", "Tiền nhà", -4500000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"MB{k + 1:06d}", "Giao dịch", (k % 7 - 3) * 10000] for k in range(n)]


def money(amount):
    """Có sẵn. -650000 -> "-650.000đ", 120000 -> "+120.000đ"."""
    return ("+" if amount > 0 else "-") + f"{abs(amount):,}".replace(",", ".") + "đ"


def statement_slow(txs):
    """Có sẵn. Bản cũ: list mọi giao dịch, mới nhất trước, dựng bằng insert(0, ...)."""
    result = []
    for tx in txs:
        result.insert(0, tx)
    return result


def _tao_ma_giao_dich_tiep_theo(txs):
    """Sinh mã giao dịch dạng MB + ít nhất 3 chữ số dựa trên số thứ tự lớn nhất hiện có."""
    so_lon_nhat = 0
    for giao_dich in txs:
        if isinstance(giao_dich, (list, tuple)) and len(giao_dich) >= 1 and isinstance(giao_dich[0], str):
            khop = re.fullmatch(r"MB(\d+)", giao_dich[0].strip())
            if khop:
                so_thu_tu = int(khop.group(1))
                if so_thu_tu > so_lon_nhat:
                    so_lon_nhat = so_thu_tu
    return f"MB{so_lon_nhat + 1:03d}"


def _chuyen_so_tien(amount_text):
    """Kiểm tra và chuyển chuỗi số tiền thành số nguyên khác 0; lỗi thì ném ValueError."""
    if isinstance(amount_text, bool) or not isinstance(amount_text, str):
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")

    chuoi_so = amount_text.strip()
    if not chuoi_so or chuoi_so in ("+", "-"):
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")

    # Tách dấu +/- để kiểm tra phần chữ số (cũng hỗ trợ định dạng dấu chấm hàng nghìn như -45.000)
    dau = -1 if chuoi_so.startswith("-") else 1
    phan_so = chuoi_so[1:] if chuoi_so[0] in "+-" else chuoi_so

    if "." in phan_so:
        nhom = phan_so.split(".")
        if len(nhom) > 1 and all(p.isdigit() for p in nhom) and len(nhom[0]) >= 1 and all(len(p) == 3 for p in nhom[1:]):
            phan_so = "".join(nhom)
        else:
            raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")

    if not phan_so.isdigit():
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")

    gia_tri = dau * int(phan_so)
    if gia_tri == 0:
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")
    return gia_tri


def add_tx(txs, content, amount_text):
    """Ghi giao dịch vào cuối, mã "MB" + số thứ tự 3 chữ số (ít nhất). Lỗi (lịch sử giữ nguyên):
    "Nội dung không được để trống", "Số tiền phải là số nguyên khác 0 (âm là tiền ra)"."""
    if not isinstance(content, str) or content.strip() == "":
        raise ValueError("Nội dung không được để trống")

    so_tien = _chuyen_so_tien(amount_text)
    ma_gd = _tao_ma_giao_dich_tiep_theo(txs)
    giao_dich_moi = [ma_gd, content.strip(), so_tien]
    txs.append(giao_dich_moi)
    return giao_dich_moi


def latest_first(txs, k):
    """List k giao dịch gần nhất, mới nhất trước (k lớn hơn số giao dịch thì trả tất cả). Đọc theo chỉ số từ cuối, dùng append;
    không dùng insert, reverse, [::-1], reversed. Không làm đổi txs."""
    if not txs or k <= 0:
        return []

    tong_so = len(txs)
    so_lay = k if k < tong_so else tong_so
    ket_qua = []
    # Duyệt chỉ số từ phần tử cuối lùi dần và append -> O(k) thời gian, O(k) bộ nhớ phụ
    for chi_so in range(tong_so - 1, tong_so - 1 - so_lay, -1):
        ket_qua.append(txs[chi_so])
    return ket_qua


def capacity_steps(n):
    """Thêm lần lượt n phần tử (số 0) vào một list rỗng; trả về list bộ (số phần tử, sys.getsizeof) tại lúc bắt đầu
    và mỗi khi getsizeof thay đổi (tức là list vừa chuyển sang vùng nhớ lớn hơn)."""
    if type(n) is not int or n < 1 or n > 100:
        raise ValueError("n phải là số nguyên từ 1 đến 100")

    danh_sach = []
    dung_luong_truoc = sys.getsizeof(danh_sach)
    cac_moc = [(0, dung_luong_truoc)]

    for so_phan_tu in range(1, n + 1):
        danh_sach.append(0)
        dung_luong_hien_tai = sys.getsizeof(danh_sach)
        if dung_luong_hien_tai != dung_luong_truoc:
            cac_moc.append((so_phan_tu, dung_luong_hien_tai))
            dung_luong_truoc = dung_luong_hien_tai

    return cac_moc


def benchmark(sizes, number=3):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần statement_slow và một lần latest_first(txs, n) (ms).
    Trả về list bộ (n, ms bản cũ, ms bản mới)."""
    ket_qua = []
    for n in sizes:
        lich_su = make_big_txs(n)
        # Đo thời gian bản cũ insert(0, ...) và bản mới đọc từ cuối + append (đổi sang ms)
        thoi_gian_cu_ms = timeit.timeit(lambda: statement_slow(lich_su), number=number) * 1000.0 / number
        thoi_gian_moi_ms = timeit.timeit(lambda: latest_first(lich_su, n), number=number) * 1000.0 / number
        ket_qua.append((n, thoi_gian_cu_ms, thoi_gian_moi_ms))
    return ket_qua