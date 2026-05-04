"""Centralized configuration and constants."""

from __future__ import annotations

from dataclasses import dataclass

REQUIRED_COLUMNS = [
    "trip_id",
    "trip_datetime",
    "pickup_location",
    "dropoff_location",
    "fare_amount",
    "tip_amount",
    "surge_multiplier",
    "distance_km",
    "passenger_count",
    "platform",
]

NUMERIC_COLUMNS = [
    "fare_amount",
    "tip_amount",
    "surge_multiplier",
    "distance_km",
    "passenger_count",
]

CATEGORICAL_COLUMNS = ["pickup_location", "dropoff_location", "platform"]

WEEKDAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


@dataclass(frozen=True)
class AppConfig:
    """Runtime app settings."""

    default_data_path: str = "data/uber_airbnb_sample.csv"
    page_title: str = "Uber/Airbnb Analytics Dashboard"
