
import pandas as pd

df = pd.read_csv("indian_road_accidents.csv")

print("Total rows:", len(df))
print("Exact duplicate rows:", df.duplicated().sum())

print("\n===== ACCIDENT ID CHECK =====")
print("Unique accident IDs:", df["accident_id"].nunique())

print("\n===== DATE AND TIME CHECK =====")
print("Unique dates:", df["date"].nunique())
print("Unique hours:", sorted(df["hour"].dropna().unique()))

print("\n===== TARGET LABEL CHECK =====")
print(df["accident_severity"].value_counts(normalize=True).round(4))

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\nDuplicate analysis completed!")
