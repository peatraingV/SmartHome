"""Huấn luyện Random Forest ngoại tuyến và xuất cây cho ứng dụng PyQt5."""
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error


def simulate(n, seed):
    """Sinh một tình huống phòng cho mỗi hàng. Mức quạt 0 nghĩa là tắt."""
    rng = np.random.default_rng(seed)
    t = rng.uniform(16, 37, n)
    humidity = rng.uniform(35, 90, n)
    ambient = rng.uniform(21, 38, n)
    light = rng.uniform(0, 100, n)
    fan = rng.integers(0, 6, n)
    mode = rng.choice(4, n, p=[.35,.35,.15,.15])
    target = rng.integers(16, 31, n)
    # Quy ước chế độ máy lạnh theo chỉ số của np.choose: tắt, làm lạnh, hút ẩm, ngủ.
    thermostat = np.choose(mode, [ambient, target+.6, np.maximum(25,target+1), target+1.5])
    cooling = np.minimum(ambient,thermostat)
    equilibrium = (cooling + .004*light - .05*fan +
                   .008*(humidity-60) + .07*(ambient-cooling))
    tau = np.choose(mode, [25,12,19,23])
    # Tạo nhãn bằng mô hình nhiệt bậc nhất. tau càng lớn, nhiệt độ đổi càng chậm.
    # Mỗi phòng có thêm sai khác về nhiệt độ cân bằng, tau và nhiễu đo.
    horizon = np.array([5,10,15,20,25,30])
    temp = t[:,None]
    target_temp = equilibrium[:,None] + rng.normal(0,.32,(n,1))
    actual_tau = tau[:,None]*rng.uniform(.86,1.14,(n,1))
    y = target_temp + (temp-target_temp)*np.exp(-horizon/actual_tau)
    y += rng.normal(0,.09,y.shape)
    # X có ba cột. Mỗi hàng của y có sáu nhiệt độ ứng với các mốc 5 đến 30 phút.
    return np.column_stack([t, equilibrium, tau]), y


def compact(tree):
    """Xuất nút chia thành [đặc trưng, ngưỡng, trái, phải], lá chứa sáu dự báo."""
    model = tree.tree_
    def node(i):
        if model.children_left[i] == -1:
            return [round(float(v), 3) for v in model.value[i,:,0]]
        return [int(model.feature[i]), round(float(model.threshold[i]), 5),
                node(model.children_left[i]), node(model.children_right[i])]
    return node(0)


def main():
    x, y = simulate(32000, 2026)
    test_x, test_y = simulate(6000, 2027)
    forest = RandomForestRegressor(n_estimators=18, max_depth=10, min_samples_leaf=6,
                                   n_jobs=-1, random_state=44).fit(x, y)
    # Dùng tập mô phỏng độc lập để đo MAE tại phút 30. Mốc so sánh là
    # giữ nguyên nhiệt độ ban đầu; chỉ số này chỉ mô tả sai số trên phòng mô phỏng.
    prediction = forest.predict(test_x)[:, -1]
    stats = dict(train=len(x), test=len(test_x),
                 mae=round(mean_absolute_error(test_y[:,-1],prediction),3),
                 baseline=round(mean_absolute_error(test_y[:,-1],test_x[:,0]),3))
    print(stats)
    data = dict(stats=stats, trees=[compact(tree) for tree in forest.estimators_])
    path = Path(__file__).resolve().parent / "desktop" / "room-model.json"
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
