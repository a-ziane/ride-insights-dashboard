"""Basic tests for data processing and analytics behavior."""

from __future__ import annotations

import pandas as pd

from src.uber_airbnb_analysis.analytics import kpi_summary
from src.uber_airbnb_analysis.data_processing import clean_data, load_dataset


def test_load_dataset_has_required_columns() -> None:
    df = load_dataset("data/uber_airbnb_sample.csv")
    assert "trip_id" in df.columns
    assert "trip_datetime" in df.columns


def test_clean_data_generates_derived_fields() -> None:
    raw = pd.DataFrame(
        {
            "trip_id": ["a", "a", "b"],
            "trip_datetime": ["2025-01-01 08:00:00", "2025-01-01 08:00:00", "bad date"],
            "pickup_location": ["Downtown", "Downtown", "Midtown"],
            "dropoff_location": ["Airport", "Airport", "Suburb"],
            "fare_amount": [10, 10, 20],
            "tip_amount": [2, 2, 3],
            "surge_multiplier": [1.0, 1.0, 1.2],
            "distance_km": [5, 5, 10],
            "passenger_count": [1, 1, 2],
            "platform": ["Uber", "Uber", "Airbnb"],
        }
    )

    cleaned = clean_data(raw)
    assert len(cleaned) == 1
    assert "revenue" in cleaned.columns
    assert "hour" in cleaned.columns


def test_kpi_summary_values() -> None:
    df = load_dataset("data/uber_airbnb_sample.csv")
    cleaned = clean_data(df)
    kpis = kpi_summary(cleaned)
    assert kpis["total_trips"] > 0
    assert kpis["total_revenue"] > 0
