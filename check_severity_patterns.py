
import pandas as pd

df = pd.read_csv("indian_road_accidents.csv")

print("\n===== SEVERITY vs VEHICLES INVOLVED =====")
print(
    pd.crosstab(
        pd.cut(df["vehicles_involved"], bins=[0, 1, 2, 3, 5, 20]),
        df["accident_severity"],
        normalize="index"
    ).round(3)
)

print("\n===== SEVERITY vs LANES =====")
print(
    pd.crosstab(
        df["lanes"],
        df["accident_severity"],
        normalize="index"
    ).round(3)
)

print("\n===== SEVERITY vs PEAK HOUR =====")
print(
    pd.crosstab(
        df["is_peak_hour"],
        df["accident_severity"],
        normalize="index"
    ).round(3)
)

print("\n===== SEVERITY vs WEEKEND =====")
print(
    pd.crosstab(
        df["is_weekend"],
        df["accident_severity"],
        normalize="index"
    ).round(3)
)

print("\n===== SEVERITY vs CITY =====")
print(
    pd.crosstab(
        df["city"],
        df["accident_severity"],
        normalize="index"
    ).round(3)
)

print("\nPattern analysis completed!")
