# Uber/Airbnb Data Analysis (Production-Refactored)

## What Changed

This refactor improves maintainability and production-readiness by introducing a modular package structure, central config, cached data loading, logging, version-pinned dependencies, and baseline tests.

## Project Structure

```text
.
├── app.py
├── utils.py
├── requirements.txt
├── .gitignore
├── README.md
├── data/
│   └── uber_airbnb_sample.csv
├── notebooks/
│   └── analysis_notes.md
├── src/
│   └── uber_airbnb_analysis/
│       ├── __init__.py
│       ├── analytics.py
│       ├── config.py
│       ├── data_processing.py
│       └── visualizations.py
└── tests/
    └── test_data_processing.py
```

## Best Practices Added

- Separation of concerns:
  - `data_processing.py`: loading and cleaning
  - `analytics.py`: aggregations/KPIs/insights
  - `visualizations.py`: chart generation
  - `config.py`: constants and app config
- Backward compatibility via `utils.py` re-export layer
- Streamlit caching with `@st.cache_data` to avoid redundant recomputation
- Structured logging for failure diagnostics
- Type hints and concise docstrings
- Dependency pinning in `requirements.txt`
- Baseline tests for critical data logic

## Dashboard Features

- Sidebar filters:
  - Date range
  - Pickup location
- KPI cards:
  - Total revenue
  - Total trips
  - Average revenue per trip
  - Average distance
- 7 charts:
  - Trips by hour
  - Daily revenue trend
  - Top pickup locations
  - Revenue by weekday
  - Distance distribution
  - Correlation heatmap
  - Platform mix
- Business insights generated from filtered data

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Test

```bash
pip install pytest
pytest -q
```

## Expected CSV Schema

- `trip_id`
- `trip_datetime`
- `pickup_location`
- `dropoff_location`
- `fare_amount`
- `tip_amount`
- `surge_multiplier`
- `distance_km`
- `passenger_count`
- `platform`
