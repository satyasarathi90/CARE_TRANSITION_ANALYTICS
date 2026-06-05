from __future__ import annotations

import os
import sys
import tempfile

import pandas as pd
import plotly.express as px
import streamlit as st

from src.config import ALERT_THRESHOLDS


ROOT_DIR = os.path.dirname(__file__)
sys.path.insert(0, ROOT_DIR)

from src.analytics import compute_kpis
from src.backlog import detect_backlog_periods
from src.data_loader import load_dataset


st.set_page_config(page_title="Care Transition Efficiency Analytics", layout="wide")

st.title("Care Transition Efficiency & Placement Outcome Analytics")

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# Allow upload or default CSV from data/
uploaded = st.sidebar.file_uploader("Upload dataset CSV", type=["csv"])

default_csv = None
for name in ["dataset.csv", "uac_dataset.csv", "data.csv"]:
    p = os.path.join(DATA_DIR, name)
    if os.path.exists(p):
        default_csv = p
        break

# Prefer uploaded file; otherwise fall back to default CSV in data/
csv_source = None
if uploaded is not None:
    csv_source = uploaded
elif default_csv is not None:
    csv_source = default_csv

if csv_source is None:
    st.info("Add a CSV to the `data/` folder as `dataset.csv`, or upload one in the sidebar.")
    st.stop()

# Load data
if isinstance(csv_source, str):
    df_raw = load_dataset(csv_source)
else:
    # UploadedFile -> normalize via our loader.
    # Use .getvalue() (works across Streamlit versions) and write to temp CSV.
    tmp_path = os.path.join(DATA_DIR, "_uploaded_dataset.csv")
    with open(tmp_path, "wb") as f:
        f.write(csv_source.getvalue())
    df_raw = load_dataset(tmp_path)

# Date range selection
min_date = df_raw["Date"].min().date()
max_date = df_raw["Date"].max().date()

start_date, end_date = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

mask = (df_raw["Date"].dt.date >= start_date) & (df_raw["Date"].dt.date <= end_date)
df = df_raw.loc[mask].copy().sort_values("Date")

if df.empty:
    st.warning("No data in the selected date range.")
    st.stop()

kpis = compute_kpis(df)

# KPI panels
c1, c2, c3 = st.columns(3)

latest = kpis.iloc[-1]

with c1:
    st.metric(
        "Transfer Efficiency Ratio",
        value=f"{latest['transfer_efficiency_ratio']:.3f}" if pd.notna(latest["transfer_efficiency_ratio"]) else "NA",
    )
with c2:
    st.metric(
        "Discharge Effectiveness Index",
        value=f"{latest['discharge_effectiveness_index']:.3f}" if pd.notna(latest["discharge_effectiveness_index"]) else "NA",
    )
with c3:
    st.metric(
        "Pipeline Throughput Rate",
        value=f"{latest['pipeline_throughput_rate']:.3f}" if pd.notna(latest["pipeline_throughput_rate"]) else "NA",
    )

# Flow visualization (active counts)
st.subheader("Care pipeline flow (active counts)")

flow_df = kpis[["Date", "Children in HHS Care", "Children in CBP custody"]].rename(
    columns={"Children in CBP custody": "CBP Active", "Children in HHS Care": "HHS Active"}
)


fig_flow = px.line(flow_df, x="Date", y=["CBP Active", "HHS Active"], markers=False)
fig_flow.update_layout(legend_title_text="Stage")
st.plotly_chart(fig_flow, use_container_width=True)

# Efficiency charts
st.subheader("Efficiency & outcome metrics over time")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Transfer Efficiency", "Discharge Effectiveness", "Throughput", "Backlog & Stability"]
)

with tab1:
    fig = px.line(kpis, x="Date", y="transfer_efficiency_ratio")
    fig.update_yaxes(title_text="Transfers / CBP Active")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    fig = px.line(kpis, x="Date", y="discharge_effectiveness_index")
    fig.update_yaxes(title_text="Discharges / HHS Active")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    fig = px.line(kpis, x="Date", y="pipeline_throughput_rate")
    fig.update_yaxes(title_text="Total Exits / Total Entries")
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    fig = px.line(kpis, x="Date", y="backlog_accumulation_rate")
    fig.update_yaxes(title_text="Backlog Accumulation Rate (heuristic)")
    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.line(kpis, x="Date", y="outcome_stability_score")
    fig2.update_yaxes(title_text="Outcome Stability Score (1=stable)")
    st.plotly_chart(fig2, use_container_width=True)

# Bottleneck / backlog detection
st.subheader("Bottleneck detection (sustained backlog accumulation)")

# Threshold-based alerts (latest day)
latest_row = latest

alert_transfer = pd.notna(latest_row["transfer_efficiency_ratio"]) and latest_row["transfer_efficiency_ratio"] < ALERT_THRESHOLDS["transfer_efficiency_min"]
alert_discharge = pd.notna(latest_row["discharge_effectiveness_index"]) and latest_row["discharge_effectiveness_index"] < ALERT_THRESHOLDS["discharge_effectiveness_min"]
alert_stability = pd.notna(latest_row["outcome_stability_score"]) and latest_row["outcome_stability_score"] < ALERT_THRESHOLDS["outcome_stability_min"]

# backlog_accumulation_rate is a heuristic signal; treat higher values as worse.
alert_backlog = pd.notna(latest_row["backlog_accumulation_rate"]) and latest_row["backlog_accumulation_rate"] > ALERT_THRESHOLDS["backlog_accumulation_max"]

any_alert = alert_transfer or alert_discharge or alert_stability or alert_backlog
if any_alert:
    st.error("Threshold alert triggered on latest date (risk of slowdown/backlog/outcome instability).")
    cA, cB = st.columns(2)
    with cA:
        if alert_transfer:
            st.warning(f"Transfer Efficiency Ratio below min: {latest_row['transfer_efficiency_ratio']:.3f}")
        if alert_discharge:
            st.warning(f"Discharge Effectiveness Index below min: {latest_row['discharge_effectiveness_index']:.3f}")
    with cB:
        if alert_backlog:
            st.warning(f"Backlog Accumulation Rate above max: {latest_row['backlog_accumulation_rate']:.3f}")
        if alert_stability:
            st.warning(f"Outcome Stability Score below min: {latest_row['outcome_stability_score']:.3f}")
else:
    st.success("Latest day does not breach current threshold alerts.")

backlog_periods = detect_backlog_periods(kpis)


if backlog_periods.empty:
    st.success("No sustained backlog accumulation periods detected in this range.")
else:
    st.dataframe(backlog_periods)
    fig = px.area(kpis, x="Date", y="backlog_accumulation_rate", title="Backlog severity signal")
    st.plotly_chart(fig, use_container_width=True)

# Weekday vs weekend
st.subheader("Temporal patterns")

avg = (
    kpis.groupby("is_weekend")[["transfer_efficiency_ratio", "discharge_effectiveness_index"]]
    .mean()
    .reset_index()
    .rename(columns={"is_weekend": "Weekend"})
)

fig3 = px.bar(avg, x="Weekend", y="transfer_efficiency_ratio", barmode="group")
fig3.update_yaxes(title_text="Avg Transfer Efficiency Ratio")
st.plotly_chart(fig3, use_container_width=True)

fig4 = px.bar(avg, x="Weekend", y="discharge_effectiveness_index", barmode="group")
fig4.update_yaxes(title_text="Avg Discharge Effectiveness Index")
st.plotly_chart(fig4, use_container_width=True)

