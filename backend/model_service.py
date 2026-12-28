from pathlib import Path

import joblib
import pandas as pd

MODEL_PATH = Path(__file__).resolve().parent.parent / "loan_pipeline.pkl"

model = joblib.load(MODEL_PATH)


def predict_loan(data: dict):

    input_data = pd.DataFrame([data])

    prediction = int(model.predict(input_data)[0])

    probabilities = model.predict_proba(input_data)[0]
    scores = dict(zip(model.classes_, probabilities))

    return {
        "prediction": prediction,
        "default_probability": float(scores[0]),
        "repayment_probability": float(scores[1])
    }