import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.datasets import load_iris
from sklearn.ensemble import AdaBoostClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

# python LLM\task4\main.py

iris = load_iris()
names = list(iris.target_names)
x_train, x_test, y_train, y_test = train_test_split(
    iris.data, iris.target, test_size=0.3, random_state=42, stratify=iris.target
)
print(pd.DataFrame(iris.data, columns=iris.feature_names).head().to_string(index=False))
print(f"train {len(y_train)}, test {len(y_test)}, classes: {', '.join(names)}")

stump = dict(max_depth=1, min_samples_leaf=5)
models = {
    "deviance": GradientBoostingClassifier(
        learning_rate=0.25, n_estimators=60, random_state=42, **stump
    ),
    "exponential": AdaBoostClassifier(
        estimator=DecisionTreeClassifier(random_state=42, **stump),
        n_estimators=60, learning_rate=0.25, random_state=42,
    ),
}

results = {}
for loss, model in models.items():
    model.fit(x_train, y_train)
    results[loss] = {
        "model": model,
        "yp_tr": model.predict(x_train),
        "yp_te": model.predict(x_test),
        "tr": [accuracy_score(y_train, pred) for pred in model.staged_predict(x_train)],
        "te": [accuracy_score(y_test, pred) for pred in model.staged_predict(x_test)],
        "imp": model.feature_importances_,
    }

rows = []
for loss, m in results.items():
    print(f"\n=== {loss} ===")
    for split, yt, yp in (("train", y_train, m["yp_tr"]), ("test", y_test, m["yp_te"])):
        print(split, "\n", classification_report(yt, yp, target_names=names, digits=4, zero_division=0), sep="")
        print(confusion_matrix(yt, yp, labels=range(3)))
        prf = precision_recall_fscore_support(yt, yp, average="macro", zero_division=0)
        rows.append({"loss": loss, "split": split, "accuracy": accuracy_score(yt, yp),
                     "precision": prf[0], "recall": prf[1], "f1-score": prf[2]})
metrics = pd.DataFrame(rows)
print(metrics.to_string(index=False, float_format=lambda v: f"{v:.4f}"))

print("\n4 числа: чашелистик д/ш, лепесток д/ш  |  номер 0..149  |  Enter — дальше")
while True:
    line = input("> ").strip()
    if not line:
        break
    try:
        nums = [float(t.replace(",", ".")) for t in line.split()]
    except ValueError:
        print("пример: 5.1 3.5 1.4 0.2")
        continue
    if len(nums) == 1 and nums[0].is_integer() and 0 <= int(nums[0]) < 150:
        i = int(nums[0])
        row = iris.data[i]
        print(f"#{i} настоящий вид: {names[iris.target[i]]}")
    elif len(nums) == 4:
        row = np.array(nums)
    else:
        print("нужно 4 признака или номер 0..149")
        continue
    print(dict(zip(iris.feature_names, [round(float(v), 2) for v in row])))
    for loss, m in results.items():
        pred = int(m["model"].predict(row.reshape(1, -1))[0])
        print(f"{loss}: {names[pred]}")

out = Path(__file__).resolve().parent
fig, ax = plt.subplots(2, 2, figsize=(12, 8))
metrics[metrics["split"] == "test"].set_index("loss")[["accuracy", "precision", "recall", "f1-score"]].T.plot.bar(ax=ax[0, 0])
ax[0, 0].set_title("test metrics")
ax[0, 0].set_ylim(0, 1.15)
cms = np.hstack([confusion_matrix(y_test, results[loss]["yp_te"], labels=range(3)) for loss in results])
ax[0, 1].imshow(cms, cmap="Blues")
ax[0, 1].set_title("confusion test: deviance | exponential")
ax[0, 1].set_xticks(range(6), names + names, rotation=20, ha="right")
ax[0, 1].set_yticks(range(3), names)
for i in range(3):
    for j in range(6):
        ax[0, 1].text(j, i, str(int(cms[i, j])), ha="center", va="center")
for loss, m in results.items():
    ax[1, 0].plot(m["tr"], label=f"{loss} train")
    ax[1, 0].plot(m["te"], label=f"{loss} test")
ax[1, 0].set_title("learning curves")
ax[1, 0].legend(fontsize=8)
pd.DataFrame({loss: m["imp"] for loss, m in results.items()}, index=iris.feature_names).plot.barh(ax=ax[1, 1])
ax[1, 1].set_title("feature importance")
plt.tight_layout()
plt.savefig(out / "charts.png", dpi=150)
print(f"Chart saved: {out / 'charts.png'}")
plt.show()
