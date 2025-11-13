from pydantic import BaseModel


class DecisionConfig(BaseModel):
    # risk thresholds
    low_risk_threshold: float = 0.2
    medium_risk_threshold: float = 0.35

    # basic policy thresholds
    max_dti_for_approve: float = 0.5  # debt-to-income ratio
    preferred_credit_score: int = 680


config = DecisionConfig()
