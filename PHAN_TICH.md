# Phân tích và thiết kế: Hệ thống gộp giỏ hàng Hasaki

## 1. Input / Output sáu chức năng

Giỏ hàng dùng `dict` với khóa là SKU in hoa và giá trị là số lượng. Khi nhập dòng sản phẩm, SKU phải có 4-10 ký tự chữ/số và số lượng nguyên từ 1 đến 50. Các lỗi nghiệp vụ được in dưới dạng `Lỗi: <thông báo>`; chúng không kết thúc vòng lặp menu.

| Chức năng | Trường hợp thường: Input → Output | Edge cases: Input → Output |
|---|---|---|
| 1. Xem giỏ | Không có dữ liệu bổ sung → in các cặp theo thứ tự thêm, ví dụ `SRM0101 x2, TONER22 x1`. Giỏ rỗng → `Giỏ hàng trống.` | Bẫy 1: sau khi nhập `srm0101 x3`, vẫn thấy `SRM0101` ở vị trí đầu, số lượng x5. Bẫy 2/3/4: giỏ giữ nguyên nếu thao tác bị từ chối. Bẫy 5: thao tác xem không duyệt một danh sách tìm kiếm; in theo thứ tự khóa của dict. |
| 2. Thêm sản phẩm | Nhập `KEM001 x2` → `Giỏ có KEM001 x2.`; SKU đã có thì cộng số lượng, không đổi vị trí đầu tiên. | Bẫy 1: `srm0101 x3` cộng với x2 thành x5, cùng khóa `SRM0101`. Bẫy 2: khi đang x5, nhập `SRM0101 x46` → `Lỗi: Mỗi sản phẩm tối đa 50 cái: SRM0101`; vẫn x5. Bẫy 4: `KEM x2`, `SKU x0`, `SKU x51`, SKU có dấu gạch nối hoặc số thập phân đều báo `Lỗi: Dòng sản phẩm sai dạng: <dòng>` và không đổi giỏ. |
| 3. Bỏ sản phẩm | Nhập SKU có trong giỏ, không phân biệt hoa/thường → xóa khóa và in `Đã bỏ 1 sản phẩm.` | SKU vắng mặt → `Lỗi: Giỏ không có <SKU in hoa>`; giỏ không đổi. Sau khi xóa, thêm SKU đó lại sẽ tạo khóa ở cuối thứ tự. |
| 4. Dán nhiều dòng | Nhập `KEM001 x2; KEM001 x3; MASK01 x1` → `Đã gộp 3 dòng. Giỏ có 4 sản phẩm.` Các dòng trùng SKU được cộng dồn. | Bẫy 1: các SKU trùng khác hoa/thường vẫn gộp chung. Bẫy 2: nếu tổng một SKU vượt 50, báo `Mỗi sản phẩm tối đa 50 cái: <SKU>` và giữ nguyên cả giỏ. Bẫy 3: `KEM001 x2; x` báo `Dòng sản phẩm sai dạng: x`; dòng hợp lệ đứng trước cũng không được áp dụng. Bẫy 4: dòng rỗng, thiếu `x`, SKU sai độ dài/ký tự, số lượng 0/51/thập phân đều bị từ chối. |
| 5. Đo bộ nhớ | Không cần nhập thêm dữ liệu → in tiêu đề và số byte list, set, dict ứng với n = 1.000, 10.000, 100.000. | Bẫy 5: tạo 100.000 lượt thêm vào giỏ 20.000 SKU khác nhau phải hoàn tất trong 2 giây theo bài kiểm tra; dict được chọn để tránh quét tuyến tính mỗi lượt. Phép đo tạo n SKU phân biệt cho mỗi vùng chứa; không tính phần bộ nhớ của chuỗi SKU. |
| 6. Thoát | Chọn `6` → `Đã lưu giỏ hàng. Tạm biệt!` rồi kết thúc. | Nhập menu không phải số 1-6, kể cả rỗng hoặc chữ → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` rồi tiếp tục menu; không thoát ngoài ý muốn. EOF cũng kết thúc an toàn. |

### Năm edge cases của đề

1. **Trùng khác kiểu chữ:** `srm0101 x3` sau `SRM0101 x2` cho `SRM0101 x5`, giữ thứ tự của lần thêm đầu.
2. **Tổng vượt 50:** thao tác bị từ chối với đúng thông báo `Mỗi sản phẩm tối đa 50 cái: SRM0101`; số lượng cũ không đổi.
3. **Dán có dòng lỗi:** kiểm tra toàn bộ trước khi cập nhật, nên một dòng sai làm cả thao tác thất bại và giỏ giữ nguyên.
4. **Dòng sai dạng:** các dòng thiếu dấu phân cách, SKU không hợp lệ, số lượng ngoài 1-50, số thập phân hoặc dòng trống đều báo đúng `Dòng sản phẩm sai dạng: <dòng>`.
5. **Giỏ sỉ:** 100.000 lượt thêm vào 20.000 SKU chạy trong giới hạn 2 giây của bài kiểm tra; số lượng mỗi SKU sau 5 lần thêm là 5.

## 2. Luồng chương trình và cấu trúc dữ liệu

1. Khởi tạo `{"SRM0101": 2, "TONER22": 1}`.
2. Menu đọc một lựa chọn. Lựa chọn không hợp lệ chỉ thông báo rồi lặp lại.
3. Thêm sản phẩm: phân tích dòng, chuẩn hóa SKU thành chữ hoa, kiểm tra tổng không quá 50 rồi cập nhật.
4. Dán nhiều dòng: phân tích mọi dòng trước; tính tổng tạm theo từng SKU và kiểm tra giới hạn. Chỉ khi tất cả hợp lệ mới cập nhật dict.
5. Đo bộ nhớ: tạo list, set và dict với cùng n SKU phân biệt; gọi `sys.getsizeof` trên từng vùng chứa.
6. Bỏ sản phẩm xóa khóa; thoát kết thúc vòng lặp.

Từ Python 3.7, thứ tự chèn của dict là một đảm bảo của ngôn ngữ. Gán lại một khóa đã có không đổi vị trí; khóa mới được thêm ở cuối. Vì vậy dict vừa cho phép tra SKU trực tiếp để cộng gộp (trung bình O(1)), vừa giữ thứ tự sản phẩm được thêm lần đầu. Trường hợp xấu do va chạm hash có thể lên O(n), nhưng thao tác thông thường là O(1) trung bình.

Với list các cặp `(SKU, số lượng)`, mỗi lần thêm phải duyệt tìm SKU trùng, nên tìm/cộng là O(n) và tổng thể 100.000 lượt thêm vào giỏ lớn có thể thành O(n²). List vẫn phù hợp nếu dữ liệu rất nhỏ và thứ tự là quan trọng duy nhất; dict phù hợp hơn khi cần tra cứu/gộp nhanh theo SKU. Xóa sản phẩm trong list cũng cần tìm và dịch phần tử (O(n)); dict tra cứu/xóa trung bình O(1).

## 3. Đo bộ nhớ trên môi trường chạy bài

Đo bằng `sys.getsizeof` của Python 3.14.6 trên máy chạy bài. Chỉ đo vùng chứa, không tính các chuỗi SKU được vùng chứa tham chiếu.

| n | list (byte) | set (byte) | dict (byte) | set / list | dict / list |
|---:|---:|---:|---:|---:|---:|
| 1.000 | 8.856 | 32.984 | 26.032 | 3,72x | 2,94x |
| 10.000 | 85.176 | 524.504 | 207.616 | 6,16x | 2,44x |
| 100.000 | 800.984 | 4.194.520 | 3.844.864 | 5,24x | 4,80x |

Kích thước có thể khác theo phiên bản Python và cách cấp phát. Bảng này phản ánh đúng kết quả đo của môi trường trên, không phải hằng số áp dụng cho mọi máy.

## 4. Đánh đổi bộ nhớ và tốc độ

Set và dict tốn bộ nhớ vùng chứa hơn list; riêng dict gấp khoảng 2,44-4,80 lần list ở các mốc đo. Đổi bộ nhớ lấy tốc độ là đáng với giỏ lớn hoặc nhiều lần thêm trùng: tra SKU trung bình O(1) thay cho O(n) giảm đáng kể công việc, và dict còn thể hiện trực tiếp quan hệ SKU → số lượng cũng như giữ thứ tự thêm. Với giỏ rất nhỏ, chênh lệch thời gian không đáng kể nên list có thể tiết kiệm bộ nhớ hơn; với yêu cầu giỏ sỉ 20.000 SKU và 100.000 lượt thêm, lợi ích tốc độ của dict phù hợp hơn khoản bộ nhớ tăng thêm.
