
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================
# 1. LOAD DATASET
# =====================================

df = pd.read_csv("indian_road_accidents.csv")

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)

# =====================================
# 2. CLEAN DATA
# =====================================

df["hour"] = pd.to_numeric(df["hour"], errors="coerce")

df = df.dropna(
    subset=["hour", "accident_severity", "accident_id"]
)

df["hour"] = df["hour"].astype(int)

# Keep only valid hours
df = df[df["hour"].between(0, 23)]

# =====================================
# 3. CREATE OUTPUT FOLDER
# =====================================

output_dir = Path("model_results")
output_dir.mkdir(exist_ok=True)

# =====================================
# 4. TIME PERIOD CLASSIFICATION
# =====================================

def get_time_period(hour):

    if 5 <= hour < 12:
        return "Morning"

    elif 12 <= hour < 17:
        return "Afternoon"

    elif 17 <= hour < 21:
        return "Evening"

    else:
        return "Night"


df["time_period"] = df["hour"].apply(get_time_period)

# =====================================
# 5. TIME PERIOD ACCIDENT ANALYSIS
# =====================================

period_hours = {
    "Morning": 7,
    "Afternoon": 5,
    "Evening": 4,
    "Night": 8
}

period_order = [
    "Morning",
    "Afternoon",
    "Evening",
    "Night"
]

period_analysis = df.groupby("time_period").agg(
    total_accidents=("accident_id", "count")
).reindex(period_order)

period_analysis["hours"] = period_hours

period_analysis["average_accidents_per_hour"] = (
    period_analysis["total_accidents"] /
    period_analysis["hours"]
).round(2)

print("\n===== TIME PERIOD ANALYSIS =====")
print(period_analysis)

# Save time period analysis
period_analysis.to_csv(
    output_dir / "time_period_analysis.csv"
)

# =====================================
# 6. SEVERITY-WISE TIME ANALYSIS
# =====================================

severity_period = pd.crosstab(
    df["time_period"],
    df["accident_severity"],
    normalize="index"
).reindex(period_order).fillna(0) * 100

severity_period = severity_period.round(2)

print("\n===== TIME PERIOD - ACCIDENT SEVERITY =====")
print(severity_period)

severity_period.to_csv(
    output_dir / "severity_by_time_period.csv"
)

# =====================================
# 7. HOURLY ACCIDENT ANALYSIS
# =====================================

hourly_count = (
    df.groupby("hour")
    .size()
    .reindex(range(24), fill_value=0)
)

severity_table = pd.crosstab(
    df["hour"],
    df["accident_severity"],
    normalize="index"
).reindex(range(24)).fillna(0) * 100

result = pd.DataFrame({
    "accident_count": hourly_count
}).join(severity_table).fillna(0)

result.to_csv(
    output_dir / "hourly_analysis.csv"
)

print("\n===== HOURLY ACCIDENT ANALYSIS =====")
print(result.round(2))

# =====================================
# 8. 12-HOUR AM/PM GRAPH
# =====================================

hour_labels = [
    "12 AM", "1 AM", "2 AM", "3 AM",
    "4 AM", "5 AM", "6 AM", "7 AM",
    "8 AM", "9 AM", "10 AM", "11 AM",
    "12 PM", "1 PM", "2 PM", "3 PM",
    "4 PM", "5 PM", "6 PM", "7 PM",
    "8 PM", "9 PM", "10 PM", "11 PM"
]

plt.figure(figsize=(14, 5))

plt.bar(
    hour_labels,
    hourly_count.values
)

plt.title("Road Accidents by Time (12-Hour Format)")
plt.xlabel("Time")
plt.ylabel("Number of Accidents")
plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig(
    output_dir / "hourly_accidents.png",
    dpi=300
)

plt.show()

# =====================================
# 9. SEVERITY BY TIME PERIOD GRAPH
# =====================================

severity_period.plot(
    kind="bar",
    figsize=(10, 6),
    width=0.8
)

plt.title("Accident Severity by Time Period")
plt.xlabel("Time Period")
plt.ylabel("Accident Percentage")
plt.xticks(rotation=0)
plt.legend(title="Severity")

plt.tight_layout()

plt.savefig(
    output_dir / "severity_by_time_period.png",
    dpi=300
)

plt.show()

# =====================================
# 10. FINAL SUMMARY
# =====================================

print("\n===== ANALYSIS COMPLETED =====")

print("Total accidents analysed:", len(df))

print("\nOutput files saved inside model_results:")
print("1. hourly_analysis.csv")
print("2. time_period_analysis.csv")
print("3. severity_by_time_period.csv")
print("4. hourly_accidents.png")
print("5. severity_by_time_period.png")

print("\nHourly accident analysis completed successfully!")
