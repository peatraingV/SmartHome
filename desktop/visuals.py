"""Các thành phần vẽ bằng Qt. Dùng lại hình SVG của dự án SmartHome."""

import json
import math
import time
from functools import lru_cache
from pathlib import Path

from PyQt5.QtCore import Qt, QRectF, QPointF
from PyQt5.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap, QLinearGradient
from PyQt5.QtSvg import QSvgRenderer
from PyQt5.QtWidgets import QWidget, QPushButton, QSizePolicy, QToolTip

ASSETS = Path(__file__).parent / "assets"
ICONS = json.loads((ASSETS / "icons.json").read_text(encoding="utf-8"))
ART = {p.stem: p.read_text(encoding="utf-8") for p in ASSETS.glob("*.svg")}


@lru_cache(maxsize=96)
def icon(name, color):
    xml = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
           f'stroke="{color}" stroke-width="1.8" stroke-linecap="round" '
           f'stroke-linejoin="round" fill="none">{ICONS[name]}</svg>')
    pix = QPixmap(40, 40)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    QSvgRenderer(xml.encode()).render(painter)
    painter.end()
    return QIcon(pix)


class Switch(QPushButton):
    """Nút Qt có hai trạng thái. Qt tự phát tín hiệu toggled(bool) khi đổi trạng thái."""

    def __init__(self, text, enabled, slot):
        super().__init__()
        self.setCheckable(True)
        self.setChecked(enabled)
        self.setAccessibleName(text)
        self.setToolTip("Bật / tắt " + text.lower())
        self.setFixedSize(44, 26)
        self.setCursor(Qt.PointingHandCursor)
        self.toggled.connect(slot)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#7963f5" if self.isChecked() else "#78839e"))
        p.drawRoundedRect(0, 1, 44, 24, 12, 12)
        p.setBrush(Qt.white)
        p.drawEllipse(22 if self.isChecked() else 3, 4, 18, 18)
        if self.hasFocus():
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor("#b5a7ff"), 1))
            p.drawRoundedRect(0, 0, 43, 25, 13, 13)


class Banner(QWidget):
    def __init__(self, state):
        super().__init__()
        self.s = state
        self.setFixedHeight(186)
        self.last = None

    def paintEvent(self, event):
        dark = self.s["dark"]
        power = self.s["power"]
        key = dark, power["lamp"], self.s["lamp_mode"], self.s["brightness"]
        bg = "#242949" if dark else "#eeedff"
        if self.last != (self.width(), key):
            self.last = self.width(), key
            xml = ART["house"]
            if dark:
                for old, new in zip(["#aaaafc", "#e6c7f9", "#ffdcc5", "#eeedff", "#fff9d3", "#ffd0c1", 'opacity=".53"'],
                                    ["#151a45", "#3e4289", "#7866bc", bg, "#696bb0", "#b6dfff", 'opacity=".14"']):
                    xml = xml.replace(old, new)
            else:
                xml = xml.replace('class="stars"', 'opacity="0"')
            opacity = .35 + self.s["brightness"] / 155
            if power["lamp"]:
                xml = xml.replace('class="lit"', f'opacity="{opacity}"')
                if self.s["lamp_mode"] == "Làm việc":
                    xml = xml.replace("#ffc37c", "#80b9ff").replace("#ffebaf", "#ebffff")
            else:
                xml = xml.replace("url(#glass)", "#524d85")
            self.picture = QSvgRenderer(xml.encode())
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 19, 19)
        p.setClipPath(path)
        p.fillRect(self.rect(), QColor(bg))
        w = self.width()
        self.picture.render(p, QRectF(int(w * .37), 0, w - int(w * .37), self.height()))
        fg = QColor("#f5f5ff" if dark else "#20233f")
        sub = QColor("#c3c9e2" if dark else "#53567c")
        p.setPen(fg)
        p.setFont(QFont("Inter", 20, QFont.Bold))
        p.drawText(32, 59, "Phòng khách")
        count = sum(power.values())
        data = [("temp", "Nhiệt độ", f"{self.s['temp']:.1f}".replace(".", ","), "°C"),
                ("hum", "Độ ẩm", str(round(self.s["hum"])), "%"),
                ("bolt", "Đang bật", f"{count}/4", " thiết bị")]
        for i, (name, title, value, unit) in enumerate(data):
            x = 32 + i * min(137, int(w * .154))
            if i:
                p.setPen(QColor("#484c70" if dark else "#cecde2"))
                p.drawLine(x - 15, 94, x - 15, 151)
            icon(name, ["#b99afa", "#58c5fa", "#ffb644"][i]).paint(p, x, 89, 17, 17)
            p.setFont(QFont("Inter", 10))
            p.setPen(sub)
            p.drawText(x + 21, 103, title)
            p.setFont(QFont("Inter", 20, QFont.Bold))
            p.setPen(fg)
            p.drawText(x, 143, value)
            offset = p.fontMetrics().horizontalAdvance(value)
            p.setFont(QFont("Inter", 10 if i == 2 else 13))
            p.drawText(x + offset + 2, 143, unit)


class DeviceArt(QWidget):
    def __init__(self, key, state):
        super().__init__()
        self.key, self.s = key, state
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumSize(76, 90)
        self.last = None
        self.angle = 0

    def paintEvent(self, event):
        s, k = self.s, self.key
        on = s["power"][k]
        frame = int(self.angle) if k == "fan" else 0
        if k == "ac" and on and s["motion"]:
            frame = round(6 * math.sin(time.monotonic() * 4))
        key = (on, frame, s["lamp_mode"], s["mode"], s["target"])
        if self.last != key:
            self.last = key
            xml = ART[k]
            if k == "fan":
                xml = xml.replace('class="rotor"', f'transform="rotate({frame})"')
            if k == "tv" and not on:
                xml = xml.replace('id="picture"', 'opacity="0"').replace('#35e7be', '#dd6262')
            if k == "ac":
                if on:
                    xml = xml.replace('class="flap"', 'opacity="0"')
                    xml = xml.replace('class="breeze"', f'transform="translate(0 {frame})"')
                    xml = xml.replace('url(#air)', ['#60b8ff', '#22bfaa', '#987ae9'][s["mode"]])
                    xml = xml.replace('</text>', str(s["target"]) + '°</text>')
                else:
                    xml = xml.replace('class="breeze"', 'opacity="0"')
            if k == "lamp":
                if not on:
                    xml = xml.replace('class="glow"', 'opacity="0"').replace('url(#bulb)', '#a9afc5')
                elif s["lamp_mode"] != "Đọc sách":
                    color = "#9ad6ff" if s["lamp_mode"] == "Làm việc" else "#ff8c42"
                    for old in ["#ffed89", "#ffcd44", "#ffa021", "#ffdf62", "#ffda60", "#ffac29", "#f7b336"]:
                        xml = xml.replace(old, color)
            self.svg = QSvgRenderer(xml.encode())
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not on:
            p.setOpacity(.60)
        elif k == "lamp":
            p.setOpacity(.42 + .0058 * s["brightness"])
        width = min(self.width(), self.height() * 180 / 170)
        if k == "lamp":
            width *= .93
        height = width * 170 / 180
        self.svg.render(p, QRectF((self.width()-width)/2, (self.height()-height)/2 + (4 if k == "lamp" else 0), width, height))


class Plot(QWidget):
    """Vẽ một hoặc hai dãy số. Trục X biểu diễn thời gian hoặc thứ tự các mốc."""
    def __init__(self, color, dark, bars=False):
        super().__init__()
        self.color, self.dark, self.bars = color, dark, bars
        self.setMinimumHeight(145)
        self.setMouseTracking(True)
        self.points = []

    def series(self, points, labels, other=None, bounds=None):
        self.points, self.labels = points, labels
        self.other, self.bounds = other, bounds
        self.update()

    def mouseMoveEvent(self, event):
        if self.points:
            x = (event.x()-39) / max(1, self.width()-58)
            i = min(range(len(self.points)), key=lambda i: abs(self.points[i][0]-x))
            v = self.points[i][1]
            QToolTip.showText(event.globalPos(), self.labels[i] + "  ·  " + ("—" if v is None else f"{v:g}"), self)

    def paintEvent(self, event):
        if not self.points:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setFont(QFont("Inter", 8))
        w, h = self.width()-58, self.height()-37
        values = [v for _, v in self.points if v is not None] + (self.other or [])
        lo, hi = self.bounds or (math.floor(min(values)-.5), math.ceil(max(values)+.5))
        ink = QColor("#b9c1dc" if self.dark else "#696f89")
        def y(v):
            return 10 + h * (hi-v) / (hi-lo)
        for i in range(5):
            v = lo + (hi-lo)*i/4
            p.setPen(QPen(QColor("#363c57" if self.dark else "#dce0f1"), 1, Qt.DashLine))
            p.drawLine(QPointF(39, y(v)), QPointF(39+w, y(v)))
            p.setPen(ink)
            p.drawText(QRectF(0, y(v)-10, 34, 20), Qt.AlignRight | Qt.AlignVCenter, f"{v:.1f}".removesuffix(".0"))
        end = -100
        for i, (fraction, value) in enumerate(self.points):
            x = 39 + fraction*w
            if x > end + 43:
                p.drawText(QRectF(x-21, h+15, 43, 20), Qt.AlignCenter, self.labels[i])
                end = x
        if self.bars:
            p.setPen(Qt.NoPen)
            gradient = QLinearGradient(0, 10, 0, h+10)
            gradient.setColorAt(0, QColor("#8064f8"))
            gradient.setColorAt(1, QColor("#79d6ff"))
            p.setBrush(gradient)
            bw = w / len(self.points) * .65
            for fraction, v in self.points:
                if v is not None:
                    p.drawRoundedRect(QRectF(39+fraction*w-bw/2, y(v), bw, max(1, h+10-y(v))), 4, 4)
            return
        for alternate in ([True, False] if self.other else [False]):
            color = QColor("#f2a54e" if alternate else self.color)
            pen = QPen(color, 2.4, Qt.DashLine if alternate else Qt.SolidLine)
            p.setPen(pen)
            path = QPainterPath()
            dots = []
            for i, (fraction, value) in enumerate(self.points):
                dot = QPointF(39 + fraction*w, y(self.other[i] if alternate else value))
                (path.lineTo if i else path.moveTo)(dot)
                dots.append(dot)
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)
            if not self.other:
                path.lineTo(dot.x(), h+10)
                path.lineTo(dots[0].x(), h+10)
                gradient = QLinearGradient(0, 0, 0, h+10)
                color.setAlpha(90)
                gradient.setColorAt(0, color)
                color.setAlpha(0)
                gradient.setColorAt(1, color)
                p.fillPath(path, gradient)
            p.setPen(QPen(Qt.white, 1.3))
            p.setBrush(pen.color())
            for dot in dots if self.other else dots[-1:]:
                p.drawEllipse(dot, 3.5, 3.5)
