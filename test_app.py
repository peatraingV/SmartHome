"""Chạy bằng python3 -m unittest -v, không cần Internet."""
import json
from datetime import datetime, timedelta
from io import BytesIO
import threading
import unittest
from unittest.mock import patch
from urllib.request import urlopen
from urllib.error import HTTPError

import main
import weather


class TestSmartHome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = main.ThreadingHTTPServer(("127.0.0.1", 0), main.Handler)
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def get(self, path):
        with urlopen(self.base + path, timeout=4) as response:
            return response.read()

    def test_resources(self):
        for url in main.FILES:
            self.assertTrue(self.get(url))
        self.assertIn(b'app.js', self.get('/'))

    def test_bad_request(self):
        for path in ('/main.py', '/api/forecast?city=unknown'):
            with self.assertRaises(HTTPError):
                self.get(path)

    def test_cities(self):
        for city in weather.CITIES:
            result = json.loads(self.get('/api/forecast?city=' + city))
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
        result = json.loads(self.get('/api/forecast?online=1'))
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
