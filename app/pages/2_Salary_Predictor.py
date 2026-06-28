import os
import sys
import pickle

import streamlit as st
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(ROOT)
from scripts import config as cfg

st.set_page_config(page_title="Salary Predictor", page_icon="🤖", layout="wide")
st.title("🤖 ML Salary Predictor")
st.caption("A Random Forest Regressor trained on Role + City Tier + State from the cleaned, merged dataset.")

MODELS_DIR = os.path.join(ROOT, "models")
model_path = os.path.join(MODELS_DIR, "salary_model.pkl")
enc_path = os.path.join(MODELS_DIR, "label_encoders.pkl")

if not (os.path.exists(model_path) and os.path.exists(enc_path)):
    st.error("No trained model found. Run `python scripts/04_train_models.py` first (after running scripts 01-03).")
    st.stop()

with open(model_path, "rb") as f:
    model = pickle.load(f)
with open(enc_path, "rb") as f:
    encoders = pickle.load(f)

role_enc, tier_enc, state_enc = encoders["role"], encoders["tier"], encoders["state"]

col1, col2 = st.columns(2)
with col1:
    role = st.selectbox("Role", sorted(role_enc.classes_))
    city = st.selectbox("City", sorted(cfg.CITY_REFERENCE.keys()))

state, tier, col_index = cfg.CITY_REFERENCE[city]

try:
    role_code = role_enc.transform([role])[0]
    tier_code = tier_enc.transform([tier])[0]
    state_code = state_enc.transform([state])[0]
    X = pd.DataFrame([[role_code, tier_code, state_code]], columns=["role_enc", "tier_enc", "state_enc"])
    pred_lpa = model.predict(X)[0]

    with col2:
        st.metric(f"Predicted fair-market CTC — {role} in {city}", f"₹{pred_lpa:.1f} LPA")
        st.caption(f"{city}, {state} — HRA Tier {tier}")

    st.divider()
    st.subheader("Where this role sits across city tiers")
    rows = []
    for t in ["X", "Y", "Z"]:
        try:
            t_code = tier_enc.transform([t])[0]
            Xt = pd.DataFrame([[role_code, t_code, state_code]], columns=["role_enc", "tier_enc", "state_enc"])
            rows.append({"Tier": t, "Predicted CTC (LPA)": round(model.predict(Xt)[0], 1)})
        except ValueError:
            continue
    st.bar_chart(pd.DataFrame(rows).set_index("Tier"))

except ValueError as e:
    st.warning(f"This combination wasn't seen enough in the training data to predict confidently: {e}")

st.divider()
st.caption(
    "Model trained on synthetic/sample data unless you've run the pipeline with a live Adzuna India key. "
    "Re-run scripts/01-04 after adding real listings to retrain on live data."
)
