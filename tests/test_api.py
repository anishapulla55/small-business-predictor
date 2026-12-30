import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["model_loaded"] is True


def test_model_info():
    response = client.get("/model/info")

    assert response.status_code == 200

    data = response.json()

    assert data["model_type"] == "RandomForestClassifier"
    assert len(data["features"]) == 16
    assert data["classes"] == [0, 1]


def test_invalid_prediction():
    response = client.post("/predict", json={})

    assert response.status_code == 422


def test_valid_prediction(test_db):
    loan_data = {
        "State": "VA",
        "BankState": "VA",
        "NAICS": 722511,
        "ApprovalFY": "2006",
        "Term": 84,
        "NoEmp": 5,
        "NewExist": 1,
        "CreateJob": 2,
        "RetainedJob": 5,
        "FranchiseCode": 0,
        "UrbanRural": 1,
        "RevLineCr": "N",
        "LowDoc": "N",
        "DisbursementGross": 50000,
        "GrAppv": 50000,
        "SBA_Appv": 40000
    }

    response = client.post("/predict", json=loan_data)

    assert response.status_code == 200

    data = response.json()

    assert data["prediction"] in [0, 1]
    assert 0 <= data["default_probability"] <= 1
    assert 0 <= data["repayment_probability"] <= 1
    assert data["model_version"] == "2.0"
    assert data["decision_threshold"] == pytest.approx(0.22)

    total = (
        data["default_probability"]
        + data["repayment_probability"]
    )

    assert total == pytest.approx(1.0)

    # Verify database persistence
    assessment_id = data["assessment_id"]

    history_response = client.get("/assessments?limit=1")

    assert history_response.status_code == 200

    saved_assessment = history_response.json()[0]

    assert saved_assessment["id"] == assessment_id
    assert saved_assessment["prediction"] == data["prediction"]
    assert saved_assessment["loan_data"] == loan_data
    assert saved_assessment["model_version"] == "2.0"

    # Verify SHAP explanation
    explanation_response = client.get(
        f"/assessments/{assessment_id}/explanation"
    )

    assert explanation_response.status_code == 200

    explanation = explanation_response.json()

    total_contribution = sum(
        item["contribution"]
        for item in explanation["contributions"]
    )

    assert len(explanation["contributions"]) == 12

    assert (
        explanation["base_raw_score"] + total_contribution
        == pytest.approx(explanation["raw_default_score"])
    )

    assert explanation["calibrated_default_score"] == pytest.approx(
        data["default_probability"]
    )


def test_feature_importance():
    response = client.get("/model/importance")

    assert response.status_code == 200

    data = response.json()

    assert data["model_version"] == "2.0"
    assert len(data["features"]) == 12

    assert all(
        item["importance"] >= 0
        for item in data["features"]
    )