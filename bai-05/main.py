"""Chương trình menu dòng lệnh sao kê MB Bank. Chạy: python main.py"""
from sao_ke import make_txs, money, add_tx, latest_first, capacity_steps, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MB BANK - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê gần nhất")
    print("2. Ghi giao dịch")
    print("3. Quan sát dung lượng list")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def _xu_ly_xem_sao_ke(lich_su):
    """Xử lý chức năng 1: nhập k và in tối đa k giao dịch gần nhất (mới nhất trước)."""
    chuoi_k = input("Số giao dịch: ").strip()
    try:
        so_giao_dich = int(chuoi_k)
        if so_giao_dich < 1:
            raise ValueError
    except ValueError:
        print("Lỗi: Số giao dịch phải là số nguyên dương")
        return

    danh_sach_sao_ke = latest_first(lich_su, so_giao_dich)
    for ma_gd, noi_dung, so_tien in danh_sach_sao_ke:
        print(f"{ma_gd} | {noi_dung} | {money(so_tien)}")


def _xu_ly_ghi_giao_dich(lich_su):
    """Xử lý chức năng 2: đọc nội dung và số tiền, ghi vào cuối lịch sử."""
    noi_dung = input("Nội dung: ")
    chuoi_so_tien = input("Số tiền (âm là tiền ra): ")
    try:
        giao_dich_moi = add_tx(lich_su, noi_dung, chuoi_so_tien)
        print(f"Đã ghi {giao_dich_moi[0]}: {money(giao_dich_moi[2])}.")
    except ValueError as loi:
        print(f"Lỗi: {loi}")


def _xu_ly_dung_luong_list():
    """Xử lý chức năng 3: nhập n (1-100) và in các mốc thay đổi dung lượng list."""
    chuoi_n = input("Nhập n (1-100): ").strip()
    try:
        so_luong = int(chuoi_n)
        if not (1 <= so_luong <= 100):
            raise ValueError
        cac_moc = capacity_steps(so_luong)
    except ValueError:
        print("Lỗi: Số phần tử phải là số nguyên từ 1 đến 100")
        return

    print("số phần tử | getsizeof (byte)")
    for so_pt, dung_luong in cac_moc:
        print(f"{so_pt} | {dung_luong}")


def _xu_ly_do_hieu_nang():
    """Xử lý chức năng 4: so sánh thời gian statement_slow và latest_first."""
    bang_do = benchmark(SIZES, number=3)
    print("n | insert(0) (ms) | đọc từ cuối (ms)")
    for n, ms_cu, ms_moi in bang_do:
        print(f"{n} | {ms_cu:.2f} | {ms_moi:.2f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    lich_su = make_txs()

    while True:
        show_menu()
        lua_chon = input("Chọn chức năng (1-5): ").strip()

        if lua_chon == "1":
            _xu_ly_xem_sao_ke(lich_su)
        elif lua_chon == "2":
            _xu_ly_ghi_giao_dich(lich_su)
        elif lua_chon == "3":
            _xu_ly_dung_luong_list()
        elif lua_chon == "4":
            _xu_ly_do_hieu_nang()
        elif lua_chon == "5":
            print("Cảm ơn quý khách đã sử dụng MB Bank!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()