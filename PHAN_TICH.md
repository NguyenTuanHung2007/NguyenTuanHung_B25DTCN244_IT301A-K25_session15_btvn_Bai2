# Phân tích và thiết kế: ghép chuyến đi chung

## 1. Input / Output

Ký hiệu một yêu cầu là `(customer, pickup, dropoff)`:

| Hàm | Đầu vào | Trả về khi bình thường | Trả về trong các bẫy |
|---|---|---|---|
| `route_of(pickup, dropoff)` | `pickup: str`, `dropoff: str` | Tuple `(pickup.strip().upper(), dropoff.strip().upper())` | Không có bẫy riêng; chuỗi rỗng vẫn được chuẩn hóa thành `""` |
| `match_v1(requests)` | `requests: list[(str, str, str)]` | `(pairs, waiting)`: `pairs` là list cặp `(khách chờ, khách mới)`, `waiting` là list khách còn chờ theo thứ tự đặt | Danh sách rỗng -> `([], [])`; chiều ngược không ghép; yêu cầu lặp cùng tuyến của khách đang chờ bị bỏ qua |
| `match_v2(requests)` | Cùng `match_v1` | Cùng kết quả với `match_v1` | Cùng các bẫy với `match_v1` |
| `match_lines(requests)` | Cùng `match_v1` | Dòng `"Ghép ..."` theo thứ tự ghép, rồi `"Còn chờ: ..."` | Không có khách chờ -> `"Còn chờ: không có"` |

Hai hàm ghép không sửa `requests`. Tên điểm được chuẩn hóa bằng `route_of` trước khi tìm tuyến; `"mỹ đình "` và `"Mỹ Đình"` cùng một tuple.

## 2. Giải pháp 1: duyệt tuyến tính

### Ý tưởng

Giải pháp 1 lưu danh sách khách đang chờ và tuyến tương ứng. Với mỗi yêu cầu, trước hết tìm trong danh sách xem khách đó có đang chờ trên cùng tuyến hay không; nếu có thì bỏ qua. Nếu không, duyệt danh sách để tìm một tuyến trùng; tìm thấy thì ghép và xóa phần tử, không thấy thì thêm vào cuối.

Trên ví dụ, `KH01` thêm tuyến `MỸ ĐÌNH -> NỘI BÀI`. Khi `KH03` đến, duyệt tìm thấy `KH01`, ghép `KH01 + KH03`, rồi xóa `KH01`; chiều `NỘI BÀI -> MỸ ĐÌNH` là một tuyến khác nên không ghép.

### Mã giả

```text
pairs <- []
waiting <- []

for (customer, pickup, dropoff) in requests:
    route <- route_of(pickup, dropoff)

    if exists entry (customer, route) in waiting:
        continue

    index <- first index where waiting[index].route == route
    if index not found:
        waiting.append((customer, route))
    else:
        old_customer <- waiting[index].customer
        waiting.pop(index)
        pairs.append((old_customer, customer))

return pairs, customer names in waiting order
```

## 3. Giải pháp 2: tra tuyến bằng bảng băm

### Ý tưởng

Giải pháp 2 dùng `dict` `route_to_customer` để ánh xạ tuyến -> `[khách đang chờ, vị trí trong waiting]`. Khi yêu cầu đến, tra tuyến bằng `dict` trung bình O(1). Nếu chưa có thì ghi tuyến và vị trí; nếu có khách khác thì ghép, xóa ánh xạ và đánh dấu vị trí waiting là `None`.

Đánh dấu `None` thay vì `list.remove` giữ thao tác xóa O(1) và vẫn bảo toàn thứ tự của các phần tử chưa ghép. Khi trả kết quả, lọc các vị trí `None`.

Trên ví dụ, `KH01` tạo `A -> [KH01, 0]`; `KH03` tra `A`, tìm `KH01`, ghép và xóa `A`. `KH04` có tuyến ngược nên tạo khóa khác. `KH06` gửi lại cùng tuyến đang chờ: tra khóa `A`, thấy cùng khách và bỏ qua.

### Mã giả

```text
pairs <- []
waiting <- []
route_to_customer <- {}

for (customer, pickup, dropoff) in requests:
    route <- route_of(pickup, dropoff)
    entry <- route_to_customer.get(route)

    if entry exists and entry.customer == customer:
        continue

    if entry not found:
        route_to_customer[route] <- [customer, len(waiting)]
        waiting.append([customer, route])
    else:
        old_customer, index <- entry
        route_to_customer.delete(route)
        waiting[index] <- None
        pairs.append((old_customer, customer))

return pairs, customer names where waiting[index] != None
```

## 4. Đo thời gian và số thao tác

Đo bằng `timeit.timeit(..., number=1)` trên trường hợp xấu nhất: `n` yêu cầu, `n` tuyến khác nhau, không ai được ghép. Mỗi yêu cầu có mã khác nhau và một tuyến khác nhau. Số phép so sánh tuyến là số lần so sánh `route == waiting_route` trong giải pháp 1; giải pháp 2 không duyệt tuyến nên số phép so sánh tuyến tuyến tính bằng 0.

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số so sánh GP1 | Số so sánh GP2 |
|---|---:|---:|---:|---:|
| 2.000 | 0.132870 | 0.000734 | 1.999.000 | 0 |
| 4.000 | 0.523406 | 0.001472 | 7.998.000 | 0 |
| 8.000 | 2.166011 | 0.003186 | 31.996.000 | 0 |

Phiên bản Python và máy đo:

- Python 3.13.13
- Máy: MSI MS-7D48
- CPU: Intel(R) Core(TM) i5-14400F, 16 luồng logic
- Hệ điều hành: Windows

Các số đo là một lần chạy; thời gian có thể thay đổi theo tải máy, nhưng tỉ lệ tăng của giải pháp 1 xấp xỉ bình phương và giải pháp 2 xấp xỉ tuyến tính.

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(n^2) trong trường hợp xấu không ghép; mỗi yêu cầu duyệt danh sách chờ | Trung bình O(n) cho `n` yêu cầu; tra tuyến dict trung bình O(1), trường hợp xấu của hash là O(n^2) |
| Bộ nhớ phụ (Big-O) | O(n) cho danh sách chờ và cặp ghép | O(n) cho danh sách chờ, dict tuyến và cặp ghép |
| Kết quả đo | 2.000 yêu cầu mất 0.132870 s; 8.000 yêu cầu mất 2.166011 s | 2.000 yêu cầu mất 0.000734 s; 8.000 yêu cầu mất 0.003186 s |
| Dễ đọc, dễ bảo trì | Dễ hiểu, không cần cấu trúc phụ; nhưng hai vòng duyệt và thao tác `pop` làm logic khó tối ưu | Cần hiểu dict và đánh dấu `None`, nhưng cập nhật tuyến rõ ràng và không có `list.remove` O(n) |
| Phù hợp với bối cảnh | Không phù hợp cho 100.000 yêu cầu hoặc hàng chục nghìn tuyến | Phù hợp: tìm tuyến gần như tức thì, dữ liệu lớn không bị duyệt toàn bộ hàng chờ |

### Giải pháp được chọn

Chọn giải pháp 2 cho `match_lines`. Bảng so sánh cho thấy giải pháp 1 tăng từ 0.132870 s ở 2.000 yêu cầu lên 2.166011 s ở 8.000 yêu cầu, còn giải pháp 2 chỉ tăng từ 0.000734 s lên 0.003186 s. Giải pháp 2 giữ bộ nhớ O(n), không sửa đầu vào, và phù hợp với yêu cầu tìm khách chờ gần như tức thì trên hàng chục nghìn tuyến.

## 6. Chạy tay tám yêu cầu của kịch bản

Các tuyến được đặt tên:

- `A`: Mỹ Đình -> Nội Bài
- `B`: Hoàn Kiếm -> Nội Bài
- `C`: Nội Bài -> Mỹ Đình
- `D`: Cầu Giấy -> Hà Đông

`waiting` của giải pháp 1 là danh sách các khách. `waiting` của giải pháp 2 là danh sách vật lý, trong đó `-` là vị trí đã ghép và không còn chờ.

| Yêu cầu | GP1: hàng chờ sau lệnh | GP2: hàng chờ sau lệnh | Cặp đã ghép | So sánh tuyến GP1 / GP2 |
|---|---|---|---|---|
| KH01, A | `[KH01]` | `[KH01]` | `[]` | 0 / 0 |
| KH02, B | `[KH01, KH02]` | `[KH01, KH02]` | `[]` | 1 / 0 |
| KH03, A | `[KH02]` | `[-, KH02]` | `[(KH01, KH03)]` | 1 / 0 |
| KH04, C | `[KH02, KH04]` | `[-, KH02, KH04]` | `[(KH01, KH03)]` | 1 / 0 |
| KH05, B | `[KH04]` | `[-, -, KH04]` | `[(KH01, KH03), (KH02, KH05)]` | 1 / 0 |
| KH06, A | `[KH04, KH06]` | `[-, -, KH04, KH06]` | Hai cặp trên | 1 / 0 |
| KH06, A (lặp) | `[KH04, KH06]` | `[-, -, KH04, KH06]` | Hai cặp trên | 1 / 0 |
| KH07, D | `[KH04, KH06, KH07]` | `[-, -, KH04, KH06, KH07]` | Hai cặp trên | 2 / 0 |

Tổng số phép so sánh tuyến: giải pháp 1 là 8; giải pháp 2 là 0 phép duyệt tuyến. Giải pháp 2 vẫn thực hiện tra cứu dict, nhưng không so sánh tuyến bằng vòng lặp tuyến tính.

## 7. Độ phức tạp chi tiết

Ký hiệu `n` là số yêu cầu và `m` là số tuyến đang chờ.

| Hàm / thao tác | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `route_of` | O(L), `L` là độ dài điểm | O(L) cho tuple/chuỗi chuẩn hóa |
| `match_v1` | O(n^2) trong trường hợp xấu; mỗi yêu cầu có thể duyệt `m` tuyến | O(n) |
| `match_v2` | Trung bình O(n), do tra tuyến dict O(1) trung bình; trường hợp hash xấu O(n^2) | O(n) |
| `match_lines` | O(n) trung bình khi dùng giải pháp 2, cộng O(n) để tạo dòng | O(n) |

`match_v1` dùng `pop(index)`, nên xóa một phần tử có thể dịch các phần tử sau O(m). Tuy nhiên trường hợp xấu chính là không ghép: không có `pop`, nhưng hai vòng duyệt vẫn dẫn O(n^2).
