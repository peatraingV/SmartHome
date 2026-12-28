"""Chạy python3 main.py để mở bảng điều khiển bốn thiết bị bằng PyQt5."""

import csv
import json
import math
import sys
import time
from collections import deque
from datetime import datetime
from functools import partial

from PyQt5.QtCore import Qt, QSettings, QTimer, QSize, QSignalBlocker
from PyQt5.QtGui import QFontDatabase, QIcon
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QGridLayout,
                             QHBoxLayout, QScrollArea, QSlider, QFileDialog, QMessageBox,
                             QSizePolicy)

from desktop.room import (ROOT, NAMES, SPEED, LIGHTS, MODES, SCENES, initial_state,
                          current_plan, simulate, recommend, context)
from desktop.visuals import Banner, DeviceArt, Switch, Plot, icon
from desktop.ui import box, row, button, label, combo, style, DARK, LIGHT
from desktop.forecast import WeatherPage

PAGES = {"overview": "Tổng quan", "auto": "AI Auto", "charts": "Biểu đồ",
         "weather": "Dự báo thời tiết", "log": "Nhật ký", **NAMES, "settings": "Cài đặt"}
# Các cột tương ứng với thứ tự của một mẫu trong take_sample().
METRICS = {
    "temp": ("Nhiệt độ", "°C", "#f58256", 1, "temp"),
    "fan": ("Tốc độ quạt", "RPM", "#8974ff", 2, "fan"),
    "hum": ("Độ ẩm", "%", "#459ff7", 3, "hum"),
    "lamp": ("Độ sáng", "%", "#f8b543", 4, "lamp"),
    "ac": ("Nhiệt độ cài đặt", "°C", "#48b5e2", 5, "ac"),
    "tv": ("Âm lượng tivi", "%", "#c281ff", 6, "tv"),
}


class SmartHome(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SmartHome")
        self.setWindowIcon(QIcon(str(ROOT / "desktop/assets/home.svg")))
        self.setMinimumSize(920, 620)
        screen = QApplication.primaryScreen().availableGeometry()
        self.resize(min(1510, screen.width()-20), min(940, screen.height()-55))
        self.settings = QSettings("SmartHome", "Desktop")
        self.s = initial_state()
        # QSettings lưu trạng thái theo tài khoản hệ điều hành. Mỗi lần mở cửa sổ
        # ta khôi phục các khóa đã có và lấy giá trị mặc định cho trường mới.
        self.s.update(json.loads(self.settings.value("state", "{}")))
        self.history = deque(json.loads(self.settings.value("history", "[]")), maxlen=31000)
        self.rpm = SPEED[current_plan(self.s)[0]]
        self.angle = 0
        self.last_frame = self.last_sample = time.monotonic()
        self.last_auto = self.last_save = 0
        self.ranges = {}
        self.page = "overview"
        self.expire_timers()
        if not self.history or not 0 <= time.time() - self.history[-1][0] < 86400:
            self.seed_history()
        self.take_sample()
        self.build_window()
        self.navigate(self.page)
        # QTimer chạy trong vòng lặp sự kiện Qt. Giao diện vẫn nhận thao tác
        # trong khi quạt quay, đồng hồ chạy và cảm biến cập nhật.
        self.animation = QTimer(self)
        self.animation.timeout.connect(self.animate)
        self.animation.start(33)
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.tick)
        self.clock.start(1000)
        self.controller = QTimer(self)
        self.controller.timeout.connect(self.auto_tick)
        self.controller.start(15000)

    def save(self, history=False):
        self.settings.setValue("state", json.dumps(self.s, ensure_ascii=False))
        if history:
            self.settings.setValue("history", json.dumps(list(self.history)))
            self.last_save = time.monotonic()

    def closeEvent(self, event):
        self.save(True)
        self.settings.sync()
        super().closeEvent(event)

    def build_window(self):
        self.setStyleSheet(style(self.s["dark"]))
        self.colors = DARK if self.s["dark"] else LIGHT
        root = QWidget()
        root.setObjectName("canvas")
        self.setCentralWidget(root)
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        side, menu = box("sidebar", pad=14, gap=5)
        side.setFixedWidth(211)
        shell.addWidget(side)
        logo = label()
        logo.setPixmap(self.windowIcon().pixmap(34, 34))
        row(menu, logo, label(f'Smart<span style="color:{self.colors[7]}">Home</span>', "subtitle"), None)
        self.links = {}
        self.dots = {}
        for key, text in PAGES.items():
            if key in ("overview", "fan"):
                menu.addSpacing(20)
                menu.addWidget(label("DANH MỤC" if key == "overview" else "THIẾT BỊ", "section"))
            if key == "settings":
                menu.addStretch()
            link = button("  " + text, partial(self.navigate, key), "nav", key, self.colors[3])
            link.setCheckable(True)
            link.setIconSize(QSize(19, 19))
            link.setFixedHeight(40)
            self.links[key] = link
            menu.addWidget(link)
            if key in NAMES or key == "auto":
                dot = QWidget(link)
                dot.setGeometry(162, 17, 7, 7)
                self.dots[key] = dot
        menu.addWidget(label("Chế độ mô phỏng\nDữ liệu thiết bị ảo", "hint"))
        body = QVBoxLayout()
        shell.addLayout(body, 1)
        self.body_layout = body
        self.center_panel()
        body.setSpacing(0)
        center = QWidget()
        center.setMaximumWidth(1230)
        center.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        body.addWidget(center)
        main = QVBoxLayout(center)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)
        self.heading = label("", "heading")
        self.date = label("", "muted")
        self.date.setPixmap(icon("calendar", self.colors[3]).pixmap(18, 18))
        self.time_text = label("", "muted")
        theme = button("", self.theme, "round", "sun" if self.s["dark"] else "moon", self.colors[2])
        bell = button("", partial(self.navigate, "log"), "round", "bell", self.colors[2])
        for btn, name in [(theme, "Đổi giao diện sáng / tối"), (bell, "Nhật ký hoạt động")]:
            btn.setFixedSize(36, 36)
            btn.setToolTip(name)
            btn.setAccessibleName(name)
        self.heading.setFixedHeight(74)
        row(main, self.heading, None, self.date, self.time_text, theme, bell, gap=13)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        main.addWidget(self.scroll, 1)

    def navigate(self, page):
        self.page = page
        self.heading.setText(PAGES[page])
        for key, link in self.links.items():
            link.setChecked(key == page)
        self.cards, self.plots = {}, {}
        self.banner = self.auto_switch = self.countdown = None
        self.compact = self.width() < 1220
        content = QWidget()
        content.setObjectName("canvas")
        self.layout_page = QVBoxLayout(content)
        self.layout_page.setContentsMargins(2, 2, 2, 18)
        self.layout_page.setSpacing(17)
        self.layout_page.setAlignment(Qt.AlignTop)
        if page in NAMES:
            self.detail(page)
        elif page == "weather":
            self.layout_page.addWidget(WeatherPage(self.s, self.save))
        else:
            {"overview": self.overview, "auto": self.ai_page, "charts": self.charts,
             "settings": self.options, "log": self.logs}[page]()
        self.layout_page.addStretch()
        self.scroll.setWidget(content)
        self.scroll.verticalScrollBar().setValue(0)
        self.refresh()

    def center_panel(self):
        margin = max(20, (self.width() - 211 - 1230) // 2)
        self.body_layout.setContentsMargins(margin, 0, margin, 0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.center_panel()
        if self.page == "overview" and hasattr(self, "compact") and self.compact != (self.width() < 1220):
            self.navigate("overview")

    def theme(self):
        self.s["dark"] = not self.s["dark"]
        self.save()
        self.build_window()
        self.navigate(self.page)

    def overview(self):
        self.banner = Banner(self.s)
        self.layout_page.addWidget(self.banner)
        self.auto_switch = Switch("AI Auto", self.s["auto"], self.toggle_auto)
        self.bulk = button("", self.all_power, glyph="power")
        row(self.layout_page, label("Điều khiển thiết bị", "subtitle"), None,
            button(" AI Auto", partial(self.navigate, "auto"), "accent", "auto"),
            self.auto_switch, self.bulk)
        grid = QGridLayout()
        grid.setSpacing(14)
        columns = 2 if self.compact else 4
        for i, key in enumerate(NAMES):
            grid.addWidget(self.device_card(key), i // columns, i % columns)
            grid.setColumnStretch(i % columns, 1)
        self.layout_page.addLayout(grid)
        row(self.layout_page, label("Giám sát trực tiếp", "subtitle"), None,
            button("Xem tất cả  ›", partial(self.navigate, "charts"), "accent"))
        row(self.layout_page, self.chart("temp"), self.chart("fan"), gap=16)

    def device_card(self, key):
        frame, layout = box(pad=16, gap=2)
        frame.setFixedHeight(233)
        title = button(NAMES[key] + "  ›", partial(self.navigate, key), "title")
        # partial gắn mã thiết bị vào slot. Qt truyền thêm giá trị bool của nút.
        switch = Switch(NAMES[key], self.s["power"][key], partial(self.set_power, key))
        switch.setObjectName("power_" + key)
        status = label()
        row(layout, title, None, switch)
        layout.addWidget(status)
        middle = QHBoxLayout()
        middle.setSpacing(0)
        info = QVBoxLayout()
        info.addStretch()
        info.addWidget(label({"fan": "Tốc độ", "lamp": "Độ sáng", "ac": "Chế độ", "tv": "Âm lượng"}[key], "muted"))
        value = label("", "value")
        if key == "fan":
            value.setMinimumWidth(99)
        if key != "ac":
            info.addWidget(value)
        middle.addLayout(info)
        art = DeviceArt(key, self.s)
        middle.addWidget(art, 1)
        info.addStretch()
        layout.addLayout(middle, 1)
        control, buttons = box("tray", True, pad=4, gap=3)
        control.setFixedHeight(38)
        card = dict(switch=switch, status=status, art=art, value=value, control=control)
        if key == "fan":
            buttons.addWidget(label(" Mức ", "muted"))
            card["steps"] = []
            for level in range(1, 6):
                btn = button(str(level), partial(self.set_speed, level), "level")
                btn.setCheckable(True)
                buttons.addWidget(btn, 1)
                card["steps"].append(btn)
        elif key == "ac":
            mode = combo(MODES, self.s["mode"], self.set_mode)
            mode.setObjectName("mode")
            mode.setFixedWidth(107)
            info.insertWidget(2, mode)
            card["mode"] = mode
            buttons.addWidget(button("−", partial(self.adjust, "target", -1), "level"))
            value.setObjectName("title")
            value.setAlignment(Qt.AlignCenter)
            buttons.addWidget(value, 1)
            buttons.addWidget(button("+", partial(self.adjust, "target", 1), "level"))
        else:
            if key == "lamp":
                preset = combo([*LIGHTS, "Tùy chỉnh"], 0, self.set_light)
                preset.setFixedWidth(106)
                preset.setObjectName("mode")
                preset.model().item(3).setEnabled(False)
                info.insertWidget(3, preset)
                card["mode"] = preset
            control.setObjectName("plain")
            slider = QSlider(Qt.Horizontal)
            slider.setObjectName(key)
            slider.setFixedHeight(24)
            slider.setRange(1 if key == "lamp" else 0, 100)
            field = "brightness" if key == "lamp" else "volume"
            slider.setValue(self.s[field])
            slider.setAccessibleName("Độ sáng" if key == "lamp" else "Âm lượng")
            slider.valueChanged.connect(partial(self.slider_change, key, field))
            slider.sliderReleased.connect(partial(self.slider_done, key, field))
            card["slider"] = slider
            if key == "tv":
                buttons.addWidget(button("−", lambda: slider.setValue(slider.value()-5), "level"))
            else:
                buttons.addWidget(label("☀", "title"))
            buttons.addWidget(slider, 1)
            if key == "tv":
                buttons.addWidget(button("+", lambda: slider.setValue(slider.value()+5), "level"))
            else:
                buttons.addWidget(label("☀", "title"))
        layout.addWidget(control)
        self.cards[key] = card
        return frame

    def detail(self, key):
        card = self.device_card(key)
        card.setMaximumWidth(420)
        row(self.layout_page, card, self.chart(key), gap=15)
        timer, layout = box()
        self.countdown = label("", "muted")
        row(layout, label("Hẹn giờ tắt", "title"), None, self.countdown)
        self.timer_buttons = [button(f"{n} phút", partial(self.schedule, key, n)) for n in (1, 15, 30, 60)]
        self.cancel = button("Hủy", partial(self.schedule, key, 0))
        row(layout, *self.timer_buttons, self.cancel)
        self.layout_page.addWidget(timer)
        self.logs()

    def logs(self):
        panel, layout = box()
        layout.addWidget(label("Nhật ký hoạt động", "title"))
        self.events = label("", "muted", True)
        self.events.setTextFormat(Qt.PlainText)
        self.events.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self.events)
        self.layout_page.addWidget(panel)
        self.update_events()

    def update_events(self):
        if self.page in NAMES or self.page == "log":
            self.events.setText("\n\n".join(f"{stamp}      {text}" for stamp, key, text in self.s["events"]
                                            if self.page == "log" or self.page == key) or "Chưa có thao tác nào.")

    def record(self, key, text):
        self.s["events"].insert(0, [time.strftime("%H:%M:%S  %d/%m/%Y"), key, text])
        del self.s["events"][150:]

    def changed(self, key, text):
        self.record(key, text)
        self.take_sample()
        self.save()
        self.update_events()
        self.refresh()

    def manual(self):
        if self.s["auto"]:
            self.s["auto"] = False
            self.record("auto", "Dừng AI Auto để ưu tiên điều khiển thủ công.")

    def set_power(self, key, on):
        """Slot nhận toggled(bool) của đúng công tắc vừa bấm."""
        if key in ("fan", "ac"):
            self.manual()
        self.s["power"][key] = on
        self.s["timers"].pop(key, None)
        self.changed(key, ("Bật " if on else "Tắt ") + NAMES[key].lower())

    def all_power(self):
        self.manual()
        on = not any(self.s["power"].values())
        self.s["timers"].clear()
        for key in NAMES:
            if self.s["power"][key] != on:
                self.record(key, ("Bật " if on else "Tắt ") + NAMES[key].lower())
            self.s["power"][key] = on
        self.changed("overview", "Bật tất cả" if on else "Tắt tất cả")

    def set_speed(self, speed):
        self.manual()
        self.s["speed"] = speed
        self.changed("fan", f"Chỉnh quạt đến mức {speed}")

    def set_mode(self, mode):
        self.manual()
        self.s["mode"] = mode
        self.changed("ac", "Máy lạnh · " + MODES[mode])

    def adjust(self, key, step):
        lo = 16 if key == "target" else 22
        self.s[key] = max(lo, min(30, self.s[key] + step))
        if key == "target":
            self.manual()
            self.changed("ac", f"Đặt máy lạnh ở {self.s[key]}°C")
        else:
            self.changed("auto", f"Đặt mục tiêu {self.s[key]}°C")
            self.auto_tick(True)

    def set_light(self, index):
        name = list(LIGHTS)[index]
        self.s.update(lamp_mode=name, brightness=LIGHTS[name])
        self.changed("lamp", f"Đèn · {name} · {LIGHTS[name]}%")

    def slider_change(self, key, field, value):
        self.s[field] = value
        if self.cards[key]["slider"].isSliderDown():
            self.update_card(key)
            if self.banner:
                self.banner.update()
        else:
            self.slider_done(key, field)

    def slider_done(self, key, field):
        title = "Độ sáng" if key == "lamp" else "Âm lượng tivi"
        self.changed(key, f"{title} · {self.s[field]}%")

    def schedule(self, key, minutes):
        if key in ("fan", "ac"):
            self.manual()
        if minutes:
            self.s["timers"][key] = time.time() + minutes * 60
        else:
            self.s["timers"].pop(key, None)
        self.changed(key, f"Hẹn tắt {NAMES[key]} sau {minutes} phút" if minutes else "Hủy hẹn giờ " + NAMES[key])

    def expire_timers(self):
        for key, deadline in list(self.s["timers"].items()):
            if deadline <= time.time():
                if key in ("fan", "ac"):
                    self.manual()
                self.s["power"][key] = False
                del self.s["timers"][key]
                self.record(key, "Tự tắt " + NAMES[key] + " theo hẹn giờ")
                self.save()

    def seed_history(self):
        """Khởi tạo dữ liệu minh họa cho biểu đồ khi chưa có lịch sử trong 24 giờ."""
        self.history.clear()
        now, s = time.time(), self.s
        for minute in range(1440, 0, -1):
            scale = 1 - math.exp(-minute / 3)
            drift = scale * (1.2 * math.sin(minute / 8) + .32 * math.sin(minute / 2))
            rpm = self.rpm + scale * (100 * math.sin(minute / 5) + 55 * math.cos(minute / 2))
            self.history.append([now - 60 * minute, round(s["temp"] + drift, 1),
                                 round(rpm) if self.rpm else 0, round(s["hum"] - 2*drift),
                                 s["brightness"] if s["power"]["lamp"] else 0,
                                 s["target"] if s["power"]["ac"] else 0,
                                 s["volume"] if s["power"]["tv"] else 0])
        self.record("charts", "Khởi tạo 24 giờ dữ liệu mô phỏng")

    def take_sample(self):
        # Dùng đồng hồ đơn điệu cho khoảng thời gian, giờ hệ thống cho mốc CSV.
        now = time.monotonic()
        simulate(self.s, now - self.last_sample)
        self.last_sample = now
        s, power = self.s, self.s["power"]
        t = time.time()
        while self.history and self.history[0][0] < t - 86400:
            self.history.popleft()
        self.history.append([t, round(s["temp"], 1), round(self.rpm), round(s["hum"]),
                             s["brightness"] if power["lamp"] else 0,
                             s["target"] if power["ac"] else 0, s["volume"] if power["tv"] else 0])

    def animate(self):
        now = time.monotonic()
        dt = min(.1, now - self.last_frame)
        self.last_frame = now
        goal = SPEED[current_plan(self.s)[0]]
        self.rpm += max(-300*dt, min(goal-self.rpm, 300*dt))
        if self.s["motion"]:
            self.angle = (self.angle + dt * self.rpm * .48) % 360
        if "fan" in self.cards:
            card = self.cards["fan"]
            card["art"].angle = self.angle
            card["value"].setText(f'{round(self.rpm)}<span style="font-size:12px"> RPM</span>')
            if self.rpm and self.s["motion"]:
                card["art"].update()
        if "ac" in self.cards and self.s["motion"] and self.s["power"]["ac"]:
            self.cards["ac"]["art"].update()

    def tick(self):
        self.expire_timers()
        if time.monotonic() - self.last_sample >= 2.9 or self.rpm != self.history[-1][2]:
            self.take_sample()
        if time.monotonic() - self.last_save > 60:
            self.save(True)
        self.update_events()
        self.refresh()

    def update_card(self, key):
        s, card = self.s, self.cards[key]
        on = s["power"][key]
        # Chặn tín hiệu trong lúc phản ánh trạng thái từ AI hoặc nút Tắt tất cả.
        # Nếu phát toggled lần nữa, ứng dụng sẽ xử lý nhầm thành lệnh thủ công.
        with QSignalBlocker(card["switch"]):
            card["switch"].setChecked(on)
        card["status"].setText("●  Đang bật" if on else "●  Đã tắt")
        card["status"].setStyleSheet("font-size:12px;color:" + self.colors[8 if on else 3])
        card["control"].setEnabled(on)
        card["art"].update()
        if "mode" in card:
            card["mode"].setEnabled(on)
        if key == "fan":
            for i, btn in enumerate(card["steps"], 1):
                btn.setChecked(on and i == s["speed"])
        elif key == "ac":
            card["mode"].setCurrentIndex(s["mode"])
            card["value"].setText(str(s["target"]) + "°C")
        else:
            value = s["brightness" if key == "lamp" else "volume"]
            card["value"].setText(f"{value if on else 0}%")
            with QSignalBlocker(card["slider"]):
                card["slider"].setValue(value)
            if key == "lamp":
                preset = s["lamp_mode"]
                card["mode"].setCurrentIndex(list(LIGHTS).index(preset) if value == LIGHTS[preset] else 3)

    def refresh(self):
        d = datetime.now()
        day = ["Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy", "Chủ nhật"][d.weekday()]
        self.time_text.setText(f"{day}, {d:%d/%m/%Y}    │    {d:%H:%M:%S}")
        for key, dot in self.dots.items():
            on = self.s["auto"] if key == "auto" else self.s["power"][key]
            dot.setStyleSheet("border-radius:3px;background:" + ("#39cca5" if on else "#8992ac"))
        if self.banner:
            self.banner.update()
            self.bulk.setText(" Tắt tất cả" if any(self.s["power"].values()) else " Bật tất cả")
        if self.auto_switch:
            with QSignalBlocker(self.auto_switch):
                self.auto_switch.setChecked(self.s["auto"])
        if self.countdown:
            t = self.s["timers"].get(self.page)
            self.countdown.setText(f"Tắt sau {max(0, int(t-time.time()))} giây" if t else "Chưa hẹn giờ")
            self.cancel.setEnabled(bool(t))
            for btn in self.timer_buttons:
                btn.setEnabled(self.s["power"][self.page])
        for key in self.cards:
            self.update_card(key)
        self.draw_charts()
        if self.page == "auto":
            self.update_ai()

    def charts(self):
        row(self.layout_page, label("Dữ liệu mô phỏng trong 24 giờ gần nhất", "muted"), None,
            button(" Xuất CSV", self.export, glyph="download"))
        grid = QGridLayout()
        grid.setSpacing(15)
        for i, key in enumerate(METRICS):
            grid.addWidget(self.chart(key), i // 2, i % 2)
        self.layout_page.addLayout(grid)

    def chart(self, key):
        title, _, color, _, symbol = METRICS[key]
        panel, layout = box(gap=4)
        panel.setMinimumHeight(248)
        panel.setMinimumWidth(295)
        glyph = label()
        glyph.setPixmap(icon(symbol, color).pixmap(22, 22))
        span = combo(["5 phút qua", "1 giờ qua", "6 giờ qua", "24 giờ qua"],
                     self.ranges.get(key, 1), partial(self.set_range, key))
        row(layout, glyph, label(title, "title"), None, span)
        value = label("", "value")
        layout.addWidget(value)
        graph = Plot(color, self.s["dark"])
        layout.addWidget(graph, 1)
        self.plots[key] = graph, value
        return panel

    def set_range(self, key, index):
        self.ranges[key] = index
        self.draw_charts()

    def draw_charts(self):
        for key, (graph, reading) in self.plots.items():
            _, unit, _, column, _ = METRICS[key]
            current = self.history[-1][column]
            value = str(current).replace(".", ",")
            reading.setText("Tắt" if key == "ac" and not current else
                            f'{value} <span style="font-size:13px">{unit}</span>')
            duration = [300, 3600, 21600, 86400][self.ranges.get(key, 1)]
            start = self.history[-1][0] - duration
            samples = {}
            for sample in reversed(self.history):
                if sample[0] < start:
                    break
                fraction = (sample[0] - start) / duration
                samples.setdefault(int(fraction*450), (fraction, sample[column], sample[0]))
            points = list(reversed(samples.values()))
            graph.series([(x, v) for x, v, _ in points],
                         [time.strftime("%H:%M", time.localtime(t)) for _, _, t in points])

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Xuất CSV", "SmartHome.csv", "CSV (*.csv)")
        if path:
            try:
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Giờ địa phương"] + [f"{m[0]} ({m[1]})" for m in METRICS.values()])
                    for timestamp, *values in self.history:
                        writer.writerow([datetime.fromtimestamp(timestamp).isoformat()] + values)
            except OSError as error:
                QMessageBox.warning(self, "Lỗi ghi tệp", str(error))

    def ai_page(self):
        panel, layout = box()
        self.ai_title = label("", "subtitle")
        self.auto_switch = Switch("AI Auto", self.s["auto"], self.toggle_auto)
        self.goal = label("", "title")
        row(layout, self.ai_title, self.auto_switch, None, label("Mục tiêu", "muted"),
            button("−", partial(self.adjust, "goal", -1)), self.goal, button("+", partial(self.adjust, "goal", 1)))
        self.layout_page.addWidget(panel)
        chart, left = box()
        left.addWidget(label("Nhiệt độ phòng", "title"))
        self.estimate = label("", "muted", True)
        left.addWidget(self.estimate)
        self.curve = Plot("#9383ff", self.s["dark"])
        left.addWidget(self.curve)
        left.addWidget(label('<span style="color:#ee9a45">┄  Tắt quạt và máy lạnh</span>　　 <span style="color:#9283ff">━  Theo đề xuất</span>'))
        plan, right = box()
        right.addWidget(label("Đề xuất điều khiển", "title"))
        self.plan_label = label("", "", True)
        right.addWidget(self.plan_label)
        self.why = label("", "muted", True)
        right.addWidget(self.why)
        self.once = button("Áp dụng một lần", partial(self.apply_plan, True), "primary")
        right.addWidget(self.once)
        line = row(self.layout_page, chart, plan, gap=16)
        line.setStretch(0, 3)
        line.setStretch(1, 2)
        scenarios, layout = box()
        layout.addWidget(label("Thử tình huống", "title"))
        self.scenes = []
        for key, (t, h, _) in SCENES.items():
            btn = button(f"{key}\n{t:g}°C · {h}%", partial(self.scenario, key), "level")
            btn.setCheckable(True)
            self.scenes.append(btn)
        row(layout, *self.scenes)
        self.layout_page.addWidget(scenarios)
        habits, layout = box()
        self.remember = button("Nhớ lựa chọn", self.remember_plan)
        row(layout, label("Thói quen của bạn", "title"), None, self.remember)
        layout.addWidget(label("Lưu cách chỉnh quạt và máy lạnh ở chế độ thủ công.", "muted"))
        for i, (ctx, saved) in enumerate(self.s["habits"]):
            row(layout, label(f"{ctx[0]:.1f}°C · {ctx[1]:.0f}%   —   " + self.plan_text(saved)),
                None, button("Quên", partial(self.forget, i)))
        self.layout_page.addWidget(habits)

    @staticmethod
    def plan_text(plan):
        level, ac, mode, target = plan
        fan = f"Mức {level}" if level else "Tắt"
        air = f"{MODES[mode]} · {target}°C" if ac else "Tắt"
        return f"Quạt điện · {fan}      Máy lạnh · {air}"

    def update_ai(self):
        self.ai_title.setText("Đang tự điều chỉnh" if self.s["auto"] else "Điều khiển thủ công")
        self.goal.setText(f"{self.s['goal']}°C")
        plan, bare, after, reason = recommend(self.s)
        self.estimate.setText(f"Hiện tại {bare[0]}°C    ·    Sau 30 phút khi tắt {bare[-1]}°C    ·    Theo đề xuất {after[-1]}°C")
        self.curve.series([(i/6, v) for i, v in enumerate(after)],
                          [f"+{i*5}′" for i in range(7)], bare)
        self.plan_label.setText(self.plan_text(plan).replace("      ", "\n\n"))
        self.why.setText(reason)
        self.once.setVisible(not self.s["auto"])
        self.remember.setEnabled(not self.s["auto"])
        for key, btn in zip(SCENES, self.scenes):
            btn.setChecked(key == self.s["scenario"])

    def scenario(self, name):
        t, h, _ = SCENES[name]
        self.s.update(scenario=name, temp=t, hum=h)
        self.changed("auto", "Thử tình huống · " + name)
        self.auto_tick(True)

    def remember_plan(self):
        self.s["habits"].insert(0, [context(self.s), current_plan(self.s)])
        del self.s["habits"][30:]
        self.changed("auto", "Ghi nhớ · " + self.plan_text(current_plan(self.s)))
        self.navigate("auto")

    def forget(self, index):
        self.s["habits"].pop(index)
        self.changed("auto", "Đã quên một lựa chọn")
        self.navigate("auto")

    def toggle_auto(self, on):
        if on and self.cooling_timer():
            self.refresh()
            return
        self.s["auto"] = on
        self.changed("auto", ("Bật" if on else "Tắt") + " AI Auto")
        self.auto_tick(True)

    def cooling_timer(self):
        if any(k in self.s["timers"] for k in ("fan", "ac")):
            QMessageBox.information(self, "Hẹn giờ", "Hãy hủy hẹn giờ quạt và máy lạnh trước.")
            return True
        return False

    def auto_tick(self, force=False):
        if self.s["auto"] and (force or time.monotonic() - self.last_auto >= 90):
            self.apply_plan()

    def apply_plan(self, once=False):
        if self.cooling_timer():
            return
        plan, _, _, _ = recommend(self.s)
        current = current_plan(self.s)
        if plan[:2] == current[:2] and (not plan[1] or plan[2:] == current[2:]):
            if once:
                self.statusBar().showMessage("Thiết bị đã khớp với đề xuất", 2500)
            return
        speed, ac, mode, target = plan
        self.s["power"].update(fan=bool(speed), ac=ac)
        if speed:
            self.s["speed"] = speed
        if ac:
            self.s.update(mode=mode, target=target)
        self.last_auto = time.monotonic()
        self.changed("auto", ("Áp dụng một lần · " if once else "AI Auto · ") + self.plan_text(plan))

    def options(self):
        panel, layout = box(gap=20)
        layout.addWidget(label("Tùy chọn hiển thị", "subtitle"))
        for field, name in [("dark", "Giao diện tối"), ("motion", "Hiệu ứng chuyển động"),
                            ("online", "Thời tiết trực tuyến")]:
            row(layout, label(name), None, Switch(name, self.s[field], partial(self.preference, field)))
        layout.addWidget(label("SmartHome · PyQt5\nThiết bị và cảm biến trong phòng được mô phỏng. "
                               "Dữ liệu được lưu trên máy bằng QSettings.", "hint", True))
        self.layout_page.addWidget(panel)

    def preference(self, field, value):
        if field == "dark":
            self.theme()
        else:
            self.s[field] = value
            self.save()


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    app = QApplication(sys.argv)
    for font in (ROOT / "desktop/assets/fonts").glob("*.ttf"):
        QFontDatabase.addApplicationFont(str(font))
    window = SmartHome()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
