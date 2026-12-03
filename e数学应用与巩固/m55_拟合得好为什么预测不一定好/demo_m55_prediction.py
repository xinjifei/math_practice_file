"""教师演示：同一预测问题中，训练拟合与样本外表现可能不同。

使用一组与学生 found_0 实践不同的模拟观测；学生练习不能直接照抄这份数据或结论。
"""

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error


# 固定随机数，方便重复检查；这不是对现实数据的真实性保证。
rng = np.random.default_rng(55)
days = np.arange(1, 31)
signal = np.linspace(0.0, 1.0, 30)
noise = rng.normal(0.0, 0.12, size=30)
target = 0.25 * signal + noise

# 按时间顺序切分：前 20 个观测用于拟合，后 10 个模拟未来。
split = 20
x_train = signal[:split, None]
x_test = signal[split:, None]
y_train = target[:split]
y_test = target[split:]

# 基线不学习 signal，只预测训练集目标的中位数。
baseline_value = float(np.median(y_train))
baseline_test = np.full(y_test.shape, baseline_value)

# 回归模型只在训练段拟合；测试段只用于最后的检查。
model = LinearRegression()
model.fit(x_train, y_train)
model_train = model.predict(x_train)
model_test = model.predict(x_test)

print(f"train_n={len(y_train)}, test_n={len(y_test)}")
print(f"model_train_mae={mean_absolute_error(y_train, model_train):.3f}")
print(f"model_test_mae={mean_absolute_error(y_test, model_test):.3f}")
print(f"baseline_test_mae={mean_absolute_error(y_test, baseline_test):.3f}")
