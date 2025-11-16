from typing import List
from pathlib import Path

import joblib
import numpy as np

from .models import CreditApplicationRequest, DecisionOutcome
from .config import config


# Where we expect the trained model to live
MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "model.pkl"

# Load the model once at import time (if present)
_model = None
if MODEL_PATH.exists():
    _model = joblib.load(MODEL_PATH)


def calculate_features(request: CreditApplicationRequest) -> dict:
    """
    Derive simple financial features from the raw application data.
    """
    monthly_income = max(request.monthly_income, 1.0)  # avoid divide-by-zero
    dti = request.existing_debt / monthly_income  # debt-to-income ratio
    request_to_income = request.requested_amount / monthly_income

    return {
        "dti": dti,
        "request_to_income": request_to_income,
        "credit_score": request.credit_score,
        "employment_years": request.employment_years,
        "age": request.age,
        "monthly_income": monthly_income,
        "requested_amount": request.requested_amount,
        "existing_debt": request.existing_debt,
    }


def score_risk(features: dict) -> float:
    """
    Compute a risk score in [0, 1].

    If a trained model is available, use it to estimate probability of default.
    Otherwise, fall back to a heuristic-based risk score.
    """

    # 1) Preferred path: use trained model if available
    if _model is not None:
        X = np.array(
            [
                [
                    features["age"],
                    features["monthly_income"],
                    features["requested_amount"],
                    features["existing_debt"],
                    features["credit_score"],
                    features["employment_years"],
                ]
            ]
        )
        # Assume class 1 = "default"
        prob_default = float(_model.predict_proba(X)[0, 1])
        # clamp to [0, 1] just in case
        return max(0.0, min(1.0, prob_default))

    # 2) Fallback path: heuristic logic (no model.pkl)
    base_risk = 0.3  # neutral baseline

    # adjust for credit score
    if features["credit_score"] >= 750:
        base_risk -= 0.15
    elif features["credit_score"] >= 700:
        base_risk -= 0.1
    elif features["credit_score"] <= 600:
        base_risk += 0.1

    # adjust for debt-to-income ratio
    if features["dti"] > 0.6:
        base_risk += 0.15
    elif features["dti"] > 0.4:
        base_risk += 0.05
    else:
        base_risk -= 0.05

    # adjust for employment stability
    if features["employment_years"] >= 5:
        base_risk -= 0.05
    elif features["employment_years"] <= 1:
        base_risk += 0.05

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


def calculate_approved_limit(
    request: CreditApplicationRequest,
    features: dict,
    risk_score: float,
) -> float:
    """
    Simple policy: offer up to requested amount, scaled by inverse risk.
    Lower risk → higher multiplier.
    """
    multiplier = max(0.3, 1.0 - risk_score)
    return round(request.requested_amount * multiplier, 2)


def evaluate_application(request: CreditApplicationRequest) -> DecisionOutcome:
    """
    End-to-end evaluation of a credit application:
    - derive features
    - compute risk score (model or heuristic)
    - apply policy thresholds
    - generate decision and reasons
    """
    features = calculate_features(request)
    risk_score = score_risk(features)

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
