"""Data loading and cleaning logic."""

from __future__ import annotations

import logging

import pandas as pd

from .config import CATEGORICAL_COLUMNS, NUMERIC_COLUMNS, REQUIRED_COLUMNS

logger = logging.getLogger(__name__)


def load_dataset(csv_path: str) -> pd.DataFrame:
    """Load dataset and validate expected schema."""
    df = pd.read_csv(csv_path)

    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Dataset is missing required columns: {missing_cols}. Expected columns: {REQUIRED_COLUMNS}"
        )

    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean data by handling nulls, dtypes, duplicates, and invalid rows."""
    cleaned = df.copy()
    initial_rows = len(cleaned)

    cleaned = cleaned.drop_duplicates()
    cleaned["trip_datetime"] = pd.to_datetime(cleaned["trip_datetime"], errors="coerce")

    for col in NUMERIC_COLUMNS:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    for col in CATEGORICAL_COLUMNS:
        if cleaned[col].isna().any():
            mode_value = cleaned[col].mode(dropna=True)
            cleaned[col] = cleaned[col].fillna(mode_value.iloc[0] if not mode_value.empty else "Unknown")

    for col in NUMERIC_COLUMNS:
        if cleaned[col].isna().any():
            cleaned[col] = cleaned[col].fillna(cleaned[col].median())

    cleaned = cleaned.dropna(subset=["trip_datetime"])

    cleaned = cleaned[
        (cleaned["fare_amount"] >= 0)
        & (cleaned["tip_amount"] >= 0)
        & (cleaned["distance_km"] > 0)
        & (cleaned["passenger_count"] > 0)
        & (cleaned["surge_multiplier"] > 0)
    ].copy()

    cleaned["revenue"] = (cleaned["fare_amount"] + cleaned["tip_amount"]).round(2)
    cleaned["date"] = cleaned["trip_datetime"].dt.date
    cleaned["hour"] = cleaned["trip_datetime"].dt.hour
    cleaned["weekday"] = cleaned["trip_datetime"].dt.day_name()
    cleaned["month"] = cleaned["trip_datetime"].dt.to_period("M").astype(str)

    final_rows = len(cleaned)
    logger.info("Data cleaned: %s -> %s rows", initial_rows, final_rows)

    return cleaned.reset_index(drop=True)
