from pathlib import Path

import joblib
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import classification_report
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from data import (
    load_data,
    FEATURES,
    CATEGORICAL_FEATURES,
    NUMERICAL_FEATURES
)

df = load_data()

train = df[df["year"] <= 2004]
validation = df[df["year"].between(2005, 2006)]

X_train = train[FEATURES]
y_train = train["target"]

X_val = validation[FEATURES]
y_val = validation["target"]

# Baseline model
baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train, y_train)

print("\nBASELINE MODEL")
print(classification_report(
    y_val, baseline.predict(X_val), zero_division=0
))

# Data preprocessing
preprocessor = ColumnTransformer([
    ("categorical", Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(
            handle_unknown="ignore",
            min_frequency=50
        ))
    ]), CATEGORICAL_FEATURES),

    ("numerical", SimpleImputer(
        strategy="median"
    ), NUMERICAL_FEATURES)
])

# Random Forest pipeline
pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=100,
        max_depth=12,
        min_samples_leaf=10,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    ))
])

print("\nTraining Random Forest...")
pipeline.fit(X_train, y_train)

print("\nRANDOM FOREST MODEL")
print(classification_report(
    y_val, pipeline.predict(X_val), zero_division=0
))

# Save the new model separately
output = Path(__file__).parent / "loan_pipeline_v2.pkl"

joblib.dump(pipeline, output, compress=3)

print("\nModel saved:", output)