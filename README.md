# First-attempt failure dashboard

A Streamlit dashboard for the supplied `metrics.csv` file. It shows the overall failure rate, location rankings, and daily rates.

## Run locally

```sh
uv sync
uv run streamlit run streamlit_app.py
```

The app reads `data/metrics.csv` relative to `streamlit_app.py`.
