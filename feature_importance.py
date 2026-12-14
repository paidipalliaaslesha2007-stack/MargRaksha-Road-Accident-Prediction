import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline


# ==========================================
# 1. LOAD DATASET
# ==========================================

df = pd.read_csv("indian_road_accidents.csv")

print("Dataset loaded successfully!")


# ==========================================
# 2. REMOVE UNUSED COLUMNS
# ==========================================

df = df.drop(columns=[
    "accident_id",
    "latitude",
    "longitude",
    "date",
    "time",
    "cause",
    "festival",
    "casualties",
    "risk_score"
])


# ==========================================
# 3. FEATURES AND TARGET
# ==========================================

X = df.drop("accident_severity", axis=1)

y = df["accident_severity"]


# ==========================================
# 4. CATEGORICAL COLUMNS
# ==========================================

categorical_columns = [
    "city",
    "state",
    "road_type",
    "weather",
    "traffic_density",
    "visibility",
    "day_of_week"
]


# ==========================================
# 5. NUMERICAL COLUMNS
# ==========================================

numerical_columns = [
    "hour",
    "is_weekend",
    "lanes",
    "traffic_signal",
    "temperature",
    "vehicles_involved",
    "is_peak_hour"
]


# ==========================================
# 6. PREPROCESSING
# ==========================================

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_columns
        ),
        (
            "numerical",
            "passthrough",
            numerical_columns
        )
    ]
)


# ==========================================
# 7. RANDOM FOREST
# ==========================================

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced"
)


# ==========================================
# 8. PIPELINE
# ==========================================

pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ]
)


# ==========================================
# 9. TRAIN-TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# ==========================================
# 10. TRAIN MODEL
# ==========================================

print("Training Random Forest...")

pipeline.fit(X_train, y_train)

print("Training completed!")


# ==========================================
# 11. GET FEATURE NAMES
# ==========================================

feature_names = pipeline.named_steps[
    "preprocessor"
].get_feature_names_out()


# ==========================================
# 12. GET FEATURE IMPORTANCE
# ==========================================

importance = pipeline.named_steps[
    "model"
].feature_importances_


# ==========================================
# 13. CREATE DATAFRAME
# ==========================================

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance
})


# ==========================================
# 14. SORT FEATURES
# ==========================================

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)


# ==========================================
# 15. DISPLAY TOP 15 FEATURES
# ==========================================

print("\n================================")
print("TOP 15 IMPORTANT FEATURES")
print("================================")

print(
    importance_df.head(15).to_string(index=False)
)


# ==========================================
# 16. PLOT FEATURE IMPORTANCE
# ==========================================

top_features = importance_df.head(15)

plt.figure(figsize=(10, 6))

plt.barh(
    top_features["Feature"],
    top_features["Importance"]
)

plt.xlabel("Importance")
plt.ylabel("Feature")

plt.title(
    "Top 15 Factors Contributing to Accident Severity"
)

plt.gca().invert_yaxis()

plt.tight_layout()

plt.show()


# ==========================================
# 17. SAVE RESULTS
# ==========================================

importance_df.to_csv(
    "feature_importance_results.csv",
    index=False
)

print("\nFeature importance results saved!")
print("File: feature_importance_results.csv")