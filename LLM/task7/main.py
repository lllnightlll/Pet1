import os
import urllib.request
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# python LLM\task7\main.py
# King County: площадь, район (zipcode), комнаты, год постройки.
# Boston Housing убран из sklearn, у Kaggle House Prices нужна авторизация.

url = "https://raw.githubusercontent.com/Shreyas3108/house-price-prediction/master/kc_house_data.csv"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
page = urllib.request.urlopen(req)
df = pd.read_csv(page)
page.close()

df = df[(df["price"] > 0) & (df["sqft_living"] > 0) & (df["bedrooms"].between(1, 12))]
df["zipcode"] = df["zipcode"].astype(str)
num_cols = [
    "sqft_living", "bedrooms", "bathrooms", "sqft_lot", "floors",
    "waterfront", "view", "condition", "grade", "yr_built", "lat", "long",
]
cat_cols = ["zipcode"]
x = df[num_cols + cat_cols]
y = df["price"]
print(df[["price", "sqft_living", "zipcode", "bedrooms", "yr_built"]].head().to_string(index=False))
print("строк:", len(df), ", районов:", df["zipcode"].nunique())

x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.3, random_state=42)
print("train", len(y_train), "test", len(y_test))


def pipe(model):
    pre = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
    ])
    return Pipeline([("pre", pre), ("model", model)])


models = {
    "лес": RandomForestRegressor(
        n_estimators=80, max_depth=14, min_samples_leaf=4, random_state=42, n_jobs=-1
    ),
    "бустинг": GradientBoostingRegressor(
        n_estimators=120, learning_rate=0.08, max_depth=3, subsample=0.8, random_state=42
    ),
    "гребневая": Ridge(alpha=1.0),
}

cv = KFold(n_splits=5, shuffle=True, random_state=42)
cv_rmse = {}
for name, model in models.items():
    scores = -cross_val_score(
        pipe(model), x_train, y_train, cv=cv, scoring="neg_root_mean_squared_error"
    )
    cv_rmse[name] = float(scores.mean())
    print(name, "CV RMSE", round(cv_rmse[name]))

inv = {name: 1.0 / err for name, err in cv_rmse.items()}
total = sum(inv.values())
weights = {name: inv[name] / total for name in models}
print("веса (обратно пропорциональны CV RMSE):")
for name in models:
    print(" ", name, format(weights[name], ".3f"), ", CV RMSE", round(cv_rmse[name]))

preds = {}
for name, model in models.items():
    est = pipe(model)
    est.fit(x_train, y_train)
    preds[name] = est.predict(x_test)

stack = np.column_stack([preds[name] for name in models])
w = np.array([weights[name] for name in models])
preds["простое"] = stack.mean(axis=1)
preds["взвешенное"] = stack @ w

order = ["лес", "бустинг", "гребневая", "простое", "взвешенное"]
rows = []
for name in order:
    pred = preds[name]
    rows.append({
        "модель": name,
        "MAE": mean_absolute_error(y_test, pred),
        "RMSE": mean_squared_error(y_test, pred) ** 0.5,
        "R2": r2_score(y_test, pred),
    })
metrics = pd.DataFrame(rows).set_index("модель")
print(metrics.to_string(formatters={
    "MAE": lambda v: f"{v:,.0f}",
    "RMSE": lambda v: f"{v:,.0f}",
    "R2": lambda v: f"{v:.4f}",
}))

base = list(models)
ranked = sorted(base, key=lambda name: weights[name], reverse=True)
best = min(base, key=lambda name: metrics.loc[name, "RMSE"])
gain_simple = metrics.loc["простое", "RMSE"] - metrics.loc["взвешенное", "RMSE"]
gain_best = metrics.loc[best, "RMSE"] - metrics.loc["взвешенное", "RMSE"]
useful = [name for name in ranked if weights[name] >= weights[ranked[0]] - 0.03]
print("Вклад:", ", ".join(name + " " + format(100 * weights[name], ".1f") + "%" for name in ranked))
print("Наиболее полезные модели — " + " и ".join(useful) + ": у них ниже ошибка на кросс-валидации, поэтому вес больше.")
print("Меньший вклад у «" + ranked[-1] + "»: CV RMSE " + str(round(cv_rmse[ranked[-1]])) + ".")
if gain_simple > 0:
    print("Взвешенное усреднение даёт прирост к простому среднему: test RMSE ниже на " + str(round(gain_simple)) + ".")
    print("Простое среднее сильнее тянет вниз слабую модель, взвешенное уменьшает её долю.")
else:
    print("Взвешенное усреднение прироста к простому среднему не даёт: test RMSE выше на " + str(round(-gain_simple)) + ".")
if abs(gain_best) < 0.005 * metrics.loc[best, "RMSE"]:
    print("С лучшей отдельной моделью («" + best + "») взвешенный ансамбль практически совпал: разница RMSE " + str(round(abs(gain_best))) + ".")
elif gain_best > 0:
    print("Взвешенный ансамбль точнее лучшей отдельной модели («" + best + "») на " + str(round(gain_best)) + " по RMSE.")
else:
    print("Лучшая отдельная модель — «" + best + "»: она точнее взвешенного ансамбля на " + str(round(-gain_best)) + " по RMSE.")

fig, ax = plt.subplots(2, 2, figsize=(12, 8))
ax[0, 0].bar(order, metrics.loc[order, "RMSE"])
ax[0, 0].set_title("test RMSE")
ax[0, 0].tick_params(axis="x", rotation=15)
ax[0, 1].bar(base, [weights[name] for name in base])
ax[0, 1].set_ylim(0, 1)
ax[0, 1].set_title("веса ансамбля")
fact = y_test.to_numpy()
pred_w = preds["взвешенное"]
ax[1, 0].scatter(fact, pred_w, s=8, alpha=0.35)
lims = [min(fact.min(), pred_w.min()), max(fact.max(), pred_w.max())]
ax[1, 0].plot(lims, lims, color="gray", lw=0.8)
ax[1, 0].set_title("взвешенное: факт vs прогноз")
ax[1, 0].set_xlabel("факт")
ax[1, 0].set_ylabel("прогноз")
ax[1, 1].scatter(pred_w, fact - pred_w, s=8, alpha=0.35)
ax[1, 1].axhline(0, color="gray", lw=0.8)
ax[1, 1].set_title("остатки взвешенного")
ax[1, 1].set_xlabel("прогноз")
plt.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts.png")
plt.savefig(out, dpi=150)
print("Chart saved:", out)
plt.show()
