"""
data_cleaning.py
Cleans and validates all four datasets.
Returns clean versions ready for analysis.
"""

import pandas as pd
import numpy as np
from data_loading import load_all, build_master


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    """
    - Parse datetime columns (already done in load_orders)
    - Fill missing actual_delivery_min for non-delivered orders with NaN (keep as-is)
    - Convert numeric cols to float
    - Strip whitespace from string cols
    - Add helper columns: order_month, order_hour, order_dow, is_delivered, delivery_delay_min
    """
    df = df.copy()

    # Strip whitespace from object columns
    str_cols = df.select_dtypes("object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

    # Ensure numeric types
    num_cols = [
        "subtotal_inr", "discount_inr", "discount_percent",
        "delivery_fee_inr", "tax_inr", "packaging_fee_inr",
        "total_amount_inr", "distance_km",
        "expected_delivery_min", "actual_delivery_min",
        "customer_rating", "items_count"
    ]
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Boolean: is the order successfully delivered?
    df["is_delivered"] = df["order_status"] == "Delivered"

    # Delivery delay (actual - expected); positive = late
    df["delivery_delay_min"] = df["actual_delivery_min"] - df["expected_delivery_min"]

    # Time feature extraction
    df["order_month"]    = df["order_datetime"].dt.month
    df["order_month_name"] = df["order_datetime"].dt.strftime("%b")
    df["order_hour"]     = df["order_datetime"].dt.hour
    df["order_dow"]      = df["order_datetime"].dt.day_name()
    df["order_quarter"]  = df["order_datetime"].dt.quarter
    df["order_year"]     = df["order_datetime"].dt.year

    # Promo used flag
    df["promo_used"] = ~df["promo_code"].isin(["NONE", ""])

    # Remove impossible values
    df = df[df["subtotal_inr"] >= 0]
    df = df[df["total_amount_inr"] >= 0]

    return df


def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    str_cols = df.select_dtypes("object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

    # Days since signup (use max date in data as reference)
    ref_date = pd.Timestamp("2026-01-01")
    df["days_since_signup"] = (ref_date - df["signup_date"]).dt.days

    return df


def clean_restaurants(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    str_cols = df.select_dtypes("object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

    df["is_active"] = df["is_active"].str.lower() == "yes"
    df["average_prep_time_min"] = pd.to_numeric(df["average_prep_time_min"], errors="coerce")
    df["restaurant_rating"] = pd.to_numeric(df["restaurant_rating"], errors="coerce")

    return df


def clean_delivery_partners(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    str_cols = df.select_dtypes("object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

    df["partner_experience_months"] = pd.to_numeric(df["partner_experience_months"], errors="coerce")
    df["partner_rating"] = pd.to_numeric(df["partner_rating"], errors="coerce")

    # Experience tier
    df["experience_tier"] = pd.cut(
        df["partner_experience_months"],
        bins=[0, 12, 36, 72, float("inf")],
        labels=["Junior (<1yr)", "Mid (1-3yr)", "Senior (3-6yr)", "Expert (6+yr)"]
    )

    return df


def get_clean_data():
    """
    Main entry-point: load, clean and return dict + master DataFrame.
    """
    raw = load_all()
    cleaned = {
        "orders":    clean_orders(raw["orders"]),
        "customers": clean_customers(raw["customers"]),
        "restaurants": clean_restaurants(raw["restaurants"]),
        "partners":  clean_delivery_partners(raw["partners"]),
    }
    master = build_master({
        "orders":    cleaned["orders"],
        "customers": cleaned["customers"],
        "restaurants": cleaned["restaurants"],
        "partners":  cleaned["partners"],
    })
    return cleaned, master


def print_quality_report(cleaned: dict):
    """Print a concise data-quality summary for each dataset."""
    for name, df in cleaned.items():
        print(f"\n{'='*50}")
        print(f"Dataset: {name}  |  Rows: {df.shape[0]}  |  Cols: {df.shape[1]}")
        nulls = df.isnull().sum()
        nulls = nulls[nulls > 0]
        if len(nulls):
            print("Missing values:")
            print(nulls.to_string())
        else:
            print("No missing values in core columns.")
        dupes = df.duplicated().sum()
        print(f"Duplicate rows: {dupes}")


if __name__ == "__main__":
    cleaned, master = get_clean_data()
    print_quality_report(cleaned)
    print(f"\nMaster DataFrame shape: {master.shape}")
