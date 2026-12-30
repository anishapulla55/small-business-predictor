from pathlib import Path
import json

import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    brier_score_loss,
    fbeta_score,
    precision_score,
    recall_score
)

from data import load_data, FEATURES

ROOT = Path(__file__).parent

df = load_data()
model = joblib.load(ROOT / "loan_pipeline_v2.pkl")

calibration = df[df["year"] == 2005]
validation = df[df["year"] == 2006]

default_index = list(model.classes_).index(0)


def get_scores(dataset):
    return model.predict_proba(
        dataset[FEATURES]
    )[:, default_index]


# Calibrate using 2005 records
raw_calibration = get_scores(calibration)
y_calibration = (calibration["target"] == 0).astype(int)

calibrator = LogisticRegression()
calibrator.fit(
    raw_calibration.reshape(-1, 1),
    y_calibration
)

# Evaluate calibration on 2006 records
raw_scores = get_scores(validation)
y_val = (validation["target"] == 0).astype(int)

calibrated_scores = calibrator.predict_proba(
    raw_scores.reshape(-1, 1)
)[:, 1]

print("Raw Brier score:",
      brier_score_loss(y_val, raw_scores))

print("Calibrated Brier score:",
      brier_score_loss(y_val, calibrated_scores))

# Find the threshold that maximizes F2
thresholds = np.linspace(0.05, 0.95, 91)

best_threshold = max(
    thresholds,
    key=lambda t: fbeta_score(
        y_val,
        calibrated_scores >= t,
        beta=2,
        zero_division=0
    )
)

predictions = calibrated_scores >= best_threshold

print("\nSelected threshold:", round(best_threshold, 2))
print("Precision:", precision_score(y_val, predictions))
print("Recall:", recall_score(y_val, predictions))
print("F2 score:", fbeta_score(y_val, predictions, beta=2))

joblib.dump(calibrator, ROOT / "loan_calibrator_v2.pkl")

with open(ROOT / "model_config.json", "w") as file:
    json.dump({
        "default_threshold": float(best_threshold),
        "model_version": "2.0"
    }, file, indent=2)