"""Tải dự báo ở luồng nền để cửa sổ vẫn phản hồi khi kết nối chậm."""

from PyQt5.QtCore import QRectF, Qt, QObject, QRunnable, QThreadPool, pyqtSignal
from PyQt5.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QWidget
from PyQt5.QtGui import QPainter, QColor, QPainterPath, QLinearGradient, QPixmap, QIcon
from PyQt5.QtSvg import QSvgRenderer
import json
from functools import lru_cache
from weather import forecast
from .visuals import Plot, Switch, ASSETS
from .ui import label, combo, row, button, box

CITIES = {"hcm": "TP. Hồ Chí Minh", "hn": "Hà Nội", "dn": "Đà Nẵng",
          "ct": "Cần Thơ", "dl": "Đà Lạt", "hp": "Hải Phòng"}


SKY = json.loads((ASSETS / "weather.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=8)
def weather_icon(code, day):
    group = 95 if code >= 95 else 51 if code >= 51 else 1 if code else 0
    renderer = QSvgRenderer(SKY[f"{int(day)}-{group}"].encode())
    image = QPixmap(240, 240)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    return QIcon(image)


class Skyline(QWidget):
    def __init__(self, current):
        super().__init__()
        self.setFixedHeight(176)
        self.day = current["day"]
        self.city = QSvgRenderer(SKY["city" + str(int(self.day))].encode())
        self.symbol = weather_icon(current["code"], self.day)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 18, 18)
        painter.setClipPath(path)
        w = self.width()
        gradient = QLinearGradient(0, 0, w, self.height())
        gradient.setColorAt(0, QColor("#375fc5" if self.day else "#303475"))
        gradient.setColorAt(1, QColor("#88cffc" if self.day else "#6459b2"))
        painter.fillPath(path, gradient)
        self.city.render(painter, QRectF(w*.42, 0, w*.58, self.height()))
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        self.symbol.paint(painter, int(w*.8)-68, 16, 144, 144)


class Result(QObject):
    ready = pyqtSignal(int, dict)


class Request(QRunnable):
    def __init__(self, state, sequence):
        super().__init__()
        self.city, self.online = state["city"], state["online"]
        self.sequence = sequence
        self.result = Result()

    def run(self):
        self.result.ready.emit(self.sequence, forecast(self.city, self.online))


def chance(value):
    return "—" if value is None else f"{value}%"


def condition(code, day):
    if code == 0:
        return "Trời nắng" if day else "Trời quang"
    if code <= 3:
        return "Có mây" if code < 3 else "Nhiều mây"
    if code <= 48:
        return "Sương mù"
    return "Mưa dông" if code >= 95 else "Có mưa"


class WeatherPage(QFrame):
    def __init__(self, state, save):
        super().__init__()
        self.state, self.save = state, save
        self.sequence = 0
        self.layout_box = QVBoxLayout(self)
        self.layout_box.setContentsMargins(0, 0, 0, 0)
        self.layout_box.setSpacing(16)
        choose = combo(CITIES.values(), list(CITIES).index(state["city"]), self.city)
        row(self.layout_box, choose, None, label("Trực tuyến", "muted"),
            Switch("Trực tuyến", state["online"], self.online),
            button(" Cập nhật", self.fetch, glyph="refresh"))
        self.body = QFrame()
        self.layout_box.addWidget(self.body)
        self.fetch()

    def city(self, index):
        self.state["city"] = list(CITIES)[index]
        self.fetch()

    def online(self, value):
        self.state["online"] = value
        self.fetch()

    def replace(self, item):
        self.layout_box.removeWidget(self.body)
        self.body.deleteLater()
        self.body = item
        self.layout_box.addWidget(item)

    def fetch(self):
        self.save()
        self.sequence += 1
        self.replace(label("Đang tải dự báo…", "hint"))
        job = Request(self.state, self.sequence)
        job.result.ready.connect(self.display, Qt.QueuedConnection)
        QThreadPool.globalInstance().start(job)

    def display(self, sequence, data):
        # Nếu người dùng đổi thành phố khi đang tải, chỉ hiển thị yêu cầu mới nhất.
        if sequence != self.sequence:
            return
        self.data = data
        self.day, self.offset, self.week = -1, 0, False
        panel, layout = box("plain", pad=0, gap=15)
        cur = data["hours"][data["index"]]
        header = Skyline(cur)
        top = QVBoxLayout(header)
        top.setContentsMargins(27, 18, 27, 18)
        header.setStyleSheet("QLabel{color:white;}")
        source = {"demo": "Dữ liệu mô phỏng", "online": "Open-Meteo",
                  "fallback": "Kết nối thất bại · Dữ liệu mô phỏng"}[data["source"]]
        top.addWidget(label(data["time"][:16].replace("T", "   ") + "   (GMT+7)    ·    " + source))
        temp = label(f'{data["now"]}°C')
        temp.setStyleSheet("font-size:42px; font-weight:bold; color:white;")
        text = label(f'{condition(cur["code"], cur["day"])}\nCảm giác như {data["feels"]}°C')
        row(top, temp, text, None, gap=20)
        top.addWidget(label(f'Độ ẩm  {data["humidity"]}%      |      Gió  {data["wind"]} km/h'))
        layout.addWidget(header)
        hours, hourly = box()
        self.title = label("Theo giờ", "title")
        self.prev = button("‹", lambda: self.shift(-6))
        self.next = button("›", lambda: self.shift(6))
        row(hourly, self.title, None, button("24 giờ tới", lambda: self.select(-1)), self.prev, self.next)
        self.hourly = []
        slots = []
        for _ in range(6):
            tile, column = box("tray", pad=5, gap=3)
            parts = [label("", "muted"), label(), label("", "title"), label("", "muted")]
            for part in parts:
                part.setAlignment(Qt.AlignCenter)
                column.addWidget(part)
            self.hourly.append(parts)
            slots.append(tile)
        row(hourly, *slots, gap=5)
        rain, left = box()
        row(left, label("Khả năng mưa (%)", "title"), None, combo(["Theo giờ", "7 ngày"], 0, self.range))
        self.plot = Plot("#8d7aff", self.state["dark"], True)
        left.addWidget(self.plot)
        days, right = box()
        right.addWidget(label("Dự báo 7 ngày", "title"))
        for i, day in enumerate(data["days"]):
            text = f'{day["date"][8:10]}/{day["date"][5:7]}     {chance(day["rain"])}      {day["low"]:.0f}° – {day["high"]:.0f}°'
            btn = button(text, lambda d=i: self.select(d))
            btn.setIcon(weather_icon(day["code"], True))
            btn.setMinimumHeight(43)
            right.addWidget(btn)
        line = QHBoxLayout()
        column = QVBoxLayout()
        column.addWidget(hours)
        column.addWidget(rain, 1)
        column.setSpacing(12)
        line.addLayout(column, 3)
        line.addWidget(days, 2)
        layout.addLayout(line)
        layout.addWidget(label("Xác suất mưa theo ngày là giá trị theo giờ cao nhất trong ngày.", "muted"))
        self.replace(panel)
        self.select(-1)

    def select(self, day):
        self.day, self.offset = day, 0
        start = self.data["index"] + 1 if day == -1 else day * 24
        self.hours = self.data["hours"][start:start + 24]
        self.shift(0)
        self.range(self.week)

    def shift(self, step):
        self.offset += step
        self.prev.setEnabled(self.offset > 0)
        self.next.setEnabled(self.offset < 18)
        self.title.setText("Theo giờ · " + self.hours[self.offset]["time"][:10])
        for item, hour in zip(self.hourly, self.hours[self.offset:]):
            item[0].setText(hour["time"][11:16])
            item[1].setPixmap(weather_icon(hour["code"], hour["day"]).pixmap(30, 30))
            item[2].setText(f'{hour["temp"]:.0f}°')
            item[3].setText(chance(hour["rain"]))

    def range(self, week):
        self.week = week
        rows = self.data["days"] if week else self.hours
        labels = [r["date"][8:10] + "/" + r["date"][5:7] if week else r["time"][11:13] + "h" for r in rows]
        self.plot.series([((i+.5)/len(rows), r["rain"]) for i, r in enumerate(rows)], labels, bounds=(0, 100))
