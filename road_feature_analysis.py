
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Load dataset
df = pd.read_csv("RA2019_A48.csv")

# Remove summary row
df = df[
    df["State/UT"].astype(str).str.strip().str.lower() != "total"
].copy()

# Find required columns automatically
curved_col = next(
    c for c in df.columns
    if "Curved Road" in c and "Number of Accidents" in c
)

steep_col = next(
    c for c in df.columns
    if "Steep Grade" in c and "Number of Accidents" in c
)

# Convert accident counts to numeric
df[curved_col] = pd.to_numeric(df[curved_col], errors="coerce").fillna(0)
df[steep_col] = pd.to_numeric(df[steep_col], errors="coerce").fillna(0)

# Create output folder
output = Path("model_results")
output.mkdir(exist_ok=True)

# Display totals
print("ROAD FEATURE ANALYSIS")
print("---------------------")
print("Number of cities:", len(df))
print("Curved Road Accidents:", int(df[curved_col].sum()))
print("Steep Grade Accidents:", int(df[steep_col].sum()))

# Top 10 curved road cities
curved_top = df.nlargest(10, curved_col)

plt.figure(figsize=(11, 6))
plt.bar(curved_top["State/UT"], curved_top[curved_col])
plt.title("Top 10 Cities - Ghat-Related Curved Road Accidents (2019)")
plt.xlabel("City")
plt.ylabel("Number of Accidents")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(output / "curved_road_accidents.png", dpi=300)
plt.close()

# Top 10 steep grade cities
steep_top = df.nlargest(10, steep_col)

plt.figure(figsize=(11, 6))
plt.bar(steep_top["State/UT"], steep_top[steep_col])
plt.title("Top 10 Cities - Ghat-Related Steep Grade Accidents (2019)")
plt.xlabel("City")
plt.ylabel("Number of Accidents")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(output / "steep_grade_accidents.png", dpi=300)
plt.close()

# Save analysis tables
df[["State/UT", curved_col, steep_col]].to_csv(
    output / "road_feature_analysis.csv", index=False
)

print("\nAnalysis completed successfully!")
print("Charts and CSV saved inside model_results folder.")
