
import pandas as pd

df = pd.read_csv("indian_road_accidents.csv")

print("\n========== DATASET QUALITY ==========")

print("Dataset shape:", df.shape)

print("\n========== SEVERITY DISTRIBUTION ==========")
print(df["accident_severity"].value_counts())

print("\n========== SEVERITY BY ROAD TYPE ==========")
print(pd.crosstab(
    df["road_type"],
    df["accident_severity"],
    normalize="index"
).round(3))

print("\n========== SEVERITY BY WEATHER ==========")
print(pd.crosstab(
    df["weather"],
    df["accident_severity"],
    normalize="index"
).round(3))

print("\n========== SEVERITY BY TRAFFIC DENSITY ==========")
print(pd.crosstab(
    df["traffic_density"],
    df["accident_severity"],
    normalize="index"
).round(3))

print("\n========== SEVERITY BY HOUR ==========")
print(pd.crosstab(
    df["hour"],
    df["accident_severity"],
    normalize="index"
).round(3))

print("\n========== NUMERICAL FEATURE CORRELATION ==========")

numeric_columns = [
    "hour",
    "lanes",
    "traffic_signal",
    "temperature",
    "vehicles_involved",
    "casualties",
    "risk_score"
]

print(
    df[numeric_columns + ["accident_severity"]]
    .corr(numeric_only=True)
    .round(3)
)

print("\nDataset analysis completed!")
