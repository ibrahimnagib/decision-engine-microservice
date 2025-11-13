from app.models import CreditApplicationRequest
from app.decision_engine import evaluate_application


def test_low_risk_applicant_is_approved():
    req = CreditApplicationRequest(
        applicant_id="test_1",
        age=35,
        monthly_income=8000,
        requested_amount=5000,
        credit_score=750,
        existing_debt=1000,
        employment_years=5,
    )
    decision = evaluate_application(req)
    assert decision.approved is True
    assert decision.limit_approved >= 4000


def test_high_dti_is_declined():
    req = CreditApplicationRequest(
        applicant_id="test_2",
        age=35,
        monthly_income=3000,
        requested_amount=15000,
        credit_score=720,
        existing_debt=20000,
        employment_years=3,
    )
    decision = evaluate_application(req)
    assert decision.approved is False
