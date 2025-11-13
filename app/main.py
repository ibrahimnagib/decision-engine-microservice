from fastapi import FastAPI
from .models import CreditApplicationRequest, CreditDecisionResponse
from .decision_engine import evaluate_application

app = FastAPI(
    title="Decision Engine Microservice",
    version="0.1.0",
    description="A lightweight API for real-time credit decisioning.",
)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


@app.post("/decisions/credit", response_model=CreditDecisionResponse)
def evaluate_credit_application(request: CreditApplicationRequest) -> CreditDecisionResponse:
    decision = evaluate_application(request)
    return CreditDecisionResponse(applicant_id=request.applicant_id, decision=decision)
