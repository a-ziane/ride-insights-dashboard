"""Core analytics and insight generation."""

from __future__ import annotations

import numpy as np
import pandas as pd


def peak_hours_analysis(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("hour", as_index=False)
        .agg(trips=("trip_id", "count"), revenue=("revenue", "sum"))
        .sort_values("trips", ascending=False)
    )


def revenue_trends(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("date", as_index=False)
        .agg(total_revenue=("revenue", "sum"), trips=("trip_id", "count"))
        .sort_values("date")
    )


def location_demand(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("pickup_location", as_index=False)
        .agg(
            trips=("trip_id", "count"),
            total_revenue=("revenue", "sum"),
            avg_revenue_per_trip=("revenue", "mean"),
        )
        .sort_values("trips", ascending=False)
    )


def kpi_summary(df: pd.DataFrame) -> dict[str, float | int]:
    return {
        "total_revenue": float(df["revenue"].sum()),
        "total_trips": int(df["trip_id"].count()),
        "avg_trip_revenue": float(df["revenue"].mean()) if not df.empty else 0.0,
        "avg_distance": float(df["distance_km"].mean()) if not df.empty else 0.0,
    }


def business_insights(df: pd.DataFrame) -> list[str]:
    insights: list[str] = []

    hourly = peak_hours_analysis(df)
    if not hourly.empty:
        insights.append(
            f"Peak demand occurs around {int(hourly.iloc[0]['hour'])}:00, indicating an opportunity for dynamic driver allocation."
        )

    trends = revenue_trends(df)
    if len(trends) >= 2:
        baseline = max(float(trends.iloc[0]["total_revenue"]), 1.0)
        growth_pct = ((float(trends.iloc[-1]["total_revenue"]) - baseline) / baseline) * 100
        insights.append(
            f"Revenue changed by {growth_pct:.1f}% from first to last observed day, useful for short-term performance tracking."
        )

    loc = location_demand(df)
    if not loc.empty:
        insights.append(
            f"{str(loc.iloc[0]['pickup_location'])} is the highest-demand pickup zone; prioritize supply and promotions there."
        )

    avg_surge = df["surge_multiplier"].mean() if not df.empty else np.nan
    if not np.isnan(avg_surge):
        insights.append(
            f"Average surge multiplier is {avg_surge:.2f}; pricing controls can balance customer conversion and margin."
        )

    return insights
