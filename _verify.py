"""Quick verification that all modules load and produce results."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_cleaning import get_clean_data
from revenue_analysis import kpi_summary
from delivery_analysis import delivery_kpis

cleaned, master = get_clean_data()
kpis = kpi_summary(cleaned["orders"])
dkpis = delivery_kpis(cleaned["orders"])

print("Module imports: OK")
print(f"Total orders: {kpis['total_orders']}")
print(f"Total revenue INR: {kpis['total_revenue_inr']}")
print(f"Delivery rate: {kpis['delivery_rate_pct']}%")
print(f"On-time rate: {dkpis['on_time_pct']}%")
print(f"Avg delivery: {dkpis['avg_actual_delivery_min']} min")
print("Verification PASSED")
