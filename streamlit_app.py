import csv
from datetime import date
from pathlib import Path

import streamlit as st


DATA_FILE = Path(__file__).parent / "data" / "metrics.csv"

st.set_page_config(page_title="Delivery failure dashboard", layout="wide")
st.title("Delivery failure dashboard")
st.caption("By Manha Alom, Merik Zhang, and William McGonagle")


@st.cache_data
def load_metrics() -> list[dict]:
    with DATA_FILE.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        row["value"] = float(row["value"])
    return rows


metrics = load_metrics()
kpis = [row for row in metrics if row["metric"] == "kpi"]
ranking = sorted(
    (row for row in metrics if row["metric"] == "ranking"),
    key=lambda row: row["value"], reverse=True,
)
trend = sorted(
    (
        {"date": date.fromisoformat(row["label"]), "value": row["value"]}
        for row in metrics if row["metric"] == "trend"
    ),
    key=lambda row: row["date"],
)

if not kpis or not ranking or not trend:
    st.error("metrics.csv needs kpi, ranking, and trend rows.")
    st.stop()

st.sidebar.header("Explore the charts")
depot_names = [row["label"] for row in ranking]
selected_depots = st.sidebar.multiselect("Depots", depot_names, default=depot_names)
selected_dates = st.sidebar.date_input(
    "Tight-window trend dates",
    value=(trend[0]["date"], trend[-1]["date"]),
    min_value=trend[0]["date"],
    max_value=trend[-1]["date"],
)

left, right = st.columns(2)
with left:
    for kpi in kpis:
        st.metric(kpi["label"], f"{kpi['value']:.1f}%")
with right:
    top_two_share = 100 * sum(row["value"] for row in ranking[:2]) / sum(
        row["value"] for row in ranking
    )
    st.metric("Top two depots' share of redeliveries", f"{top_two_share:.1f}%")

st.subheader("Redelivery attempts by depot")
shown_depots = [row for row in ranking if row["label"] in selected_depots]
if shown_depots:
    st.bar_chart(shown_depots, x="label", y="value", x_label="Depot", y_label="Redelivery attempts")
    focused_depot = st.selectbox("Inspect a depot", [row["label"] for row in shown_depots])
    focused_count = next(row["value"] for row in shown_depots if row["label"] == focused_depot)
    st.caption(f"{focused_depot}: {focused_count:,.0f} redelivery attempts")
else:
    st.info("Select at least one depot to view this chart.")

st.subheader("Daily failure rate for tight delivery windows")
st.caption("Tight windows are 2 hours or less. The date control applies to this chart only.")
if len(selected_dates) == 2:
    shown_trend = [
        row for row in trend
        if selected_dates[0] <= row["date"] <= selected_dates[1]
    ]
    st.line_chart(shown_trend, x="date", y="value", x_label="Promised date", y_label="Failure rate (%)")
else:
    st.info("Select both a start and end date to view the trend.")

with st.expander("View exported metrics"):
    st.dataframe(metrics, hide_index=True, use_container_width=True)

st.caption("These figures come only from metrics.csv. Its separate summaries do not support recalculating the KPI or depot counts for a selected date.")
