from fastapi import FastAPI

from backend.schemas import LoanRequest
from backend.model_service import (
    model,
    predict_loan,
    model_metrics,
    MODEL_VERSION,
    THRESHOLD
)
from fastapi import Depends
from sqlalchemy.orm import Session

from sqlalchemy import select
from fastapi import Query

from backend.database import get_db
from backend.models import Assessment

from fastapi import HTTPException

from backend.explanation_service import (
    explain_loan,
    feature_importance
)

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
def predict(
    request: LoanRequest,
    db: Session = Depends(get_db)
):
    loan_data = request.model_dump()

    result = predict_loan(loan_data)

    assessment = Assessment(
        model_version=result["model_version"],
        decision_threshold=result["decision_threshold"],
        loan_data=loan_data,
        prediction=result["prediction"],
        default_probability=result["default_probability"],
        repayment_probability=result["repayment_probability"]
    )

    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    return {
        "assessment_id": assessment.id,
        **result
    }


@app.get("/assessments")
def get_assessments(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    statement = (
        select(Assessment)
        .order_by(Assessment.id.desc())
        .limit(limit)
    )

    assessments = db.scalars(statement).all()

    return assessments

@app.get("/model/metrics")
def get_model_metrics():
    return model_metrics

@app.get("/model/importance")
def get_feature_importance():
    return feature_importance

@app.get("/assessments/{assessment_id}/explanation")
def get_assessment_explanation(
    assessment_id: int,
    db: Session = Depends(get_db)
):
    assessment = db.get(Assessment, assessment_id)

    if assessment is None:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found"
        )

    if assessment.model_version != MODEL_VERSION:
        raise HTTPException(
            status_code=409,
            detail="Explanation unavailable for this model version"
        )

    return {
        "assessment_id": assessment.id,
        "model_version": assessment.model_version,
        "calibrated_default_score": assessment.default_probability,
        **explain_loan(assessment.loan_data)
    }