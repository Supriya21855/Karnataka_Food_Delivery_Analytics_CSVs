"""
main.py
Master pipeline — runs all analysis modules, generates charts, and exports results to Excel.
Execute: python -X utf8 main.py
"""

import os
import sys
# Force UTF-8 output on Windows (handles rupee symbol etc.)
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf_8"):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import warnings
warnings.filterwarnings("ignore")

import pandas as pd

# ── Modules ──────────────────────────────────────────────────────────────────
from data_cleaning import get_clean_data
from eda import run_eda
from statistical_analysis import run_all_stats
from customer_analysis import run_customer_analysis
from restaurant_analysis import run_restaurant_analysis
from revenue_analysis import run_revenue_analysis
from delivery_analysis import run_delivery_analysis
from visualizations import generate_all_charts

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def export_to_excel(results: dict, filename: str = "karnataka_food_delivery_analysis.xlsx"):
    """
    Export all analysis tables to separate sheets in one Excel workbook.
    Uses openpyxl for formatting.
    """
    path = os.path.join(OUTPUT_DIR, filename)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for sheet, df in results.items():
            if isinstance(df, pd.DataFrame):
                df.to_excel(writer, sheet_name=sheet[:31], index=False)
            elif isinstance(df, dict):
                # Convert scalar dicts to single-column DataFrames
                pd.DataFrame(list(df.items()), columns=["Metric", "Value"]).to_excel(
                    writer, sheet_name=sheet[:31], index=False
                )
    print(f"\n[Export] Excel report saved: {path}")
    return path


def print_banner(text: str):
    width = 60
    print("\n" + "=" * width)
    print(f"  {text}")
    print("=" * width)


def main():
    print_banner("Karnataka Food Delivery Analytics Pipeline")

    # ── Phase 1: Load & Clean ─────────────────────────────────────────────────
    print_banner("Step 1/7: Loading & Cleaning Data")
    cleaned, master = get_clean_data()
    for name, df in cleaned.items():
        print(f"  {name}: {df.shape[0]} rows, {df.shape[1]} cols")
    print(f"  Master (merged): {master.shape[0]} rows, {master.shape[1]} cols")

    # ── Phase 2: EDA ──────────────────────────────────────────────────────────
    print_banner("Step 2/7: Exploratory Data Analysis")
    eda = run_eda(master)
    print(f"  Order statuses: {eda['order_status']['order_status'].tolist()}")
    print(f"  Cities analysed: {len(eda['city_volume'])}")
    print(f"  Food categories: {len(eda['food_category'])}")

    # ── Phase 3: Statistics ───────────────────────────────────────────────────
    print_banner("Step 3/7: Statistical Analysis")
    stats_results = run_all_stats(master)
    print("  Descriptive stats computed for", len(stats_results["descriptive"]), "columns")
    for t_name, t_res in stats_results["tests"].items():
        status = "SIGNIFICANT [YES]" if t_res["significant"] else "not significant"
        print(f"  [{t_res['test']}] {status}")

    # ── Phase 4: Customer Analysis ────────────────────────────────────────────
    print_banner("Step 4/7: Customer Analysis")
    cust = run_customer_analysis(cleaned)
    print(f"  Total customers: {cust['repeat_stats']['total_customers']}")
    print(f"  Repeat customers: {cust['repeat_stats']['repeat_customers']} "
          f"({cust['repeat_stats']['repeat_pct']}%)")

    # ── Phase 5: Restaurant Analysis ──────────────────────────────────────────
    print_banner("Step 5/7: Restaurant Analysis")
    rest = run_restaurant_analysis(cleaned)
    print(f"  Restaurants analysed: {len(rest['performance'])}")
    print(f"  Active: {rest['active_stats']['active']} / {rest['active_stats']['total_restaurants']}")
    print(f"  Top revenue restaurant: {rest['performance'].iloc[0]['restaurant_name']}")

    # ── Phase 6: Revenue & Delivery ───────────────────────────────────────────
    print_banner("Step 6/7: Revenue & Delivery Analysis")
    rev = run_revenue_analysis(cleaned)
    kpis = rev["kpis"]
    print(f"  Total Orders:     {kpis['total_orders']:,}")
    print(f"  Total Revenue:    INR {kpis['total_revenue_inr']:,.2f}")
    print(f"  Avg Order Value:  INR {kpis['avg_order_value_inr']:,.2f}")
    print(f"  Delivery Rate:    {kpis['delivery_rate_pct']}%")
    print(f"  Total Discount:   INR {kpis['total_discount_inr']:,.2f}")

    deliv = run_delivery_analysis(cleaned)
    d_kpis = deliv["kpis"]
    print(f"  On-Time Rate:     {d_kpis['on_time_pct']}%")
    print(f"  Avg Delivery:     {d_kpis['avg_actual_delivery_min']} min")
    print(f"  Avg Delay:        {d_kpis['avg_delay_min']} min")

    # ── Phase 7: Visualizations & Export ──────────────────────────────────────
    print_banner("Step 7/7: Generating Charts & Exporting Excel")
    generate_all_charts(master, cleaned, eda, cust, rest, rev, deliv)

    # Build export dict
    excel_data = {
        "KPIs":               kpis,
        "Delivery_KPIs":      d_kpis,
        "EDA_Order_Status":   eda["order_status"],
        "EDA_City_Volume":    eda["city_volume"],
        "EDA_Monthly":        eda["monthly_trends"],
        "EDA_Food_Category":  eda["food_category"],
        "EDA_Payment":        eda["payment"],
        "EDA_Order_Type":     eda["order_type"],
        "EDA_Hourly":         eda["hourly"],
        "Stats_Descriptive":  stats_results["descriptive"],
        "Pearson_Corr":       stats_results["pearson_corr"].reset_index(),
        "Cust_Segments":      cust["segment_analysis"],
        "Cust_Top10":         cust["top_customers"],
        "Rest_Performance":   rest["performance"],
        "Rest_Top10":         rest["top_restaurants"],
        "Rest_Cuisine":       rest["cuisine"],
        "Rev_Monthly":        rev["monthly"],
        "Rev_Discount":       rev["discount"],
        "Rev_Promo_ROI":      rev["promo_roi"],
        "Rev_City":           rev["city_revenue"],
        "Del_Partner_Perf":   deliv["partner_perf"],
        "Del_Top_Partners":   deliv["top_partners"],
        "Del_Vehicle":        deliv["vehicle"],
        "Del_Traffic":        deliv["traffic"],
        "Del_Weather":        deliv["weather"],
        "Del_Distance_Band":  deliv["distance_band"],
        "Del_City":           deliv["city_delivery"],
    }
    excel_path = export_to_excel(excel_data)

    print_banner("Pipeline Complete!")
    print(f"  Excel report:  {excel_path}")
    print(f"  Charts folder: {os.path.join(OUTPUT_DIR, 'charts')}")
    print("\n  To launch the interactive dashboard, run:")
    print("  streamlit run dashboard/app.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
