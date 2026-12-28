# SmartHome · Điều khiển bốn thiết bị bằng Python và PyQt5

Bảng điều khiển phòng khách cho phép bật, tắt độc lập **quạt, đèn, máy lạnh và tivi**. Bộ đếm trên hình ngôi nhà cho biết số thiết bị đang bật. Ứng dụng mô phỏng trạng thái thiết bị và cảm biến trên máy tính.

![Cửa sổ PyQt5 với bốn công tắc, nhiệt độ và biểu đồ tốc độ quạt](docs/screenshots/pyqt5.png)

## Chạy bản PyQt5 trên Ubuntu 22.04

Mở Terminal tại thư mục chứa `main.py`. Dùng Python hệ thống và cài hai gói sau một lần.

```bash
sudo apt install python3-pyqt5 python3-pyqt5.qtsvg
/usr/bin/python3 main.py
```

Nếu đang dùng môi trường ảo Python, cài bằng `python -m pip install -r requirements.txt` rồi chạy `python main.py` trong môi trường đó. Dùng Python 3.9 trở lên. Giữ thư mục `desktop/` cạnh `main.py` để Qt đọc phông chữ, biểu tượng và mô hình đã huấn luyện.

## Bốn thiết bị độc lập

| Thiết bị | Điều khiển | Hiển thị |
| --- | --- | --- |
| Quạt | Công tắc và 5 mức tốc độ | Cánh quạt tăng và giảm tốc dần, từ 400 đến 1.200 vòng/phút khi chạy ổn định |
| Đèn | Đọc sách 75%, Làm việc 100%, Ngủ 10% và thanh trượt 1–100% | Màu bóng đèn và cửa sổ thay đổi theo chế độ, độ sáng |
| Máy lạnh | Làm lạnh, Hút ẩm, Ngủ và mức đặt 16–30°C | Nhiệt độ cài đặt và luồng gió |
| Tivi | Công tắc, thanh âm lượng, nút tăng và giảm | Màn hình sáng khi bật, âm lượng 0–100% |

## Thử các nút điều khiển

1. Từ **Tổng quan**, bấm **Tắt tất cả**. Bộ đếm về 0/4. Bật lần lượt quạt, đèn, máy lạnh và tivi. Quan sát trạng thái từng thẻ và bộ đếm tăng đến 4/4.
2. Chọn một trong năm mức quạt, chọn chế độ đèn, chỉnh máy lạnh từ 16 đến 30°C và kéo âm lượng tivi từ 0 đến 100%. Đặt âm lượng 0% vẫn giữ màn hình tivi sáng. Công tắc nguồn tắt cả màn hình.
3. Bấm tên một thiết bị để xem biểu đồ, hẹn giờ và lịch sử riêng. Mục **Biểu đồ** có sáu đại lượng, xuất CSV theo giờ địa phương. Lần đầu chạy có 24 giờ số liệu minh họa. Các mẫu tiếp theo do ứng dụng mô phỏng.
4. Trong **AI Auto**, thử tình huống **Phòng nóng** với mục tiêu 26°C. AI điều khiển quạt và máy lạnh. Đèn và tivi vẫn do bạn điều khiển. Dùng **Dự báo thời tiết** để chọn thành phố và nguồn dữ liệu.

![Biểu đồ của sáu đại lượng trong phòng](docs/screenshots/charts.png)

Ứng dụng lưu tối đa 150 sự kiện gần nhất. Hẹn giờ tắt theo mốc 1, 15, 30 hoặc 60 phút. Khi mở lại chương trình, ứng dụng kiểm tra các mốc đã quá hạn.

<details>
<summary>Xem nhật ký thao tác trên tivi và AI Auto</summary>

![Nhật ký hoạt động](docs/screenshots/activity.png)

</details>

## Luồng xử lý khi vấn đáp

| Vị trí | Vai trò |
| --- | --- |
| `main.py` – `main()` | Tạo `QApplication`, mở cửa sổ `SmartHome(QMainWindow)` và xử lý sự kiện bằng `app.exec_()`. |
| `desktop/visuals.py` – `Switch` | Kế thừa `QPushButton`. `setCheckable(True)` giữ hai trạng thái. Qt phát `toggled(bool)` khi trạng thái thay đổi. |
| `main.py` – `device_card()`, `set_power()` | `partial` gắn mã thiết bị vào hàm nhận tín hiệu. Bấm tắt tivi gọi `set_power("tv", False)`, cập nhật khóa `power["tv"]` và hủy hẹn giờ của tivi. |
| `changed()`, `refresh()`, `update_card()` | Ghi nhật ký, lấy mẫu, lưu bằng `QSettings` và cập nhật màn hình. `QSignalBlocker` ngăn tín hiệu lặp khi chương trình tự đặt lại công tắc. |
| `animate()`, `tick()`, `auto_tick()` | Ba bộ hẹn giờ `QTimer` chạy hiệu ứng, kiểm tra hẹn giờ và định kỳ đánh giá AI. |
| `desktop/room.py` | Mô phỏng nhiệt, đọc cây quyết định từ `desktop/room-model.json` và chọn cấu hình quạt, máy lạnh. |
| `desktop/forecast.py` | Luồng nền gọi `weather.forecast()`, sau đó gửi dữ liệu về luồng giao diện qua `pyqtSignal`. |

Bản PyQt5 dùng `QSettings` để lưu trạng thái, tùy chọn, nhật ký và lịch sử trên máy.

## Mô hình dự đoán nhiệt độ phòng như thế nào?

![AI Auto so sánh nhiệt độ sau 30 phút khi tắt thiết bị làm mát và khi áp dụng đề xuất](docs/screenshots/ai-auto.png)

### Từ dữ liệu mô phỏng đến đường dự báo

1. `train_room.py` tạo 32.000 tình huống gồm nhiệt độ ban đầu, độ ẩm, nhiệt độ môi trường, độ sáng, mức quạt và máy lạnh. Công thức mô phỏng cho nhiệt độ tiến dần về mức cân bằng, có thêm biến thiên giữa các phòng và nhiễu đo. Đây là nguồn nhãn để học.
2. Hàm `thermal()` trong `desktop/room.py` quy các thông số về ba đầu vào. Đó là nhiệt độ hiện tại, nhiệt độ cân bằng ước tính và hằng số thời gian nhiệt. Hằng số càng nhỏ thì phòng thay đổi nhiệt độ càng nhanh. Các giá trị dùng trong mô hình là 25 phút khi tắt máy lạnh, 12 khi làm lạnh, 19 khi hút ẩm và 23 khi ngủ.
3. **Random Forest** gồm 18 cây quyết định đã được huấn luyện sẵn trong `desktop/room-model.json`. Mỗi cây đi theo các nhánh dựa trên ba đầu vào và trả về sáu nhiệt độ. Hàm `predict()` lấy trung bình của 18 cây ở từng mốc **5, 10, 15, 20, 25 và 30 phút**. Ứng dụng đọc dữ liệu cây bằng thư viện JSON và lưu trong bộ nhớ.
4. Trên biểu đồ, đường nét đứt giả định tắt cả quạt và máy lạnh. Đường liền giả định dùng phương án đề xuất. Hai đường cùng xuất phát từ số đo hiện tại và giả định điều kiện cũng như cấu hình được giữ cố định trong suốt khoảng dự báo. Khi điều kiện thay đổi, ứng dụng tính lại đường dự báo.

**Đọc sai số.** MAE là trung bình của độ lớn các chênh lệch giữa giá trị dự đoán và giá trị đối chiếu. Sai lệch dương và âm đều được tính. Ở phút thứ 30, mô hình đi kèm đạt MAE **0,289°C** trên 6.000 tình huống kiểm tra độc lập. Nếu luôn lấy nhiệt độ hiện tại làm dự báo, MAE trên cùng tập là 4,987°C. Cả hai tập dùng cùng quy luật mô phỏng. Độ chính xác trong phòng thật chưa được kiểm chứng. MAE cũng không phải giới hạn sai số của từng lần dự báo.

### Từ dự báo đến lệnh điều khiển

Người dùng chọn mục tiêu từ 22 đến 30°C. Hàm `recommend()` kết hợp kết quả dự báo với quy tắc điều khiển. Gọi **D** là giá trị lớn hơn giữa nhiệt độ hiện tại và nhiệt độ dự báo sau 30 phút khi tắt quạt cùng máy lạnh, trừ đi nhiệt độ mục tiêu.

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

Ví dụ, khi phòng đang ở 32°C và mục tiêu là 26°C, D ít nhất bằng 6°C. Nếu chưa lưu thói quen phù hợp, hệ thống đề xuất quạt mức 5 và so sánh các mức máy lạnh từ 22 đến 26°C.

### Thói quen, chu kỳ và quyền điều khiển

- **Nhớ lựa chọn** lưu cấu hình quạt và máy lạnh ở chế độ thủ công. Tối đa 30 mục gần nhất được giữ lại. Khi so khớp, ứng dụng chia chênh lệch nhiệt độ phòng, độ ẩm, giờ, mục tiêu và nhiệt độ môi trường lần lượt cho 2°C, 9 điểm phần trăm, 3 giờ, 1,5°C và 3°C. Giờ được tính theo khoảng cách ngắn nhất qua nửa đêm. Ứng dụng chọn mục có tổng bình phương các chênh lệch đã chuẩn hóa nhỏ nhất và dưới 1. Nếu có mục phù hợp, cấu hình đã lưu được ưu tiên trước bảng quy tắc. Việc lưu hay quên thói quen không huấn luyện lại rừng cây.
- Khi bật chế độ tự động, AI Auto kiểm tra mỗi **15 giây** và chờ ít nhất **90 giây** giữa hai lần tự đổi cấu hình định kỳ. Bật AI, đổi mục tiêu hay chọn tình huống có thể áp dụng ngay. Nếu thiết bị đã khớp với đề xuất, ứng dụng giữ nguyên cấu hình.
- Chỉnh tay hoặc đặt hẹn giờ quạt hay máy lạnh sẽ dừng AI Auto. Hủy hẹn giờ của hai thiết bị này trước khi bật lại AI hoặc áp dụng một lần. Khi tắt AI, quạt và máy lạnh giữ cài đặt cuối.
- Để tự huấn luyện lại, cài NumPy và scikit-learn trong môi trường Python riêng rồi chạy `python3 train_room.py`. Lệnh ghi lại `desktop/room-model.json`. Khởi động lại ứng dụng để dùng bộ cây mới.

## Dự báo thời tiết

![Dự báo theo giờ, theo ngày và biểu đồ mưa trong chế độ mô phỏng](docs/screenshots/weather.png)

Chọn thành phố và bật **Trực tuyến** để lấy dữ liệu từ [Open-Meteo](https://open-meteo.com/). Ứng dụng gửi tọa độ trung tâm thành phố, dùng múi giờ Việt Nam và ghi rõ nguồn trên giao diện. Khi tắt tùy chọn này hoặc khi kết nối thất bại, chương trình tạo số liệu mẫu. Trong mục **Dự báo 7 ngày**, bấm một ngày để xem từng giờ. Mỗi giá trị mưa theo ngày là xác suất theo giờ cao nhất của ngày đó.

`desktop/forecast.py` gọi `weather.forecast()` trong một tác vụ nền qua `QThreadPool`. Giao diện lấy `hours` và `days` để hiển thị dữ liệu thời tiết. Mô hình phòng dùng nhiệt độ môi trường từ tình huống mô phỏng đã chọn.

### Hồi quy Ridge dự báo sáu giờ tiếp theo

1. `weather.py` lấy **337 mốc** từ 336 giờ trước đến đầu giờ hiện tại, tính cả hai đầu theo giờ Việt Nam (UTC+7). Khi trực tuyến, đây là dữ liệu theo giờ do Open-Meteo cung cấp. Các giá trị dự báo tương lai của dịch vụ được tách riêng để hiển thị trên trang.
2. Tại mỗi mốc đủ lịch sử, hàm `features()` lấy nhiệt độ, độ ẩm, chênh lệch nhiệt độ so với 1 và 3 giờ trước, nhiệt độ cùng giờ hôm trước và các cặp sin/cos có chu kỳ 24 giờ và 12 giờ. Nhờ đó mô hình có thông tin về xu hướng gần nhất và giờ trong ngày.
3. Hàm `estimate()` huấn luyện **sáu mô hình riêng**, lần lượt cho 1 đến 6 giờ sau. Mỗi mô hình học trực tiếp từ cùng một thời điểm xuất phát. Ví dụ, dự báo giờ thứ sáu không cần dùng kết quả giờ thứ năm làm đầu vào. Hồi quy Ridge chọn các hệ số sao cho tổng bình phương sai số cộng phần phạt độ lớn hệ số là nhỏ nhất. Ở đây hệ số phạt là 2 và được bỏ qua cho hệ số tự do.
4. Khi đánh giá, chương trình giữ lại **24 thời điểm phát dự báo** gần cuối chuỗi. Với mỗi khoảng dự báo, mô hình chỉ học từ các cặp có kết quả đã biết tại thời điểm bắt đầu kiểm tra. MAE là trung bình của **144 sai lệch tuyệt đối** (24 thời điểm × 6 khoảng). Sau đó từng mô hình học lại trên toàn bộ các cặp đã biết đến giờ hiện tại để dự báo sáu giờ tới.

Kết quả Ridge nằm trong `temps` và `mae`. Để kiểm tra nhanh bằng dữ liệu mẫu của TP. Hồ Chí Minh, chạy lệnh sau trong thư mục dự án.

```bash
python3 -c "from weather import forecast; d = forecast('hcm'); print(d['temps'], d['mae'])"
```

## Kiểm thử

```bash
/usr/bin/python3 -m unittest -v
```

Các bài kiểm thử dùng cửa sổ Qt ở chế độ ngoài màn hình và tệp cấu hình tạm. Chúng kiểm tra đủ 16 tổ hợp công tắc, nút bật/tắt tất cả, điều khiển thủ công khi AI hoạt động, các mức sáng, hẹn giờ tivi, dự báo nhiệt độ và xử lý lỗi mạng.

## Tài nguyên

- Phông Inter đi kèm [giấy phép SIL Open Font License](desktop/assets/fonts/OFL.txt).
- Dữ liệu thời tiết trực tuyến do [Open-Meteo](https://open-meteo.com/en/docs) cung cấp theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
