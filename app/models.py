from pydantic import BaseModel, Field
from typing import List, Optional


class CreditApplicationRequest(BaseModel):
    applicant_id: str = Field(..., description="Unique identifier for the applicant")
    age: int = Field(..., ge=18, description="Age in years")
    monthly_income: float = Field(..., gt=0, description="Monthly income in base currency")
    requested_amount: float = Field(..., gt=0, description="Requested loan amount")
    credit_score: int = Field(..., ge=300, le=850, description="Credit score (e.g., FICO range)")
    existing_debt: float = Field(0, ge=0, description="Current total outstanding debt")
    employment_years: int = Field(..., ge=0, description="Years in current or most recent employment")


class DecisionOutcome(BaseModel):
    approved: bool
    risk_score: float
    limit_approved: Optional[float] = None
    reasons: List[str]


class CreditDecisionResponse(BaseModel):
    applicant_id: str
    decision: DecisionOutcome
