import streamlit as st

st.set_page_config(
    page_title="Real-Wage Navigator — India",
    page_icon="🪙",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🪙 The Real-Wage Career Calculator — India Edition")
st.subheader("A Data Science Approach to Finding Your True Purchasing Power")
st.divider()

col1, col2 = st.columns([2, 1])
with col1:
    st.markdown("""
    ### 📖 The Problem: The "₹12 LPA Illusion"
    Two offers, same headline CTC, very different lives: **₹12 LPA in Mumbai**
    and **₹12 LPA in Bhubaneswar** are not the same offer once tax, EPF,
    professional tax, and cost of living are factored in.

    Job boards show you the **CTC** — the gross number on the offer letter.
    They don't show you the **Real Purchasing Power** of that number once it
    lands in your bank account and meets your city's rent.

    ### 💡 The Solution
    This app scrapes job listings, joins them with state labour data and
    city-level cost of living, runs them through India's actual tax rules,
    and trains a model to predict the *true* market value of a role —
    city by city.
    """)

st.divider()
st.header("🛠️ How It Works: The Data Pipeline")
st.caption("Three data sources, merged into one analytical engine — same architecture as the original project, rebuilt for Indian sources and Indian tax law.")

c1, c2, c3, c4, c5 = st.columns([1, 0.2, 1, 0.2, 1])
with c1:
    st.markdown("#### 📥 1. Ingestion")
    st.success("**Adzuna India API**")
    st.caption("Live job listings (or synthetic sample data if no key is set)")
    st.success("**PLFS / MoSPI**")
    st.caption("State-wise unemployment (static bulletin table)")
    st.success("**Numbeo + HRA Tiers**")
    st.caption("City cost-of-living index, Tier X/Y/Z")
with c2:
    st.markdown("<h1 style='text-align:center;color:grey;'>➔</h1>", unsafe_allow_html=True)
with c3:
    st.markdown("#### ⚙️ 2. Processing")
    st.warning("**ETL Pipeline**")
    st.caption("• City alias matching (Bengaluru/Bangalore...)")
    st.caption("• City-tier-level imputation")
    st.caption("• New-regime tax + EPF + professional tax engine")
    st.caption("• Real-Wage Index calculation")
with c4:
    st.markdown("<h1 style='text-align:center;color:grey;'>➔</h1>", unsafe_allow_html=True)
with c5:
    st.markdown("#### 🚀 3. Application")
    st.error("**This Dashboard**")
    st.caption("• Real-wage calculator")
    st.caption("• Salary prediction (ML)")
    st.caption("• City purchasing-power map")
    st.caption("• Skill valuation")

st.divider()
st.header("🌟 Key Features")
f1, f2, f3 = st.columns(3)
with f1:
    st.markdown("### 🧮 Real-Wage Calculator")
    st.write("Enter a CTC, role and city — get a full pay ledger (tax, EPF, professional tax) and a cost-of-living-adjusted **Real-Wage Index**.")
with f2:
    st.markdown("### 🤖 ML Salary Predictor")
    st.write("A **Random Forest Regressor** trained on Role + City Tier + State, predicting fair-market CTC for any role across India.")
with f3:
    st.markdown("### 🗺️ City Purchasing-Power Map")
    st.write("See where your exact take-home goes furthest, plotted across 30 Indian cities.")

st.divider()
st.markdown("""
<div style="text-align:center;color:grey;">
<i>India edition — same architecture, Indian sources, Indian tax law. See the sidebar for the calculator, predictor, and city map.</i>
</div>
""", unsafe_allow_html=True)

st.warning(
    "⚠️ **Disclaimer:** Tax, EPF, professional tax, and cost-of-living figures here are "
    "simplified, illustrative approximations (new tax regime, FY2025-26/26-27 slabs). "
    "Not a substitute for a chartered accountant or financial advisor."
)
