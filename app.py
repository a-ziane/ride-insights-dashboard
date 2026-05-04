"""Streamlit entrypoint for Uber/Airbnb analytics dashboard."""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
import streamlit as st

from src.uber_airbnb_analysis import (
    business_insights,
    clean_data,
    create_visualizations,
    kpi_summary,
    load_dataset,
)
from src.uber_airbnb_analysis.config import AppConfig

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger(__name__)

config = AppConfig()
st.set_page_config(page_title=config.page_title, layout="wide")


@st.cache_data(show_spinner=False)
def load_and_clean_local(csv_path: str) -> pd.DataFrame:
    """Load local CSV and return cleaned data with Streamlit caching."""
    return clean_data(load_dataset(csv_path))


@st.cache_data(show_spinner=False)
def clean_uploaded(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Clean uploaded data with Streamlit caching."""
    return clean_data(raw_df)


def parse_date_range(selected_dates: Any) -> tuple:
    """Normalize Streamlit date_input value to a start/end tuple."""
    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        return selected_dates
    return selected_dates, selected_dates


def main() -> None:
    st.title("Uber/Airbnb Dataset Analysis Dashboard")
    st.caption("Production-ready EDA dashboard with quality checks, KPIs, trends, and demand analytics.")

    st.sidebar.header("Data Input")
    uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])

    try:
        if uploaded_file is not None:
            raw_df = pd.read_csv(uploaded_file)
            df = clean_uploaded(raw_df)
        else:
            df = load_and_clean_local(config.default_data_path)
    except Exception as exc:
        logger.exception("Dataset load/clean failure")
        st.error(f"Failed to process dataset: {exc}")
        st.stop()

    if df.empty:
        st.warning("No valid rows remain after cleaning. Please verify source data quality.")
        st.stop()

    st.sidebar.header("Filters")
    min_date = df["trip_datetime"].min().date()
    max_date = df["trip_datetime"].max().date()
    selected_dates = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    start_date, end_date = parse_date_range(selected_dates)

    all_locations = sorted(df["pickup_location"].dropna().unique().tolist())
    selected_locations = st.sidebar.multiselect("Pickup locations", options=all_locations, default=all_locations)

    filtered_df = df[
        (df["trip_datetime"].dt.date >= start_date)
        & (df["trip_datetime"].dt.date <= end_date)
        & (df["pickup_location"].isin(selected_locations))
    ].copy()

    if filtered_df.empty:
        st.warning("No rows match current filters. Expand date range or pickup locations.")
        st.stop()

    kpis = kpi_summary(filtered_df)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Revenue", f"${kpis['total_revenue']:,.2f}")
    c2.metric("Total Trips", f"{kpis['total_trips']:,}")
    c3.metric("Avg Revenue / Trip", f"${kpis['avg_trip_revenue']:,.2f}")
    c4.metric("Avg Distance (km)", f"{kpis['avg_distance']:.2f}")

    figures = create_visualizations(filtered_df)

    row1_col1, row1_col2 = st.columns(2)
    with row1_col1:
        st.subheader("Peak Hours")
        st.pyplot(figures["peak_hours"], use_container_width=True)
    with row1_col2:
        st.subheader("Revenue Trend")
        st.pyplot(figures["revenue_trend"], use_container_width=True)

    row2_col1, row2_col2 = st.columns(2)
    with row2_col1:
        st.subheader("Location Demand")
        st.pyplot(figures["location_demand"], use_container_width=True)
    with row2_col2:
        st.subheader("Revenue by Weekday")
        st.pyplot(figures["weekday_revenue"], use_container_width=True)

    row3_col1, row3_col2 = st.columns(2)
    with row3_col1:
        st.subheader("Distance Distribution")
        st.pyplot(figures["distance_distribution"], use_container_width=True)
    with row3_col2:
        st.subheader("Correlation Heatmap")
        st.pyplot(figures["correlation_heatmap"], use_container_width=True)

    st.subheader("Platform Split")
    st.pyplot(figures["platform_mix"], use_container_width=False)

    st.subheader("Business Insights")
    for idx, insight in enumerate(business_insights(filtered_df), start=1):
        st.write(f"{idx}. {insight}")


if __name__ == "__main__":
    main()
