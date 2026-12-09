import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600
df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
    "test_duration_trend": rng.normal(0, 1, n).round(3),
    "author_recent_commits": rng.integers(0, 25, n),
})

score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    + 0.8 * df["test_duration_trend"]
    - 0.06 * df["author_recent_commits"]
    - 2.5
    + rng.normal(0, 0.5, n)
)
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv("ml/build_history.csv", index=False)
print("Builds:", n, "Failure rate:", round(df["failed"].mean(), 3))

fail_chance = {
    "test_parse_orders": 0.0,
    "test_order_total": 0.0,
    "test_bad_line_raises": 0.0,
    "test_checkout_api": 0.35,
    "test_payment_timeout": 0.45,
}
rows = []
for test, p in fail_chance.items():
    for run in range(1, 21):
        rows.append({"test": test, "run": run, "result": "fail" if rng.random() < p else "pass"})
pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)
print("Test runs written:", len(rows))
