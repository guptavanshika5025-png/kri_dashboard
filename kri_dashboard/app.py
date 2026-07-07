"""
Business KRI Dashboard
-----------------------
A Streamlit application to monitor Key Risk Indicators (KRIs):
  - Risk Exposure KRI
  - Compliance Breach KRI
  - Operational Loss Trend
  - Monthly Trends
  - Interactive Filters (Department / Region / Date range)
  - Plotly charts

Run with:  streamlit run app.py
"""

import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from data.generate_data import generate_kri_data

# --------------------------------------------------------------------------
# Page config
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Business KRI Dashboard",
    page_icon="⚠️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = "data/kri_data.csv"

# --------------------------------------------------------------------------
# Data loading (auto-generate if missing)
# --------------------------------------------------------------------------
@st.cache_data
def load_data():
    if not os.path.exists(DATA_PATH):
        os.makedirs("data", exist_ok=True)
        df = generate_kri_data()
        df.to_csv(DATA_PATH, index=False)
    else:
        df = pd.read_csv(DATA_PATH, parse_dates=["Date"])
    df["Date"] = pd.to_datetime(df["Date"])
    return df

df = load_data()

# --------------------------------------------------------------------------
# Sidebar - Interactive Filters
# --------------------------------------------------------------------------
st.sidebar.title("🔎 Filters")

departments = sorted(df["Department"].unique().tolist())
regions = sorted(df["Region"].unique().tolist())

selected_departments = st.sidebar.multiselect(
    "Department", options=departments, default=departments
)
selected_regions = st.sidebar.multiselect(
    "Region", options=regions, default=regions
)

min_date, max_date = df["Date"].min(), df["Date"].max()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date.date(), max_date.date()),
    min_value=min_date.date(),
    max_value=max_date.date(),
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date.date(), max_date.date()

risk_threshold = st.sidebar.slider(
    "Risk Exposure Alert Threshold ($'000)", 0, 1500, 700, step=50
)

st.sidebar.markdown("---")
st.sidebar.caption("Business KRI Dashboard • Built with Streamlit & Plotly")

# --------------------------------------------------------------------------
# Apply filters
# --------------------------------------------------------------------------
mask = (
    df["Department"].isin(selected_departments)
    & df["Region"].isin(selected_regions)
    & (df["Date"] >= pd.to_datetime(start_date))
    & (df["Date"] <= pd.to_datetime(end_date))
)
fdf = df.loc[mask].copy()

if fdf.empty:
    st.warning("No data matches the selected filters. Please adjust your filters.")
    st.stop()

# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
st.title("⚠️ Business KRI Dashboard")
st.caption("Key Risk Indicator monitoring across departments and regions")

# --------------------------------------------------------------------------
# KPI-style summary cards for each KRI
# --------------------------------------------------------------------------
monthly = (
    fdf.groupby(pd.Grouper(key="Date", freq="MS"))
    .agg(
        Risk_Exposure_KRI=("Risk_Exposure_KRI", "sum"),
        Compliance_Breach_KRI=("Compliance_Breach_KRI", "sum"),
        Operational_Loss_KRI=("Operational_Loss_KRI", "sum"),
    )
    .reset_index()
)

def delta_pct(series):
    if len(series) < 2 or series.iloc[-2] == 0:
        return None
    return (series.iloc[-1] - series.iloc[-2]) / series.iloc[-2] * 100

col1, col2, col3, col4 = st.columns(4)

latest_risk = monthly["Risk_Exposure_KRI"].iloc[-1] if not monthly.empty else 0
latest_breach = monthly["Compliance_Breach_KRI"].iloc[-1] if not monthly.empty else 0
latest_loss = monthly["Operational_Loss_KRI"].iloc[-1] if not monthly.empty else 0

d_risk = delta_pct(monthly["Risk_Exposure_KRI"])
d_breach = delta_pct(monthly["Compliance_Breach_KRI"])
d_loss = delta_pct(monthly["Operational_Loss_KRI"])

col1.metric(
    "💰 Risk Exposure KRI ($'000, latest month)",
    f"{latest_risk:,.0f}",
    f"{d_risk:+.1f}%" if d_risk is not None else "N/A",
    delta_color="inverse",
)
col2.metric(
    "🚨 Compliance Breach KRI (count, latest month)",
    f"{latest_breach:,.0f}",
    f"{d_breach:+.1f}%" if d_breach is not None else "N/A",
    delta_color="inverse",
)
col3.metric(
    "📉 Operational Loss KRI ($'000, latest month)",
    f"{latest_loss:,.0f}",
    f"{d_loss:+.1f}%" if d_loss is not None else "N/A",
    delta_color="inverse",
)

breaches_over_threshold = fdf[fdf["Risk_Exposure_KRI"] > risk_threshold].shape[0]
col4.metric(
    "🔴 Records Over Risk Threshold",
    f"{breaches_over_threshold}",
)

st.markdown("---")

# --------------------------------------------------------------------------
# Tabs for each KRI + trends
# --------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Risk Exposure KRI", "🚨 Compliance Breach KRI",
     "📉 Operational Loss Trend", "📈 Monthly Trends (All KRIs)"]
)

# --- Tab 1: Risk Exposure KRI ---
with tab1:
    st.subheader("Risk Exposure KRI Over Time")
    fig = px.line(
        monthly, x="Date", y="Risk_Exposure_KRI", markers=True,
        title="Monthly Risk Exposure ($'000)"
    )
    fig.add_hline(
        y=risk_threshold, line_dash="dash", line_color="red",
        annotation_text="Alert Threshold", annotation_position="top left"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Risk Exposure by Department")
    dept_risk = fdf.groupby("Department")["Risk_Exposure_KRI"].sum().reset_index()
    fig2 = px.bar(
        dept_risk.sort_values("Risk_Exposure_KRI", ascending=False),
        x="Department", y="Risk_Exposure_KRI", color="Department",
        title="Total Risk Exposure by Department"
    )
    st.plotly_chart(fig2, use_container_width=True)

# --- Tab 2: Compliance Breach KRI ---
with tab2:
    st.subheader("Compliance Breach KRI Over Time")
    fig3 = px.bar(
        monthly, x="Date", y="Compliance_Breach_KRI",
        title="Monthly Compliance Breaches (count)"
    )
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Compliance Breaches by Region")
    region_breach = fdf.groupby("Region")["Compliance_Breach_KRI"].sum().reset_index()
    fig4 = px.pie(
        region_breach, names="Region", values="Compliance_Breach_KRI",
        title="Share of Compliance Breaches by Region", hole=0.4
    )
    st.plotly_chart(fig4, use_container_width=True)

# --- Tab 3: Operational Loss Trend ---
with tab3:
    st.subheader("Operational Loss Trend")
    fig5 = px.area(
        monthly, x="Date", y="Operational_Loss_KRI",
        title="Monthly Operational Loss ($'000)"
    )
    st.plotly_chart(fig5, use_container_width=True)

    st.subheader("Operational Loss Heatmap (Department x Region)")
    heat_df = fdf.pivot_table(
        index="Department", columns="Region",
        values="Operational_Loss_KRI", aggfunc="sum"
    ).fillna(0)
    fig6 = px.imshow(
        heat_df, text_auto=".0f", aspect="auto",
        color_continuous_scale="Reds",
        title="Operational Loss by Department & Region"
    )
    st.plotly_chart(fig6, use_container_width=True)

# --- Tab 4: Monthly Trends (All KRIs combined) ---
with tab4:
    st.subheader("All KRIs — Combined Monthly Trend")
    fig7 = go.Figure()
    fig7.add_trace(go.Scatter(
        x=monthly["Date"], y=monthly["Risk_Exposure_KRI"],
        mode="lines+markers", name="Risk Exposure KRI"
    ))
    fig7.add_trace(go.Scatter(
        x=monthly["Date"], y=monthly["Compliance_Breach_KRI"],
        mode="lines+markers", name="Compliance Breach KRI", yaxis="y2"
    ))
    fig7.add_trace(go.Scatter(
        x=monthly["Date"], y=monthly["Operational_Loss_KRI"],
        mode="lines+markers", name="Operational Loss KRI"
    ))
    fig7.update_layout(
        title="Monthly Trend Comparison Across KRIs",
        yaxis=dict(title="Risk Exposure / Operational Loss ($'000)"),
        yaxis2=dict(title="Compliance Breach (count)", overlaying="y", side="right"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig7, use_container_width=True)

    st.subheader("Raw Filtered Data")
    st.dataframe(fdf.sort_values("Date", ascending=False), use_container_width=True)

    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Filtered Data as CSV",
        data=csv,
        file_name="filtered_kri_data.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption("Business KRI Dashboard | Data auto-generated for demo purposes | Streamlit + Plotly")
