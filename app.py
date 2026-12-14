from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import joblib
import pandas as pd
from datetime import datetime

app = Flask(__name__)
@app.route("/api/accident-hotspots")
def accident_hotspots():
    import pandas as pd

    df = pd.read_csv("indian_road_accidents.csv")

    df = df.dropna(
        subset=[
            "city",
            "latitude",
            "longitude",
            "accident_severity"
        ]
    )

    # Normalize severity names
    df["accident_severity"] = (
        df["accident_severity"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Get average coordinates for each city
    city_locations = (
        df.groupby("city")
        .agg(
            latitude=("latitude", "mean"),
            longitude=("longitude", "mean")
        )
        .reset_index()
    )

    # Count each severity separately
    severity_counts = (
        df.groupby(["city", "accident_severity"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )

    # Ensure all severity columns exist
    for severity in ["minor", "major", "fatal"]:
        if severity not in severity_counts.columns:
            severity_counts[severity] = 0

    # Combine coordinates and severity counts
    result = city_locations.merge(
        severity_counts,
        on="city",
        how="left"
    )

    result = result.rename(columns={
        "minor": "minor_count",
        "major": "major_count",
        "fatal": "fatal_count"
    })

    result["accident_count"] = (
        result["minor_count"]
        + result["major_count"]
        + result["fatal_count"]
    )

    return jsonify(
        result.fillna(0).to_dict(orient="records")
    )
@app.route("/api/accident-trends")
def accident_trends():
    import pandas as pd

    df = pd.read_csv("indian_road_accidents.csv")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "accident_severity"])

    df["month"] = df["date"].dt.strftime("%Y-%m")

    trends = (
        df.groupby(["month", "accident_severity"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )

    for severity in ["minor", "major", "fatal"]:
        if severity not in trends.columns:
            trends[severity] = 0

    trends["total_accidents"] = (
        trends["minor"] +
        trends["major"] +
        trends["fatal"]
    )

    return jsonify(
        trends.sort_values("month").to_dict(orient="records")
    )
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
MODEL_PATH = os.path.join(BASE_DIR, "road_accident_model.pkl")

# ==========================================
# 1. LOAD TRAINED MODEL
# ==========================================

try:
    model = joblib.load(MODEL_PATH)
    print("Random Forest model loaded successfully!")

except Exception as error:
    model = None
    print("Model loading failed:", error)


# ==========================================
# 2. GET TRAINING CATEGORIES
# ==========================================

def get_categories():

    categories = {}

    if model is None:
        return categories

    try:
        preprocessor = model.named_steps["preprocessor"]

        encoder = (
            preprocessor
            .named_transformers_["categorical"]
        )

        categorical_columns = [
            "city",
            "state",
            "road_type",
            "weather",
            "traffic_density",
            "visibility",
            "day_of_week"
        ]

        for column, values in zip(
            categorical_columns,
            encoder.categories_
        ):
            categories[column] = list(values)

    except Exception as error:
        print("Category loading error:", error)

    return categories


TRAINING_CATEGORIES = get_categories()


# ==========================================
# 3. MATCH INPUT WITH TRAINING CATEGORY
# ==========================================
def is_supported_category(column, value):
    available = TRAINING_CATEGORIES.get(column, [])
    return any(
        str(item).strip().lower() == str(value).strip().lower()
        for item in available
    )
def match_category(column, value, default=None):

    available = TRAINING_CATEGORIES.get(column, [])

    if not available:
        return value

    value = str(value).strip()

    # Exact match
    for item in available:
        if str(item).lower() == value.lower():
            return item

    # Common aliases
    aliases = {
        "urban road": "urban",
        "rural road": "rural",
        "highway road": "highway"
    }

    normalized = aliases.get(value.lower(), value)

    for item in available:
        if str(item).lower() == normalized.lower():
            return item

    # Use default only if it exists in training categories
    if default is not None:
        for item in available:
            if str(item).lower() == str(default).lower():
                return item

    raise ValueError(
        f"Unsupported {column}: {value}. "
        f"Supported values: {available}"
    )

   


# ==========================================
# 4. SAFE NUMBER CONVERSION
# ==========================================

def safe_int(value, default, minimum, maximum):

    try:
        number = int(float(value))
        return max(minimum, min(number, maximum))

    except (TypeError, ValueError):
        return default


def safe_float(value, default):

    try:
        return float(value)

    except (TypeError, ValueError):
        return default


# ==========================================
# 5. HOME PAGE
# ==========================================

@app.route("/")
def home():

    return send_from_directory(
        FRONTEND_DIR,
        "index.html"
    )


# ==========================================
# 6. FRONTEND FILES
# ==========================================

@app.route("/<path:filename>")
def frontend_files(filename):

    return send_from_directory(
        FRONTEND_DIR,
        filename
    )


# ==========================================
# 7. HEALTH CHECK
# ==========================================

@app.route("/health")
def health():

    return jsonify({
        "status": "online",
        "model_loaded": model is not None
    })


# ==========================================
# 8. ACCIDENT SEVERITY PREDICTION
# ==========================================

@app.route("/predict", methods=["POST"])
def predict():

    if model is None:
        return jsonify({
            "error": "Model is not loaded"
        }), 500

    try:

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Invalid input data"
            }), 400

        # ----------------------------------
        # TIME INFORMATION
        # ----------------------------------

        hour = safe_int(
            data.get("hour", 12),
            12,
            0,
            23
        )

        current_day = datetime.now().strftime("%A")

        day_of_week = match_category(
            "day_of_week",
            data.get("day_of_week", current_day),
            current_day
        )

        is_weekend = int(
            day_of_week in ["Saturday", "Sunday"]
        )

        is_peak_hour = int(
            hour in [8, 9, 17, 18, 19]
        )

        # ----------------------------------
        # CITY AND STATE
        # ----------------------------------

        city_input = data.get(
            "city",
            data.get("area", "Hyderabad")
        )

        city = match_category(
            "city",
            city_input,
            "Hyderabad"
        )

        state = match_category(
            "state",
            data.get("state", "Telangana"),
            "Telangana"
        )

        # ----------------------------------
        # ROAD TYPE
        # ----------------------------------

        requested_road_type = str(
            data.get("road_type", "urban")
        ).strip()

        if not is_supported_category("road_type", requested_road_type):
            return jsonify({
                "error": "Unsupported road type",
                "details": (
                    f"{requested_road_type} is not supported "
                    "by the current trained model."
                )
            }), 400

        road_type = match_category(
            "road_type",
            requested_road_type
        )

        # ----------------------------------
        # WEATHER AND VISIBILITY
        # ----------------------------------

        weather = match_category(
            "weather",
            data.get("weather", "clear"),
            "clear"
        )

        visibility = match_category(
            "visibility",
            data.get("visibility", "medium"),
            "medium"
        )

        traffic_density = match_category(
            "traffic_density",
            data.get("traffic_density", "medium"),
            "medium"
        )

        # ----------------------------------
        # NUMERICAL FEATURES
        # ----------------------------------

        lanes = safe_int(
            data.get("lanes", 2),
            2,
            1,
            20
        )

        traffic_signal = int(
            str(data.get("traffic_signal", "No")).lower()
            in ["yes", "1", "true"]
        )

        temperature = safe_float(
            data.get("temperature", 30),
            30.0
        )

        vehicles_involved = safe_int(
            data.get("vehicles_involved", 2),
            2,
            1,
            100
        )

        # ----------------------------------
        # MODEL INPUT
        # ----------------------------------

        input_data = {

            "city": city,
            "state": state,
            "hour": hour,
            "day_of_week": day_of_week,
            "is_weekend": is_weekend,
            "road_type": road_type,
            "lanes": lanes,
            "traffic_signal": traffic_signal,
            "weather": weather,
            "visibility": visibility,
            "temperature": temperature,
            "traffic_density": traffic_density,
            "vehicles_involved": vehicles_involved,
            "is_peak_hour": is_peak_hour
        }

        input_df = pd.DataFrame([input_data])

        # Preserve exact training feature order
        input_df = input_df[
            list(model.feature_names_in_)
        ]

        # ----------------------------------
        # PREDICTION
        # ----------------------------------

        prediction = model.predict(input_df)[0]

        result = {
            "prediction": str(prediction),
            "severity": str(prediction),
            "input_used": input_data
        }

        # ----------------------------------
        # PREDICTION PROBABILITIES
        # ----------------------------------

        if hasattr(model, "predict_proba"):

            probabilities = model.predict_proba(
                input_df
            )[0]

            result["probabilities"] = {

                str(label): round(
                    float(probability) * 100,
                    2
                )

                for label, probability in zip(
                    model.classes_,
                    probabilities
                )
            }

        return jsonify(result)

    except Exception as error:

        app.logger.exception("Prediction failed")

        return jsonify({
            "error": "Prediction failed",
            "details": str(error)
        }), 400


# ==========================================
# 9. RUN FLASK SERVER
# ==========================================

if __name__ == "__main__":

    print("RoadSafe AI Server Started")
    print("Laptop: http://127.0.0.1:5000")
    print("Mobile/Other Laptop: http://192.168.137.39:5000")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )