
import pandas as pd

data = pd.read_csv("data/sample_data.csv")

factors = [
    "transparency",
    "information_quality",
    "recommendation_fit",
    "interaction_quality",
    "human_likeness",
    "privacy",
    "reliability"
]

required_columns = factors + ["trust", "intention_to_use"]

missing_columns = [
    col for col in required_columns if col not in data.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

data[required_columns] = data[required_columns].apply(
    pd.to_numeric, errors="coerce"
)

# Descriptive statistics
stats = data[factors].agg(
    ["mean", "std", "min", "max"]
).T

stats = stats.rename(columns={
    "mean": "Mean",
    "std": "Std_Deviation",
    "min": "Minimum",
    "max": "Maximum"
})

stats["Rank"] = stats["Mean"].rank(
    ascending=False,
    method="min"
).astype("Int64")

stats = stats.sort_values("Mean", ascending=False)

print("\nTrustLens - Descriptive Statistical Analysis")
print("--------------------------------------------")
print(stats.round(2))

print("\nCustomer Trust:", round(data["trust"].mean(), 2))
print("Intention to Use:", round(data["intention_to_use"].mean(), 2))
print("Number of Responses:", len(data))

stats.to_csv(
    "data/descriptive_report.csv",
    encoding="utf-8-sig"
)

print("\nReport saved: data/descriptive_report.csv")
