README.md — Plaintext, Copy-Safe Version

decision-engine-microservice

A lightweight Python microservice that exposes a REST API for real-time credit decisioning.

Given a credit application payload (income, requested amount, existing debt, credit score, etc.), the service:

Computes simple financial features (e.g., debt-to-income ratio)

Applies a rule-based decision engine (approve/decline)

Returns a structured response with a decision, risk score, and reason codes

This project is designed to demonstrate:

Python + FastAPI fundamentals

REST API design and JSON contracts

How to structure a decision engine that can later be extended with a machine learning model

Production-minded concerns such as configuration and testability

Tech Stack

Python 3.10+

FastAPI

Uvicorn

Pydantic

Pytest

Getting Started

Clone the repository:
git clone https://github.com/
<your-username>/decision-engine-microservice.git
cd decision-engine-microservice

Create a virtual environment:
python -m venv venv
source venv/bin/activate (On Windows: venv\Scripts\activate)

Install dependencies:
pip install -r requirements.txt

Run the service:
uvicorn app.main:app --reload

API Endpoints

Health Check:
GET /health
Response: {"status": "ok"}

Credit Decision:
POST /decisions/credit

Example request body:
{
"applicant_id": "app_123",
"age": 32,
"monthly_income": 6500,
"requested_amount": 10000,
"credit_score": 710,
"existing_debt": 5000,
"employment_years": 4
}

Example response:
{
"applicant_id": "app_123",
"decision": {
"approved": true,
"risk_score": 0.18,
"limit_approved": 12000,
"reasons": ["Strong credit profile and healthy financial ratios"]
}
}

Project Structure
app/
    __init__.py
    main.py
    models.py
    decision_engine.py
    config.py
  tests/
    __init__.py
    test_decision_engine.py
Project Roadmap

Add a simple ML model (logistic regression) for risk scoring

Add decision log persistence (SQLite or Postgres)

Add Dockerfile and GitHub Actions workflow

Add richer feature engineering and explainability

Running Tests

pytest