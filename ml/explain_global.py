from pathlib import Path
import json
import joblib

from ml.data import load_data, FEATURES
from ml.shap_utils import explain_raw

ROOT = Path(__file__).parent

model = joblib.load(ROOT / "loan_pipeline_v2.pkl")

df = load_data()

sample = df[df["year"].between(2007, 2009)].sample(
    n=200,
    random_state=42
)

print("Calculating SHAP values...")

values, base_value = explain_raw(
    model,
    sample[FEATURES]
)

importance = values.abs().mean().sort_values(
    ascending=False
)

print("\nGlobal Feature Importance:")
print(importance)

output = {
    "model_version": "2.0",
    "sample_size": len(sample),
    "base_raw_score": base_value,
    "features": [
        {
            "feature": name,
            "importance": float(value)
        }
        for name, value in importance.items()
    ]
}

with open(ROOT / "feature_importance.json", "w") as file:
    json.dump(output, file, indent=2)

print("\nFeature importance saved successfully.")