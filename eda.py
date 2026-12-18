"""
eda.py
Exploratory Data Analysis — distributions, counts, trends.
"""

import pandas as pd
import numpy as np
from data_cleaning import get_clean_data


def order_status_distribution(df: pd.DataFrame) -> pd.DataFrame:
    counts = df["order_status"].value_counts().reset_index()
    counts.columns = ["order_status", "count"]
    counts["pct"] = (counts["count"] / counts["count"].sum() * 100).round(2)
    return counts


def city_order_volume(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("city")
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
            avg_rating=("customer_rating", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("total_orders", ascending=False)
    )


def monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["order_year", "order_month", "order_month_name"])
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values(["order_year", "order_month"])
    )


def food_category_analysis(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("food_category")
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
            avg_rating=("customer_rating", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("orders", ascending=False)
    )


def payment_method_distribution(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("payment_method")
        .agg(orders=("order_id", "count"), revenue=("total_amount_inr", "sum"))
        .round(2)
        .reset_index()
        .sort_values("orders", ascending=False)
    )


def order_type_analysis(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("order_type")
        .agg(
            orders=("order_id", "count"),
            avg_order_value=("total_amount_inr", "mean"),
            avg_items=("items_count", "mean"),
        )
        .round(2)
        .reset_index()
    )


def hourly_pattern(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("order_hour")
        .agg(orders=("order_id", "count"), avg_order_value=("total_amount_inr", "mean"))
        .round(2)
        .reset_index()
    )


def day_of_week_pattern(df: pd.DataFrame) -> pd.DataFrame:
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    result = (
        df.groupby("order_dow")
        .agg(orders=("order_id", "count"), revenue=("total_amount_inr", "sum"))
        .reindex(days_order)
        .reset_index()
    )
    return result


def promo_usage(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["promo_code", "promo_used"])
        .agg(
            orders=("order_id", "count"),
            avg_discount=("discount_inr", "mean"),
            total_discount=("discount_inr", "sum"),
        )
        .round(2)
        .reset_index()
        .sort_values("orders", ascending=False)
    )


def traffic_weather_impact(df: pd.DataFrame) -> pd.DataFrame:
    delivered = df[df["is_delivered"]].dropna(subset=["actual_delivery_min"])
    return (
        delivered.groupby(["traffic_condition", "weather_condition"])
        .agg(
            orders=("order_id", "count"),
            avg_delivery_time=("actual_delivery_min", "mean"),
            avg_delay=("delivery_delay_min", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("avg_delivery_time", ascending=False)
    )


def run_eda(master: pd.DataFrame) -> dict:
    return {
        "order_status":    order_status_distribution(master),
        "city_volume":     city_order_volume(master),
        "monthly_trends":  monthly_trends(master),
        "food_category":   food_category_analysis(master),
        "payment":         payment_method_distribution(master),
        "order_type":      order_type_analysis(master),
        "hourly":          hourly_pattern(master),
        "day_of_week":     day_of_week_pattern(master),
        "promo":           promo_usage(master),
        "traffic_weather": traffic_weather_impact(master),
    }


if __name__ == "__main__":
    _, master = get_clean_data()
    eda = run_eda(master)
    for key, tbl in eda.items():
        print(f"\n{'='*50}")
        print(f"EDA: {key}")
        print(tbl.to_string(index=False))
