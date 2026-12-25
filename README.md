# Smart_home

Bảng điều khiển phòng khách bằng tiếng Việt. Bạn có thể bật đèn, điều chỉnh quạt và máy lạnh, rồi so sánh hai dự báo nhiệt độ phòng sau 30 phút khi tắt thiết bị làm mát và khi dùng đề xuất của AI Auto.

[Chạy ứng dụng](#start) · [Đèn](#lamp) · [AI Auto](#auto) · [Biểu đồ](#charts) · [Thời tiết](#weather) · [Nhật ký](#log) · [Mã nguồn](#source)

![Trang Tổng quan hiển thị nhiệt độ, độ ẩm, ba thiết bị đang bật và biểu đồ giám sát](docs/screenshots/overview.webp)

**Phạm vi mô phỏng.** Ứng dụng mô phỏng thiết bị và cảm biến trong phòng, chưa kết nối ESP32 hay Firebase. Riêng dự báo thời tiết có thể lấy dữ liệu trực tuyến từ Open-Meteo.

<a name="start"></a>

## Chạy ứng dụng

Dùng **Python 3.9 trở lên**. Bạn có thể chạy ứng dụng ngay với thư viện chuẩn của Python. Sau khi clone repo `Smart_home` hoặc giải nén mã nguồn, mở Terminal tại thư mục chứa `main.py`.

**Ubuntu / macOS**

```bash
python3 main.py
```

**Windows**

```powershell
py main.py
```

Trình duyệt sẽ tự mở. Nếu trình duyệt không hiện, mở địa chỉ in trong Terminal, thường là http://127.0.0.1:8765/. Khi cổng bận, ứng dụng chọn một cổng trống. Giữ Terminal mở trong lúc dùng và nhấn Ctrl+C để dừng. Có thể chạy `python3 main.py --no-browser --port 8888` để tự mở trang. Mở trực tiếp index.html sẽ thiếu dịch vụ dự báo của Python.

<a name="lamp"></a>

## Đèn chiếu sáng

Ở **Tổng quan**, bật đèn rồi mở danh sách ngay dưới phần trăm độ sáng. Hoặc chọn **Đèn chiếu sáng** ở thanh bên để dùng ba nút bên dưới thanh trượt. Bóng đèn, quầng sáng và thanh trượt đổi màu theo lựa chọn. Độ sáng của cửa sổ trên hình ngôi nhà cũng thay đổi.

| Chế độ | Độ sáng đặt sẵn | Ánh sáng mô phỏng |
| --- | ---: | --- |
| Đọc sách | 75% | Vàng ấm |
| Làm việc | 100% | Trắng mát |
| Ngủ | 10% | Hổ phách |

Lần đầu mở, đèn ở chế độ **Đọc sách**. Nếu trình duyệt đã lưu độ sáng từ bản cũ, ứng dụng giữ giá trị đó và dùng màu vàng ấm khi chưa có thông tin về màu.

- **Chỉnh tay** bằng thanh trượt từ 1 đến 100%. Ví dụ, chọn **Ngủ** rồi kéo lên 20% sẽ giữ màu hổ phách và hiện **Tùy chỉnh**. Chọn lại **Ngủ** để trở về 10%. Tùy chỉnh là trạng thái của thanh trượt.
- **Tắt đèn** đưa độ sáng trên biểu đồ về 0% và khóa phần chỉnh đèn. Bật lại sẽ khôi phục màu và mức sáng trước đó. Trình duyệt cũng lưu hai giá trị này khi tải lại trang.
- **Ngủ** chỉ đổi màu và giảm sáng. Muốn tự tắt đèn, vào **Hẹn giờ tắt** và chọn 1, 15, 30 hoặc 60 phút. Đổi chế độ đèn giữ nguyên hẹn giờ. Bật hoặc tắt đèn bằng công tắc sẽ hủy hẹn giờ của đèn.
- **AI Auto** chỉ điều khiển quạt và máy lạnh. Đổi chế độ, chỉnh sáng hoặc hẹn giờ đèn vẫn giữ AI Auto hoạt động. Mô phỏng nhiệt tính đến độ sáng của đèn. Màu hiển thị chỉ là hiệu ứng trên màn hình.

Muốn đổi mức đặt sẵn, sửa trường `value` của từng mục trong `lampModes` ở `web/lamp.js`. Các màu của bóng và quầng sáng nằm trong `web/lamp.css`. Sau khi sửa, tải lại trang và chọn lại chế độ.

<a name="auto"></a>

## Thử AI Auto trong một phút

![AI Auto so sánh nhiệt độ sau 30 phút khi tắt thiết bị làm mát và khi dùng đề xuất](docs/screenshots/ai-auto.webp)

Trong tình huống trên, mục tiêu là **22°C**. Mô hình dự báo phòng sẽ đạt **31,3°C** nếu tắt cả quạt và máy lạnh, hoặc **22,4°C** nếu chạy quạt mức 5 và đặt máy lạnh ở chế độ Ngủ, 20°C. Hai con số là dự báo cho cùng một thời điểm.

1. Chọn **AI Auto** trên thanh bên. Mặc định chế độ này tắt khi dùng lần đầu. Giữ mục tiêu 26°C, chọn **Phòng nóng**. Hai đường biểu diễn dự báo đến 30 phút nếu tắt cả quạt và máy lạnh hoặc duy trì phương án đề xuất. Chọn tình huống sẽ thay đổi cả số đo và lịch sử của phòng mô phỏng.
2. Bật công tắc **AI Auto** để áp dụng đề xuất. Mở **Tổng quan** để xem hoạt ảnh và tốc độ quạt. Bạn cũng có thể giữ chế độ thủ công và bấm **Áp dụng một lần**.
3. Thử **Độ ẩm cao** và **Trời mát**. Tình huống **Bình thường** đặt lại điều kiện đầu vào về 26,4°C và độ ẩm 62%. Mô hình phòng chạy tại máy, độc lập với API thời tiết ngoài trời.
4. Thử chỉnh mức quạt bằng tay. AI Auto sẽ dừng và giữ lựa chọn mới. Trong trang AI Auto, bấm **Nhớ lựa chọn** để lưu cả quạt và máy lạnh cùng điều kiện hiện tại. Khi gặp tình huống tương tự, đề xuất sẽ ưu tiên lựa chọn đã lưu. Có thể bấm **Quên** để gỡ từng mục.
5. Xem lý do ngay dưới **Đề xuất điều khiển**. Để xem lịch sử, chọn **Nhật ký** trên thanh bên hoặc biểu tượng chuông. Công tắc tắt AI giữ nguyên thiết bị. **Tắt tất cả** dừng AI và tắt cả đèn. Đèn và hẹn giờ đèn luôn do bạn điều khiển.

## Mô hình dự đoán nhiệt độ phòng như thế nào?

### Từ dữ liệu mô phỏng đến đường dự báo

1. `train_room.py` tạo 32.000 tình huống gồm nhiệt độ ban đầu, độ ẩm, nhiệt độ môi trường, độ sáng, mức quạt và máy lạnh. Công thức mô phỏng cho nhiệt độ tiến dần về mức cân bằng, có thêm biến thiên giữa các phòng và nhiễu đo. Đây là nguồn nhãn để học.
2. Hàm `thermal()` trong `web/room.js` quy các thông số về ba đầu vào. Đó là nhiệt độ hiện tại, nhiệt độ cân bằng ước tính và hằng số thời gian nhiệt. Hằng số càng nhỏ thì phòng thay đổi nhiệt độ càng nhanh. Các giá trị dùng trong mô hình là 25 phút khi tắt máy lạnh, 12 khi làm lạnh, 19 khi hút ẩm và 23 khi ngủ.
3. **Random Forest** gồm 18 cây quyết định đã được huấn luyện sẵn trong `web/room-model.js`. Mỗi cây đi theo các nhánh dựa trên ba đầu vào và trả về sáu nhiệt độ. Hàm `trajectory()` lấy trung bình của 18 cây ở từng mốc **5, 10, 15, 20, 25 và 30 phút**. Suy luận chạy ngay trong trình duyệt.
4. Trên biểu đồ, đường nét đứt giả định tắt cả quạt và máy lạnh. Đường liền giả định dùng phương án đề xuất. Hai đường cùng xuất phát từ số đo hiện tại và giả định điều kiện cũng như cấu hình được giữ cố định trong suốt khoảng dự báo. Khi điều kiện thay đổi, ứng dụng tính lại đường dự báo.

**Đọc sai số.** MAE là trung bình của độ lớn các chênh lệch giữa giá trị dự đoán và giá trị đối chiếu. Sai lệch dương và âm đều được tính. Ở phút thứ 30, mô hình đi kèm đạt MAE **0,289°C** trên 6.000 tình huống kiểm tra độc lập. Nếu luôn lấy nhiệt độ hiện tại làm dự báo, MAE trên cùng tập là 4,987°C. Cả hai tập dùng cùng quy luật mô phỏng. Độ chính xác trong phòng thật chưa được kiểm chứng. MAE cũng không phải giới hạn sai số của từng lần dự báo.

### Từ dự báo đến lệnh điều khiển

Người dùng chọn mục tiêu từ 22 đến 30°C. Hàm `recommendation()` kết hợp kết quả dự báo với quy tắc điều khiển. Gọi **D** là giá trị lớn hơn giữa nhiệt độ hiện tại và nhiệt độ dự báo sau 30 phút khi tắt quạt cùng máy lạnh, trừ đi nhiệt độ mục tiêu.

| D (°C) | Quạt khi không có thói quen phù hợp và không ưu tiên hút ẩm |
| --- | --- |
| D ≤ 0 | Tắt |
| 0 < D ≤ 0,7 | Mức 1 |
| 0,7 < D ≤ 1,5 | Mức 2 |
| 1,5 < D ≤ 3 | Mức 3 |
| 3 < D ≤ 5 | Mức 4 |
| D > 5 | Mức 5 |

- **D > 2°C** thì bật máy lạnh. Bộ điều khiển lần lượt thử các mức từ mục tiêu trừ 4°C đến mục tiêu, giới hạn dưới 16°C. Mỗi mức được chấm bằng độ lệch tuyệt đối so với mục tiêu sau 30 phút cộng thêm 0,035 cho mỗi độ đặt thấp hơn mục tiêu. Mức có điểm thấp nhất được chọn.
- **D ≤ 2°C**, độ ẩm từ 70% và nhiệt độ hiện tại cao hơn mục tiêu trừ 1,5°C thì ưu tiên hút ẩm với quạt mức 1. Những trường hợp còn lại khi D ≤ 2°C sẽ tắt máy lạnh.
- **Từ 22 giờ đến trước 6 giờ** theo đồng hồ máy, nếu cần làm mát và nhiệt độ hiện tại thấp hơn mục tiêu cộng 2°C, máy lạnh có thể dùng chế độ Ngủ. Hút ẩm được ưu tiên trước quy tắc này. Chế độ Ngủ của máy lạnh độc lập với đèn.

Ví dụ, khi phòng đang ở 32°C và mục tiêu là 26°C, D ít nhất bằng 6°C. Nếu chưa lưu thói quen phù hợp, hệ thống đề xuất quạt mức 5 và so sánh các mức máy lạnh từ 22 đến 26°C. Con số vượt mục tiêu trong lý do điều khiển là chênh lệch dự báo sau 30 phút khi tắt cả hai thiết bị.

### Thói quen, chu kỳ và quyền điều khiển

- **Nhớ lựa chọn** lưu cấu hình quạt và máy lạnh ở chế độ thủ công. Tối đa 30 mục gần nhất được giữ lại. Khi so khớp, ứng dụng chia chênh lệch nhiệt độ phòng, độ ẩm, giờ, mục tiêu và nhiệt độ môi trường lần lượt cho 2°C, 9 điểm phần trăm, 3 giờ, 1,5°C và 3°C. Giờ được tính theo khoảng cách ngắn nhất qua nửa đêm. Ứng dụng chọn mục có tổng bình phương các chênh lệch đã chuẩn hóa nhỏ nhất và dưới 1. Nếu có mục phù hợp, cấu hình đã lưu được ưu tiên trước bảng quy tắc. Việc lưu hay quên thói quen không huấn luyện lại rừng cây.
- Khi tab đang hiển thị, AI Auto kiểm tra mỗi **15 giây** và chờ ít nhất **90 giây** giữa hai lần tự đổi cấu hình định kỳ. Bật AI, đổi mục tiêu hay chọn tình huống có thể áp dụng ngay. Nếu thiết bị đã khớp với đề xuất, ứng dụng giữ nguyên cấu hình.
- Chỉnh tay hoặc đặt hẹn giờ quạt hay máy lạnh sẽ dừng AI Auto. Hủy hẹn giờ của hai thiết bị này trước khi bật lại AI hoặc áp dụng một lần. Khi tắt AI, quạt và máy lạnh giữ cài đặt cuối.
- Để tự huấn luyện lại, cài NumPy và scikit-learn trong môi trường Python riêng rồi chạy `python3 train_room.py`. Lệnh ghi lại `web/room-model.js`. Bản đã huấn luyện có sẵn trong ZIP.

<a name="log"></a>

## Nhật ký hoạt động

![Nhật ký ghi từng lần thay đổi nhiệt độ cài đặt máy lạnh cùng thời gian thực hiện](docs/screenshots/activity.webp)

Chọn **Nhật ký** hoặc nhấn chuông để xem tối đa 150 sự kiện gần nhất, mới nhất ở trên. Mỗi dòng có thời gian theo máy và nội dung thao tác. Khi AI áp dụng cấu hình mới, dòng tương ứng cho biết mức quạt, chế độ máy lạnh và lý do. Các lần kiểm tra định kỳ không làm thay đổi thiết bị sẽ không tạo thêm dòng lệnh.

Ví dụ, sau khi nhấn **Ngủ** trên đèn, nhật ký ghi **Đèn · Ngủ · Hổ phách · 10%**. Các trang thiết bị lọc theo từng thiết bị. Muốn xem các lệnh gắn nhãn **AI Auto**, hãy dùng nhật ký chung. Trang AI Auto chỉ hiển thị đề xuất hiện tại, biểu đồ, tình huống và thói quen cùng các nút điều khiển.

<a name="charts"></a>

## Biểu đồ và điều khiển thiết bị

![Biểu đồ nhiệt độ, tốc độ quạt, độ ẩm, độ sáng và nhiệt độ cài đặt trong 5 phút](docs/screenshots/charts.webp)

Trong ảnh, tốc độ quạt giảm từ **1.200 xuống 800 vòng/phút** trong khi độ sáng đèn giữ ở **75%**. Để quan sát thay đổi tương tự, chọn khoảng thời gian ngắn trên biểu đồ rồi đổi mức quạt.

1. Tại **Tổng quan**, đổi quạt từ mức 1 sang 5. Chọn khoảng **5 phút qua** trên biểu đồ tốc độ để thấy thay đổi rõ nhất. Năm mức tương ứng 400, 600, 800, 1.000 và 1.200 vòng/phút. Cánh quạt tăng hoặc giảm tốc từ mức đang quay, kể cả khi đổi mức liên tiếp. Khi tắt, quạt chạy chậm dần đến khi dừng. Hoạt ảnh được làm chậm để nhìn rõ cánh quạt.
2. Kéo độ sáng từ 1 đến 100%. Tắt đèn để xem bóng đèn và cửa sổ tối đi. Tăng hoặc giảm nhiệt độ máy lạnh từ 16 đến 30°C. Nhấn vào tên chế độ trên thẻ máy lạnh. **Làm lạnh** điều chỉnh nhiệt độ về gần mức đặt, **Hút ẩm** ưu tiên hạ độ ẩm về khoảng 45%, **Ngủ** giảm luồng gió và làm lạnh chậm hơn. Đây là các quy tắc mô phỏng.
3. Nhấn tên thiết bị hoặc chọn trên thanh bên trái để xem biểu đồ riêng, nhật ký và hẹn giờ tắt. Màn hình hẹp có nút menu ở góc trái. Hẹn giờ cần trang hoạt động. Nếu đóng trang, lệnh quá hạn sẽ được áp dụng khi mở lại.
4. Chọn **Biểu đồ** để xem năm đại lượng, rê chuột lên đường biểu diễn để đọc giá trị. Nút **Xuất CSV** tải toàn bộ lịch sử hiện có, tối đa 24 giờ. Mốc thời gian trong CSV dùng UTC, biểu đồ dùng giờ địa phương. Cột nhiệt độ cài đặt bằng 0 biểu thị máy lạnh đã tắt.
5. Chọn **Dự báo thời tiết** rồi chọn thành phố. Mặc định khi mở trang thời tiết, Python gọi [Open-Meteo](https://open-meteo.com/) qua HTTPS. Tắt **Trực tuyến** nếu muốn sử dụng dữ liệu mẫu. Ứng dụng chỉ gửi tọa độ trung tâm thành phố đã chọn và tham số truy vấn thời tiết. Nếu tải thất bại, trang sẽ báo và chuyển sang dữ liệu mô phỏng.
6. Bấm biểu tượng mặt trăng hoặc mặt trời cạnh chuông để chuyển giao diện tối hoặc sáng. Vào **Cài đặt** để tạm dừng chuyển động hoặc chọn nguồn dữ liệu dự báo. Biểu tượng chuông mở nhật ký.

<a name="weather"></a>

## Dự báo thời tiết

![Dự báo tại TP. Hồ Chí Minh theo giờ và trong 7 ngày kèm biểu đồ xác suất mưa](docs/screenshots/weather.webp)

- Giao diện gửi yêu cầu đến máy chủ Python tại `/api/forecast?city=hcm&online=1`. Hàm `observations` trong weather.py gọi `https://api.open-meteo.com/v1/forecast`. Không cần nhập khóa API cho bản thử nghiệm. Nút mũi tên xoay tải lại dữ liệu. Trình duyệt giữ kết quả tối đa 10 phút khi chuyển trang và lấy lại nếu sang giờ mới.
- Nhiệt độ, độ ẩm, cảm giác nhiệt và gió trên thẻ đầu trang ứng với mốc đầu giờ hiển thị theo giờ Việt Nam. Dùng mũi tên hoặc vuốt ngang để xem 24 giờ sắp tới. Chọn một ngày trong 7 ngày (gồm hôm nay) để xem từ 00h đến 23h của ngày đó. Nhấn **Đặt lại** để về 24 giờ sắp tới.
- Biểu đồ **Khả năng mưa** lấy `precipitation_probability` theo giờ và `precipitation_probability_max` theo ngày khi trực tuyến. Di chuột hoặc chạm vào cột để xem giá trị. Ví dụ, 40% ở 15h ứng với khả năng lượng giáng thủy vượt 0,1 mm trong khoảng 14h–15h. Số theo ngày là xác suất theo giờ cao nhất trong ngày. Dấu gạch ngang nghĩa là thiếu dữ liệu.

### Phần nào gọi API, phần nào dùng học máy?

| Thành phần | Nguồn dữ liệu | Kết quả |
| --- | --- | --- |
| Trang thời tiết trực tuyến | Dữ liệu theo giờ và ngày do Open-Meteo cung cấp | Thẻ hiện tại, dự báo theo giờ, 7 ngày và biểu đồ khả năng mưa |
| Hồi quy Ridge trong Python | Chuỗi nhiệt độ và độ ẩm đến đầu giờ hiện tại của thành phố | Sáu ước tính nhiệt độ ngoài trời trong trường `temps` của API cục bộ |
| Random Forest trong trình duyệt | Phòng mô phỏng và cấu hình thiết bị | Hai đường nhiệt độ phòng và dữ liệu đầu vào cho AI Auto |

Đổi thành phố chỉ ảnh hưởng phần thời tiết. Nhiệt độ môi trường dùng trong AI Auto đến từ tình huống phòng đã chọn. Ridge chỉ dự báo nhiệt độ. Xác suất mưa trên biểu đồ đến từ dịch vụ thời tiết khi trực tuyến hoặc từ bộ tạo mẫu khi mô phỏng.

### Hồi quy Ridge dự báo sáu giờ tiếp theo

1. `weather.py` lấy **337 mốc** từ 336 giờ trước đến đầu giờ hiện tại, tính cả hai đầu theo giờ Việt Nam (UTC+7). Khi trực tuyến, đây là dữ liệu theo giờ do Open-Meteo cung cấp. Các giá trị dự báo tương lai của dịch vụ được tách riêng để hiển thị trên trang.
2. Tại mỗi mốc đủ lịch sử, hàm `features()` lấy nhiệt độ, độ ẩm, chênh lệch nhiệt độ so với 1 và 3 giờ trước, nhiệt độ cùng giờ hôm trước và các cặp sin/cos có chu kỳ 24 giờ và 12 giờ. Nhờ đó mô hình có thông tin về xu hướng gần nhất và giờ trong ngày.
3. Hàm `estimate()` huấn luyện **sáu mô hình riêng**, lần lượt cho 1 đến 6 giờ sau. Mỗi mô hình học trực tiếp từ cùng một thời điểm xuất phát. Ví dụ, dự báo giờ thứ sáu không cần dùng kết quả giờ thứ năm làm đầu vào. Hồi quy Ridge chọn các hệ số sao cho tổng bình phương sai số cộng phần phạt độ lớn hệ số là nhỏ nhất. Ở đây hệ số phạt là 2 và được bỏ qua cho hệ số tự do.
4. Khi đánh giá, chương trình giữ lại **24 thời điểm phát dự báo** gần cuối chuỗi. Với mỗi khoảng dự báo, mô hình chỉ học từ các cặp có kết quả đã biết tại thời điểm bắt đầu kiểm tra. MAE là trung bình của **144 sai lệch tuyệt đối** (24 thời điểm × 6 khoảng). Sau đó từng mô hình học lại trên toàn bộ các cặp đã biết đến giờ hiện tại để dự báo sáu giờ tới.

Giá trị **0,58°C** trong ảnh minh họa là MAE của lần chạy đó. Kết quả thay đổi theo thành phố, giờ và nguồn dữ liệu. Khi dùng dữ liệu mẫu, sai số chỉ có ý nghĩa minh họa. Không dùng MAE này để kết luận độ chính xác của xác suất mưa hoặc để so sánh trực tiếp với MAE dự báo nhiệt độ phòng.

### Xem kết quả Ridge khi cần

Khung sáu giờ đã được gỡ khỏi trang thời tiết. Khi máy chủ đang chạy, mở [kết quả trực tuyến cho TP. Hồ Chí Minh](http://127.0.0.1:8765/api/forecast?city=hcm&online=1) hoặc [bản dùng dữ liệu mẫu](http://127.0.0.1:8765/api/forecast?city=hcm&online=0). Thay `8765` bằng cổng trong Terminal nếu cần. Các mã thành phố là `hcm` (TP. Hồ Chí Minh), `hn` (Hà Nội), `dn` (Đà Nẵng), `ct` (Cần Thơ), `dl` (Đà Lạt), `hp` (Hải Phòng).

| Trường JSON | Cách đọc |
| --- | --- |
| `source` | `online` khi nhận dữ liệu trực tuyến, `demo` khi chủ động dùng mẫu, `fallback` khi tải thất bại và phải chuyển sang mẫu |
| `time` | Mốc đầu giờ làm gốc cho dự báo, kèm múi giờ |
| `temps` | Sáu nhiệt độ tính bằng °C. Nếu mốc gốc là 21 giờ, phần tử đầu ứng với 22 giờ và phần tử cuối ứng với 3 giờ sáng hôm sau |
| `mae` | Sai số tuyệt đối trung bình của phép kiểm tra Ridge, tính bằng °C |
| `hours`, `days` | Dữ liệu dùng cho phần theo giờ và theo ngày trên giao diện |

Để in riêng sáu kết quả thay vì đọc cả tệp JSON, mở Terminal thứ hai trong thư mục dự án trên Ubuntu và chạy đoạn sau khi máy chủ đang hoạt động.

```bash
python3 - <<'PYTHON'
import json
from datetime import datetime, timedelta
from urllib.request import urlopen

url = "http://127.0.0.1:8765/api/forecast?city=hcm&online=1"
with urlopen(url, timeout=20) as response:
    data = json.load(response)
start = datetime.fromisoformat(data["time"])
print("Nguồn", data["source"], " · MAE", data["mae"], "°C")
for h, temp in enumerate(data["temps"], 1):
    print((start + timedelta(hours=h)).strftime("%d/%m %H:%M"), temp, "°C")
PYTHON
```

## Dữ liệu và giới hạn

- Đây là mô phỏng. Các công tắc chưa gửi lệnh đến ESP32, Firebase hay thiết bị vật lý. Ứng dụng khởi tạo 24 giờ dữ liệu mẫu để biểu đồ có thể xem ngay. Hàm sample trong web/app.js cập nhật dữ liệu khoảng 3 giây một lần khi tab hiển thị. Lúc quạt thay đổi tốc độ, ứng dụng ghi mẫu nhanh hơn. Ứng dụng không thu thập mẫu khi đóng trang. Biểu đồ có thể nối các điểm qua quãng ngừng lấy mẫu.
- Trạng thái, lịch sử, tối đa 150 sự kiện và tùy chọn nằm trong localStorage của trình duyệt (hai khóa `smarthome.state` và `smarthome.series`). Mở đúng địa chỉ, cổng và hồ sơ trình duyệt để xem lại dữ liệu. Xóa dữ liệu trang web sẽ đặt lại mô phỏng.
- Nguồn dữ liệu tùy chọn [Open-Meteo](https://open-meteo.com/en/docs) theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Phông Inter kèm giấy phép trong web/fonts/OFL.txt.

<a name="source"></a>

## Cấu trúc mã nguồn

| Tệp | Nội dung |
| --- | --- |
| `docs/screenshots/` | Ảnh chụp giao diện dùng trong README |
| main.py | Máy chủ HTTP, mở trình duyệt, tuyến /api/forecast |
| weather.py | Tải hoặc tạo dữ liệu, huấn luyện Ridge, kiểm tra sai số |
| web/index.html, web/style.css, web/theme.css | Bố cục và hiệu ứng |
| train_room.py, web/room-model.js | Mã huấn luyện tùy chọn và mô hình đã huấn luyện |
| web/room.js, web/auto.js, web/auto.css | Dự báo trong phòng, logic điều khiển và giao diện AI Auto |
| web/lamp.js, web/lamp.css | Chế độ đèn, màu sắc, nút và thanh trượt |
| web/app.js | Mô phỏng, điều hướng, điều khiển, lưu trạng thái, CSV |
| web/weather.js, web/weather.css | Dự báo và biểu đồ xác suất mưa |
| web/charts.js | Biểu đồ Canvas |
| web/scene.js, web/icons.js, web/home.svg | Minh họa SVG và biểu tượng |
| test_room.js, test_lamp.js | Kiểm tra quy tắc AI Auto và chuyển chế độ đèn |
| test_app.py | Kiểm thử máy chủ và mô hình bằng thư viện chuẩn |

Chạy `python3 -m unittest -v` trong thư mục chứa `main.py` để kiểm thử ngoại tuyến.

Nếu có Node.js 18 trở lên, chạy thêm `node test_room.js` và `node test_lamp.js` để kiểm thử phần điều khiển. Không cần Node.js khi sử dụng ứng dụng.
