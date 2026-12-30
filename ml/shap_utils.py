import numpy as np
import pandas as pd
import shap

from ml.data import CATEGORICAL_FEATURES, NUMERICAL_FEATURES


def explain_raw(model, inputs):
    preprocessor = model.named_steps["preprocessor"]
    classifier = model.named_steps["classifier"]

    transformed = preprocessor.transform(inputs)

    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()

    explainer = shap.TreeExplainer(classifier)

    default_index = list(model.classes_).index(0)

    values = np.asarray(
        explainer.shap_values(transformed)
    )[:, :, default_index]

    feature_names = preprocessor.get_feature_names_out()

    grouped = pd.DataFrame(index=inputs.index)

    for feature in CATEGORICAL_FEATURES + NUMERICAL_FEATURES:

        indices = [
            i for i, name in enumerate(feature_names)
            if name.split("__", 1)[-1] == feature
            or name.split("__", 1)[-1].startswith(feature + "_")
        ]

        grouped[feature] = values[:, indices].sum(axis=1)

    base_value = float(explainer.expected_value[default_index])

    raw_scores = model.predict_proba(inputs)[:, default_index]

    np.testing.assert_allclose(
        base_value + grouped.sum(axis=1).to_numpy(),
        raw_scores,
        atol=1e-6
    )

    return grouped, base_value