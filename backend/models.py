from datetime import datetime

from sqlalchemy import Integer, Float, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String

from backend.database import Base


class Assessment(Base):
    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    loan_data: Mapped[dict] = mapped_column(JSONB)

    prediction: Mapped[int] = mapped_column(Integer)

    default_probability: Mapped[float] = mapped_column(Float)

    repayment_probability: Mapped[float] = mapped_column(Float)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    model_version: Mapped[str] = mapped_column(
        String(20),
        server_default="1.0"
    )

    decision_threshold: Mapped[float] = mapped_column(
        Float,
        server_default="0.5"
    )