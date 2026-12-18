"""
delivery_analysis.py
Delivery performance: on-time %, delays, partner analysis, traffic/weather impact.
"""

import pandas as pd
import numpy as np
from data_cleaning import get_clean_data


def delivery_kpis(orders: pd.DataFrame) -> dict:
    delivered = orders[orders["is_delivered"]].dropna(subset=["actual_delivery_min"])
    total_del = len(delivered)
    on_time = delivered[delivered["delivery_delay_min"] <= 0]
    late = delivered[delivered["delivery_delay_min"] > 0]
    very_late = delivered[delivered["delivery_delay_min"] > 15]

    return {
        "total_delivered": total_del,
        "on_time_deliveries": int(len(on_time)),
        "late_deliveries": int(len(late)),
        "very_late_15min_plus": int(len(very_late)),
        "on_time_pct": round(len(on_time) / total_del * 100, 2),
        "avg_actual_delivery_min": round(delivered["actual_delivery_min"].mean(), 2),
        "avg_expected_delivery_min": round(delivered["expected_delivery_min"].mean(), 2),
        "avg_delay_min": round(delivered["delivery_delay_min"].mean(), 2),
        "max_delay_min": round(delivered["delivery_delay_min"].max(), 2),
        "avg_distance_km": round(delivered["distance_km"].mean(), 2),
    }


def partner_performance(orders: pd.DataFrame, partners: pd.DataFrame) -> pd.DataFrame:
    delivered = orders[orders["is_delivered"]]
    agg = delivered.groupby("delivery_partner_id").agg(
        total_deliveries=("order_id", "count"),
        avg_delivery_time=("actual_delivery_min", "mean"),
        avg_delay=("delivery_delay_min", "mean"),
        avg_customer_rating=("customer_rating", "mean"),
        total_revenue_handled=("total_amount_inr", "sum"),
    ).round(2).reset_index()

    agg = agg.merge(
        partners[["delivery_partner_id", "partner_name", "city", "vehicle_type",
                   "partner_experience_months", "partner_rating", "experience_tier"]],
        on="delivery_partner_id", how="left"
    )
    return agg.sort_values("total_deliveries", ascending=False)


def top_partners(perf: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return perf.nlargest(n, "total_deliveries")[
        ["partner_name", "city", "vehicle_type", "total_deliveries",
         "avg_delivery_time", "avg_delay", "avg_customer_rating", "partner_rating"]
    ]


def vehicle_type_performance(orders: pd.DataFrame, partners: pd.DataFrame = None) -> pd.DataFrame:
    """orders should already contain vehicle_type column (pre-merged)."""
    delivered = orders[orders["is_delivered"]]
    if "vehicle_type" not in delivered.columns and partners is not None:
        delivered = delivered.merge(
            partners[["delivery_partner_id", "vehicle_type"]], on="delivery_partner_id", how="left"
        )
    return (
        delivered.dropna(subset=["actual_delivery_min", "vehicle_type"])
        .groupby("vehicle_type")
        .agg(
            deliveries=("order_id", "count"),
            avg_delivery_time=("actual_delivery_min", "mean"),
            avg_delay=("delivery_delay_min", "mean"),
            avg_rating=("customer_rating", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("avg_delivery_time")
    )


def traffic_impact(orders: pd.DataFrame) -> pd.DataFrame:
    delivered = orders[orders["is_delivered"]].dropna(subset=["actual_delivery_min"])
    return (
        delivered.groupby("traffic_condition")
        .agg(
            deliveries=("order_id", "count"),
            avg_time=("actual_delivery_min", "mean"),
            avg_delay=("delivery_delay_min", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("avg_time", ascending=False)
    )


def weather_impact(orders: pd.DataFrame) -> pd.DataFrame:
    delivered = orders[orders["is_delivered"]].dropna(subset=["actual_delivery_min"])
    return (
        delivered.groupby("weather_condition")
        .agg(
            deliveries=("order_id", "count"),
            avg_time=("actual_delivery_min", "mean"),
            avg_delay=("delivery_delay_min", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("avg_time", ascending=False)
    )


def distance_band_performance(orders: pd.DataFrame) -> pd.DataFrame:
    df = orders[orders["is_delivered"]].copy().dropna(subset=["actual_delivery_min"])
    df["distance_band"] = pd.cut(
        df["distance_km"],
        bins=[0, 5, 10, 15, 20, float("inf")],
        labels=["0-5 km", "5-10 km", "10-15 km", "15-20 km", "20+ km"]
    )
    return (
        df.groupby("distance_band", observed=True)
        .agg(
            deliveries=("order_id", "count"),
            avg_time=("actual_delivery_min", "mean"),
            avg_delay=("delivery_delay_min", "mean"),
        )
        .round(2)
        .reset_index()
    )


def city_delivery_performance(orders: pd.DataFrame) -> pd.DataFrame:
    delivered = orders[orders["is_delivered"]].dropna(subset=["actual_delivery_min"])
    return (
        delivered.groupby("city")
        .agg(
            deliveries=("order_id", "count"),
            avg_time=("actual_delivery_min", "mean"),
            avg_delay=("delivery_delay_min", "mean"),
            on_time_pct=("delivery_delay_min", lambda x: round((x <= 0).sum() / len(x) * 100, 2)),
        )
        .round(2)
        .reset_index()
        .sort_values("on_time_pct", ascending=False)
    )


def run_delivery_analysis(cleaned: dict) -> dict:
    orders = cleaned["orders"]
    partners = cleaned["partners"]

    # Enrich orders with vehicle_type for vehicle-level analysis
    orders_enriched = orders.merge(
        partners[["delivery_partner_id", "vehicle_type"]], on="delivery_partner_id", how="left"
    )

    perf = partner_performance(orders_enriched, partners)
    return {
        "kpis":            delivery_kpis(orders),
        "partner_perf":    perf,
        "top_partners":    top_partners(perf),
        "vehicle":         vehicle_type_performance(orders_enriched, partners),
        "traffic":         traffic_impact(orders),
        "weather":         weather_impact(orders),
        "distance_band":   distance_band_performance(orders),
        "city_delivery":   city_delivery_performance(orders),
    }


if __name__ == "__main__":
    cleaned, _ = get_clean_data()
    results = run_delivery_analysis(cleaned)

    print("\n=== DELIVERY KPIs ===")
    for k, v in results["kpis"].items():
        print(f"  {k}: {v}")

    print("\n=== TRAFFIC IMPACT ===")
    print(results["traffic"].to_string(index=False))

    print("\n=== WEATHER IMPACT ===")
    print(results["weather"].to_string(index=False))

    print("\n=== VEHICLE TYPE PERFORMANCE ===")
    print(results["vehicle"].to_string(index=False))
