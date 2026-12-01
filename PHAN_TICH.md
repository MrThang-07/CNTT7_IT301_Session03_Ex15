# Phản biện mã do AI viết: thống kê chi tiêu theo nhóm lồng nhau

Kết quả dưới đây lấy từ lần chạy thật (Python 3.13). Ký hiệu kết quả là (tổng, số giao dịch, số cấp). "Sau khi sửa" là kết quả của ba hàm đã sửa và `total_spending_loop`.

## 1. Các bộ dữ liệu thử

| Bộ | Dữ liệu | Hàm | Kết quả đúng | Kết quả của mã AI | Đúng / Sai | Sau khi sửa |
|---|---|---|---|---|---|---|
| 1 | `[120000, -20000]` (hoàn tiền ở cấp ngoài) | total_spending | 100000 | 120000 | Sai | 100000 (đúng) |
| 2 | `[100000, [50000, -50000]]` (hoàn tiền trong nhóm con) | total_spending | 100000 | 150000 | Sai | 100000 (đúng) |
| 2 | (cùng dữ liệu) | count_transactions | 3 | 4 | Sai | 3 (đúng) |
| 3 | `[120000, [45000, -45000], [[250000], -50000]]` (ví dụ của đề) | total_spending | 320000 | 415000 | Sai | 320000 (đúng) |
| 3 | (cùng dữ liệu) | count_transactions | 5 | 8 | Sai | 5 (đúng) |
| 4 | `[10, [20, 30], 40]` (đếm có nhóm con) | count_transactions | 4 | 5 | Sai | 4 (đúng) |
| 5 | `[10, []]` (nhóm rỗng) | count_transactions | 1 | 2 | Sai | 1 (đúng) |
| 6 | `[[[1]], [2]]` (nhóm sâu nhất đứng đầu, nhóm nông theo sau) | deepest_level | 3 | 2 | Sai | 3 (đúng) |
| 6 | (cùng dữ liệu) | count_transactions | 2 | 5 | Sai | 2 (đúng) |
| 7 | `[[[1]], 2, [3]]` (nhóm sâu nhất ở giữa) | deepest_level | 3 | 2 | Sai | 3 (đúng) |
| 8 | lồng 5.000 cấp, mỗi nhóm một phần tử, trong cùng là `1` | total_spending | 1 | RecursionError | Sai | đệ quy đã sửa vẫn RecursionError; `total_spending_loop` trả 1 (đúng) |
| 8 | (cùng dữ liệu) | count_transactions / deepest_level | 1 / 5000 | RecursionError | Sai | vẫn RecursionError (xem mục 5) |
| 9 | `[]` (tháng chưa có giao dịch) | cả ba hàm | (0, 0, 1) | (0, 0, 1) | Đúng | (0, 0, 1) |

Tổng chi tiêu của bộ 3: 120000 + 45000 − 45000 + 250000 − 50000 = 320000.

Dữ liệu 5.000 cấp được dựng bằng vòng lặp, không bằng đệ quy.

## 2. Các lỗi tìm được

| Lỗi | Bộ dữ liệu làm lộ lỗi | Dòng lệnh gây lỗi | Nguyên nhân |
|---|---|---|---|
| 1. Bỏ qua hoàn tiền | Bộ 1, 2, 3 | `elif item > 0:` trong `total_spending` | Số âm không rơi vào nhánh nào nên bị bỏ, trong khi đề yêu cầu trừ vào tổng. Bốn mục của AI chỉ có số dương nên không thấy. |
| 2. Đếm nhóm như giao dịch | Bộ 2, 3, 4, 5, 6 | `count += 1 + count_transactions(item)` trong `count_transactions` | Số `1 +` cộng thêm một đơn vị cho mỗi nhóm, nhưng nhóm chỉ để sắp xếp, không phải giao dịch. Mục kiểm tra của AI không có nhóm con nên không thấy. |
| 3. Cấp sâu nhất bị ghi đè | Bộ 6, 7 | `deepest = deepest_level(item) + 1` trong `deepest_level` | Mỗi nhóm con ghi đè `deepest`, nên kết quả là cấp của nhóm con cuối cùng chứ không phải lớn nhất. Mục kiểm tra của AI để nhóm sâu nhất ở cuối list nên vô tình đúng. Cần `max(...)`. |
| 4. Không chịu được dữ liệu rất sâu | Bộ 8 | Lời gọi đệ quy `total_spending(item)`, `count_transactions(item)`, `deepest_level(item)` | Mỗi cấp lồng thêm một tầng call stack, Python giới hạn mặc định 1000 tầng. Khác ba lỗi trên, đây là giới hạn của cách làm đệ quy chứ không phải sai một dòng lệnh. |

### Chạy tay lỗi 1

Bộ nhỏ nhất: `[100, -30]`, đáp án đúng là 70.

| Bước | item | Nhánh | total |
|---|---|---|---|
| bắt đầu | | | 0 |
| 1 | 100 | không phải list, `100 > 0` đúng, cộng | 100 |
| 2 | -30 | không phải list, `-30 > 0` sai, không làm gì | 100 |
| kết thúc | | | **100** (đúng phải là 70) |

### Chạy tay lỗi 2

Bộ nhỏ nhất: `[[7]]`, đáp án đúng là 1 (chỉ có giao dịch 7).

| Lời gọi | item | Việc làm | count |
|---|---|---|---|
| `count_transactions([[7]])` | `[7]` là list | gọi `count_transactions([7])`, rồi cộng `1 +` kết quả | chờ |
| `count_transactions([7])` | 7 | không phải list, `count += 1` | 1, trả về 1 |
| quay lại lời gọi ngoài | | `count += 1 + 1` | **2** (đúng phải là 1) |

### Chạy tay lỗi 3

Bộ nhỏ nhất: `[[[1]], [2]]`, đáp án đúng là 3 (đường đi sâu nhất là list ngoài, `[[1]]`, `[1]`).

| Lời gọi | item | Việc làm | deepest |
|---|---|---|---|
| `deepest_level([[[1]], [2]])` | bắt đầu | | 1 |
| | `[[1]]` | `deepest_level([[1]])` = 2 (vì `[[1]]` chứa `[1]`, 1 + 1), nên `deepest = 2 + 1` | 3 |
| | `[2]` | `deepest_level([2])` = 1 (không có nhóm con), nên `deepest = 1 + 1` (ghi đè) | **2** |
| kết thúc | | | **2** (đúng phải là 3) |

### Ba câu hỏi kiểm tra cho hàm chứa lỗi

Áp dụng cho `deepest_level`, hàm có lỗi 3. Ba câu hỏi này là ba câu kiểm tra thường dùng cho hàm đệ quy: điều kiện dừng, tiến gần điều kiện dừng, và kết hợp kết quả con. Nếu Lesson 01 của lớp dùng ba câu khác thì cần đối chiếu lại.

1. **Điều kiện dừng có đúng không?** Có. List không còn nhóm con thì vòng `for` không gọi đệ quy nữa và trả 1 cấp. Danh sách rỗng cũng trả 1, đúng theo đề.
2. **Mỗi lời gọi đệ quy có tiến gần điều kiện dừng không?** Có. Mỗi lần ta gọi trên một nhóm con, ngắn hơn và nông hơn một cấp, nên cuối cùng sẽ hết nhóm con. Với dữ liệu sâu hơn giới hạn call stack thì vẫn tiến gần nhưng bị `RecursionError` trước khi tới.
3. **Giả sử lời gọi con đúng, thì cách kết hợp có cho kết quả đúng không?** Không. Đây là chỗ lỗi nằm. Cấp của list bằng 1 + cấp lớn nhất trong các nhóm con, nhưng mã gán `deepest = deepest_level(item) + 1`, chỉ giữ nhóm con cuối cùng. Sửa thành `deepest = max(deepest, deepest_level(item) + 1)`.

Hai hàm còn lại cũng sai ở bước kết hợp (câu 3): `count_transactions` cộng thừa `1`, `total_spending` bỏ số âm.

## 3. Độ sâu call stack

Dữ liệu lồng d cấp cần d tầng gọi hàm (cộng thêm một khung của nơi gọi, ví dụ khung module khi chạy từ `__main__`). Báo RecursionError từ khoảng 1000 cấp (Python 3.13, giới hạn đệ quy mặc định `sys.getrecursionlimit()` = 1000, đã thử với 900 đến 1000 và 5000: 999 cấp còn chạy khi gọi từ mức module, từ 1000 cấp trở lên thì cả ba hàm lỗi). Với 5.000 cấp cần 5.000 tầng, gấp 5 lần giới hạn.

Lưu ý: `kiem_tra.py` tăng kích thước stack của luồng kiểm tra lên 64 MB, nhưng việc đó chỉ cho thêm chỗ ở bộ nhớ C và không đổi giới hạn đệ quy của Python, nên giới hạn 1000 vẫn áp dụng. Vì thế lời giải thích "đệ quy xử lý được mọi độ sâu" của AI là sai.

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã của AI | Quyết định (giữ / sửa / loại bỏ) | Lý do |
|---|---|---|
| Cách nhận biết nhóm con `type(item) == list` | Sửa | Chạy đúng với dữ liệu hiện tại, nhưng `isinstance(item, list)` là cách viết chuẩn và nhận cả lớp con của list. Đổi nhỏ, không đổi hành vi với dữ liệu đề cho. |
| `elif item > 0` trong total_spending | Loại bỏ | Làm mất hoàn tiền (lỗi 1). Dùng `else: total += item` để số âm được trừ vào tổng. |
| `count += 1 + count_transactions(item)` | Sửa | Giữ cấu trúc đệ quy nhưng bỏ `1 +`, vì nhóm không phải giao dịch (lỗi 2). |
| `deepest = deepest_level(item) + 1` | Sửa | Giữ phép đệ quy `+ 1` nhưng bọc trong `max(deepest, ...)` (lỗi 3). |
| Lời giải thích "xử lý được mọi độ sâu" | Loại bỏ | Sai: đệ quy bị giới hạn khoảng 1000 tầng (lỗi 4). Thay bằng ghi chú rõ giới hạn và thêm `total_spending_loop` không đệ quy. |

Phần được giữ nguyên: khung vòng `for` duyệt từng phần tử, giá trị khởi đầu (`total = 0`, `count = 0`, `deepest = 1`), và việc đệ quy khi gặp nhóm con. Các phần này đúng.

## 5. Giải pháp thứ hai

Ý tưởng: không dùng call stack của Python mà tự quản lý một ngăn xếp (stack) chứa các iterator của những list đang duyệt dở. Gặp nhóm con thì đẩy iterator của nhóm đó lên đỉnh và đi xuống; duyệt hết một list thì bỏ iterator đó đi và quay lại list cha. Ngăn xếp nằm trên heap nên không bị giới hạn 1000 tầng. Dùng iterator nên không sao chép và không sửa list đầu vào.

Mã giả:

```
total ← 0
stack ← [iterator của items]
trong khi stack không rỗng:
    với mỗi item còn lại ở iterator trên đỉnh stack:
        nếu item là list:
            đẩy iterator của item lên stack
            ngắt vòng, tiếp tục với iterator mới (đi xuống nhóm con)
        ngược lại:
            total ← total + item   (số âm tự trừ)
    nếu iterator trên đỉnh đã hết:
        bỏ iterator đó khỏi stack   (lên cấp cha)
trả về total
```

Gọi n là tổng số phần tử (giao dịch và nhóm), d là số cấp lồng.

| Tiêu chí | total_spending (đệ quy, đã sửa) | total_spending_loop |
|---|---|---|
| Thời gian (Big-O) | O(n), mỗi phần tử được thăm đúng một lần | O(n), mỗi phần tử được thăm đúng một lần |
| Bộ nhớ phụ (Big-O) | O(d), mỗi cấp một khung call stack | O(d), mỗi cấp một iterator trên stack tự quản lý (nằm trên heap) |
| Độ sâu dữ liệu chịu được | Dưới khoảng 1000 cấp (giới hạn đệ quy của Python), 5.000 cấp thì RecursionError | Giới hạn chỉ là bộ nhớ, đã thử 5.000 cấp đúng (kết quả 1) |
| Dễ đọc | Cao: gần như đọc ra đúng định nghĩa "tổng của nhóm = tổng các phần tử + tổng các nhóm con" | Thấp hơn: phải hiểu stack, `break` và nhánh `for ... else` |
| Phù hợp với dữ liệu thường / dữ liệu lỗi | Rất phù hợp với dữ liệu thường (2–3 cấp), không an toàn với dữ liệu lỗi 5.000 cấp | Đều dùng được: dữ liệu thường vẫn đúng và dữ liệu lỗi không bị sập |

Giải pháp chọn cho màn hình và lý do: chọn `total_spending_loop` cho phép tính tổng. Với dữ liệu thường hai cách cho kết quả như nhau (đã kiểm tra so khớp trên 5.000 bộ ngẫu nhiên), nhưng dữ liệu nhập từ ứng dụng cũ có thể lỗi lồng rất sâu, và màn hình thà hiển thị đúng còn hơn bị sập vì `RecursionError`. Cái giá là mã khó đọc hơn, chấp nhận được vì hàm ngắn và đã có ghi chú.

Hạn chế còn lại: `count_transactions` và `deepest_level` đã sửa lỗi 2 và 3 nhưng vẫn viết đệ quy theo yêu cầu đề, nên với dữ liệu 5.000 cấp vẫn báo `RecursionError`. Nếu màn hình phải chịu được dữ liệu lỗi thì cần viết bản lặp tương tự cho hai hàm này, hoặc chặn dữ liệu quá sâu từ lúc nhập.
