from typing import List
from .models import CreditApplicationRequest, DecisionOutcome
from .config import config


def calculate_features(request: CreditApplicationRequest) -> dict:
    """
    Derive simple financial features from the raw application data.
    """
    monthly_income = max(request.monthly_income, 1.0)  # avoid divide by zero
    dti = request.existing_debt / monthly_income  # debt-to-income ratio
    request_to_income = request.requested_amount / monthly_income

    return {
        "dti": dti,
        "request_to_income": request_to_income,
        "credit_score": request.credit_score,
        "employment_years": request.employment_years,
        "age": request.age,
    }


def score_risk(features: dict) -> float:
    """
    Placeholder risk scoring function.
    In a future iteration, this will call an ML model.
    For now, we approximate risk with a simple heuristic.
    """
    base_risk = 0.3  # neutral baseline

    # adjust risk based on credit score
    if features["credit_score"] >= 750:
        base_risk -= 0.15
    elif features["credit_score"] >= 700:
        base_risk -= 0.1
    elif features["credit_score"] <= 600:
        base_risk += 0.1

    # adjust risk based on debt-to-income ratio
    if features["dti"] > 0.6:
        base_risk += 0.15
    elif features["dti"] > 0.4:
        base_risk += 0.05
    else:
        base_risk -= 0.05

    # adjust risk slightly for employment stability
    if features["employment_years"] >= 5:
        base_risk -= 0.05
    elif features["employment_years"] <= 1:
        base_risk += 0.05

    # clamp risk between 0 and 1
    risk_score = max(0.0, min(1.0, base_risk))
    return risk_score


def generate_reasons(approved: bool, features: dict) -> List[str]:
    reasons: List[str] = []

    if features["credit_score"] < 650:
        reasons.append("Low credit score")
    if features["dti"] > 0.5:
        reasons.append("High debt-to-income ratio")
    if features["request_to_income"] > 2.0:
        reasons.append("Requested amount is high relative to income")
    if features["employment_years"] < 1:
        reasons.append("Limited employment history")

    if approved and not reasons:
        reasons.append("Strong credit profile and healthy financial ratios")

    return reasons


def calculate_approved_limit(request: CreditApplicationRequest, features: dict, risk_score: float) -> float:
    """
    Simple policy: offer up to requested amount, scaled by inverse risk.
    """
    # Lower risk → closer to 1, higher risk → lower multiplier
    multiplier = max(0.3, 1.0 - risk_score)
    return round(request.requested_amount * multiplier, 2)


def evaluate_application(request: CreditApplicationRequest) -> DecisionOutcome:
    """
    End-to-end evaluation of a credit application:
    - derive features
    - compute risk score
    - apply policy thresholds
    - generate decision and reasons
    """
    features = calculate_features(request)
    risk_score = score_risk(features)

    # simple policy
    approved = False
    if risk_score <= config.low_risk_threshold and features["dti"] <= config.max_dti_for_approve:
        approved = True
    elif (
        risk_score <= config.medium_risk_threshold
        and features["dti"] <= config.max_dti_for_approve
        and features["credit_score"] >= config.preferred_credit_score
    ):
        approved = True

    reasons = generate_reasons(approved, features)
    limit_approved = calculate_approved_limit(request, features, risk_score) if approved else 0.0

    return DecisionOutcome(
        approved=approved,
        risk_score=round(risk_score, 4),
        limit_approved=limit_approved,
        reasons=reasons,
    )
