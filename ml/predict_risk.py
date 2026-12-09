import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = [
    "files_changed",
    "lines_changed",
    "deps_updated",
    "test_duration_trend",
    "author_recent_commits",
]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def diff_features(base):
    files = lines = deps = 0
    for row in git("diff", "--numstat", f"{base}...HEAD").splitlines():
        added, deleted, path = row.split("\t", 2)
        files += 1
        if added == "-":
            continue
        lines += int(added) + int(deleted)
        if path.endswith("requirements.txt"):
            deps += int(added)
    author = git("log", "-1", "--format=%ae").strip()
    recent = git("log", "--since=30 days ago", f"--author={author}", "--oneline").splitlines()
    trend = float(os.environ.get("TEST_DURATION_TREND", "0"))
    return {
        "files_changed": files,
        "lines_changed": lines,
        "deps_updated": deps,
        "test_duration_trend": trend,
        "author_recent_commits": len(recent),
    }


feats = diff_features(sys.argv[1] if len(sys.argv) > 1 else "origin/main")

model = joblib.load("ml/model.joblib")
X = pd.DataFrame([feats])[FEATURES]
prob = float(model.predict_proba(X)[0][1])

if prob < 0.30:
    level = "LOW"
elif prob < 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"

values = X.iloc[0].to_numpy(dtype=float)
weights = model.coef_[0] if hasattr(model, "coef_") else model.feature_importances_
contrib = weights * values
reasons = sorted(zip(FEATURES, contrib, values), key=lambda r: r[1], reverse=True)[:2]

print(f"Build risk: {level} ({prob:.2f})")
for name, score, value in reasons:
    print(f"  - {name} = {value:g} (impact {score:.2f})")

lines = [
    "<!-- ai-risk-report -->",
    "## AI Build Risk Report",
    "",
    f"**Build risk: {level} ({prob:.2f})**",
    "",
    "| Feature | Value |",
    "|---|---|",
]
lines += [f"| {k} | {v} |" for k, v in feats.items()]
lines += ["", "Top reasons:"]
lines += [f"- {name} = {value:g} (impact {score:.2f})" for name, score, value in reasons]
with open("risk_comment.md", "w") as f:
    f.write("\n".join(lines) + "\n")
with open("risk_level.txt", "w") as f:
    f.write(level + "\n")

out = os.environ.get("GITHUB_OUTPUT")
if out:
    with open(out, "a") as f:
        f.write(f"level={level}\n")
