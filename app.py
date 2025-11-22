# app.py
from flask import Flask, request, jsonify, send_file, render_template
import pandas as pd
import joblib
import os
import io

app = Flask(__name__)

# ------------------------------
# 1. Load Model
# ------------------------------
MODEL_PATH = os.path.join(os.path.dirname(__file__), "sensor_model.pkl")

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

model = joblib.load(MODEL_PATH)

# Model's expected feature names
required_cols = model.feature_names_in_.tolist()


# ------------------------------
# Home Route
# ------------------------------
@app.route("/")
def index():
    return jsonify({
        "message": "Flask prediction API is running",
        "expected_columns_sample": required_cols[:10]
    })


# ------------------------------
# HTML Upload Page
# ------------------------------
@app.route("/upload", methods=["GET"])
def upload_page():
    return render_template("upload.html")


# ------------------------------
# Prediction Route
# ------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    # Check if file exists
    if "file" not in request.files:
        return jsonify({"error": "Please upload CSV file with key 'file'"}), 400

    file = request.files["file"]

    try:
        df = pd.read_csv(file)
    except Exception as e:
        return jsonify({"error": f"CSV read error: {str(e)}"}), 400

    # CLEAN COLUMN NAMES — ONLY strip spaces
    df.columns = df.columns.str.strip()

    # Check missing columns
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        return jsonify({
            "error": "Missing required columns",
            "missing_columns": missing
        }), 400

    # Ensure correct column order
    X = df[required_cols]

    # Convert all columns to numeric (model needs numeric input)
    X = X.apply(pd.to_numeric, errors="coerce").fillna(0)

    # Predict
    try:
        preds = model.predict(X)
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    # Output CSV
    output_df = pd.DataFrame({"prediction": preds})

    mem = io.StringIO()
    output_df.to_csv(mem, index=False)
    mem.seek(0)

    return send_file(
        io.BytesIO(mem.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="predictions.csv"
    )


# ------------------------------
# Run Application
# ------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
