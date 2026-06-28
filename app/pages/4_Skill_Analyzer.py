import os
import sys

import streamlit as st
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(ROOT)

st.set_page_config(page_title="Skill Analyzer", page_icon="🧠", layout="wide")
st.title("🧠 Skill Analyzer")
st.caption("Dictionary-based keyword extraction over job descriptions, fed into a Linear Regression to estimate each skill's pay premium.")

skills_path = os.path.join(ROOT, "models", "top_skills.csv")
if not os.path.exists(skills_path):
    st.error("No skill premium file found. Run `python scripts/04_train_models.py` first.")
    st.stop()

df = pd.read_csv(skills_path).sort_values("lpa_premium", ascending=False)

col1, col2 = st.columns([2, 1])
with col1:
    st.bar_chart(df.set_index("skill")["lpa_premium"])
with col2:
    st.dataframe(
        df.rename(columns={"skill": "Skill", "lpa_premium": "LPA Premium", "pct_premium_vs_base": "% vs Base"}),
        use_container_width=True, hide_index=True,
    )

st.caption(
    "A negative premium just means that skill, on its own in this sample, correlates with slightly lower-paying "
    "listings than the role's base rate — not that the skill itself reduces pay. With more listings and a richer "
    "feature set (seniority, company size, etc.) these estimates would tighten up considerably."
)
