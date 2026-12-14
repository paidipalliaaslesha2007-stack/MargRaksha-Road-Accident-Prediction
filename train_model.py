
import os
import json
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    ConfusionMatrixDisplay
)

# ==========================================
# 1. FILE PATHS
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(BASE_DIR, "indian_road_accidents.csv")
MODEL_PATH = os.path.join(BASE_DIR, "road_accident_model.pkl")

OUTPUT_DIR = os.path.join(BASE_DIR, "model_results")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==========================================
# 2. LOAD DATASET
# ==========================================

df = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully!")
print("Original dataset shape:", df.shape)

# ==========================================
# 3. FEATURE SELECTION
# ==========================================

categorical_features = [
    "city",
    "state",
    "road_type",
    "weather",
    "traffic_density",
    "visibility",
    "day_of_week"
]

numerical_features = [
    "hour",
    "is_weekend",
    "lanes",
    "traffic_signal",
    "temperature",
    "vehicles_involved",
    "is_peak_hour"
]

features = categorical_features + numerical_features
target = "accident_severity"

required_columns = features + [target]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing dataset columns: {missing_columns}"
    )

# ==========================================
# 4. DATA CLEANING
# ==========================================

df = df.drop_duplicates().copy()

for col in categorical_features:
    df[col] = df[col].astype("string").str.strip()

for col in numerical_features:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df[target] = (
    df[target]
    .astype("string")
    .str.strip()
    .str.lower()
)

df = df.dropna(subset=required_columns).copy()

if df.empty:
    raise ValueError("No valid records available after cleaning.")

X = df[features].copy()
y = df[target].copy()

print("\nCleaned dataset shape:", df.shape)

print("\nSeverity distribution:")
print(y.value_counts())

# ==========================================
# 5. TRAIN-TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

# ==========================================
# 6. PREPROCESSING
# ==========================================

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numerical",
            "passthrough",
            numerical_features
        )
    ]
)

# ==========================================
# 7. RANDOM FOREST PIPELINE
# IMPORTANT: Step name is "model"
# This matches app.py
# ==========================================

pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "model",
            RandomForestClassifier(
                random_state=42,
                class_weight="balanced",
                n_jobs=-1
            )
        )
    ]
)

# ==========================================
# 8. HYPERPARAMETER TUNING
# ==========================================

param_distributions = {
    "model__n_estimators": [100, 200, 300],
    "model__max_depth": [None, 10, 20, 30],
    "model__min_samples_split": [2, 5, 10],
    "model__min_samples_leaf": [1, 2, 4],
    "model__max_features": ["sqrt", 0.8]
}

search = RandomizedSearchCV(
    estimator=pipeline,
    param_distributions=param_distributions,
    n_iter=10,
    scoring="f1_macro",
    cv=3,
    random_state=42,
    n_jobs=-1,
    verbose=1,
    refit=True
)

# ==========================================
# 9. TRAIN MODEL
# ==========================================

print("\n================================")
print("RANDOM FOREST TRAINING STARTED")
print("================================")

search.fit(X_train, y_train)

best_model = search.best_estimator_

print("\nTraining completed!")

print("\nBest parameters:")
print(search.best_params_)

# ==========================================
# 10. MODEL EVALUATION
# ==========================================

predictions = best_model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

macro_f1 = f1_score(
    y_test,
    predictions,
    average="macro",
    zero_division=0
)

report = classification_report(
    y_test,
    predictions,
    zero_division=0
)

print("\n================================")
print("MODEL EVALUATION")
print("================================")

print(f"Test Accuracy: {accuracy * 100:.2f}%")
print(f"Test Macro F1-score: {macro_f1:.4f}")

print("\nClassification Report:")
print(report)

print("\nBest Cross-validation Macro F1:")
print(round(search.best_score_, 4))

# ==========================================
# 11. SAVE CLASSIFICATION REPORT
# ==========================================

report_path = os.path.join(
    OUTPUT_DIR,
    "classification_report.txt"
)

with open(report_path, "w", encoding="utf-8") as file:
    file.write("ROADSAFE AI - MODEL EVALUATION\n\n")
    file.write(f"Accuracy: {accuracy * 100:.2f}%\n")
    file.write(f"Macro F1: {macro_f1:.4f}\n")
    file.write(f"CV Macro F1: {search.best_score_:.4f}\n\n")
    file.write(report)

# ==========================================
# 12. CONFUSION MATRIX
# ==========================================

labels = list(best_model.named_steps["model"].classes_)

cm = confusion_matrix(
    y_test,
    predictions,
    labels=labels
)

print("\nConfusion Matrix:")
print(cm)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=labels
)

fig, ax = plt.subplots(figsize=(8, 6))

display.plot(
    ax=ax,
    cmap="Blues",
    values_format="d"
)

plt.title("RoadSafe AI - Confusion Matrix")
plt.tight_layout()

cm_path = os.path.join(
    OUTPUT_DIR,
    "confusion_matrix.png"
)

plt.savefig(cm_path, dpi=300)
plt.close()

# ==========================================
# 13. FEATURE IMPORTANCE
# ==========================================

feature_names = (
    best_model
    .named_steps["preprocessor"]
    .get_feature_names_out()
)

importance = (
    best_model
    .named_steps["model"]
    .feature_importances_
)

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance
})

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

importance_path = os.path.join(
    OUTPUT_DIR,
    "feature_importance_results.csv"
)

importance_df.to_csv(
    importance_path,
    index=False
)

# ==========================================
# 14. FEATURE IMPORTANCE GRAPH
# ==========================================

top_features = importance_df.head(15).sort_values(
    by="Importance",
    ascending=True
)

plt.figure(figsize=(11, 7))

plt.barh(
    top_features["Feature"],
    top_features["Importance"]
)

plt.xlabel("Feature Importance")
plt.ylabel("Features")

plt.title(
    "Top 15 Factors Related to Accident Severity"
)

plt.tight_layout()

importance_graph_path = os.path.join(
    OUTPUT_DIR,
    "feature_importance.png"
)

plt.savefig(
    importance_graph_path,
    dpi=300
)

plt.close()

# ==========================================
# 15. SAVE METRICS
# ==========================================

metrics = {
    "accuracy_percent": round(accuracy * 100, 2),
    "macro_f1": round(float(macro_f1), 4),
    "cross_validation_macro_f1": round(
        float(search.best_score_), 4
    ),
    "training_records": len(X_train),
    "testing_records": len(X_test),
    "best_parameters": search.best_params_,
    "severity_classes": labels
}

metrics_path = os.path.join(
    OUTPUT_DIR,
    "model_metrics.json"
)

with open(metrics_path, "w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=4)

# ==========================================
# 16. SAVE COMPLETE MODEL
# ==========================================

joblib.dump(best_model, MODEL_PATH)

print("\n================================")
print("ROADSAFE AI TRAINING COMPLETED")
print("================================")

print("Model saved:", MODEL_PATH)
print("Results folder:", OUTPUT_DIR)
print("Classification report:", report_path)
print("Confusion matrix:", cm_path)
print("Feature importance CSV:", importance_path)
print("Feature importance graph:", importance_graph_path)
print("Metrics:", metrics_path)