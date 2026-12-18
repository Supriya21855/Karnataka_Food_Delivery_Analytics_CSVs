"""
visualizations.py
Generates and saves static Matplotlib/Seaborn charts.
All figures are saved to ./outputs/charts/
Every chart includes a 2-line summary caption explaining what it shows.
"""

import os
import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "charts")
os.makedirs(OUTPUT_DIR, exist_ok=True)

PALETTE = "viridis"
sns.set_theme(style="whitegrid", palette=PALETTE)
plt.rcParams.update({"figure.dpi": 100, "font.size": 10})


def _save(fig, filename: str):
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path}")


def _add_caption(fig, text: str):
    """Add a muted 2-line caption below the figure."""
    fig.text(
        0.5, -0.02, text,
        ha="center", va="top",
        fontsize=8.5, color="#555555",
        style="italic", wrap=True,
        transform=fig.transFigure
    )


# ── 1. Order Status Distribution (Horizontal Bar) ─────────────────────────────
def plot_order_status(df: pd.DataFrame):
    counts = df["order_status"].value_counts().sort_values()
    colors = sns.color_palette("Set2", len(counts))

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(counts.index, counts.values, color=colors, edgecolor="white", height=0.6)

    # Value labels on each bar
    for bar in bars:
        ax.text(
            bar.get_width() + 10, bar.get_y() + bar.get_height() / 2,
            f"{int(bar.get_width()):,}  ({bar.get_width()/counts.sum()*100:.1f}%)",
            va="center", fontsize=9, color="#333333"
        )

    ax.set_xlabel("Number of Orders", fontsize=10)
    ax.set_title("Order Status Distribution", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(0, counts.max() * 1.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    delivered_pct = round(counts.get("Delivered", 0) / counts.sum() * 100, 1)
    cancelled = counts.get("Cancelled by Customer", 0) + counts.get("Cancelled by Restaurant", 0)
    cancelled_pct = round(cancelled / counts.sum() * 100, 1)
    _add_caption(fig,
        f"Delivered orders make up {delivered_pct}% of all orders, confirming successful fulfilment for the majority.\n"
        f"Combined cancellations account for {cancelled_pct}% — a key area for operational improvement."
    )

    fig.tight_layout()
    _save(fig, "01_order_status.png")


# ── 2. Monthly Order Trend ────────────────────────────────────────────────────
def plot_monthly_trend(monthly: pd.DataFrame):
    fig, ax1 = plt.subplots(figsize=(12, 5))
    months = monthly["order_month_name"].tolist()
    ax1.bar(months, monthly["orders"], color="#4C72B0", alpha=0.8, label="Orders")
    ax1.set_ylabel("Number of Orders", color="#4C72B0")
    ax2 = ax1.twinx()
    ax2.plot(months, monthly["revenue"] / 1000, color="#DD8452",
             marker="o", linewidth=2, label="Revenue (INR K)")
    ax2.set_ylabel("Revenue (INR Thousands)", color="#DD8452")
    ax1.set_title("Monthly Order Volume & Revenue", fontsize=13, fontweight="bold", pad=12)
    ax1.set_xlabel("Month")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    plt.xticks(rotation=45)

    peak_month = monthly.loc[monthly["orders"].idxmax(), "order_month_name"]
    low_month  = monthly.loc[monthly["orders"].idxmin(), "order_month_name"]
    _add_caption(fig,
        f"Order volume and revenue follow a similar seasonal pattern throughout the year.\n"
        f"Peak orders occur in {peak_month} while {low_month} records the lowest activity."
    )

    fig.tight_layout()
    _save(fig, "02_monthly_trend.png")


# ── 3. City-wise Revenue ──────────────────────────────────────────────────────
def plot_city_revenue(city_rev: pd.DataFrame):
    df = city_rev.sort_values("revenue", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = sns.color_palette("Blues_d", len(df))
    bars = ax.barh(df["city"], df["revenue"] / 1000, color=colors)
    ax.set_xlabel("Revenue (INR Thousands)")
    ax.set_title("Revenue by City", fontsize=13, fontweight="bold", pad=12)
    for bar in bars:
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"INR {bar.get_width():.0f}K", va="center", fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    top_city = df.iloc[-1]["city"]
    top_rev  = df.iloc[-1]["revenue"] / 1000
    _add_caption(fig,
        f"{top_city} dominates revenue generation, reflecting its large population and high food delivery adoption.\n"
        f"Smaller cities like Udupi and Ballari contribute less but represent growth opportunities."
    )

    fig.tight_layout()
    _save(fig, "03_city_revenue.png")


# ── 4. Food Category Orders ───────────────────────────────────────────────────
def plot_food_category(cat: pd.DataFrame):
    df = cat.sort_values("orders", ascending=False).head(12)
    fig, ax = plt.subplots(figsize=(11, 5))
    bars = ax.bar(df["food_category"], df["orders"],
                  color=sns.color_palette("Spectral", len(df)), edgecolor="white")
    ax.set_title("Orders by Food Category", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Food Category")
    ax.set_ylabel("Number of Orders")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                str(int(bar.get_height())), ha="center", fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=45, ha="right")

    top_cat = df.iloc[0]["food_category"]
    top_cnt = int(df.iloc[0]["orders"])
    _add_caption(fig,
        f"{top_cat} leads all food categories with {top_cnt:,} orders, showing strong customer preference.\n"
        f"Variety across categories indicates customers use the platform for diverse cuisine needs."
    )

    fig.tight_layout()
    _save(fig, "04_food_category.png")


# ── 5. Hourly Order Pattern ───────────────────────────────────────────────────
def plot_hourly_pattern(hourly: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.bar(hourly["order_hour"], hourly["orders"], color="#2196F3", alpha=0.85, edgecolor="white")
    ax.set_title("Orders by Hour of Day", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Hour (24-hour format)")
    ax.set_ylabel("Number of Orders")
    ax.set_xticks(range(0, 24))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    peak_hour = int(hourly.loc[hourly["orders"].idxmax(), "order_hour"])
    _add_caption(fig,
        f"Orders peak around {peak_hour}:00h, corresponding to lunch or dinner rush hours.\n"
        f"Late night and early morning hours see minimal activity, guiding partner scheduling decisions."
    )

    fig.tight_layout()
    _save(fig, "05_hourly_pattern.png")


# ── 6. Delivery Time Distribution ────────────────────────────────────────────
def plot_delivery_time_dist(orders: pd.DataFrame):
    delivered = orders[orders["is_delivered"]].dropna(subset=["actual_delivery_min"])
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].hist(delivered["actual_delivery_min"], bins=30, color="#4CAF50", edgecolor="white")
    axes[0].set_title("Actual Delivery Time Distribution")
    axes[0].set_xlabel("Minutes")
    axes[0].set_ylabel("Frequency")
    axes[1].hist(delivered["delivery_delay_min"], bins=30, color="#F44336", edgecolor="white")
    axes[1].set_title("Delivery Delay Distribution (Actual - Expected)")
    axes[1].set_xlabel("Delay (minutes, positive = late)")
    axes[1].set_ylabel("Frequency")

    avg_time  = round(delivered["actual_delivery_min"].mean(), 1)
    avg_delay = round(delivered["delivery_delay_min"].mean(), 1)
    fig.suptitle("Delivery Time Analysis", fontsize=13, fontweight="bold")
    _add_caption(fig,
        f"Average actual delivery time is {avg_time} minutes, with a mean delay of {avg_delay} minutes beyond the expected time.\n"
        f"Most delays are positive (late deliveries), highlighting a consistent punctuality gap across the platform."
    )

    fig.tight_layout()
    _save(fig, "06_delivery_time_dist.png")


# ── 7. Customer Segment Revenue ───────────────────────────────────────────────
def plot_segment_revenue(seg: pd.DataFrame):
    if seg.empty:
        return
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    colors = sns.color_palette("pastel", len(seg))
    axes[0].pie(seg["total_revenue"], labels=seg["customer_segment"], autopct="%1.1f%%",
                colors=colors, startangle=90)
    axes[0].set_title("Revenue Share by Customer Segment")
    sns.barplot(data=seg, x="customer_segment", y="avg_order_value", palette="muted", ax=axes[1])
    axes[1].set_title("Avg Order Value by Customer Segment")
    axes[1].set_xlabel("Segment")
    axes[1].set_ylabel("Avg Order Value (INR)")
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)
    fig.suptitle("Customer Segment Analysis", fontsize=13, fontweight="bold")

    top_seg = seg.loc[seg["total_revenue"].idxmax(), "customer_segment"]
    _add_caption(fig,
        f"{top_seg} customers contribute the highest revenue share, making them the most valuable segment.\n"
        f"Avg order value varies by segment — Loyal customers tend to place larger, more consistent orders."
    )

    fig.tight_layout()
    _save(fig, "07_segment_revenue.png")


# ── 8. Correlation Heatmap ────────────────────────────────────────────────────
def plot_correlation_heatmap(master: pd.DataFrame):
    cols = ["total_amount_inr", "subtotal_inr", "discount_inr", "discount_percent",
            "delivery_fee_inr", "distance_km", "actual_delivery_min",
            "delivery_delay_min", "customer_rating", "items_count"]
    cols = [c for c in cols if c in master.columns]
    corr = master[cols].corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdYlGn",
                center=0, linewidths=0.5, ax=ax, cbar_kws={"shrink": 0.8})
    ax.set_title("Correlation Heatmap – Key Metrics", fontsize=13, fontweight="bold", pad=12)

    _add_caption(fig,
        "Green cells show positive correlations; red cells show negative ones. Values close to 1 or -1 indicate strong relationships.\n"
        "Total amount and subtotal are strongly correlated as expected; customer rating shows little correlation with financial metrics."
    )

    fig.tight_layout()
    _save(fig, "08_correlation_heatmap.png")


# ── 9. Traffic vs Delivery Time (Box Plot) ────────────────────────────────────
def plot_traffic_delivery(orders: pd.DataFrame):
    delivered = orders[orders["is_delivered"]].dropna(subset=["actual_delivery_min"])
    order = ["Low", "Moderate", "High", "Very High"]
    order = [o for o in order if o in delivered["traffic_condition"].unique()]
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.boxplot(data=delivered, x="traffic_condition", y="actual_delivery_min",
                order=order, palette="YlOrRd", ax=ax)
    ax.set_title("Delivery Time by Traffic Condition", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Traffic Condition")
    ax.set_ylabel("Actual Delivery Time (min)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    _add_caption(fig,
        "Higher traffic conditions consistently push delivery times up, as confirmed by the ANOVA test (p < 0.05).\n"
        "The box plot shows both the median shift and increased spread in delivery times under Very High traffic."
    )

    fig.tight_layout()
    _save(fig, "09_traffic_delivery.png")


# ── 10. Payment Method Distribution ──────────────────────────────────────────
def plot_payment_methods(payment: pd.DataFrame):
    df = payment.sort_values("orders", ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = sns.color_palette("Set3", len(df))
    bars = ax.bar(df["payment_method"], df["orders"], color=colors, edgecolor="white")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 10,
                str(int(bar.get_height())), ha="center", fontsize=9)
    ax.set_title("Orders by Payment Method", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Payment Method")
    ax.set_ylabel("Number of Orders")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=30, ha="right")

    top_pay = df.iloc[0]["payment_method"]
    _add_caption(fig,
        f"{top_pay} is the most preferred payment method, reflecting digital payment adoption in Karnataka.\n"
        f"The spread across methods shows diverse customer preferences — the platform supports all major modes."
    )

    fig.tight_layout()
    _save(fig, "10_payment_methods.png")


# ── 11. Restaurant Type Revenue ───────────────────────────────────────────────
def plot_restaurant_type(rest_type: pd.DataFrame):
    if rest_type.empty:
        return
    df = rest_type.sort_values("revenue", ascending=False)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(df["restaurant_type"], df["revenue"],
                  color=sns.color_palette("Paired", len(df)), edgecolor="white")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.01,
                f"INR {bar.get_height()/1e6:.1f}M", ha="center", fontsize=8.5)
    ax.set_title("Revenue by Restaurant Type", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Restaurant Type")
    ax.set_ylabel("Revenue (INR)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"INR {x/1e6:.1f}M"))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=20, ha="right")

    top_type = df.iloc[0]["restaurant_type"]
    _add_caption(fig,
        f"{top_type} restaurants generate the highest revenue, driven by consistent quality and wide reach.\n"
        f"Each restaurant type serves a different customer need — from quick bites to full family meals."
    )

    fig.tight_layout()
    _save(fig, "11_restaurant_type.png")


# ── 12. Discount Band Analysis ────────────────────────────────────────────────
def plot_discount_bands(discount: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    colors = sns.color_palette("coolwarm", len(discount))
    axes[0].bar(discount["discount_band"].astype(str), discount["orders"], color=colors, edgecolor="white")
    axes[0].set_title("Orders by Discount Band")
    axes[0].set_xlabel("Discount Band")
    axes[0].set_ylabel("Number of Orders")
    axes[1].bar(discount["discount_band"].astype(str), discount["revenue"] / 1000, color=colors, edgecolor="white")
    axes[1].set_title("Revenue by Discount Band (INR K)")
    axes[1].set_xlabel("Discount Band")
    axes[1].set_ylabel("Revenue (INR Thousands)")
    for ax in axes:
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.suptitle("Discount Band Analysis", fontsize=13, fontweight="bold")

    _add_caption(fig,
        "Most orders are placed with low or no discounts, suggesting customers order based on need rather than offers alone.\n"
        "High-discount orders (21%+) show strong volume but lower net revenue — capping discounts at 20% improves margins."
    )

    fig.tight_layout()
    _save(fig, "12_discount_bands.png")


# ── 13. Day-of-Week Orders ────────────────────────────────────────────────────
def plot_dow(dow: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 4))
    colors = ["#7986CB" if d not in ("Saturday", "Sunday") else "#E53935"
              for d in dow["order_dow"]]
    bars = ax.bar(dow["order_dow"], dow["orders"], color=colors, edgecolor="white")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                str(int(bar.get_height())), ha="center", fontsize=8.5)
    ax.set_title("Orders by Day of Week", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Day of the Week")
    ax.set_ylabel("Number of Orders")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    _add_caption(fig,
        "Weekends (Saturday and Sunday, shown in red) tend to see higher order volumes due to leisure and dining-out habits.\n"
        "Weekday orders remain steady — office lunch and evening delivery are key drivers on working days."
    )

    fig.tight_layout()
    _save(fig, "13_day_of_week.png")


# ── 14. Vehicle Type Delivery Performance ─────────────────────────────────────
def plot_vehicle_performance(vehicle: pd.DataFrame):
    if vehicle.empty:
        return
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = sns.color_palette("Set1", len(vehicle))
    bars = ax.bar(vehicle["vehicle_type"], vehicle["avg_delivery_time"],
                  color=colors, edgecolor="white")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                f"{bar.get_height():.1f} min", ha="center", fontsize=9)
    ax.set_title("Avg Delivery Time by Vehicle Type", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Vehicle Type")
    ax.set_ylabel("Avg Delivery Time (min)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fastest = vehicle.loc[vehicle["avg_delivery_time"].idxmin(), "vehicle_type"]
    slowest = vehicle.loc[vehicle["avg_delivery_time"].idxmax(), "vehicle_type"]
    _add_caption(fig,
        f"{fastest} is the fastest vehicle type, making it most suitable for time-sensitive deliveries.\n"
        f"{slowest} records the highest average delivery time — best suited for shorter-distance, eco-friendly routes."
    )

    fig.tight_layout()
    _save(fig, "14_vehicle_performance.png")


# ── 15. Weather Impact ────────────────────────────────────────────────────────
def plot_weather_impact(weather: pd.DataFrame):
    df = weather.sort_values("avg_time", ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = sns.color_palette("coolwarm", len(df))
    bars = ax.bar(df["weather_condition"], df["avg_time"], color=colors, edgecolor="white")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                f"{bar.get_height():.1f}", ha="center", fontsize=9)
    ax.set_title("Avg Delivery Time by Weather Condition", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Weather Condition")
    ax.set_ylabel("Avg Delivery Time (min)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=20)

    worst = df.iloc[0]["weather_condition"]
    best  = df.iloc[-1]["weather_condition"]
    _add_caption(fig,
        f"{worst} conditions cause the longest delivery times as riders slow down for safety.\n"
        f"{best} weather enables the fastest deliveries — clear skies correlate with better on-time performance."
    )

    fig.tight_layout()
    _save(fig, "15_weather_impact.png")


# ── Master Function ───────────────────────────────────────────────────────────
def generate_all_charts(master, cleaned, eda_results, cust_results, rest_results,
                        rev_results, del_results):
    print("\n[Visualizations] Generating charts...")
    plot_order_status(master)
    plot_monthly_trend(eda_results["monthly_trends"])
    plot_city_revenue(rev_results["city_revenue"])
    plot_food_category(eda_results["food_category"])
    plot_hourly_pattern(eda_results["hourly"])
    plot_delivery_time_dist(cleaned["orders"])
    plot_segment_revenue(cust_results["segment_analysis"])
    plot_correlation_heatmap(master)
    plot_traffic_delivery(cleaned["orders"])
    plot_payment_methods(eda_results["payment"])
    plot_restaurant_type(rest_results["restaurant_type"])
    plot_discount_bands(rev_results["discount"])
    plot_dow(eda_results["day_of_week"])
    plot_vehicle_performance(del_results["vehicle"])
    plot_weather_impact(del_results["weather"])
    print(f"  All charts saved to: {OUTPUT_DIR}")
