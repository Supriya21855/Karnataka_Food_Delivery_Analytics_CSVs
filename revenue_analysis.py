"""
revenue_analysis.py
Revenue, discounts, promotions, and financial KPIs.
"""

import pandas as pd
import numpy as np
from data_cleaning import get_clean_data


def kpi_summary(orders: pd.DataFrame) -> dict:
    """
    Top-level business KPIs:
    - Total revenue, total orders, AOV (average order value)
    - Total discount given, avg discount %
    - Delivery fee revenue, tax collected
    - Delivery rate (% delivered successfully)
    """
    delivered = orders[orders["is_delivered"]]
    total = orders["total_amount_inr"].sum()
    num_orders = len(orders)

    cancelled = orders[orders["order_status"].str.contains("Cancelled", na=False)]
    out_for_del = orders[orders["order_status"] == "Out for Delivery"]

    return {
        "total_orders": num_orders,
        "delivered_orders": int(delivered.shape[0]),
        "cancelled_orders": int(cancelled.shape[0]),
        "out_for_delivery": int(out_for_del.shape[0]),
        "delivery_rate_pct": round(len(delivered) / num_orders * 100, 2),
        "total_revenue_inr": round(total, 2),
        "delivered_revenue_inr": round(delivered["total_amount_inr"].sum(), 2),
        "avg_order_value_inr": round(orders["total_amount_inr"].mean(), 2),
        "median_order_value_inr": round(orders["total_amount_inr"].median(), 2),
        "total_discount_inr": round(orders["discount_inr"].sum(), 2),
        "avg_discount_pct": round(orders["discount_percent"].mean(), 2),
        "total_delivery_fee_inr": round(orders["delivery_fee_inr"].sum(), 2),
        "total_tax_inr": round(orders["tax_inr"].sum(), 2),
        "total_packaging_fee_inr": round(orders["packaging_fee_inr"].sum(), 2),
        "unique_customers": int(orders["customer_id"].nunique()),
        "unique_restaurants": int(orders["restaurant_id"].nunique()),
        "unique_partners": int(orders["delivery_partner_id"].nunique()),
        "unique_cities": int(orders["city"].nunique()),
    }


def monthly_revenue(orders: pd.DataFrame) -> pd.DataFrame:
    return (
        orders.groupby(["order_year", "order_month", "order_month_name"])
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            discount_given=("discount_inr", "sum"),
            delivery_fees=("delivery_fee_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values(["order_year", "order_month"])
    )


def discount_analysis(orders: pd.DataFrame) -> pd.DataFrame:
    """Revenue impact of different discount bands."""
    orders = orders.copy()
    orders["discount_band"] = pd.cut(
        orders["discount_percent"],
        bins=[-1, 0, 10, 20, 30, 100],
        labels=["No Discount", "1-10%", "11-20%", "21-30%", "30%+"]
    )
    return (
        orders.groupby("discount_band", observed=True)
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
            total_discount=("discount_inr", "sum"),
        )
        .round(2)
        .reset_index()
    )


def promo_roi(orders: pd.DataFrame) -> pd.DataFrame:
    """Per-promo-code: orders, total revenue, total discount, net revenue."""
    agg = (
        orders.groupby("promo_code")
        .agg(
            orders=("order_id", "count"),
            gross_revenue=("subtotal_inr", "sum"),
            total_discount=("discount_inr", "sum"),
            net_revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("orders", ascending=False)
    )
    agg["discount_per_order"] = (agg["total_discount"] / agg["orders"]).round(2)
    return agg


def city_revenue(orders: pd.DataFrame) -> pd.DataFrame:
    return (
        orders.groupby("city")
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
            total_discount=("discount_inr", "sum"),
        )
        .round(2)
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def quarterly_revenue(orders: pd.DataFrame) -> pd.DataFrame:
    return (
        orders.groupby(["order_year", "order_quarter"])
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
        )
        .round(2)
        .reset_index()
    )


def payment_revenue(orders: pd.DataFrame) -> pd.DataFrame:
    return (
        orders.groupby("payment_method")
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            pct_orders=("order_id", lambda x: round(len(x) / len(orders) * 100, 2)),
        )
        .round(2)
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def run_revenue_analysis(cleaned: dict) -> dict:
    orders = cleaned["orders"]
    return {
        "kpis":          kpi_summary(orders),
        "monthly":       monthly_revenue(orders),
        "discount":      discount_analysis(orders),
        "promo_roi":     promo_roi(orders),
        "city_revenue":  city_revenue(orders),
        "quarterly":     quarterly_revenue(orders),
        "payment_rev":   payment_revenue(orders),
    }


if __name__ == "__main__":
    cleaned, _ = get_clean_data()
    results = run_revenue_analysis(cleaned)

    print("\n=== KEY PERFORMANCE INDICATORS ===")
    for k, v in results["kpis"].items():
        print(f"  {k}: {v}")

    print("\n=== PROMO ROI ===")
    print(results["promo_roi"].to_string(index=False))

    print("\n=== CITY REVENUE ===")
    print(results["city_revenue"].to_string(index=False))
