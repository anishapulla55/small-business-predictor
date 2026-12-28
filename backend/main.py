from fastapi import FastAPI

from backend.schemas import LoanRequest
from backend.model_service import model, predict_loan

app = FastAPI(title="Loan Intelligence API")


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model_loaded": True
    }


@app.get("/model/info")
def model_info():
    return {
        "model_type": type(model.named_steps["classifier"]).__name__,
        "features": model.feature_names_in_.tolist(),
        "classes": model.classes_.tolist()
    }


@app.post("/predict")
def predict(request: LoanRequest):
    return predict_loan(request.model_dump())