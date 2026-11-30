# Delivery failure dashboard

This Streamlit app reads only `data/metrics.csv`, exported by the team's Colab notebook with `export_dashboard_metrics(...)`. The CSV has three columns: `metric`, `label`, and `value`, with `kpi`, `ranking`, and `trend` rows.

```sh
uv sync
uv run streamlit run streamlit_app.py
```

After rerunning the notebook cell, copy its `dashboard_data/metrics.csv` output to `data/metrics.csv` in this repository. The sidebar lets readers choose how many depots to show and a date range for the tight-window trend. Those controls affect their respective charts; the exported summaries do not contain the detail needed for linked filters.
