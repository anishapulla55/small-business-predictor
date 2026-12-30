from pathlib import Path
import json

import joblib
import numpy as np

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    fbeta_score,
    balanced_accuracy_score,
    roc_auc_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    roc_curve,
    precision_recall_curve
)

from sklearn.calibration import calibration_curve
from data import load_data, FEATURES

ROOT = Path(__file__).parent

df = load_data()
test = df[df["year"].between(2007, 2009)]

model = joblib.load(ROOT / "loan_pipeline_v2.pkl")
calibrator = joblib.load(ROOT / "loan_calibrator_v2.pkl")

with open(ROOT / "model_config.json") as file:
    config = json.load(file)

threshold = config["default_threshold"]

# Treat default as the positive class for evaluation
y_test = (test["target"] == 0).astype(int)

default_index = list(model.classes_).index(0)

raw = model.predict_proba(
    test[FEATURES]
)[:, default_index]

scores = calibrator.predict_proba(
    raw.reshape(-1, 1)
)[:, 1]

predictions = (scores >= threshold).astype(int)


def classification_metrics(y, pred):
    return {
        "accuracy": float(accuracy_score(y, pred)),
        "balanced_accuracy": float(
            balanced_accuracy_score(y, pred)
        ),
        "precision": float(
            precision_score(y, pred, zero_division=0)
        ),
        "recall": float(
            recall_score(y, pred, zero_division=0)
        ),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "f2": float(fbeta_score(
            y, pred, beta=2, zero_division=0
        ))
    }


metrics = {
    "model_version": "2.0",
    "test_period": "2007-2009",
    "test_records": len(test),
    "threshold": threshold,

    "baseline": classification_metrics(
        y_test, np.zeros(len(test))
    ),

    "model": classification_metrics(y_test, predictions),

    "roc_auc": float(roc_auc_score(y_test, scores)),
    "average_precision": float(
        average_precision_score(y_test, scores)
    ),

    "raw_brier": float(brier_score_loss(y_test, raw)),
    "calibrated_brier": float(
        brier_score_loss(y_test, scores)
    ),

    "confusion_matrix": confusion_matrix(
        y_test, predictions, labels=[0, 1]
    ).tolist()
}

# ROC curve
fpr, tpr, _ = roc_curve(y_test, scores)

# Precision-recall curve
precision, recall, _ = precision_recall_curve(
    y_test, scores
)

# Calibration curve
observed, predicted = calibration_curve(
    y_test, scores, n_bins=10
)


def sample_curve(x, y, x_name, y_name):
    indices = np.linspace(
        0, len(x) - 1, min(len(x), 200), dtype=int
    )

    return [
        {
            x_name: float(x[i]),
            y_name: float(y[i])
        }
        for i in indices
    ]


metrics["roc_curve"] = sample_curve(
    fpr, tpr, "fpr", "tpr"
)

metrics["precision_recall_curve"] = sample_curve(
    recall, precision, "recall", "precision"
)

metrics["calibration_curve"] = sample_curve(
    predicted, observed, "predicted", "observed"
)

with open(ROOT / "model_metrics.json", "w") as file:
    json.dump(metrics, file, indent=2)

for key, value in metrics.items():
    if not key.endswith("_curve"):
        print(f"{key}: {value}")

print("\nEvaluation results saved to model_metrics.json")