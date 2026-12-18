"""
restaurant_analysis.py
Restaurant performance: ratings, revenue, cuisine popularity, prep time.
"""

import pandas as pd
import numpy as np
from data_cleaning import get_clean_data


def restaurant_performance(orders: pd.DataFrame, restaurants: pd.DataFrame) -> pd.DataFrame:
    """Per-restaurant KPIs from orders data."""
    delivered = orders[orders["is_delivered"]]

    agg = delivered.groupby("restaurant_id").agg(
        total_orders=("order_id", "count"),
        total_revenue=("total_amount_inr", "sum"),
        avg_order_value=("total_amount_inr", "mean"),
        avg_customer_rating=("customer_rating", "mean"),
        avg_delivery_time=("actual_delivery_min", "mean"),
        avg_delay=("delivery_delay_min", "mean"),
        total_discount_given=("discount_inr", "sum"),
    ).round(2).reset_index()

    # Merge with restaurant metadata
    agg = agg.merge(
        restaurants[["restaurant_id", "restaurant_name", "city", "primary_cuisine",
                      "restaurant_type", "average_prep_time_min", "restaurant_rating", "is_active"]],
        on="restaurant_id", how="left"
    )
    return agg.sort_values("total_revenue", ascending=False)


def top_restaurants(perf: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return perf.head(n)[["restaurant_name", "city", "primary_cuisine", "total_orders",
                          "total_revenue", "avg_customer_rating", "restaurant_rating"]]


def cuisine_analysis(orders: pd.DataFrame) -> pd.DataFrame:
    return (
        orders.groupby("food_category")
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
            avg_rating=("customer_rating", "mean"),
            avg_discount_pct=("discount_percent", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def restaurant_type_analysis(orders: pd.DataFrame) -> pd.DataFrame:
    if "restaurant_type" not in orders.columns:
        return pd.DataFrame()
    return (
        orders.groupby("restaurant_type")
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
            avg_rating=("customer_rating", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def prep_time_vs_rating(restaurants: pd.DataFrame) -> pd.DataFrame:
    """How does avg prep time relate to restaurant rating?"""
    return restaurants[["restaurant_name", "average_prep_time_min", "restaurant_rating",
                         "primary_cuisine", "restaurant_type"]].dropna()


def active_vs_inactive(restaurants: pd.DataFrame) -> dict:
    total = len(restaurants)
    active = int(restaurants["is_active"].sum())
    return {
        "total_restaurants": total,
        "active": active,
        "inactive": total - active,
        "active_pct": round(active / total * 100, 2),
    }


def city_restaurant_count(restaurants: pd.DataFrame) -> pd.DataFrame:
    return (
        restaurants.groupby("city")["restaurant_id"]
        .count()
        .reset_index()
        .rename(columns={"restaurant_id": "restaurant_count"})
        .sort_values("restaurant_count", ascending=False)
    )


def run_restaurant_analysis(cleaned: dict) -> dict:
    orders = cleaned["orders"]
    restaurants = cleaned["restaurants"]

    # Enrich orders with restaurant metadata for type analysis
    orders_enriched = orders.merge(
        restaurants[["restaurant_id", "restaurant_type", "average_prep_time_min", "restaurant_rating"]],
        on="restaurant_id", how="left"
    )

    perf = restaurant_performance(orders, restaurants)
    return {
        "performance":       perf,
        "top_restaurants":   top_restaurants(perf),
        "cuisine":           cuisine_analysis(orders),
        "restaurant_type":   restaurant_type_analysis(orders_enriched),
        "prep_vs_rating":    prep_time_vs_rating(restaurants),
        "active_stats":      active_vs_inactive(restaurants),
        "city_count":        city_restaurant_count(restaurants),
    }


if __name__ == "__main__":
    cleaned, _ = get_clean_data()
    results = run_restaurant_analysis(cleaned)

    print("\n=== TOP 10 RESTAURANTS BY REVENUE ===")
    print(results["top_restaurants"].to_string(index=False))

    print("\n=== CUISINE ANALYSIS ===")
    print(results["cuisine"].to_string(index=False))

    print("\n=== ACTIVE/INACTIVE ===")
    print(results["active_stats"])
