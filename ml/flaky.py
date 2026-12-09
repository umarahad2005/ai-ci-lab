import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])
df["fail"] = (df["result"] == "fail").astype(int)


def count_flips(s):
    return int((s.diff().fillna(0) != 0).sum())


flips = df.groupby("test")["fail"].apply(count_flips)
runs = df.groupby("test")["fail"].count()
rate = (flips / (runs - 1)).sort_values(ascending=False)

print("Flip rate per test:")
print(rate.round(3).to_string())

quarantine = rate[rate >= 0.20].index.tolist()
with open("quarantine.txt", "w") as f:
    f.write("\n".join(quarantine) + ("\n" if quarantine else ""))
print("Quarantined:", quarantine)
