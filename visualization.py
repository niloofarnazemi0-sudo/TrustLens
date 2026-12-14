import pandas as pd
import matplotlib.pyplot as plt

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

averages = data[factors].mean().sort_values()

plt.figure(figsize=(11, 7))

averages.plot(
    kind="barh",
    color="steelblue",
    edgecolor="black"
)

for index, value in enumerate(averages):
    plt.text(
        value + 0.05,
        index,
        f"{value:.2f}",
        va="center",
        fontsize=10
    )

plt.title("TrustLens - Trust Factors Analysis")
plt.xlabel("Average Score")
plt.ylabel("Trust Factors")

plt.xlim(0, 5)
plt.grid(axis="x", linestyle="--", alpha=0.4)

plt.tight_layout()

plt.savefig(
    "data/trust_factors_chart.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()