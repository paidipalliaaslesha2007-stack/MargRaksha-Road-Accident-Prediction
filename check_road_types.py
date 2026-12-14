import pandas as pd

df = pd.read_csv("indian_road_accidents.csv")

print("===== ROAD TYPE ANALYSIS =====")

print("\nRoad types:")
print(df["road_type"].value_counts())

print("\nRoad types - Severity:")
print(pd.crosstab(
    df["road_type"],
    df["accident_severity"]
))

print("\nUnique road types:")
print(df["road_type"].unique())