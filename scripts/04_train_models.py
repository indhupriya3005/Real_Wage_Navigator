"""
scripts/04_train_models.py
1. Salary Predictor — RandomForestRegressor on Role + City Tier + State,
   predicting CTC (LPA). Same model family as the original US project.
2. Skill Valuation — Linear Regression on the dictionary-extracted skill
   flags from 03_clean_merge.py, to quantify each skill's rupee premium.

Inputs:  data/cleaned_master.csv
Outputs: models/salary_model.pkl, models/label_encoders.pkl, models/top_skills.csv
"""

import os
import sys
import pickle

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import r2_score

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
MODELS_DIR = os.path.join(ROOT, "models")


def train_salary_model(df: pd.DataFrame):
    model_df = df.dropna(subset=["ctc_lpa", "role_query", "tier", "state"]).copy()

    role_enc = LabelEncoder()
    tier_enc = LabelEncoder()
    state_enc = LabelEncoder()
    model_df["role_enc"] = role_enc.fit_transform(model_df["role_query"])
    model_df["tier_enc"] = tier_enc.fit_transform(model_df["tier"])
    model_df["state_enc"] = state_enc.fit_transform(model_df["state"])

    X = model_df[["role_enc", "tier_enc", "state_enc"]]
    y = model_df["ctc_lpa"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=200, max_depth=8, random_state=42)
    model.fit(X_train, y_train)
    r2 = r2_score(y_test, model.predict(X_test))
    print(f"Salary model R^2 on holdout: {r2:.3f}")

    os.makedirs(MODELS_DIR, exist_ok=True)
    with open(os.path.join(MODELS_DIR, "salary_model.pkl"), "wb") as f:
        pickle.dump(model, f)
    with open(os.path.join(MODELS_DIR, "label_encoders.pkl"), "wb") as f:
        pickle.dump({"role": role_enc, "tier": tier_enc, "state": state_enc}, f)

    print(f"Saved salary_model.pkl + label_encoders.pkl -> {MODELS_DIR}")
    return model, {"role": role_enc, "tier": tier_enc, "state": state_enc}


def train_skill_value_model(df: pd.DataFrame):
    skill_cols = [c for c in df.columns if c.startswith("skill_")]
    model_df = df.dropna(subset=["ctc_lpa"]).copy()

    X = model_df[skill_cols]
    y = model_df["ctc_lpa"]

    reg = LinearRegression()
    reg.fit(X, y)

    base_salary = reg.intercept_
    premiums = pd.DataFrame({
        "skill": [c.replace("skill_", "").replace("_", " ").title() for c in skill_cols],
        "lpa_premium": reg.coef_,
    })
    premiums["pct_premium_vs_base"] = (premiums["lpa_premium"] / base_salary * 100).round(1)
    premiums = premiums.sort_values("lpa_premium", ascending=False)

    out_path = os.path.join(MODELS_DIR, "top_skills.csv")
    premiums.to_csv(out_path, index=False)
    print(f"Base salary (no skills detected): {base_salary:.1f} LPA")
    print(f"Saved skill premiums -> {out_path}")
    return premiums


def main():
    df = pd.read_csv(os.path.join(DATA_DIR, "cleaned_master.csv"))
    print(f"Loaded {len(df)} rows from cleaned_master.csv")

    train_salary_model(df)
    train_skill_value_model(df)


if __name__ == "__main__":
    main()
