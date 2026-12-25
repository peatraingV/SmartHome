"""Hồi quy Ridge trực tiếp cho từng mốc t+1 đến t+6, chỉ dùng thư viện chuẩn."""
from http.client import HTTPException
import json
import math
import random
from datetime import datetime, timedelta, timezone
from urllib.request import urlopen
from urllib.parse import urlencode

VN = timezone(timedelta(hours=7))
CITIES = {"hcm": (10.78, 106.70, 29), "hn": (21.03, 105.85, 25),
          "dn": (16.05, 108.20, 27), "ct": (10.04, 105.78, 28),
          "dl": (11.94, 108.44, 19), "hp": (20.86, 106.68, 25)}


def number(value, lo, hi):
    value = float(value)
    if not lo <= value <= hi:
        raise ValueError("Số liệu thời tiết ngoài phạm vi")
    return value


def observations(city, now):
    """Dùng giờ Việt Nam. Tách dữ liệu quá khứ cho Ridge khỏi dự báo của API."""
    lat, lon, _ = CITIES[city]
    params = urlencode(dict(latitude=lat, longitude=lon, timezone="Asia/Ho_Chi_Minh",
        hourly="temperature_2m,relative_humidity_2m,precipitation_probability,"
               "weather_code,is_day,wind_speed_10m,apparent_temperature",
        daily="weather_code,temperature_2m_min,temperature_2m_max,precipitation_probability_max",
        past_days=14, forecast_days=7))
    with urlopen("https://api.open-meteo.com/v1/forecast?" + params, timeout=10) as response:
        payload = json.load(response)
    hourly, daily = payload["hourly"], payload["daily"]
    start = now.replace(hour=0)
    base = hourly["time"].index(start.strftime("%Y-%m-%dT00:00"))
    today = daily["time"].index(start.date().isoformat())
    i = base + now.hour
    if i < 336:
        raise ValueError("Không đủ 14 ngày")
    rows = [(number(hourly["temperature_2m"][k], -60, 65),
             number(hourly["relative_humidity_2m"][k], 0, 100))
            for k in range(i - 336, i + 1)]
    hours, days = [], []
    for h in range(168):
        k = base + h
        at = start + timedelta(hours=h)
        if hourly["time"][k] != at.strftime("%Y-%m-%dT%H:00"):
            raise ValueError("Thiếu giờ")
        rain = hourly["precipitation_probability"][k]
        hours.append(dict(time=at.isoformat(), temp=number(hourly["temperature_2m"][k], -60, 65),
                          rain=None if rain is None else round(number(rain, 0, 100)),
                          code=int(number(hourly["weather_code"][k], 0, 99)),
                          day=bool(number(hourly["is_day"][k], 0, 1))))
    for d in range(7):
        k = today + d
        date = (start + timedelta(days=d)).date().isoformat()
        if daily["time"][k] != date:
            raise ValueError("Thiếu ngày")
        rain = daily["precipitation_probability_max"][k]
        days.append(dict(date=date, low=number(daily["temperature_2m_min"][k], -60, 65),
                         high=number(daily["temperature_2m_max"][k], -60, 65),
                         rain=None if rain is None else round(number(rain, 0, 100)),
                         code=int(number(daily["weather_code"][k], 0, 99))))
    return (rows, hours, days, round(number(hourly['wind_speed_10m'][i], 0, 500), 1),
            round(number(hourly['apparent_temperature'][i], -100, 100), 1))


def sample_point(city, at):
    rng = random.Random(city + str(at))
    t = (CITIES[city][2] + 3.4 * math.cos((at.hour - 14) * math.pi / 12)
         + 1.3 * math.sin(at.timestamp() / 78000) + rng.gauss(0, .55))
    rh = min(99, 72 - 4 * (t - CITIES[city][2]) + rng.gauss(0, 3))
    return t, rh


def samples(city, now):
    rows = [sample_point(city, now + timedelta(hours=i)) for i in range(-336, 1)]
    start = now.replace(hour=0)
    hours, days = [], []
    for d in range(7):
        at = start + timedelta(days=d)
        rng = random.Random(city + str(at.date()))
        peak = rng.randint(12, 20)
        amplitude = rng.randint(20, 80)
        for h in range(24):
            when = at + timedelta(hours=h)
            t, rh = sample_point(city, when)
            chance = round(min(99, 5 + rng.random()*13 + amplitude*math.exp(-((h-peak)/3.5)**2)))
            code = 95 if chance>82 else 61 if chance>60 else 3 if chance>35 else 2 if chance>15 else 0
            hours.append(dict(time=when.isoformat(), temp=round(t, 1), rain=chance,
                              code=code, day=6 <= h < 18))
        temps = [x["temp"] for x in hours[-24:]]
        worst = max(hours[-24:], key=lambda x:x["rain"])
        days.append(dict(date=at.date().isoformat(), low=min(temps), high=max(temps),
                         code=worst["code"], rain=worst["rain"]))
    return rows, hours, days, round(9 + 3*math.sin(now.hour), 1), round(rows[-1][0]+1.8, 1)


def features(series, i, hour):
    t, h = series[i]
    angle = (hour + i) * math.pi / 12
    return [1, t - 25, (h - 70) / 10, t - series[i-1][0], t - series[i-3][0],
            series[i-24][0] - 25, math.sin(angle), math.cos(angle),
            math.sin(2*angle), math.cos(2*angle)]


def ridge(xs, ys, penalty=2.0):
    """Giải (XᵀX + λI)w = Xᵀy bằng khử Gauss, bỏ qua hệ số tự do khi phạt."""
    n = len(xs[0])
    cols = list(zip(*xs)) + [ys]
    a = [[sum(u*v for u, v in zip(col, other)) for other in cols] for col in cols[:-1]]
    for i in range(1, n):
        a[i][i] += penalty
    for i in range(n):
        pivot = max(range(i, n), key=lambda k: abs(a[k][i]))
        a[pivot], a[i] = a[i], a[pivot]
        a[i] = [v / a[i][i] for v in a[i]]
        for j in range(n):
            if j != i:
                a[j] = [y - a[j][i]*x for x, y in zip(a[i], a[j])]
    return [row[-1] for row in a]


def estimate(rows, hour):
    xs = [features(rows, i, hour) for i in range(24, len(rows))]
    predictions, errors = [], []
    for h in range(1, 7):
        ys = [r[0] for r in rows[24+h:]]
        # Đánh giá 24 thời điểm phát dự báo, không dùng nhãn tương lai khi huấn luyện.
        cutoff = len(xs) - 30
        w = ridge(xs[:cutoff-h+1], ys[:cutoff-h+1])
        for j in range(cutoff, cutoff + 24):
            errors.append(abs(ys[j] - sum(x*b for x, b in zip(xs[j], w))))
        w = ridge(xs[:-h], ys)
        predictions.append(round(sum(x*b for x, b in zip(xs[-1], w)), 1))
    return predictions, round(sum(errors)/len(errors), 2)


def forecast(city, online=False):
    now = datetime.now(VN).replace(minute=0, second=0, microsecond=0)
    source = "demo"
    data = None
    if online:
        try:
            data = observations(city, now)
            source = "online"
        except (OSError, HTTPException, KeyError, IndexError, ValueError, TypeError, OverflowError):
            source = "fallback"
    rows, hours, days, wind, feels = data or samples(city, now)
    prediction, mae = estimate(rows, now.hour)
    return dict(city=city, source=source, time=now.isoformat(), now=round(rows[-1][0], 1),
                humidity=round(rows[-1][1]), temps=prediction, mae=mae,
                hours=hours, days=days, wind=wind, feels=feels, index=now.hour)
