"""
data_loading.py
Loads all four CSV datasets and returns them as Pandas DataFrames.
"""

import os
import pandas as pd

# Resolve the directory containing this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_orders() -> pd.DataFrame:
    path = os.path.join(BASE_DIR, "orders.csv")
    df = pd.read_csv(path, parse_dates=["order_datetime", "delivered_datetime"])
    return df


def load_customers() -> pd.DataFrame:
    path = os.path.join(BASE_DIR, "customers.csv")
    df = pd.read_csv(path, parse_dates=["signup_date"])
    return df


def load_restaurants() -> pd.DataFrame:
    path = os.path.join(BASE_DIR, "restaurants.csv")
    return pd.read_csv(path)


def load_delivery_partners() -> pd.DataFrame:
    path = os.path.join(BASE_DIR, "delivery_partners.csv")
    return pd.read_csv(path)


def load_all():
    """
    Returns a dict with keys: orders, customers, restaurants, partners.
    """
    return {
        "orders": load_orders(),
        "customers": load_customers(),
        "restaurants": load_restaurants(),
        "partners": load_delivery_partners(),
    }


def build_master(datasets: dict) -> pd.DataFrame:
    """
    Merge all four tables into one master DataFrame for analysis.
    orders → customers → restaurants → partners
    """
    orders = datasets["orders"]
    customers = datasets["customers"][["customer_id", "customer_segment", "preferred_payment", "signup_date"]]
    restaurants = datasets["restaurants"][
        ["restaurant_id", "restaurant_name", "primary_cuisine", "restaurant_type",
         "average_prep_time_min", "restaurant_rating", "is_active"]
    ]
    partners = datasets["partners"][
        ["delivery_partner_id", "vehicle_type", "partner_experience_months", "partner_rating"]
    ]

    master = (
        orders
        .merge(customers, on="customer_id", how="left", suffixes=("", "_cust"))
        .merge(restaurants, on="restaurant_id", how="left", suffixes=("", "_rest"))
        .merge(partners, on="delivery_partner_id", how="left", suffixes=("", "_partner"))
    )
    return master


if __name__ == "__main__":
    data = load_all()
    for name, df in data.items():
        print(f"\n{'='*40}")
        print(f"Dataset: {name}  |  Shape: {df.shape}")
        print(df.dtypes)
        print(df.head(2))
