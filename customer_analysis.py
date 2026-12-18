"""
customer_analysis.py
Customer behaviour: segmentation, LTV, repeat orders, preferences.
"""

import pandas as pd
import numpy as np
from data_cleaning import get_clean_data


def customer_summary(orders: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    """
    Per-customer aggregation: order count, total spend, avg order value,
    avg rating, preferred category, last order date.
    """
    delivered = orders[orders["is_delivered"]]

    agg = delivered.groupby("customer_id").agg(
        total_orders=("order_id", "count"),
        total_spend=("total_amount_inr", "sum"),
        avg_order_value=("total_amount_inr", "mean"),
        avg_rating_given=("customer_rating", "mean"),
        total_items=("items_count", "sum"),
        total_discount_availed=("discount_inr", "sum"),
        last_order_date=("order_datetime", "max"),
    ).round(2).reset_index()

    # Most ordered food category per customer
    top_cat = (
        delivered.groupby(["customer_id", "food_category"])["order_id"]
        .count()
        .reset_index()
        .sort_values("order_id", ascending=False)
        .drop_duplicates("customer_id")
        .rename(columns={"food_category": "fav_food_category", "order_id": "_cnt"})
        [["customer_id", "fav_food_category"]]
    )

    agg = agg.merge(top_cat, on="customer_id", how="left")
    agg = agg.merge(customers[["customer_id", "customer_segment", "city", "area"]], on="customer_id", how="left")

    return agg.sort_values("total_spend", ascending=False)


def segment_analysis(orders: pd.DataFrame) -> pd.DataFrame:
    """Revenue and behaviour by customer segment."""
    if "customer_segment" not in orders.columns:
        return pd.DataFrame()
    return (
        orders.groupby("customer_segment")
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
            avg_discount=("discount_inr", "mean"),
            avg_rating=("customer_rating", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )


def top_customers(orders: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Top N customers by total spend."""
    return (
        orders[orders["is_delivered"]]
        .groupby("customer_id")
        .agg(total_spend=("total_amount_inr", "sum"), order_count=("order_id", "count"))
        .round(2)
        .reset_index()
        .sort_values("total_spend", ascending=False)
        .head(n)
    )


def customer_payment_preference(orders: pd.DataFrame) -> pd.DataFrame:
    if "customer_segment" not in orders.columns:
        return pd.DataFrame()
    return (
        orders.groupby(["customer_segment", "payment_method"])["order_id"]
        .count()
        .reset_index()
        .rename(columns={"order_id": "count"})
        .sort_values(["customer_segment", "count"], ascending=[True, False])
    )


def repeat_vs_one_time(orders: pd.DataFrame) -> dict:
    """What % of customers placed more than one order?"""
    counts = orders.groupby("customer_id")["order_id"].count()
    repeat = int((counts > 1).sum())
    one_time = int((counts == 1).sum())
    total = int(counts.shape[0])
    return {
        "total_customers": total,
        "repeat_customers": repeat,
        "one_time_customers": one_time,
        "repeat_pct": round(repeat / total * 100, 2),
    }


def city_customer_distribution(customers: pd.DataFrame) -> pd.DataFrame:
    return (
        customers.groupby(["city", "customer_segment"])["customer_id"]
        .count()
        .reset_index()
        .rename(columns={"customer_id": "count"})
    )


def run_customer_analysis(cleaned: dict) -> dict:
    orders = cleaned["orders"]
    customers = cleaned["customers"]

    # Enrich orders with customer_segment for segment-level functions
    orders_enriched = orders.merge(
        customers[["customer_id", "customer_segment"]], on="customer_id", how="left"
    )

    return {
        "customer_summary":    customer_summary(orders, customers),
        "segment_analysis":    segment_analysis(orders_enriched),
        "top_customers":       top_customers(orders),
        "payment_preference":  customer_payment_preference(orders_enriched),
        "repeat_stats":        repeat_vs_one_time(orders),
        "city_distribution":   city_customer_distribution(customers),
    }


if __name__ == "__main__":
    cleaned, _ = get_clean_data()
    results = run_customer_analysis(cleaned)

    print("\n=== CUSTOMER SEGMENT ANALYSIS ===")
    print(results["segment_analysis"].to_string(index=False))

    print("\n=== REPEAT vs ONE-TIME ===")
    print(results["repeat_stats"])

    print("\n=== TOP 10 CUSTOMERS ===")
    print(results["top_customers"].to_string(index=False))
