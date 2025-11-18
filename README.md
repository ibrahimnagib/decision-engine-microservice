decision-engine-microservice
============================

## Live demo

The service is deployed and available here:

- API docs (Swagger UI): https://decision-engine-microservice.onrender.com/docs 
- Health check: https://decision-engine-microservice.onrender.com/health

You can use the "Try it out" button in the docs to send real requests without installing anything locally.


##    A lightweight Python microservice that exposes a REST API for real-time credit decisioning.

Given a credit application payload (income, requested amount, existing debt, credit score, etc.), the service:

-   Computes simple financial features (for example, debt-to-income ratio, request-to-income ratio)

-   Uses a trained logistic regression model to estimate probability of default

-   Applies business rules on top of the model to decide approve / decline and an approved limit

-   Returns a structured JSON response with a decision, risk score, and reason codes

This project is designed to demonstrate:

-   Python + FastAPI fundamentals

-   REST API design and clean JSON contracts

-   How to structure a decision engine with a clear separation between API layer, model, and policy rules

-   Production-minded thinking: configuration, modular design, and unit tests

* * * * *

Tech stack
----------

-   Python 3.10+

-   FastAPI

-   Uvicorn

-   Pydantic

-   scikit-learn

-   pandas

-   joblib

-   pytest

* * * * *

Project structure
-----------------

decision-engine-microservice/

  app/

    __init__.py

    main.py             # FastAPI application and routes

    models.py           # Pydantic request/response models

    decision_engine.py  # Feature engineering, model scoring, and policy rules

    config.py           # Thresholds and configuration

  model/

    train_model.py      # Script to generate synthetic data and train a model

    model.pkl           # Trained logistic regression model (ignored in git)

    sample_training_data.csv  # Synthetic training data (ignored in git)

  tests/

    test_decision_engine.py

  README.md

  requirements.txt

* * * * *

Getting started
---------------

1.  Clone the repository:

    git clone <https://github.com/ibrahimnagib/decision-engine-microservice.git>\
    cd decision-engine-microservice

2.  Create and activate a virtual environment:

    python -m venv venv\
    source venv/bin/activate (On Windows: venv\Scripts\activate)

3.  Install dependencies:

    pip install -r requirements.txt

4.  Train the model (once):

    python model/train_model.py

This will:

-   Generate synthetic credit risk data

-   Train a logistic regression model to predict default

-   Save the model to model/model.pkl

1.  Run the API:

    uvicorn app.main:app --reload

The service will be available at:

-   http://127.0.0.1:8000

-   Interactive docs: http://127.0.0.1:8000/docs

* * * * *

API endpoints
-------------

### Health check

Method: GET\
Path: /health

Example response:

`{
  "status": "ok"
}`

* * * * *

### Credit decision

Method: POST\
Path: /decisions/credit

#### Request body (JSON)

`{
  "applicant_id": "app_123",
  "age": 32,
  "monthly_income": 6500,
  "requested_amount": 10000,
  "credit_score": 710,
  "existing_debt": 5000,
  "employment_years": 4
}`

#### Response body (JSON)

`{
  "applicant_id": "app_123",
  "decision": {
    "approved": true,
    "risk_score": 0.18,
    "limit_approved": 12000.0,
    "reasons": [
      "Strong credit profile and healthy financial ratios"
    ]
  }
}`

The actual values (risk_score, limit_approved, reasons) will vary based on the model and inputs.

* * * * *

How it works
------------

1.  The client sends a credit application JSON payload to `POST /decisions/credit`.

2.  The FastAPI layer validates the payload using Pydantic models.

3.  The decision engine:

    -   Derives simple features such as:

        -   debt-to-income ratio (existing_debt / monthly_income)

        -   request-to-income ratio (requested_amount / monthly_income)

    -   Uses a logistic regression model (trained via scikit-learn) to estimate probability of default

    -   Applies configurable thresholds (from config.py) to make an approve / decline decision

    -   Computes an approved limit based on the requested amount and risk score

    -   Generates human-readable reason codes based on the applicant's profile and features

4.  The service returns a structured JSON response that can be consumed by downstream systems, UIs, or dashboards.

This is intentionally simple, but structured the way a real-world decision service would be built: API layer → decision engine → ML model + rules → JSON response.

* * * * *

Running tests
-------------

To run the unit tests:

`source venv/bin/activate      (if not already active)
pytest`

The tests in `tests/test_decision_engine.py` validate core decision logic (for example, that clearly low-risk applicants are approved and obviously high-risk applicants are declined).

* * * * *

Purpose
-----------------------

This project is meant to showcase how to:

-   Build a small but realistic decisioning microservice in Python

-   Integrate a trained ML model into a production-style API

-   Combine statistical models with business rules and reason codes

-   Structure code for clarity and testability in a forward-deployed / platform context

It is directly relevant to environments where teams operationalize AI and data-driven decisioning for real-world use cases (for example, credit, underwriting, pricing, or risk assessment).

* * * * *

Possible extensions
-------------------

Some natural next steps:

-   Persist decisions and features to a database (for example, SQLite or Postgres)

-   Add configuration for multiple decision strategies or products

-   Expose a backtesting endpoint that runs historical data through the decision engine

-   Containerize the service with Docker and add a CI pipeline (for example, GitHub Actions)

-   Replace the synthetic dataset with an anonymized real credit dataset
