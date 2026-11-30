# Delivery failure dashboard

A Streamlit dashboard focused on depot redeliveries, promised-window width, and first-attempt failure reasons. The sidebar filters by date, depot, window width, and customer type. The depot selector shows daily rates and failure reasons for one location.

## Run locally

```sh
uv sync
uv run streamlit run streamlit_app.py
```

The app reads `data/dashboard_metrics.csv` relative to `streamlit_app.py`. This file is an aggregate export from the synthetic March 2026 source data. It contains no package or customer identifiers.

## Refresh the dashboard data

The export uses `depots.csv`, `routes.csv`, `packages.csv`, `delivery_attempts.csv`, and `customers.csv`. Run:

```sh
python export_dashboard.py --source-dir /path/to/source-csvs
```

The SQL is in `dashboard_query.sql`. If the five tables are already loaded in the Colab notebook, use its `sql_df` helper instead:

```python
from pathlib import Path

dashboard = sql_df(Path("dashboard_query.sql").read_text())
dashboard.to_csv("dashboard_metrics.csv", index=False)
```

Copy the generated file to `data/dashboard_metrics.csv` in this repository. This replaces the earlier `export_dashboard_metrics(...)` call and gives Streamlit enough detail to recompute all charts when filters change.

The source CSVs yield 9,000 first attempts, 1,575 first-attempt failures, and 1,830 redelivery attempts. D03 and D05 account for 39.1% of redelivery attempts; `not_home` accounts for 46.2% of first-attempt failures. For promised windows of 2, 3, and 4 hours, the corresponding failure rates are 32.53%, 16.44%, and 13.99%. The 32.76% and 17.31% figures in the written conclusion do not reproduce from these five CSVs under this window definition, so the dashboard displays calculated values instead.
