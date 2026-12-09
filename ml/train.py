import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

OLD_FEATURES = ["files_changed", "lines_changed", "deps_updated"]
FEATURES = OLD_FEATURES + ["test_duration_trend", "author_recent_commits"]

df = pd.read_csv("ml/build_history.csv")
train_df, test_df = train_test_split(
    df, test_size=0.25, stratify=df["failed"], random_state=42
)


def make_models():
    return {
        "logreg": LogisticRegression(max_iter=5000),
        "forest": RandomForestClassifier(random_state=42),
    }


results = []
trained = {}
for label, feats in [("before", OLD_FEATURES), ("after", FEATURES)]:
    for name, model in make_models().items():
        model.fit(train_df[feats], train_df["failed"])
        pred = model.predict(test_df[feats])
        y_test = test_df["failed"]
        tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
        row = {
            "features": label,
            "model": name,
            "precision": precision_score(y_test, pred),
            "recall": recall_score(y_test, pred),
            "false_alarm_rate": fp / (fp + tn),
            "f1": f1_score(y_test, pred),
        }
        results.append(row)
        print(f"{label:6s} {name:7s} precision={row['precision']:.3f} "
              f"recall={row['recall']:.3f} false_alarm_rate={row['false_alarm_rate']:.3f}")
        if label == "after":
            trained[name] = (model, row)

best_name = max(trained, key=lambda k: trained[k][1]["f1"])
best_model, best_row = trained[best_name]
joblib.dump(best_model, "ml/model.joblib")

full_names = {"logreg": "Logistic regression", "forest": "Random forest"}
lines = [
    "# Model Metrics",
    "",
    "| Features | Model | Precision | Recall | False alarm rate |",
    "|---|---|---|---|---|",
]
for r in results:
    lines.append(f"| {r['features']} | {full_names[r['model']]} | {r['precision']:.3f} | "
                 f"{r['recall']:.3f} | {r['false_alarm_rate']:.3f} |")
choice = (f"I switched the saved model to {full_names[best_name].lower()} with the new features "
          f"because it has the best balance of precision and recall (F1 = {best_row['f1']:.3f}).")
lines += ["", choice]
with open("ml/metrics.md", "w") as f:
    f.write("\n".join(lines) + "\n")
print()
print(choice)
