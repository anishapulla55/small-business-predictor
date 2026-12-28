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

def test_valid_prediction():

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

    total = (
        data["default_probability"]
        + data["repayment_probability"]
    )

    assert abs(total - 1.0) < 0.000001