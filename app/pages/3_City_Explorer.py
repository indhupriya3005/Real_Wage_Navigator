import os
import sys

import streamlit as st
import pandas as pd
import pydeck as pdk

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from scripts import config as cfg

st.set_page_config(page_title="City Explorer", page_icon="🗺️", layout="wide")
st.title("🗺️ City Explorer")
st.caption("Cost-of-living index and HRA tier across 30 Indian cities. Bubble size = cost-of-living index.")

rows = []
for city, (state, tier, col_index) in cfg.CITY_REFERENCE.items():
    lat, lon = cfg.CITY_COORDS[city]
    rows.append({"city": city, "state": state, "tier": tier, "col_index": col_index, "lat": lat, "lon": lon})
df = pd.DataFrame(rows)

tier_colors = {"X": [31, 111, 107], "Y": [59, 91, 165], "Z": [156, 107, 18]}
df["color"] = df["tier"].map(tier_colors)

layer = pdk.Layer(
    "ScatterplotLayer",
    data=df,
    get_position="[lon, lat]",
    get_radius="col_index * 800",
    get_fill_color="color",
    pickable=True,
    opacity=0.6,
)
view_state = pdk.ViewState(latitude=22.5, longitude=80, zoom=4.2)
st.pydeck_chart(pdk.Deck(
    layers=[layer],
    initial_view_state=view_state,
    tooltip={"html": "<b>{city}</b>, {state}<br/>Tier {tier} — COL index {col_index}"},
))

st.divider()
tier_filter = st.multiselect("Filter by tier", ["X", "Y", "Z"], default=["X", "Y", "Z"])
st.dataframe(
    df[df["tier"].isin(tier_filter)][["city", "state", "tier", "col_index"]]
      .sort_values("col_index", ascending=False)
      .rename(columns={"city": "City", "state": "State", "tier": "Tier", "col_index": "Cost-of-Living Index"}),
    use_container_width=True, hide_index=True,
)
