"""Visualization builders for dashboard and EDA."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from .analytics import location_demand, revenue_trends
from .config import WEEKDAY_ORDER

sns.set_theme(style="whitegrid", context="talk")


def create_visualizations(df: pd.DataFrame) -> dict[str, plt.Figure]:
    figures: dict[str, plt.Figure] = {}

    hourly = df.groupby("hour", as_index=False)["trip_id"].count()
    fig1, ax1 = plt.subplots(figsize=(10, 4))
    sns.barplot(data=hourly, x="hour", y="trip_id", color="#1f77b4", ax=ax1)
    ax1.set_title("Trips by Hour (Peak Hours Analysis)")
    ax1.set_xlabel("Hour of Day")
    ax1.set_ylabel("Number of Trips")
    figures["peak_hours"] = fig1

    daily = revenue_trends(df)
    fig2, ax2 = plt.subplots(figsize=(10, 4))
    sns.lineplot(data=daily, x="date", y="total_revenue", marker="o", ax=ax2)
    ax2.set_title("Daily Revenue Trend")
    ax2.set_xlabel("Date")
    ax2.set_ylabel("Revenue")
    plt.setp(ax2.get_xticklabels(), rotation=45, ha="right")
    figures["revenue_trend"] = fig2

    loc = location_demand(df).head(10)
    fig3, ax3 = plt.subplots(figsize=(10, 5))
    sns.barplot(data=loc, x="trips", y="pickup_location", hue="pickup_location", legend=False, palette="Blues_r", ax=ax3)
    ax3.set_title("Top Pickup Locations by Trip Volume")
    ax3.set_xlabel("Trips")
    ax3.set_ylabel("Pickup Location")
    figures["location_demand"] = fig3

    weekday_df = df.groupby("weekday", as_index=False)["revenue"].sum().rename(columns={"revenue": "total_revenue"})
    weekday_df["weekday"] = pd.Categorical(weekday_df["weekday"], categories=WEEKDAY_ORDER, ordered=True)
    weekday_df = weekday_df.sort_values("weekday")
    fig4, ax4 = plt.subplots(figsize=(10, 4))
    sns.barplot(data=weekday_df, x="weekday", y="total_revenue", hue="weekday", legend=False, palette="viridis", ax=ax4)
    ax4.set_title("Revenue by Weekday")
    ax4.set_xlabel("Weekday")
    ax4.set_ylabel("Revenue")
    plt.setp(ax4.get_xticklabels(), rotation=30, ha="right")
    figures["weekday_revenue"] = fig4

    fig5, ax5 = plt.subplots(figsize=(10, 4))
    sns.histplot(df["distance_km"], bins=20, kde=True, color="#2ca02c", ax=ax5)
    ax5.set_title("Trip Distance Distribution")
    ax5.set_xlabel("Distance (km)")
    ax5.set_ylabel("Frequency")
    figures["distance_distribution"] = fig5

    numeric_cols = ["fare_amount", "tip_amount", "surge_multiplier", "distance_km", "passenger_count", "revenue"]
    corr = df[numeric_cols].corr(numeric_only=True)
    fig6, ax6 = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", square=True, ax=ax6)
    ax6.set_title("Numeric Feature Correlation Heatmap")
    figures["correlation_heatmap"] = fig6

    platform_mix = df.groupby("platform", as_index=False)["trip_id"].count()
    fig7, ax7 = plt.subplots(figsize=(7, 5))
    ax7.pie(platform_mix["trip_id"], labels=platform_mix["platform"], autopct="%1.1f%%", startangle=90)
    ax7.set_title("Trip Share by Platform")
    figures["platform_mix"] = fig7

    return figures
