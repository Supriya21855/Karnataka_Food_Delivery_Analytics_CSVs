"""
statistical_analysis.py
Descriptive statistics, correlations, and statistical tests.
"""

import pandas as pd
import numpy as np
from scipy import stats
from data_cleaning import get_clean_data


def descriptive_stats(df: pd.DataFrame, cols: list) -> pd.DataFrame:
    """
    Returns a tidy table: mean, median, mode, min, max, range,
    variance, std, Q1, Q3, IQR, skewness, kurtosis for each numeric column.
    """
    records = []
    for col in cols:
        s = df[col].dropna()
        try:
            mode_val = float(s.mode().iloc[0])
        except Exception:
            mode_val = np.nan
        q1 = s.quantile(0.25)
        q3 = s.quantile(0.75)
        records.append({
            "Column":    col,
            "Count":     int(s.count()),
            "Mean":      round(s.mean(), 4),
            "Median":    round(s.median(), 4),
            "Mode":      round(mode_val, 4),
            "Min":       round(s.min(), 4),
            "Max":       round(s.max(), 4),
            "Range":     round(s.max() - s.min(), 4),
            "Variance":  round(s.var(), 4),
            "Std Dev":   round(s.std(), 4),
            "Q1 (25%)":  round(q1, 4),
            "Q3 (75%)":  round(q3, 4),
            "IQR":       round(q3 - q1, 4),
            "P10":       round(s.quantile(0.10), 4),
            "P90":       round(s.quantile(0.90), 4),
            "Skewness":  round(stats.skew(s), 4),
            "Kurtosis":  round(stats.kurtosis(s), 4),
        })
    return pd.DataFrame(records)


def pearson_correlation_matrix(df: pd.DataFrame, cols: list) -> pd.DataFrame:
    """Pearson correlation matrix for selected numeric columns."""
    return df[cols].corr(method="pearson").round(4)


def spearman_correlation_matrix(df: pd.DataFrame, cols: list) -> pd.DataFrame:
    """Spearman rank correlation matrix."""
    return df[cols].corr(method="spearman").round(4)


# ── Statistical Tests ────────────────────────────────────────────────────────

def test_anova_delivery_time_by_traffic(df: pd.DataFrame) -> dict:
    """
    One-way ANOVA: Does traffic condition affect actual delivery time?
    H0: mean delivery times are equal across traffic groups.
    """
    delivered = df[df["is_delivered"]].dropna(subset=["actual_delivery_min", "traffic_condition"])
    groups = [g["actual_delivery_min"].values for _, g in delivered.groupby("traffic_condition")]
    f_stat, p_val = stats.f_oneway(*groups)
    return {
        "test": "One-way ANOVA",
        "variable": "actual_delivery_min by traffic_condition",
        "F_statistic": round(f_stat, 4),
        "p_value": round(p_val, 6),
        "significant": p_val < 0.05,
        "interpretation": (
            "Traffic condition significantly affects delivery time (p<0.05)."
            if p_val < 0.05
            else "No significant effect of traffic on delivery time (p≥0.05)."
        ),
    }


def test_kruskal_rating_by_city(df: pd.DataFrame) -> dict:
    """
    Kruskal-Wallis test: Does customer rating differ across cities?
    Non-parametric alternative to ANOVA; used when normality is not assumed.
    """
    delivered = df[df["is_delivered"]].dropna(subset=["customer_rating", "city"])
    groups = [g["customer_rating"].values for _, g in delivered.groupby("city")]
    h_stat, p_val = stats.kruskal(*groups)
    return {
        "test": "Kruskal-Wallis",
        "variable": "customer_rating by city",
        "H_statistic": round(h_stat, 4),
        "p_value": round(p_val, 6),
        "significant": p_val < 0.05,
        "interpretation": (
            "Customer ratings differ significantly across cities (p<0.05)."
            if p_val < 0.05
            else "No significant difference in ratings across cities (p≥0.05)."
        ),
    }


def test_chi_square_promo_vs_payment(df: pd.DataFrame) -> dict:
    """
    Chi-Square test of independence:
    Is promo_used independent of payment_method?
    """
    ct = pd.crosstab(df["promo_used"], df["payment_method"])
    chi2, p_val, dof, expected = stats.chi2_contingency(ct)
    return {
        "test": "Chi-Square Test of Independence",
        "variables": "promo_used vs payment_method",
        "chi2_statistic": round(chi2, 4),
        "p_value": round(p_val, 6),
        "degrees_of_freedom": int(dof),
        "significant": p_val < 0.05,
        "interpretation": (
            "Promo usage and payment method are NOT independent (p<0.05)."
            if p_val < 0.05
            else "Promo usage and payment method are independent (p≥0.05)."
        ),
    }


def test_ttest_delivered_vs_cancelled(df: pd.DataFrame) -> dict:
    """
    Independent samples t-test:
    Is the mean order value (total_amount_inr) different for
    Delivered vs Cancelled orders?
    """
    delivered = df[df["order_status"] == "Delivered"]["total_amount_inr"].dropna()
    cancelled = df[df["order_status"].isin(["Cancelled by Customer", "Cancelled by Restaurant"])]["total_amount_inr"].dropna()
    t_stat, p_val = stats.ttest_ind(delivered, cancelled, equal_var=False)  # Welch's t-test
    return {
        "test": "Welch's Independent t-test",
        "variable": "total_amount_inr: Delivered vs Cancelled",
        "mean_delivered": round(delivered.mean(), 2),
        "mean_cancelled": round(cancelled.mean(), 2),
        "t_statistic": round(t_stat, 4),
        "p_value": round(p_val, 6),
        "significant": p_val < 0.05,
        "interpretation": (
            "Significant difference in order value between Delivered and Cancelled orders (p<0.05)."
            if p_val < 0.05
            else "No significant difference in order value between Delivered and Cancelled orders (p≥0.05)."
        ),
    }


def test_pearson_distance_vs_delivery_time(df: pd.DataFrame) -> dict:
    """
    Pearson correlation test: distance_km vs actual_delivery_min.
    """
    subset = df[df["is_delivered"]].dropna(subset=["distance_km", "actual_delivery_min"])
    r, p_val = stats.pearsonr(subset["distance_km"], subset["actual_delivery_min"])
    return {
        "test": "Pearson Correlation Test",
        "variables": "distance_km vs actual_delivery_min",
        "r_coefficient": round(r, 4),
        "p_value": round(p_val, 6),
        "significant": p_val < 0.05,
        "interpretation": (
            f"Statistically significant {'positive' if r > 0 else 'negative'} correlation "
            f"(r={r:.3f}, p<0.05). Distance {'increases' if r > 0 else 'decreases'} delivery time."
            if p_val < 0.05
            else f"No significant correlation between distance and delivery time (r={r:.3f}, p≥0.05)."
        ),
    }


def run_all_stats(master: pd.DataFrame) -> dict:
    """Run all statistical analyses and return results dict."""
    numeric_cols = [
        "total_amount_inr", "subtotal_inr", "discount_inr", "discount_percent",
        "delivery_fee_inr", "tax_inr", "distance_km",
        "actual_delivery_min", "expected_delivery_min", "delivery_delay_min",
        "customer_rating", "items_count"
    ]
    # Only keep cols that exist
    numeric_cols = [c for c in numeric_cols if c in master.columns]

    desc_stats = descriptive_stats(master, numeric_cols)
    pearson_corr = pearson_correlation_matrix(master, numeric_cols)
    spearman_corr = spearman_correlation_matrix(master, numeric_cols)

    tests = {
        "anova_traffic_delivery": test_anova_delivery_time_by_traffic(master),
        "kruskal_city_rating":    test_kruskal_rating_by_city(master),
        "chi2_promo_payment":     test_chi_square_promo_vs_payment(master),
        "ttest_delivered_cancelled": test_ttest_delivered_vs_cancelled(master),
        "pearson_distance_time":  test_pearson_distance_vs_delivery_time(master),
    }

    return {
        "descriptive": desc_stats,
        "pearson_corr": pearson_corr,
        "spearman_corr": spearman_corr,
        "tests": tests,
    }


if __name__ == "__main__":
    _, master = get_clean_data()
    results = run_all_stats(master)

    print("\n=== DESCRIPTIVE STATISTICS ===")
    print(results["descriptive"].to_string(index=False))

    print("\n=== PEARSON CORRELATION (selected cols) ===")
    key_cols = ["total_amount_inr", "distance_km", "actual_delivery_min",
                "customer_rating", "discount_percent"]
    key_cols = [c for c in key_cols if c in master.columns]
    print(master[key_cols].corr(method="pearson").round(3).to_string())

    print("\n=== STATISTICAL TESTS ===")
    for name, t in results["tests"].items():
        print(f"\n{t['test']}: {t.get('variable', t.get('variables',''))}")
        print(f"  Result  → {'SIGNIFICANT' if t['significant'] else 'NOT SIGNIFICANT'}")
        print(f"  Insight → {t['interpretation']}")
