from pathlib import Path
import json

import joblib
import pandas as pd

ML_PATH = Path(__file__).resolve().parent.parent / "ml"

model = joblib.load(ML_PATH / "loan_pipeline_v2.pkl")

calibrator = joblib.load(
    ML_PATH / "loan_calibrator_v2.pkl"
)

with open(ML_PATH / "model_config.json") as file:
    config = json.load(file)

with open(ML_PATH / "model_metrics.json") as file:
    model_metrics = json.load(file)

MODEL_VERSION = config["model_version"]
THRESHOLD = config["default_threshold"]

DEFAULT_INDEX = list(model.classes_).index(0)


def predict_loan(data: dict):
    input_data = pd.DataFrame([data])

    raw_score = model.predict_proba(
        input_data
    )[0][DEFAULT_INDEX]

    default_score = float(
        calibrator.predict_proba([[raw_score]])[0][1]
    )

    prediction = 0 if default_score >= THRESHOLD else 1

    return {
        "prediction": prediction,
        "default_probability": default_score,
        "repayment_probability": 1 - default_score,
        "model_version": MODEL_VERSION,
        "decision_threshold": THRESHOLD
    }