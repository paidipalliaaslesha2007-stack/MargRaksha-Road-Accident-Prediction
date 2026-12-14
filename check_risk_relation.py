
import pandas as pd

df = pd.read_csv("indian_road_accidents.csv")

df["risk_band"] = pd.cut(
    df["risk_score"],
    bins=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
    labels=["Very Low", "Low", "Medium", "High", "Very High"],
    include_lowest=True
)

print("\n===== SEVERITY DISTRIBUTION WITHIN RISK BANDS =====")
print(
    pd.crosstab(
        df["risk_band"],
        df["accident_severity"],
        normalize="index"
    ).round(3)
)

print("\n===== EXACT RISK SCORE VALUES BY SEVERITY =====")
print(
    df.groupby("accident_severity")["risk_score"]
    .value_counts(normalize=True)
    .groupby(level=0)
    .head(10)
    .round(3)
)

print("\n===== RISK SCORE RELATION CHECK COMPLETED =====")
