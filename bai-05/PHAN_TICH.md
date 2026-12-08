# Phân tích và thiết kế: sao kê MB Bank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| `1. Xem sao kê gần nhất` (`latest_first`) | `k: int` dương (và lịch sử giao dịch `list`) | Tối đa `k` giao dịch mới nhất trước, dạng `<mã> \| <nội dung> \| <+/-tiền>` | `k` lớn hơn số giao dịch -> in tất cả; lịch sử rỗng -> không in gì; `k <= 0` hoặc sai kiểu -> `Lỗi: Số giao dịch phải là số nguyên dương` |
| `2. Ghi giao dịch` (`add_tx`) | `content: str`, `amount_text: str` | `Đã ghi <mã>: <+/-tiền>.` và thêm giao dịch vào cuối lịch sử | Nội dung trống -> `Lỗi: Nội dung không được để trống`; số tiền `0`, `-0`, `1.5`, chữ, chỉ có dấu -> `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)` |
| `3. Quan sát dung lượng list` (`capacity_steps`) | `n: int` trong `[1, 100]` | Bảng các mốc `số phần tử \| getsizeof (byte)` khi dung lượng đổi | `n < 1`, `n > 100` hoặc sai kiểu -> `Lỗi: n phải là số nguyên từ 1 đến 100` |
| `4. Đo bản cũ và bản mới` (`benchmark`) | Không nhập thêm (dùng các mốc `n` có sẵn) | Bảng `n \| insert(0) (ms) \| đọc từ cuối (ms)` | Dữ liệu lớn (`20.000`, `40.000`, `80.000`) chạy theo từng mốc; `300.000` giao dịch sao kê trong `< 1s` |
| `5. Thoát` (`main`) | Lựa chọn `5` | Thoát khỏi vòng lặp menu | Chọn sai menu (`9`, chữ, rỗng) -> `Lỗi: Lựa chọn không hợp lệ (chọn 1-5)` |

## 2. Luồng chương trình

1. Khởi tạo danh sách giao dịch từ `make_txs()` và lặp menu `1..5` trong `main()`.
2. Đọc lựa chọn người dùng; nếu chọn `1`–`4`, gọi hàm xử lý tương ứng và bắt `ValueError` để in `"Lỗi: <thông báo>"` rồi quay lại menu.
3. Trong chức năng `1`, kiểm tra `k >= 1` rồi lấy danh sách mới nhất trước bằng cách đọc chỉ số từ cuối + `append` (không sửa lịch sử gốc).
4. Trong chức năng `2`, kiểm tra `content` khác rỗng và `amount_text` là số nguyên khác `0`, tự sinh mã `MB...` tiếp theo và `append` vào cuối lịch sử (nếu lỗi thì giữ nguyên lịch sử).
5. Trong chức năng `3` và `4`, gọi `capacity_steps(n)` hoặc `benchmark(...)` và in từng dòng kết quả; nếu chọn `5` thì thoát vòng lặp.

## 3. insert(0) và đọc từ cuối

Với `n` giao dịch, `statement_slow` dùng `insert(0, tx)` nên ở bước thứ `i` (`0 <= i < n`) phải dịch `i` phần tử đang có sang phải; tổng số phần tử bị dịch là `n * (n - 1) // 2` (`O(n^2)` thời gian, `O(n)` bộ nhớ phụ). Cách đọc chỉ số từ cuối và `append` (`latest_first`) chạy `O(k)` (tối đa `O(n)`), bộ nhớ phụ `O(k)` (tối đa `O(n)`). Khi `n` gấp đôi, thời gian `insert(0)` tăng khoảng `~4` lần, còn đọc từ cuối tăng khoảng `~2–3` lần.

Phiên bản Python, máy đo: Python 3.14.6 trên máy LENOVO (Model 83JC), AMD Ryzen 5 7235HS, 24576MB RAM, Windows 11 Home Single Language 64-bit *(số đo bảng dưới lấy từ dữ liệu bạn cung cấp; bạn chạy trực tiếp `benchmark` trên máy mình trước khi nộp)*[cite: 2].

| n | insert(0) (ms) | Đọc từ cuối (ms) |
|---|---|---|
|20000 | 51.34 | 0.67|
|40000 | 199.14 | 1.97|
|80000 | 813.22 | 4.85|

## 4. Mốc dung lượng list (n = 40)

*(Mốc dưới đây là số đo giả lập trên môi trường chạy thử; hãy chạy `capacity_steps(40)` trực tiếp trên máy của bạn để lấy đúng mốc của máy).*

| Số phần tử | getsizeof (byte) | Tăng thêm |
|---|---|---|
| `0` | `56` | `0` |
| `1` | `88` | `+32` |
| `5` | `120` | `+32` |
| `9` | `184` | `+64` |
| `17` | `248` | `+64` |
| `25` | `312` | `+64` |
| `33` | `376` | `+64` |

Vì sao append tính trung bình vẫn nhanh: list cấp phát dư thêm một số ô trống phía sau nên đa số lần `append` chỉ cần ghi thẳng vào ô trống kế tiếp trong `O(1)`; chỉ thỉnh thoảng hết chỗ mới cấp phát vùng nhớ mới và sao chép phần tử, chia đều chi phí ra nhiều lần thêm nên chi phí trung bình mỗi `append` vẫn là `O(1)`.