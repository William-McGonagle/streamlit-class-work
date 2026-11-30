import csv
from datetime import date
from pathlib import Path

import streamlit as st


DATA_FILE = Path(__file__).parent / "data" / "metrics.csv"

st.set_page_config(page_title="First-attempt failure dashboard", layout="wide")
st.title("First-attempt failure dashboard")
st.caption("Failure rates from metrics.csv. All values are percentages.")


@st.cache_data
def load_metrics() -> list[dict]:
    with DATA_FILE.open(newline="", encoding="utf-8") as file:
        return [
            {**row, "value": float(row["value"])}
            for row in csv.DictReader(file)
        ]


metrics = load_metrics()
kpi = next((row for row in metrics if row["metric"] == "kpi"), None)
ranking = [row for row in metrics if row["metric"] == "ranking"]
trend = sorted(
    (
        {"date": date.fromisoformat(row["label"]), "value": row["value"]}
        for row in metrics
        if row["metric"] == "trend"
    ),
    key=lambda row: row["date"],
)

if kpi:
    st.metric(kpi["label"], f"{kpi['value']:.1f}%")

left, right = st.columns(2)
with left:
    st.subheader("Failure rate by location")
    st.bar_chart(ranking, x="label", y="value", x_label="Location", y_label="Failure rate (%)")

with right:
    st.subheader("Daily failure rate")
    st.line_chart(trend, x="date", y="value", x_label="Date", y_label="Failure rate (%)")

with st.expander("View source data"):
    st.dataframe(metrics, hide_index=True, use_container_width=True)
