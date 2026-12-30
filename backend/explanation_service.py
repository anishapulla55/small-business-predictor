import json
import pandas as pd

from backend.model_service import model, ML_PATH
from ml.shap_utils import explain_raw

with open(ML_PATH / "feature_importance.json") as file:
    feature_importance = json.load(file)

def explain_loan(loan_data: dict):

    inputs = pd.DataFrame([loan_data])

    values, base_value = explain_raw(model, inputs)

    contributions = [
        {
            "feature": feature,
            "contribution": float(value)
        }
        for feature, value in values.iloc[0].items()
    ]

    contributions.sort(
        key=lambda item: abs(item["contribution"]),
        reverse=True
    )

    return {
        "base_raw_score": base_value,
        "raw_default_score": float(
            base_value + values.iloc[0].sum()
        ),
        "contributions": contributions
    }