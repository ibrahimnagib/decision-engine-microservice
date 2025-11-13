import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
import joblib
from pathlib import Path
import numpy as np


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "sample_training_data.csv"
MODEL_PATH = BASE_DIR / "model.pkl"


def generate_synthetic_data(n: int = 1000) -> pd.DataFrame:
    rng = np.random.default_rng(42)

    ages = rng.integers(21, 70, size=n)
    incomes = rng.normal(6000, 2000, size=n).clip(2000, 15000)
    requested = rng.normal(8000, 3000, size=n).clip(1000, 30000)
    debts = rng.normal(4000, 3000, size=n).clip(0, 30000)
    credit_scores = rng.integers(550, 800, size=n)
    employment_years = rng.integers(0, 15, size=n)

    dti = debts / incomes
    request_to_income = requested / incomes

    # simple heuristic to simulate default probability
    risk_raw = (
        0.4 * (dti > 0.5).astype(int)
        + 0.3 * (credit_scores < 650).astype(int)
        + 0.2 * (request_to_income > 2.0).astype(int)
        + 0.1 * (employment_years < 1).astype(int)
    )
    # convert to 0/1 default with some randomness
    probs = 1 / (1 + np.exp(-3 * (risk_raw - 0.7)))
    defaulted = rng.binomial(1, probs)

    df = pd.DataFrame(
        {
            "age": ages,
            "monthly_income": incomes,
            "requested_amount": requested,
            "existing_debt": debts,
            "credit_score": credit_scores,
            "employment_years": employment_years,
            "defaulted": defaulted,
        }
    )

    return df


def load_or_create_data() -> pd.DataFrame:
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)
    df = generate_synthetic_data(2000)
    df.to_csv(DATA_PATH, index=False)
    return df


def train_and_save_model():
    df = load_or_create_data()

    feature_cols = [
        "age",
        "monthly_income",
        "requested_amount",
        "existing_debt",
        "credit_score",
        "employment_years",
    ]
    X = df[feature_cols]
    y = df["defaulted"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)

    y_pred_proba = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_pred_proba)
    print(f"Validation ROC AUC: {auc:.3f}")

    joblib.dump(model, MODEL_PATH)
    print(f"Saved model to {MODEL_PATH}")


if __name__ == "__main__":
    train_and_save_model()
