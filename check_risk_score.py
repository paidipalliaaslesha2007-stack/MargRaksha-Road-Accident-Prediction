
import pandas as pd

df = pd.read_csv("indian_road_accidents.csv")

print("\n===== RISK SCORE SUMMARY =====")
print(df["risk_score"].describe().round(3))

print("\n===== RISK SCORE BY SEVERITY =====")
print(
    df.groupby("accident_severity")["risk_score"]
    .agg(["count", "mean", "median", "min", "max"])
    .round(3)
)

print("\n===== RISK SCORE CORRELATION =====")
print(
    df[["risk_score", "hour", "vehicles_involved",
        "casualties", "lanes"]]
    .corr()
    .round(3)
)

print("\n===== SAMPLE RECORDS =====")
print(
    df[["road_type", "hour", "weather", "traffic_density",
        "vehicles_involved", "casualties",
        "accident_severity", "risk_score"]].head(10)
)

print("\nRisk score analysis completed!")
