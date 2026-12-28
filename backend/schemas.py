from pydantic import BaseModel, Field


class LoanRequest(BaseModel):
    State: str
    BankState: str
    NAICS: int
    ApprovalFY: str
    Term: int = Field(gt=0)
    NoEmp: int = Field(ge=0)
    NewExist: int
    CreateJob: int = Field(ge=0)
    RetainedJob: int = Field(ge=0)
    FranchiseCode: int
    UrbanRural: int
    RevLineCr: str
    LowDoc: str
    DisbursementGross: float = Field(ge=0)
    GrAppv: float = Field(gt=0)
    SBA_Appv: float = Field(ge=0)