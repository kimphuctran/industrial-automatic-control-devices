# Thực hành thiết bị điều khiển tự động công nghiệp

[English](en.md) · [Français](fr.md) · [Nederlands](nl.md) · [Tiếng Việt](vi.md)

## Lịch sử giảng dạy và biên soạn

Kim Phuc Tran biên soạn bản thảo đầu tiên của giáo trình *Thiết bị điều khiển tự động công nghiệp* năm **2012** và giảng dạy học phần này năm **2013**. Từ năm **2014 đến năm 2018**, tác giả chỉnh sửa và hoàn thiện tài liệu giảng dạy. Năm **2026**, tác giả cập nhật ví dụ và tài liệu tham khảo, hiệu đính bản tiếng Anh và công bố giáo trình. Ấn bản này bổ sung phần tổng quan về thiết bị kết nối và các bài tập về AI công nghiệp. Kho mã này chứa các bài thực hành Python đi kèm giáo trình.

[Đọc giáo trình tiếng Anh trực tuyến](https://cdn.jsdelivr.net/gh/kimphuctran/industrial-automatic-control-devices@4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Tải bản PDF](https://raw.githubusercontent.com/kimphuctran/industrial-automatic-control-devices/4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Hướng dẫn minh họa bằng tiếng Anh](../textbook/COURSE.md)

Tại thư mục gốc của kho mã, chạy `python -m device_labs all --out results`. Mở các tệp CSV và `results/summary.json`. Tệp CSV dùng dấu phẩy để phân cột, dấu chấm cho phần thập phân. Với mỗi bài, nộp một trích đoạn dữ liệu có chú thích, dự đoán trước khi đổi tham số, kết quả thu được và một giới hạn của phép thử. Các ngưỡng và thời gian dưới đây là yêu cầu của mô hình dùng trong lớp.

## 1. Kiểm tra một kênh cân

Bộ truyền tín hiệu 0–20 kg có đầu ra danh định 4–20 mA. Từ năm quả cân chuẩn, ước lượng hệ số góc và hệ số chặn của đường thẳng biểu diễn dòng điện theo khối lượng. Đảo phương trình để suy ra số chỉ khối lượng từ dòng điện. Trong `calibration.csv`, tìm bốn khối lượng kiểm tra độc lập (2, 7, 13 và 18 kg). Tự tính sai số tuyệt đối lớn nhất trên bốn điểm này. Kết quả khi dùng thang danh định là 0,1375 kg, sau hiệu chỉnh là 0,01011 kg. Giới hạn chấp nhận là 0,05 kg.

```sh
python -m device_labs calibration --span-shift-pct 1 --out results/drift
```

Độ nhạy của bộ truyền thay đổi 1 % sau khi hiệu chuẩn. Sai số lớn nhất sau hiệu chỉnh tăng lên 0,16989 kg. Khối lượng nào quyết định kết quả nghiệm thu? Vì sao tính lại hệ số trên chính năm điểm ban đầu không phát hiện được sự thay đổi? Hãy đề xuất thêm một loạt phép đo để đánh giá độ trễ khi tăng rồi giảm tải.

## 2. Đọc trình tự điều khiển xi lanh theo từng vòng quét

Khi cuộn điện từ có điện, xi lanh đi ra. Lò xo đưa xi lanh về khi ngắt điện. Mỗi dòng trong `sequence.csv` gồm các tín hiệu đầu vào đầu vòng quét, trạng thái và lệnh đầu ra sau khi xử lý. Bộ điều khiển khởi động ở HOLD. Khi dữ liệu hợp lệ và xi lanh ở vị trí thu về, sườn lên của tín hiệu đặt lại đưa hệ thống sang STOPPED. Sườn lên của tín hiệu chạy ở một vòng quét sau đưa hệ thống sang READY. Hai công tắc cuối hành trình cùng tác động, gói dữ liệu không hợp lệ hoặc mất tín hiệu cho phép vận hành đều đưa hệ thống về HOLD.

```sh
python -m device_labs sequence --scenario nominal --out results/nominal
python -m device_labs sequence --scenario jam --out results/jam
```

Khi chạy bình thường, sản phẩm đến lúc 40 ms và xi lanh nhận lệnh đi ra. Công tắc hành trình ngoài tác động lúc 60 ms, công tắc ở vị trí thu về tác động lúc 90 ms. Khi bị kẹt, phản hồi đi hết hành trình không đến trong thời hạn 80 ms. Tìm vòng quét đầu tiên ngắt lệnh. Trong trường hợp mặc định, gói dữ liệu quá hạn xuất hiện lúc 110 ms. Giải thích vì sao gói mới lúc 120 ms chưa đủ để hệ thống chạy lại và vì sao phải chờ đến 180 ms mới trở về READY.

## 3. So sánh hai bộ điều khiển PI khi đầu ra bão hòa

Động cơ mô phỏng đạt 240 vòng/phút khi điều khiển toàn phần. Hằng số thời gian là 0,60 s và chu kỳ lấy mẫu là 0,05 s. Tốc độ đặt chuyển từ 140 lên 320 vòng/phút ở giây thứ 2 rồi giảm xuống 120 vòng/phút ở giây thứ 5. Bộ PI có tích phân có điều kiện ngừng cộng dồn khi bước tích phân mới đẩy lệnh xa hơn khỏi giới hạn. Trong `speed.csv`, so sánh thành phần tích phân và mức điều khiển của hai bộ PI ngay lúc hạ tốc độ đặt.

Từ giây thứ 5 đến giây thứ 12, lấy sai số tuyệt đối ở cuối mỗi bước nhân với 0,05 s rồi cộng lại. Kết quả là 26,81 (vòng/phút)·s với tích phân có điều kiện và 301,64 với PI thông thường. Thời gian từ lúc hạ tốc độ đặt đến khi tốc độ nằm trong dải ±3 vòng/phút và giữ trong dải đó đến cuối phép thử lần lượt là 1,45 s và 3,20 s.

```sh
python -m device_labs speed --high-rpm 180 --out results/reachable
```

Hai bộ điều khiển lúc này cùng đạt thời gian xác lập 1,20 s. Dựa vào số vòng quét bị bão hòa để giải thích. Muốn dự báo dòng điện thực tế của động cơ, cần bổ sung những thông tin nào?

## 4. Phân biệt chất lượng dữ liệu và tình trạng thiết bị

Mô hình tham chiếu dự báo dòng điện từ khối lượng tải và tốc độ. Trong 20 mẫu đầu khi động cơ hoạt động bình thường, lấy trị tuyệt đối của phần dư lớn nhất cộng với 0,06 A để ấn định ngưỡng 0,09499 A. Dùng 70 lần nhận dữ liệu tiếp theo để đánh giá. Dòng điện tăng thêm 0,50 A từ giây 50 đến hết giây 69 theo thời gian nguồn. Hai mẫu hợp lệ liên tiếp vượt ngưỡng theo trị tuyệt đối mới kích hoạt cảnh báo tình trạng. Mẫu quá hạn, mang dấu thời gian tương lai hoặc có cờ chất lượng xấu đưa bộ đếm liên tiếp về 0.

Trong `monitor.csv`, đối chiếu cảnh báo đầu tiên lúc 51 s, hai mẫu quá hạn ở 54 và 55 s, và mẫu mới lúc 56 s. Có thể đánh giá 64/70 lần nhận dữ liệu. Có cảnh báo trên 14/17 mẫu lỗi hợp lệ và 0/47 mẫu bình thường hợp lệ. Sáu mẫu bị loại đều phát sinh cảnh báo chất lượng dữ liệu. Giải thích vì sao các tỷ lệ theo mẫu ở đây chưa cho biết tỷ lệ phát hiện sự cố trong nhà máy.

```sh
python -m device_labs monitor --age-limit-s 5 --out results/age5
```

Tỷ lệ mẫu có thể đánh giá tăng lên 67/70. Xác định ba trường hợp vẫn bị loại. Nếu dùng cho một quá trình khác, hãy giải thích cách chọn tuổi dữ liệu lớn nhất theo tốc độ biến đổi của quá trình.

## 5. Nghiệm thu mô phỏng một trạm phân loại

Trong `capstone.csv`, cân, truyền động và cơ cấu gạt cùng hoạt động với chu kỳ 10 ms. Tốc độ đặt là 140 vòng/phút. Tại thời điểm sản phẩm đến, khối lượng chỉ thị lớn hơn 12 kg phát sinh yêu cầu gạt nếu tốc độ nằm trong ±3 vòng/phút quanh giá trị đặt. Bốn sản phẩm nặng 8, 14, 16 và 17,5 kg. Trường hợp bình thường hoàn thành ba chu trình gạt.

Khi đang gạt sản phẩm thứ ba, hệ thống nhận một gói phản hồi vị trí đã cũ 40 ms tại thời điểm 4210 ms. Giới hạn là 30 ms. Lệnh đi ra bị ngắt ngay vòng quét đó. Dữ liệu mới trở lại nhưng bộ điều khiển vẫn ở HOLD. Hệ thống nhận tín hiệu đặt lại lúc 4500 ms và tín hiệu chạy riêng lúc 4600 ms. Hai chu trình gạt hoàn thành. Chưa đủ dữ liệu để kết luận sản phẩm đang gạt dở đã đến đúng cửa ra.

```sh
python -m device_labs capstone --fault-age-ms 30 --out results/boundary
```

Gói dữ liệu có tuổi đúng 30 ms vẫn hợp lệ. Phép thử thay đổi này không chứng minh được việc ngắt lệnh do dữ liệu quá hạn, còn kịch bản bình thường vẫn đạt. Lập bảng nghiệm thu, ghi yêu cầu, thời điểm, tên tín hiệu và kết luận. Đề xuất một phép đo độc lập để xác nhận sản phẩm đi đúng cửa ra. Thang điểm 10 gồm hiệu chuẩn và đơn vị (2), trình tự vòng quét (2), đáp ứng truyền động (2), mẫu số của các tỷ lệ cảnh báo (2) và bằng chứng nghiệm thu tái lập được (2).

## Từ PLC đến bảo trì dự đoán

[Bài thực hành mở rộng chương 10](../extension/EDGE.md) xuất phát từ hướng nghiên cứu tiến sĩ của Le Hoang Nguyen. Ngưỡng cảnh báo hiệu chuẩn trên hai băng tải có dùng được cho băng tải thứ ba không? So sánh ngưỡng chuyển từ hai máy với ngưỡng hiệu chuẩn tại máy đích. Đếm số lần bắt đầu báo động giả trên mỗi giờ máy vận hành bình thường có dữ liệu hợp lệ. Giải thích đóng góp của dòng điện và độ rung ở giây thứ 1.252. Khi đổi sang máy số 0, trường hợp nào bỏ sót sự cố?

[Tình huống thứ hai](../extension/EDGE.md#6-when-should-the-detector-adapt) gắn với nghiên cứu tiến sĩ của Viet Hieu Tran. Vì sao dòng điện 1,910 A ở giây thứ 1.140 không gây cảnh báo, nhưng 1,810 A ở giây thứ 1.252 lại gây cảnh báo? Hãy so sánh tải và độ rung, rồi giải thích cần kiểm tra gì trước khi cập nhật mô hình tham chiếu.

```sh
python -m extension.edge_conveyors
python -m extension.edge_conveyors --target 0
```

Các tệp CSV do chương trình tạo ra chứa dữ liệu mô phỏng. Dùng [bộ dữ liệu thực nghiệm của ba hệ thống băng tải](https://doi.org/10.57745/OHCU8G) của Le Hoang Nguyen, Kim Duc Tran, Sebastien Thomassey và Kim Phuc Tran cho bài tập nghiên cứu riêng.

## Danh mục thiết bị và bài thực hành AI công nghiệp

Ấn bản tiếng Anh gồm 13 chương, bốn phụ lục và 31 hình. Chọn hai thiết bị trong [danh mục 35 nhóm](../atlas/devices.csv) và đề xuất một phép kiểm tra độc lập cho mỗi thiết bị. Chạy `python atlas/replay.py` để dựng lại quyết định về bộ lọc tại ba thời điểm. Sau đó chạy `python extension/industrial_ai.py --out results/industrial_ai` và so sánh sai số phân loại cuộn vải tại từng cơ sở. [Mã bài toán bộ lọc](../atlas/replay.py) · [Bài thực hành kiểm vải](../extension/INDUSTRIAL_AI.md) · [Nghiên cứu ba băng tải](../extension/EDGE.md)

[Tra cứu danh mục ngoại tuyến](../atlas/index.html)

[Robot gắp theo camera: hiệu chuẩn, chuyển động băng tải và thời điểm đóng kẹp](../extension/VISION_PICK.md)

## Lập trình PLC bằng Python và C++

Ở vòng quét 70 ms, kiện hàng nặng đúng 1 kg nhưng tín hiệu báo phép cân hợp lệ bằng 0. Hãy dự đoán kết quả rồi chạy lại cả 14 vòng quét. Đọc chương trình Python trên Revolution Pi để xác định nơi lấy ảnh tiến trình I/O, sau đó xem chương trình C++ trên Arduino Opta điều khiển hai đèn báo như thế nào.

[Lập trình PLC bằng Python và C++](../extension/plc_programming/README.md)
