import os
import secrets
import hashlib

from fastapi import (
    FastAPI, Depends, Query, HTTPException,
    Request, Response
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.schemas import LoanRequest
from backend.model_service import (
    model,
    predict_loan,
    model_metrics,
    MODEL_VERSION,
)
from backend.database import get_db
from backend.models import Assessment
from backend.explanation_service import (
    explain_loan,
    feature_importance
)

app = FastAPI(title="Loan Intelligence API")

PUBLIC_DEMO = os.getenv("PUBLIC_DEMO", "0") == "1"


def demo_session(request: Request, response: Response = None):
    if not PUBLIC_DEMO:
        return None

    token = request.cookies.get("loan_demo_session")

    if not token:
        if response is None:
            return None

        token = secrets.token_urlsafe(32)

        response.set_cookie(
            key="loan_demo_session",
            value=token,
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=86400
        )

    return hashlib.sha256(token.encode()).hexdigest()


def public_loan_data(data):
    return {
        key: value
        for key, value in data.items()
        if key != "_demo_session"
    }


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
    loan: LoanRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    loan_data = loan.model_dump()

    result = predict_loan(loan_data)

    stored_data = dict(loan_data)

    if PUBLIC_DEMO:
        stored_data["_demo_session"] = demo_session(
            request, response
        )

    assessment = Assessment(
        model_version=result["model_version"],
        decision_threshold=result["decision_threshold"],
        loan_data=stored_data,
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
    request: Request,
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    statement = select(Assessment)

    if PUBLIC_DEMO:
        session_id = demo_session(request)

        if session_id is None:
            return []

        statement = statement.where(
            Assessment.loan_data["_demo_session"].astext
            == session_id
        )

    statement = (
        statement
        .order_by(Assessment.id.desc())
        .limit(limit)
    )

    assessments = db.scalars(statement).all()

    return [
        {
            "id": item.id,
            "loan_data": public_loan_data(item.loan_data),
            "prediction": item.prediction,
            "default_probability": item.default_probability,
            "repayment_probability": item.repayment_probability,
            "created_at": item.created_at,
            "model_version": item.model_version,
            "decision_threshold": item.decision_threshold
        }
        for item in assessments
    ]


@app.get("/model/metrics")
def get_model_metrics():
    return model_metrics


@app.get("/model/importance")
def get_feature_importance():
    return feature_importance


@app.get("/assessments/{assessment_id}/explanation")
def get_assessment_explanation(
    assessment_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    assessment = db.get(Assessment, assessment_id)

    if assessment is None:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found"
        )

    if PUBLIC_DEMO:
        session_id = demo_session(request)

        if (
            session_id is None
            or assessment.loan_data.get("_demo_session") != session_id
        ):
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
        **explain_loan(public_loan_data(assessment.loan_data))
    }