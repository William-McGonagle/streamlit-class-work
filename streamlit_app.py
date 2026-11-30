import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

import streamlit as st


DATA_FILE = Path(__file__).parent / "data" / "dashboard_metrics.csv"
HOTSPOT_DEPOTS = {"D03", "D05"}

st.set_page_config(page_title="Delivery failure dashboard", layout="wide")
st.title("Delivery failure dashboard")
st.caption("By Manha Alom, Merik Zhang, and William McGonagle")


@st.cache_data
def load_data() -> list[dict]:
    with DATA_FILE.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        row["promised_date"] = date.fromisoformat(row["promised_date"])
        for column in (
            "window_hours", "first_attempts", "failed_first_attempts",
            "redelivery_attempts",
        ):
            row[column] = int(row[column])
    return rows


def totals(rows: list[dict]) -> tuple[int, int, int]:
    return (
        sum(row["first_attempts"] for row in rows),
        sum(row["failed_first_attempts"] for row in rows),
        sum(row["redelivery_attempts"] for row in rows),
    )


def percent(part: int, whole: int) -> float:
    return 100 * part / whole if whole else 0.0


def group_totals(rows: list[dict], key: str) -> list[dict]:
    groups = defaultdict(lambda: [0, 0, 0])
    for row in rows:
        counts = groups[row[key]]
        counts[0] += row["first_attempts"]
        counts[1] += row["failed_first_attempts"]
        counts[2] += row["redelivery_attempts"]
    return [
        {
            key: label,
            "first_attempts": counts[0],
            "failed_first_attempts": counts[1],
            "redelivery_attempts": counts[2],
            "failure_rate_pct": round(percent(counts[1], counts[0]), 2),
        }
        for label, counts in groups.items()
    ]


rows = load_data()
all_dates = sorted({row["promised_date"] for row in rows})
depot_options = sorted({row["depot_name"] for row in rows})
window_options = sorted({row["window_hours"] for row in rows})
customer_options = sorted({row["customer_type"] for row in rows})

st.sidebar.header("Filters")
selected_dates = st.sidebar.date_input(
    "Promised delivery dates", value=(all_dates[0], all_dates[-1]),
    min_value=all_dates[0], max_value=all_dates[-1],
)
selected_depots = st.sidebar.multiselect("Depots", depot_options, default=depot_options)
selected_windows = st.sidebar.multiselect(
    "Promised window (hours)", window_options, default=window_options,
)
selected_customers = st.sidebar.multiselect(
    "Customer type", customer_options, default=customer_options,
)

if len(selected_dates) != 2:
    st.info("Select both a start and end date.")
    st.stop()

filtered = [
    row for row in rows
    if selected_dates[0] <= row["promised_date"] <= selected_dates[1]
    and row["depot_name"] in selected_depots
    and row["window_hours"] in selected_windows
    and row["customer_type"] in selected_customers
]
if not filtered:
    st.info("No records match these filters.")
    st.stop()

attempts, failures, redeliveries = totals(filtered)
hotspot_redeliveries = sum(
    row["redelivery_attempts"] for row in filtered
    if row["depot_id"] in HOTSPOT_DEPOTS
)
not_home = sum(
    row["failed_first_attempts"] for row in filtered
    if row["failure_reason"] == "not_home"
)
tight = [row for row in filtered if row["window_hours"] <= 2]
tight_attempts, tight_failures, _ = totals(tight)

st.caption(f"{attempts:,} first attempts · {failures:,} failures · {redeliveries:,} redelivery attempts in the selected cohort")
c1, c2, c3, c4 = st.columns(4)
c1.metric("First-attempt failure rate", f"{percent(failures, attempts):.1f}%")
c2.metric("D03 + D05 share of redeliveries", f"{percent(hotspot_redeliveries, redeliveries):.1f}%")
c3.metric("Tight-window failure rate", f"{percent(tight_failures, tight_attempts):.1f}%" if tight_attempts else "—")
c4.metric("Failures caused by not home", f"{percent(not_home, failures):.1f}%")

st.subheader("Where redeliveries concentrate")
depot_summary = sorted(
    group_totals(filtered, "depot_name"),
    key=lambda row: row["redelivery_attempts"], reverse=True,
)
st.bar_chart(depot_summary, x="depot_name", y="redelivery_attempts", x_label="Depot", y_label="Redelivery attempts")
st.dataframe(depot_summary, hide_index=True, use_container_width=True)
st.caption("Pilot a scheduling review at D03 and D05. Target: each depot's first-attempt failure rate below the 17.5% full-network baseline within 90 days.")

st.subheader("Promised-window comparison")
window_summary = sorted(group_totals(filtered, "window_hours"), key=lambda row: row["window_hours"])
for row in window_summary:
    row["window_label"] = f"{row['window_hours']} hours"
st.bar_chart(window_summary, x="window_label", y="failure_rate_pct", x_label="Promised window", y_label="First-attempt failure rate (%)")
st.dataframe(window_summary, hide_index=True, use_container_width=True)
st.caption("Tight means a promised window of 2 hours or less; compare the 2-, 3-, and 4-hour groups above.")
st.caption("Pilot wider delivery windows. Target: tight-window failure rate below 25% within 60 days.")

st.subheader("Why first attempts fail")
reason_summary = sorted(
    (
        {"reason": row["failure_reason"], "failures": row["failed_first_attempts"]}
        for row in group_totals(filtered, "failure_reason")
        if row["failure_reason"] != "delivered"
    ),
    key=lambda row: row["failures"], reverse=True,
)
st.bar_chart(reason_summary, x="reason", y="failures", x_label="Failure reason", y_label="Failed first attempts")
st.caption("Pilot pre-arrival notifications. Target: 20% fewer not-home failures within 60 days.")

st.subheader("Depot drill-down")
focused_depot = st.selectbox("Inspect a depot", [row["depot_name"] for row in depot_summary])
depot_rows = [row for row in filtered if row["depot_name"] == focused_depot]
daily_summary = sorted(group_totals(depot_rows, "promised_date"), key=lambda row: row["promised_date"])
left, right = st.columns(2)
with left:
    st.markdown("**Daily failure rate**")
    st.line_chart(daily_summary, x="promised_date", y="failure_rate_pct", x_label="Promised date", y_label="Failure rate (%)")
with right:
    st.markdown("**Failure reasons**")
    depot_reasons = [
        {"reason": row["failure_reason"], "failures": row["failed_first_attempts"]}
        for row in group_totals(depot_rows, "failure_reason")
        if row["failure_reason"] != "delivered"
    ]
    st.bar_chart(depot_reasons, x="reason", y="failures", x_label="Reason", y_label="Failed first attempts")

with st.expander("View filtered aggregate data"):
    st.dataframe(filtered, hide_index=True, use_container_width=True)

st.info("These are March 2026 synthetic data. The charts show associations, not proof that the proposed changes will cause improvement. Redelivery cost is not available in the source data.")
