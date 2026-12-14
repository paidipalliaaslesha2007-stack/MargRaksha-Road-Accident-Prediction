import pandas as pd

# Load dataset
df = pd.read_csv("indian_road_accidents.csv")

print("========== DATASET INFORMATION ==========")

print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\n========== SEVERITY ==========")
print(df["accident_severity"].value_counts())

print("\n========== CITY ==========")
print(df["city"].unique())

print("\n========== STATE ==========")
print(df["state"].unique())

print("\n========== ROAD TYPE ==========")
print(df["road_type"].unique())

print("\n========== WEATHER ==========")
print(df["weather"].unique())

print("\n========== TRAFFIC DENSITY ==========")
print(df["traffic_density"].unique())

print("\n========== VISIBILITY ==========")
print(df["visibility"].unique())

print("\n========== TRAFFIC SIGNAL ==========")
print(df["traffic_signal"].unique())

print("\n========== LANES ==========")
print(df["lanes"].unique())