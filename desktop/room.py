"""Mô phỏng phòng khách và dự báo nhiệt độ bằng Random Forest."""

import json
import math
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = {"fan": "Quạt điện", "lamp": "Đèn chiếu sáng", "ac": "Máy lạnh", "tv": "Tivi"}
SPEED = [0, 400, 600, 800, 1000, 1200]
LIGHTS = {"Đọc sách": 75, "Làm việc": 100, "Ngủ": 10}
MODES = ["Làm lạnh", "Hút ẩm", "Ngủ"]
# Mỗi bộ gồm nhiệt độ phòng, độ ẩm tương đối và nhiệt độ môi trường.
SCENES = {"Bình thường": (26.4, 62, 29.5), "Phòng nóng": (32, 61, 35),
          "Độ ẩm cao": (26.5, 82, 28), "Trời mát": (23.5, 55, 24)}


def initial_state():
    return dict(power={key: True for key in NAMES}, speed=3, mode=0, target=24,
                brightness=75, lamp_mode="Đọc sách", volume=35, dark=True, motion=True,
                temp=26.4, hum=62, scenario="Bình thường", goal=26, auto=False,
                timers={}, habits=[], events=[], city="hcm", online=True)


def current_plan(s):
    return (s["speed"] if s["power"]["fan"] else 0, s["power"]["ac"], s["mode"], s["target"])


def thermal(s, plan):
    """Ba đặc trưng đầu vào phải cùng thứ tự và đơn vị với train_room.py."""
    speed, ac, mode, target = plan
    ambient = SCENES[s["scenario"]][2]
    light = s["brightness"] if s["power"]["lamp"] else 0
    limit = [target + .6, max(25, target + 1), target + 1.5][mode]
    base = min(ambient, limit) if ac else ambient
    equilibrium = base + .004 * light - .05 * speed + .008 * (s["hum"] - 60) + .07 * (ambient - base)
    tau = [12, 19, 23][mode] if ac else 25
    return round(s["temp"], 1), equilibrium, tau


def simulate(s, seconds):
    """Sau một hằng số thời gian tau, phòng đi được khoảng 63% chênh lệch."""
    _, equilibrium, tau = thermal(s, current_plan(s))
    s["temp"] += (equilibrium - s["temp"]) * (1 - math.exp(-seconds / (60 * tau)))
    ideal = [56, 45, 60][s["mode"]] if s["power"]["ac"] else SCENES[s["scenario"]][1]
    duration = 360 if s["power"]["ac"] and s["mode"] == 1 else 1000
    s["hum"] += (ideal - s["hum"]) * (1 - math.exp(-seconds / duration))


@lru_cache(maxsize=1)
def trees():
    # Tải một lần khi cần dự báo. Mỗi lần tra cứu sau dùng bộ cây trong bộ nhớ.
    path = Path(__file__).with_name("room-model.json")
    with path.open(encoding="utf-8") as model:
        return json.load(model)["trees"]


def predict(s, plan):
    features = thermal(s, plan)
    totals = [0] * 6
    for node in trees():
        # Nút chia gồm đặc trưng, ngưỡng và hai nhánh. Lá có sáu nhiệt độ.
        while len(node) == 4:
            index, threshold, left, right = node
            node = left if features[index] <= threshold else right
        for i, value in enumerate(node):
            totals[i] += value
    return [features[0]] + [round(v / len(trees()), 1) for v in totals]


def context(s):
    clock = time.localtime()
    return [s["temp"], s["hum"], clock.tm_hour + clock.tm_min / 60,
            s["goal"], SCENES[s["scenario"]][2]]


def recommend(s):
    """So sánh khi tắt cả hai thiết bị làm mát với cấu hình được đề xuất."""
    temp, hum, hour, goal, ambient = context(s)
    bare = predict(s, (0, False, 0, goal))
    nearest = 1
    chosen = None
    for conditions, plan in s["habits"]:
        t, rh, h, g, a = conditions
        delta = abs(hour - h)
        distance = (((temp-t)/2)**2 + ((hum-rh)/9)**2 + (min(delta, 24-delta)/3)**2
                    + ((goal-g)/1.5)**2 + ((ambient-a)/3)**2)
        if distance < nearest:
            nearest, chosen = distance, tuple(plan)
    if chosen:
        return chosen, bare, predict(s, chosen), "Ưu tiên lựa chọn đã lưu trong điều kiện tương tự."

    gap = max(temp, bare[-1]) - goal
    hot = gap > 2
    dry = hum >= 70 and not hot and temp > goal - 1.5
    sleep = (hour >= 22 or hour < 6) and temp < goal + 2
    speed = 1 if dry else sum(gap > threshold for threshold in [0, .7, 1.5, 3, 5])
    mode = 1 if dry else (2 if sleep else 0)
    target = goal
    if hot:
        # Đánh giá từng mức cài đặt theo sai số ở phút 30 và mức làm lạnh thêm.
        def cost(setting):
            future = predict(s, (speed, True, mode, setting))[-1]
            return abs(future - goal) + .035 * (goal - setting)
        target = min(range(max(16, goal - 4), goal + 1), key=cost)
        why = f"Chọn mức cài đặt để đưa nhiệt độ gần {goal}°C sau 30 phút."
    elif dry:
        why = "Độ ẩm cao. Ưu tiên hút ẩm và dùng quạt nhẹ."
    elif speed:
        why = "Chênh lệch nhỏ. Dùng quạt để tạo gió."
    else:
        why = "Nhiệt độ phòng và dự báo đều ở mức mục tiêu hoặc thấp hơn."
    plan = (speed, hot or dry, mode, target)
    return plan, bare, predict(s, plan), why
