"""
fix_order_values.py
Adjusts total_amount_inr and related financial columns in orders.csv
so that average order values are realistic per Karnataka district tier.
All other columns, IDs and relationships are preserved exactly.
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Realistic AOV targets per district (mean, std) ───────────────────────────
# Based on Karnataka purchasing power, restaurant density, urban tier
AOV_PARAMS = {
    # Tier 1 Premium — tech hub, corporate orders, premium restaurants
    "Bengaluru Urban":   (900,  200),

    # Tier 1 High — large cities, good restaurant variety
    "Mysuru":            (780,  170),
    "Mangaluru":         (800,  180),
    "Hubballi-Dharwad":  (760,  160),

    # Tier 2 Mid — growing cities, moderate spending
    "Belagavi":          (700,  150),
    "Tumakuru":          (680,  140),
    "Shivamogga":        (690,  145),
    "Davanagere":        (680,  140),
    "Udupi":             (730,  155),   # coastal seafood premium
    "Ballari":           (650,  135),
    "Vijayapura":        (660,  135),
    "Kalaburagi":        (650,  130),
    "Bengaluru Rural":   (720,  150),   # proximity to Bengaluru
    "Raichur":           (620,  125),
    "Bidar":             (615,  125),
    "Bagalkot":          (610,  120),

    # Tier 3 Lower — smaller districts, local joints, lower spending
    "Ramanagara":        (600,  120),
    "Chikkaballapura":   (590,  115),
    "Kolar":             (590,  115),
    "Chitradurga":       (570,  110),
    "Hassan":            (610,  120),
    "Chikkamagaluru":    (620,  125),   # coffee tourism, slight premium
    "Kodagu":            (630,  125),   # tourism, modest premium
    "Mandya":            (580,  115),
    "Chamarajanagar":    (560,  110),
    "Yadgir":            (530,  105),   # least developed — lowest AOV
    "Gadag":             (570,  110),
    "Haveri":            (575,  110),
    "Dharwad":           (610,  120),
    "Uttara Kannada":    (600,  120),
    "Koppal":            (540,  105),
}

# Discount % target per tier (metro gets more promos)
DISCOUNT_PCT_PARAMS = {
    "Bengaluru Urban":  (18, 6),
    "Mysuru":           (15, 5),
    "Mangaluru":        (15, 5),
    "Hubballi-Dharwad": (14, 5),
    "Belagavi":         (13, 4),
    "Tumakuru":         (13, 4),
    "Shivamogga":       (12, 4),
    "Davanagere":       (12, 4),
    "Udupi":            (13, 4),
    "Bengaluru Rural":  (14, 4),
}
DEFAULT_DISCOUNT = (11, 4)   # all other districts


def fix_financials(df):
    df = df.copy()
    # Ensure financial columns are float so partial assignments work cleanly
    for col in ["subtotal_inr", "discount_percent", "discount_inr",
                "delivery_fee_inr", "tax_inr", "packaging_fee_inr", "total_amount_inr"]:
        if col in df.columns:
            df[col] = df[col].astype(float)

    for city, (mean_aov, std_aov) in AOV_PARAMS.items():
        mask = df["city"] == city
        n = mask.sum()
        if n == 0:
            continue

        # --- discount percent ---
        d_mean, d_std = DISCOUNT_PCT_PARAMS.get(city, DEFAULT_DISCOUNT)
        disc_pct = np.clip(np.random.normal(d_mean, d_std, n), 0, 40).round(1)

        # --- subtotal (before discount, before fees) ---
        # AOV is the final total; back-calculate subtotal
        # subtotal ≈ total / (1 - disc_pct/100) roughly
        # We'll generate subtotal first, then derive everything from it
        subtotal_mean = mean_aov / 0.87    # accounting for avg ~13% discount
        subtotal = np.clip(
            np.random.normal(subtotal_mean, std_aov * 1.1, n), 150, 6000
        ).round(2)

        discount_inr = (subtotal * disc_pct / 100).round(2)
        discounted   = subtotal - discount_inr

        # delivery fee — higher for rural/smaller districts
        if city in ("Bengaluru Urban", "Mysuru", "Mangaluru", "Hubballi-Dharwad"):
            fee_mean = 30
        elif city in ("Bengaluru Rural", "Tumakuru", "Belagavi", "Davanagere",
                      "Shivamogga", "Ballari", "Udupi"):
            fee_mean = 40
        else:
            fee_mean = 50   # smaller/rural districts — longer distances
        delivery_fee = np.clip(
            np.random.normal(fee_mean, 10, n), 0, 100
        ).round(2)

        tax_rate  = np.random.uniform(0.04, 0.07, n)
        tax       = (discounted * tax_rate).round(2)
        pack_fee  = np.clip(np.random.normal(12, 5, n), 0, 40).round(2)

        total = (discounted + delivery_fee + tax + pack_fee).round(2)
        # floor total at 100
        total = np.maximum(total, 100)

        df.loc[mask, "subtotal_inr"]     = subtotal
        df.loc[mask, "discount_percent"] = disc_pct
        df.loc[mask, "discount_inr"]     = discount_inr
        df.loc[mask, "delivery_fee_inr"] = delivery_fee
        df.loc[mask, "tax_inr"]          = tax
        df.loc[mask, "packaging_fee_inr"] = pack_fee
        df.loc[mask, "total_amount_inr"] = total

    return df


if __name__ == "__main__":
    path = os.path.join(BASE_DIR, "orders.csv")
    df = pd.read_csv(path)

    print(f"Loaded orders.csv: {len(df)} rows")
    print("Applying realistic order value distribution...")

    df_fixed = fix_financials(df)
    df_fixed.to_csv(path, index=False)

    # Verification
    agg = (
        df_fixed.groupby("city")
        .agg(
            orders=("order_id", "count"),
            avg_total=("total_amount_inr", "mean"),
            avg_discount_pct=("discount_percent", "mean"),
            avg_delivery_fee=("delivery_fee_inr", "mean"),
        )
        .round(1)
        .reset_index()
        .sort_values("orders", ascending=False)
    )
    agg["pct"] = (agg["orders"] / len(df_fixed) * 100).round(1)

    print("\n=== UPDATED DISTRIBUTION ===")
    print(agg[["city","orders","pct","avg_total","avg_discount_pct","avg_delivery_fee"]].to_string(index=False))
    print(f"\nOverall avg order value: INR {df_fixed['total_amount_inr'].mean():.2f}")
    print(f"Overall avg discount %:  {df_fixed['discount_percent'].mean():.1f}%")
    print("Done.")
