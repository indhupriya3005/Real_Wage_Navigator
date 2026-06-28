import os
import sys

import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from scripts import config as cfg
from scripts import tax_utils

st.set_page_config(page_title="Real-Wage Calculator", page_icon="🧮", layout="wide")
st.title("🧮 Real-Wage Calculator")
st.caption("Enter your offer. We'll work out tax, EPF, and professional tax, then adjust for cost of living.")

cities_sorted = sorted(cfg.CITY_REFERENCE.keys(), key=lambda c: cfg.CITY_REFERENCE[c][1])

left, right = st.columns([1, 2])
with left:
    ctc_lpa = st.number_input("Annual CTC (₹ Lakhs)", min_value=1.0, value=12.0, step=0.5)
    role = st.selectbox("Role", list(cfg.TARGET_ROLES))
    city = st.selectbox("City", cities_sorted, index=cities_sorted.index("Bengaluru"))
    state, tier, col_index = cfg.CITY_REFERENCE[city]
    st.caption(f"📍 {city}, {state} — HRA Tier {tier} — Cost-of-living index {col_index} (national avg = 100)")

ctc_annual = ctc_lpa * 100_000
b = tax_utils.ctc_breakdown(ctc_annual, state)
rwi = tax_utils.real_wage_index(b["net_monthly"], col_index)

with right:
    st.subheader("Pay Ledger — Annual Breakdown")
    rows = [
        ("Gross CTC", b["ctc_annual"], False),
        ("Employer EPF contribution (not cash)", -b["employer_epf"], True),
        ("Gratuity accrual (not cash)", -b["gratuity"], True),
        ("Gross taxable salary", b["gross_taxable"], False),
        ("Income tax (new regime + cess)", -b["income_tax"], True),
        ("Employee EPF deduction", -b["employee_epf"], True),
        (f"Professional tax ({state})", -b["professional_tax"], True),
    ]
    for label, val, is_sub in rows:
        sign = "–" if is_sub else ""
        st.markdown(f"<div style='display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #eee;'>"
                    f"<span>{label}</span><span style='font-family:monospace;{'color:#A8332A;' if is_sub else ''}'>"
                    f"{sign} ₹{abs(val):,.0f}</span></div>", unsafe_allow_html=True)

    m1, m2 = st.columns(2)
    m1.metric("Net take-home / year", f"₹{b['net_annual']:,.0f}")
    m2.metric("Net take-home / month", f"₹{b['net_monthly']:,.0f}")

    st.divider()
    st.subheader("Real-Wage Index")
    st.metric(
        f"Purchasing power at {city}'s cost of living",
        f"{(100 * 100 / col_index):.0f} (national avg = 100)",
        help="How far your take-home stretches here, relative to the national average city.",
    )
    st.caption(
        f"Adjusted for {city}'s cost-of-living index of {col_index}, your ₹{b['net_monthly']:,.0f}/month "
        f"behaves like ₹{rwi:,.0f}/month at the national average cost of living."
    )

st.divider()
st.subheader("Same take-home, every city")
st.caption("Holding your exact net take-home fixed, here's what it's worth (real purchasing power) if you carried it to every other tracked city.")

import pandas as pd
comp_rows = []
for c, (s, t, ci) in cfg.CITY_REFERENCE.items():
    equiv = tax_utils.equivalent_value_in_city(b["net_monthly"], col_index, ci)
    comp_rows.append({"City": c, "State": s, "Tier": t, "COL Index": ci, "Equivalent monthly value (₹)": round(equiv)})
comp_df = pd.DataFrame(comp_rows).sort_values("COL Index")
st.bar_chart(comp_df.set_index("City")["Equivalent monthly value (₹)"])
st.dataframe(comp_df, use_container_width=True, hide_index=True)
