"""Kiểm thử PyQt5 và thời tiết ngoại tuyến bằng python3 -m unittest -v."""

import itertools
import json
import os
import time
import unittest
from datetime import datetime, timedelta
from io import BytesIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt5.QtCore import Qt, QSettings
from PyQt5.QtTest import QTest
from PyQt5.QtWidgets import QApplication

import main
import weather
from desktop.room import NAMES, SCENES, initial_state, predict, recommend


class TestSmartHome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        # Cách ly dữ liệu kiểm thử để giữ nguyên cài đặt của người đang dùng.
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "test.ini")
        settings = patch("main.QSettings", side_effect=lambda *_: QSettings(self.path, QSettings.IniFormat))
        settings.start()
        self.addCleanup(settings.stop)
        self.window = main.SmartHome()
        self.window.show()
        self.addCleanup(self.window.close)

    def click(self, widget):
        self.assertTrue(widget.isEnabled())
        QTest.mouseClick(widget, Qt.LeftButton)
        self.app.processEvents()

    def test_independent_switches(self):
        w = self.window
        self.assertEqual(set(w.cards), {"fan", "lamp", "ac", "tv"})
        for bits in itertools.product((False, True), repeat=4):
            expected = dict(zip(NAMES, bits))
            for key, on in expected.items():
                if w.s["power"][key] != on:
                    before = w.s["power"].copy()
                    self.click(w.cards[key]["switch"])
                    before[key] = on
                    self.assertEqual(w.s["power"], before)
            self.assertEqual(w.s["power"], expected)
            for key, on in expected.items():
                self.assertEqual(w.cards[key]["switch"].isChecked(), on)
                self.assertEqual(w.cards[key]["control"].isEnabled(), on)
        self.click(w.bulk)
        self.assertFalse(any(w.s["power"].values()))
        self.click(w.bulk)
        self.assertTrue(all(w.s["power"].values()))

    def test_tv_timer_and_settings(self):
        w = self.window
        self.click(w.links["tv"])
        w.cards["tv"]["slider"].setValue(0)
        self.assertTrue(w.s["power"]["tv"])
        w.cards["tv"]["slider"].setValue(52)
        self.click(w.timer_buttons[0])
        w.s["timers"]["tv"] = time.time() - 1
        w.tick()
        self.assertFalse(w.s["power"]["tv"])
        self.assertNotIn("tv", w.s["timers"])
        w.close()
        stored = json.loads(QSettings(self.path, QSettings.IniFormat).value("state"))
        self.assertEqual(stored["volume"], 52)
        self.assertFalse(stored["power"]["tv"])

    def test_auto_and_manual(self):
        w = self.window
        w.scenario("Phòng nóng")
        self.click(w.auto_switch)
        self.assertTrue(w.s["power"]["ac"])
        self.assertEqual(w.s["speed"], 5)
        self.click(w.cards["tv"]["switch"])
        self.click(w.cards["lamp"]["switch"])
        self.assertTrue(w.s["auto"])
        self.click(w.cards["fan"]["switch"])
        self.assertFalse(w.s["auto"])

    def test_lamp_presets(self):
        w = self.window
        for index, value in enumerate((75, 100, 10)):
            w.cards["lamp"]["mode"].activated[int].emit(index)
            self.assertEqual(w.s["brightness"], value)
            self.assertEqual(w.cards["lamp"]["slider"].value(), value)

    def test_room_model(self):
        state = initial_state()
        for name, (temp, hum, _) in SCENES.items():
            state.update(scenario=name, temp=temp, hum=hum)
            for goal in range(22, 31):
                state["goal"] = goal
                plan, bare, after, _ = recommend(state)
                self.assertEqual(len(bare), 7)
                self.assertEqual(len(after), 7)
                self.assertEqual(after, predict(state, plan))
                self.assertIn(plan[0], range(6))
                self.assertIn(plan[3], range(16, 31))


class TestWeather(unittest.TestCase):
    def test_cities(self):
        for city in weather.CITIES:
            result = weather.forecast(city)
            self.assertEqual(result['source'], 'demo')
            self.assertEqual(len(result['temps']), 6)
            self.assertEqual(len(result['hours']), 168)
            self.assertEqual(len(result['days']), 7)
            self.assertEqual(result['hours'][result['index']]['time'], result['time'])
            self.assertTrue(all(0 <= h['rain'] <= 100 for h in result['hours']))
            for i, day in enumerate(result['days']):
                self.assertEqual(day['rain'], max(h['rain'] for h in result['hours'][24*i:24*(i+1)]))
            self.assertGreaterEqual(result['mae'], 0)

    @patch('weather.urlopen', side_effect=TimeoutError)
    def test_offline(self, mock):
        result = weather.forecast("hcm", online=True)
        self.assertEqual(result['source'], 'fallback')
        self.assertEqual(len(result['temps']), 6)

    def test_midnight_and_rollover(self):
        now = datetime(2026, 12, 31, 23, tzinfo=weather.VN)
        rows, hours, days, *_ = weather.samples("hcm", now)
        self.assertEqual(len(rows), 337)
        self.assertEqual(hours[24]["time"], "2027-01-01T00:00:00+07:00")
        self.assertEqual(days[-1]["date"], "2027-01-06")

    @patch('weather.urlopen')
    def test_api_split(self, mock):
        now = datetime(2026, 12, 31, 23, tzinfo=weather.VN)
        start = now.replace(hour=0) - timedelta(days=14)
        times = [(start+timedelta(hours=i)).strftime('%Y-%m-%dT%H:%M') for i in range(504)]
        hourly = dict(time=times, temperature_2m=[24]*360+[32]*144,
                      relative_humidity_2m=[60]*504, weather_code=[2]*504,
                      precipitation_probability=[None]*336+[27]*168,
                      wind_speed_10m=[10]*504, apparent_temperature=[28]*504, is_day=[1]*504)
        daily = dict(time=[t[:10] for t in times[::24]], weather_code=[2]*21,
                     temperature_2m_min=[19]*21, temperature_2m_max=[32]*21,
                     precipitation_probability_max=[45]*21)
        mock.return_value = BytesIO(json.dumps(dict(hourly=hourly, daily=daily)).encode())
        rows, hours, days, *_ = weather.observations("hn", now)
        self.assertEqual(rows, [(24,60)] * 337)
        self.assertEqual(hours[24]['temp'], 32)
        self.assertEqual(hours[24]['rain'], 27)
        self.assertEqual(days[1]['rain'], 45)
        self.assertEqual(days[1]['date'], "2027-01-01")

    def test_constant(self):
        temps, error = weather.estimate([(27, 75)] * 337, 10)
        self.assertEqual(temps, [27]*6)
        self.assertEqual(error, 0)


if __name__ == '__main__':
    unittest.main()
