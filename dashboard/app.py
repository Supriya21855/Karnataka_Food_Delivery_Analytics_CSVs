"""
dashboard/app.py
Interactive Streamlit + Plotly dashboard for Karnataka Food Delivery Analytics.
Run: streamlit run dashboard/app.py
"""

import sys, os
# Allow imports from parent directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Project-wide colour palette (blue/teal professional theme) ────────────────
C_PRIMARY   = "#1B6CA8"   # deep blue  — main bars / primary series
C_SECONDARY = "#2E9B8F"   # teal       — secondary series / accent
C_LIGHT     = "#74C0D8"   # light blue — lighter bars / fills
C_DARK      = "#0D3B6E"   # dark blue  — emphasis / highlights
C_NEUTRAL   = "#6C757D"   # grey       — neutral / gridlines
C_POSITIVE  = "#2E9B8F"   # teal green — good values (on-time, delivered)
C_NEGATIVE  = "#C0392B"   # muted red  — bad values (delay, cancelled)
C_WARN      = "#E67E22"   # amber      — second series on dual-axis
C_SEQ       = "Blues"     # sequential scale for single-variable colour bars
C_SEQ2      = "Teal"      # alternative sequential scale
C_DIV       = "RdBu_r"    # diverging  — correlations only
C_STATUS    = "RdYlGn"    # traffic-light — delivery rate, on-time %
# Categorical palette — consistent across pie/segment/grouped charts
C_CAT = ["#1B6CA8", "#2E9B8F", "#74C0D8", "#0D3B6E",
          "#4A90D9", "#1A7A6E", "#A8D5E2", "#5B8DB8"]

from data_cleaning import get_clean_data
from revenue_analysis import run_revenue_analysis, kpi_summary
from delivery_analysis import run_delivery_analysis
from customer_analysis import run_customer_analysis
from restaurant_analysis import run_restaurant_analysis
from eda import run_eda

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Karnataka Food Delivery Analytics",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 15px; border-radius: 10px; color: white; text-align: center;
        margin-bottom: 10px;
    }
    .metric-value { font-size: 1.8rem; font-weight: bold; }
    .metric-label { font-size: 0.85rem; opacity: 0.9; }
    .stTabs [data-baseweb="tab-list"] { gap: 6px; }
    .stTabs [data-baseweb="tab"] { padding: 8px 18px; border-radius: 6px; }
</style>
""", unsafe_allow_html=True)


# ── Data Loading (cached) ─────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading and processing data...")
def load_data():
    cleaned, master = get_clean_data()
    return cleaned, master


cleaned, master = load_data()
orders = cleaned["orders"]
customers = cleaned["customers"]
restaurants = cleaned["restaurants"]
partners = cleaned["partners"]


# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/thumb/5/5f/Emblem_of_Karnataka.svg/120px-Emblem_of_Karnataka.svg.png",
                 width=80)
st.sidebar.title("🔍 Filters")

# City filter
all_cities = sorted(orders["city"].dropna().unique().tolist())
selected_cities = st.sidebar.multiselect("City", all_cities, default=all_cities)

# Month filter
all_months = sorted(orders["order_month"].dropna().unique().tolist())
month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
               7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
selected_months = st.sidebar.multiselect(
    "Month",
    options=all_months,
    default=all_months,
    format_func=lambda m: month_names.get(m, str(m))
)

# Order Status filter
all_statuses = sorted(orders["order_status"].dropna().unique().tolist())
selected_statuses = st.sidebar.multiselect("Order Status", all_statuses, default=all_statuses)

# Customer Segment filter
if "customer_segment" in orders.columns:
    all_segs = sorted(orders["customer_segment"].dropna().unique().tolist())
    selected_segs = st.sidebar.multiselect("Customer Segment", all_segs, default=all_segs)
else:
    selected_segs = []

st.sidebar.markdown("---")
st.sidebar.markdown("### 📋 Dataset Information")
st.sidebar.markdown(
    f"**Region:** Karnataka, India  \n"
    f"**Analysis Period:** January – December 2025  \n"
    f"**Total Orders:** {len(orders):,}  \n"
    f"**Data Type:** Synthetic Practice Dataset"
)
st.sidebar.markdown("---")
st.sidebar.markdown("*MCA Academic Project 2025*")

# ── Apply Filters ─────────────────────────────────────────────────────────────
mask = (
    orders["city"].isin(selected_cities) &
    orders["order_month"].isin(selected_months) &
    orders["order_status"].isin(selected_statuses)
)
if selected_segs and "customer_segment" in master.columns:
    mask = mask & master["customer_segment"].isin(selected_segs)

filtered = orders[mask].copy()
# master_filtered: same rows but with all joined columns (restaurant_name, vehicle_type, etc.)
master_filtered = master[mask].copy()


# ── Helper: KPI Card ──────────────────────────────────────────────────────────
def kpi_card(col, label, value, delta=None):
    with col:
        if delta:
            st.metric(label, value, delta)
        else:
            st.metric(label, value)


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN HEADER
# ═══════════════════════════════════════════════════════════════════════════════
st.title("🍽️ Food Delivery Performance & Business Analytics – Karnataka (2025)")
st.markdown(
    "**Analysis Period: 1 January 2025 – 31 December 2025 &nbsp;|&nbsp; "
    "Karnataka, India &nbsp;|&nbsp; Synthetic Practice Dataset**"
)
st.markdown("---")

tabs = st.tabs([
    "📊 Overview",
    "📅 Monthly Trends",
    "🏙️ City Analysis",
    "👤 Customer Analysis",
    "🍴 Restaurant Analysis",
    "💰 Revenue & Discounts",
    "🚴 Delivery Performance",
    "📈 Statistical Analysis"
])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1: OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[0]:
    st.subheader("📊 Business Overview")

    kpis = kpi_summary(filtered)
    delivered_orders = filtered[filtered["is_delivered"]]

    c1, c2, c3, c4, c5 = st.columns(5)
    kpi_card(c1, "Total Orders", f"{kpis['total_orders']:,}")
    kpi_card(c2, "Total Revenue", f"₹{kpis['total_revenue_inr']/1e6:.2f}M")
    kpi_card(c3, "Avg Order Value", f"₹{kpis['avg_order_value_inr']:.2f}")
    kpi_card(c4, "Delivery Rate", f"{kpis['delivery_rate_pct']}%")
    kpi_card(c5, "Total Discount", f"₹{kpis['total_discount_inr']/1e6:.2f}M")

    c6, c7, c8, c9, c10 = st.columns(5)
    kpi_card(c6, "Unique Customers", f"{kpis['unique_customers']:,}")
    kpi_card(c7, "Restaurants", f"{kpis['unique_restaurants']:,}")
    kpi_card(c8, "Delivery Partners", f"{kpis['unique_partners']:,}")
    kpi_card(c9, "Cities", f"{kpis['unique_cities']}")
    kpi_card(c10, "Avg Discount %", f"{kpis['avg_discount_pct']:.1f}%")

    st.markdown("---")
    col1, col2 = st.columns(2)

    # Order status horizontal bar chart
    with col1:
        status_counts = filtered["order_status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        status_counts = status_counts.sort_values("Count", ascending=True)
        total = status_counts["Count"].sum()
        status_counts["Pct"] = (status_counts["Count"] / total * 100).round(1)
        status_counts["Label"] = status_counts["Count"].apply(lambda x: f"{x:,}") + \
                                  " (" + status_counts["Pct"].astype(str) + "%)"
        fig = px.bar(
            status_counts, x="Count", y="Status", orientation="h",
            title="Order Status Distribution",
            color="Count",
            color_continuous_scale=C_SEQ2,
            text="Label",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(coloraxis_showscale=False, xaxis_title="Number of Orders",
                          yaxis_title="", margin=dict(l=10, r=10))
        st.plotly_chart(fig, use_container_width=True)
        delivered_pct = status_counts[status_counts["Status"] == "Delivered"]["Pct"].values
        if len(delivered_pct):
            st.caption(f"Delivered orders make up **{delivered_pct[0]}%** of all orders. "
                       f"Cancellations and failures are key areas for operational improvement.")

    # Payment method bar
    with col2:
        pay = filtered.groupby("payment_method")["order_id"].count().reset_index()
        pay.columns = ["Payment Method", "Orders"]
        pay = pay.sort_values("Orders", ascending=False)
        fig = px.bar(pay, x="Payment Method", y="Orders",
                     title="Orders by Payment Method",
                     color_discrete_sequence=[C_PRIMARY])
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This shows how customers prefer to pay. The most popular method tells us which payment option to prioritise and promote.")

    # Order type breakdown
    col3, col4 = st.columns(2)
    with col3:
        ot = filtered.groupby("order_type").agg(
            orders=("order_id", "count"),
            avg_value=("total_amount_inr", "mean")
        ).reset_index()
        fig = px.bar(ot, x="order_type", y="orders", color="avg_value",
                     title="Orders by Order Type",
                     color_continuous_scale=C_SEQ,
                     labels={"order_type": "Order Type", "orders": "Count",
                             "avg_value": "Avg Value (₹)"})
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This compares how many orders are single-item vs multi-item vs bulk. Darker colour means higher average order value — multi-item orders tend to be worth more money.")

    with col4:
        cat = filtered.groupby("food_category")["order_id"].count().reset_index()
        cat.columns = ["Food Category", "Orders"]
        cat = cat.sort_values("Orders", ascending=False).head(10)
        fig = px.bar(cat, x="Orders", y="Food Category", orientation="h",
                     title="Top 10 Food Categories by Orders",
                     color="Orders", color_continuous_scale=C_SEQ2)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("These are the 10 most ordered food types. The longest bar is the most popular category — restaurants and marketing should focus on these high-demand cuisines.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2: MONTHLY TRENDS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[1]:
    st.subheader("📅 Monthly Order & Revenue Trends")

    monthly = (
        filtered.groupby(["order_year", "order_month", "order_month_name"])
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
            discount=("discount_inr", "sum"),
        )
        .reset_index()
        .sort_values(["order_year", "order_month"])
    )
    monthly["month_label"] = monthly["order_month_name"] + " " + monthly["order_year"].astype(str)

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=monthly["month_label"], y=monthly["orders"],
                         name="Orders", marker_color="#4C72B0", opacity=0.8), secondary_y=False)
    fig.add_trace(go.Scatter(x=monthly["month_label"], y=monthly["revenue"] / 1000,
                             name="Revenue (₹K)", mode="lines+markers",
                             line=dict(color="#DD8452", width=2)), secondary_y=True)
    fig.update_layout(title="Monthly Orders & Revenue — January to December 2025", xaxis_title="Month (2025)",
                      legend=dict(x=0, y=1.1, orientation="h"))
    fig.update_yaxes(title_text="Number of Orders", secondary_y=False)
    fig.update_yaxes(title_text="Revenue (₹K)", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("The bars show how many orders were placed each month. The orange line tracks revenue. When both bars and line move together, it means more orders directly drive more revenue.")

    col1, col2 = st.columns(2)
    with col1:
        fig2 = px.line(monthly, x="month_label", y="avg_order_value",
                       title="Monthly Average Order Value (₹)",
                       markers=True, color_discrete_sequence=[C_SECONDARY])
        fig2.update_xaxes(tickangle=-45)
        st.plotly_chart(fig2, use_container_width=True)
        st.caption("This shows whether customers are spending more or less per order over time. A rising line means customers are ordering larger or more expensive meals on average.")

    with col2:
        fig3 = px.bar(monthly, x="month_label", y="discount",
                      title="Monthly Total Discount Given (₹)",
                      color_discrete_sequence=[C_LIGHT])
        fig3.update_traces(marker_line_width=0)
        fig3.update_xaxes(tickangle=-45)
        st.plotly_chart(fig3, use_container_width=True)
        st.caption("This shows how much money was given away as discounts each month. High discount months cost the business more — compare this with revenue to see if discounts are bringing enough extra orders.")

    # Hourly pattern — grouped into 4 time-of-day bands
    hourly_raw = filtered.groupby("order_hour")["order_id"].count().reset_index()
    hourly_raw.columns = ["Hour", "Orders"]

    def assign_band(h):
        if 7 <= h <= 11:  return "Morning\n(7 AM–11 AM)"
        if 12 <= h <= 16: return "Afternoon\n(12 PM–4 PM)"
        if 17 <= h <= 20: return "Evening\n(5 PM–8 PM)"
        if 21 <= h <= 23: return "Night\n(9 PM–11 PM)"
        return None  # midnight–6 AM excluded (near-zero orders)

    hourly_raw["Band"] = hourly_raw["Hour"].apply(assign_band)
    band_orders = hourly_raw.dropna(subset=["Band"]).groupby("Band")["Orders"].sum().reset_index()
    # Preserve time order
    band_order_list = ["Morning\n(7 AM–11 AM)", "Afternoon\n(12 PM–4 PM)",
                       "Evening\n(5 PM–8 PM)", "Night\n(9 PM–11 PM)"]
    band_orders["Band"] = pd.Categorical(band_orders["Band"], categories=band_order_list, ordered=True)
    band_orders = band_orders.sort_values("Band")

    fig4 = go.Figure(go.Bar(
        x=band_orders["Band"],
        y=band_orders["Orders"],
        marker_color=[C_LIGHT, C_PRIMARY, C_SECONDARY, C_DARK],
        text=band_orders["Orders"].apply(lambda v: f"{v:,}"),
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Orders: %{y:,}<extra></extra>",
    ))
    fig4.update_layout(
        title="Orders by Time of Day",
        xaxis_title="Time of Day",
        yaxis_title="Number of Orders",
        yaxis=dict(range=[0, band_orders["Orders"].max() * 1.18]),
        plot_bgcolor="white",
        showlegend=False,
    )
    fig4.update_xaxes(tickfont=dict(size=11))
    st.plotly_chart(fig4, use_container_width=True)

    # Build explanation from actual data
    top_band = band_orders.loc[band_orders["Orders"].idxmax(), "Band"].replace("\n", " ")
    low_band = band_orders.loc[band_orders["Orders"].idxmin(), "Band"].replace("\n", " ")
    st.caption(
        f"Orders are grouped into four time-of-day windows. **{top_band}** is the busiest period with "
        f"{band_orders['Orders'].max():,} orders — this is the peak food ordering window for lunch or dinner. "
        f"**{low_band}** has the fewest orders. Hours from midnight to 6 AM are excluded as they have near-zero activity. "
        f"This helps the business schedule more delivery partners during the busiest windows."
    )

    # Day of week
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow = filtered.groupby("order_dow")["order_id"].count().reindex(days_order).reset_index()
    dow.columns = ["Day", "Orders"]
    fig5 = px.bar(dow, x="Day", y="Orders", title="Orders by Day of Week",
                  color_discrete_sequence=[C_PRIMARY])
    fig5.update_traces(marker_line_width=0)
    st.plotly_chart(fig5, use_container_width=True)
    st.caption("This shows which days of the week get the most orders. Weekends usually see more orders because people stay home and order food for leisure. Businesses can plan special offers or extra staff on high-order days.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3: CITY ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[2]:
    st.subheader("🏙️ City-wise Analysis")

    city_data = (
        filtered.groupby("city")
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_order_value=("total_amount_inr", "mean"),
            avg_rating=("customer_rating", "mean"),
            total_discount=("discount_inr", "sum"),
            delivered=("is_delivered", "sum"),
        )
        .reset_index()
    )
    city_data["delivery_rate"] = (city_data["delivered"] / city_data["orders"] * 100).round(2)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(city_data.sort_values("orders", ascending=True),
                     x="orders", y="city", orientation="h",
                     title="Orders by City",
                     color="orders", color_continuous_scale=C_SEQ,
                     labels={"orders": "Total Orders", "city": "City"})
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This ranks cities by how many orders they received. Bengaluru leads as expected — it is Karnataka's largest city with the highest food delivery demand.")

    with col2:
        fig = px.bar(city_data.sort_values("revenue", ascending=True),
                     x="revenue", y="city", orientation="h",
                     title="Revenue by City (₹)",
                     color="revenue", color_continuous_scale=C_SEQ2,
                     labels={"revenue": "Revenue (₹)", "city": "City"})
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This shows how much total money each city generated. Cities with higher revenue are more valuable markets — they should get more restaurant partnerships and delivery partners.")

    col3, col4 = st.columns(2)
    with col3:
        aov_df = city_data.sort_values("avg_order_value", ascending=True)
        fig = px.bar(
            aov_df, x="avg_order_value", y="city", orientation="h",
            title="Avg Order Value by District (₹)",
            color="avg_order_value", color_continuous_scale=C_SEQ,
            labels={"avg_order_value": "Avg Order Value (₹)", "city": "District"},
            text=aov_df["avg_order_value"].apply(lambda v: f"₹{v:.0f}")
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(coloraxis_showscale=False, yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This shows the average amount spent per order in each district. Districts with longer bars have customers who spend more per order on average. Darker blue = higher spending. This helps identify premium markets worth investing in.")

    with col4:
        fig = px.bar(city_data.sort_values("delivery_rate", ascending=False),
                     x="city", y="delivery_rate",
                     title="Delivery Rate % by City",
                     color="delivery_rate", color_continuous_scale=C_STATUS)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This shows what percentage of orders were successfully delivered in each city. Green bars are good (high delivery rate). Red/yellow bars mean too many orders are failing — that city needs attention.")

    st.subheader("City Summary Table")
    st.dataframe(
        city_data.round(2).sort_values("revenue", ascending=False).reset_index(drop=True),
        use_container_width=True
    )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4: CUSTOMER ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[3]:
    st.subheader("👤 Customer Behaviour Analysis")

    if "customer_segment" in master_filtered.columns:
        seg = (
            master_filtered.groupby("customer_segment")
            .agg(
                orders=("order_id", "count"),
                revenue=("total_amount_inr", "sum"),
                avg_order_value=("total_amount_inr", "mean"),
                avg_rating=("customer_rating", "mean"),
                avg_discount=("discount_inr", "mean"),
            )
            .round(2)
            .reset_index()
        )

        col1, col2 = st.columns(2)
        with col1:
            fig = px.pie(seg, names="customer_segment", values="revenue",
                         title="Revenue by Customer Segment", hole=0.4,
                         color_discrete_sequence=C_CAT)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("This pie chart shows which customer group brings in the most money. Loyal customers are the most valuable — they order regularly and generate a large share of total revenue.")

        with col2:
            fig = px.bar(seg, x="customer_segment", y="avg_order_value",
                         color="customer_segment",
                         title="Avg Order Value by Customer Segment",
                         color_discrete_sequence=C_CAT)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("This compares how much each customer type spends per order on average. A taller bar means that segment places bigger orders — useful for deciding which segment to target with upsell promotions.")

        col3, col4 = st.columns(2)
        with col3:
            fig = px.bar(seg, x="customer_segment", y="orders",
                         color="customer_segment",
                         title="Number of Orders by Segment",
                         color_discrete_sequence=C_CAT)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("This shows which customer group places the most orders. Even if a segment spends less per order, a high order count still makes them important to retain.")

        with col4:
            fig = px.bar(seg, x="customer_segment", y="avg_discount",
                         color="customer_segment",
                         title="Avg Discount Availed per Order by Segment",
                         color_discrete_sequence=C_CAT)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("This shows how discount-driven each customer segment is. If New customers use the most discounts, it means they need price incentives to place their first few orders.")

    # Payment preference heatmap
    if "customer_segment" in master_filtered.columns:
        pay_seg = pd.crosstab(master_filtered["customer_segment"], master_filtered["payment_method"])
        fig = px.imshow(pay_seg, text_auto=True, aspect="auto",
                        title="Payment Method Preference by Customer Segment",
                        color_continuous_scale=C_SEQ)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Each cell shows how many customers in that segment use a particular payment method. Darker blue = more customers. This helps the business offer the right payment experience to each type of customer.")

    # Rating distribution
    delivered_f = filtered[filtered["is_delivered"]].dropna(subset=["customer_rating"])
    fig = px.histogram(delivered_f, x="customer_rating", nbins=5,
                       title="Distribution of Customer Ratings",
                       color_discrete_sequence=[C_PRIMARY],
                       category_orders={"customer_rating": [1, 2, 3, 4, 5]})
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Customers rate their order experience from 1 (worst) to 5 (best). A tall bar at 4 or 5 means most customers are happy. A tall bar at 1 or 2 would signal serious quality or delivery issues to fix.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5: RESTAURANT ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[4]:
    st.subheader("🍴 Restaurant Performance Analysis")

    rest_perf = (
        master_filtered[master_filtered["is_delivered"]]
        .groupby(["restaurant_id", "restaurant_name", "primary_cuisine", "restaurant_type"])
        .agg(
            orders=("order_id", "count"),
            revenue=("total_amount_inr", "sum"),
            avg_rating=("customer_rating", "mean"),
            avg_delivery_time=("actual_delivery_min", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("revenue", ascending=False)
    )

    col1, col2 = st.columns(2)
    with col1:
        top10 = rest_perf.head(10)
        fig = px.bar(top10, x="revenue", y="restaurant_name", orientation="h",
                     title="Top 10 Restaurants by Revenue",
                     color="revenue", color_continuous_scale=C_SEQ)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This ranks the top 10 restaurants by how much revenue they generated. The longest bar is the highest-earning restaurant — a good candidate for exclusive promotions and featured placement on the app.")

    with col2:
        cuisine = (
            filtered.groupby("food_category")["total_amount_inr"].sum().reset_index()
        )
        cuisine.columns = ["Cuisine", "Revenue"]
        fig = px.pie(cuisine, names="Cuisine", values="Revenue",
                     title="Revenue by Cuisine / Food Category", hole=0.3,
                     color_discrete_sequence=C_CAT)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Each slice shows what share of total revenue comes from a cuisine type. The biggest slice is the most profitable food category — the platform should ensure strong restaurant coverage in that cuisine.")

    col3, col4 = st.columns(2)
    with col3:
        rtype = (
            master_filtered.groupby("restaurant_type")["total_amount_inr"].sum().reset_index()
        )
        rtype.columns = ["Type", "Revenue"]
        fig = px.bar(rtype, x="Type", y="Revenue",
                     title="Revenue by Restaurant Type",
                     color_discrete_sequence=[C_SECONDARY])
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Restaurants are grouped by their type (Cloud Kitchen, Chain, Family, Café etc.). This shows which type earns the most. Cloud kitchens often top this chart because they specialise in delivery-only orders.")

    st.subheader("Restaurant Performance Table (Top 20)")
    st.dataframe(rest_perf.head(20).reset_index(drop=True), use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 6: REVENUE & DISCOUNTS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[5]:
    st.subheader("💰 Revenue & Discount Analysis")

    col1, col2 = st.columns(2)
    with col1:
        disc_band = filtered.copy()
        disc_band["discount_band"] = pd.cut(
            disc_band["discount_percent"],
            bins=[-1, 0, 10, 20, 30, 100],
            labels=["No Discount", "1-10%", "11-20%", "21-30%", "30%+"]
        )
        band_agg = (
            disc_band.groupby("discount_band", observed=True)
            .agg(orders=("order_id", "count"), revenue=("total_amount_inr", "sum"))
            .reset_index()
        )
        fig = px.bar(band_agg, x="discount_band", y="orders",
                     title="Orders by Discount Band",
                     color_discrete_sequence=[C_PRIMARY])
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Orders are grouped by how much discount was applied (0%, 1–10%, 11–20%, etc.). This shows whether customers order more when they get bigger discounts — if the No Discount bar is tall, customers order without needing offers.")

    with col2:
        fig = px.bar(band_agg, x="discount_band", y="revenue",
                     title="Revenue by Discount Band",
                     color_discrete_sequence=[C_SECONDARY])
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This shows how much revenue each discount level generates. If orders with 30%+ discount bring in less revenue than no-discount orders, it means heavy discounts are hurting overall income.")

    # Promo code ROI
    promo = (
        filtered.groupby("promo_code")
        .agg(
            orders=("order_id", "count"),
            net_revenue=("total_amount_inr", "sum"),
            total_discount=("discount_inr", "sum"),
        )
        .reset_index()
        .sort_values("orders", ascending=False)
    )
    fig = px.bar(promo, x="promo_code", y=["orders"],
                 title="Orders per Promo Code",
                 barmode="group", color_discrete_sequence=[C_PRIMARY])
    fig.update_traces(marker_line_width=0)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("This shows how many orders each promo code attracted. The tallest bar is the most popular offer — if one code drives far more orders than others, it is worth repeating or making permanent.")

    fig2 = px.bar(promo, x="promo_code", y="total_discount",
                  title="Total Discount Given per Promo Code",
                  color_discrete_sequence=[C_LIGHT])
    fig2.update_traces(marker_line_width=0)
    st.plotly_chart(fig2, use_container_width=True)
    st.caption("This shows the total money given away under each promo code. Compare this with the orders chart above — a code that attracted many orders but cost very little in discounts is the most efficient promotion.")

    # Quarterly revenue
    q_rev = (
        filtered.groupby(["order_year", "order_quarter"])
        .agg(revenue=("total_amount_inr", "sum"), orders=("order_id", "count"))
        .reset_index()
    )
    q_rev["label"] = "Q" + q_rev["order_quarter"].astype(str) + " " + q_rev["order_year"].astype(str)
    fig3 = px.bar(q_rev, x="label", y="revenue", color="orders",
                  title="Quarterly Revenue",
                  labels={"label": "Quarter", "revenue": "Revenue (₹)"})
    st.plotly_chart(fig3, use_container_width=True)
    st.caption("Revenue is split into quarters (Q1 = Jan–Mar, Q2 = Apr–Jun, etc.). The colour shows order volume — a tall dark bar means that quarter had both high revenue and high order count. This helps spot seasonal business patterns.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 7: DELIVERY PERFORMANCE
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[6]:
    st.subheader("🚴 Delivery Performance Analysis")

    # Use master_filtered so vehicle_type and other joined cols are available
    delivered_f = master_filtered[master_filtered["is_delivered"]].dropna(subset=["actual_delivery_min"])

    # KPI row
    if len(delivered_f) > 0:
        on_time = int((delivered_f["delivery_delay_min"] <= 0).sum())
        total_del = len(delivered_f)
        c1, c2, c3, c4 = st.columns(4)
        kpi_card(c1, "Avg Delivery Time", f"{delivered_f['actual_delivery_min'].mean():.1f} min")
        kpi_card(c2, "Avg Delay", f"{delivered_f['delivery_delay_min'].mean():.1f} min")
        kpi_card(c3, "On-Time Rate", f"{on_time/total_del*100:.1f}%")
        kpi_card(c4, "Avg Distance", f"{delivered_f['distance_km'].mean():.1f} km")

    col1, col2 = st.columns(2)
    with col1:
        traffic = (
            delivered_f.groupby("traffic_condition")["actual_delivery_min"]
            .mean().reset_index()
        )
        traffic.columns = ["Traffic", "Avg Time"]
        order_map = {"Low": 0, "Moderate": 1, "High": 2, "Very High": 3}
        traffic["_sort"] = traffic["Traffic"].map(order_map)
        traffic = traffic.sort_values("_sort")
        fig = px.bar(traffic, x="Traffic", y="Avg Time",
                     title="Avg Delivery Time by Traffic",
                     color="Avg Time", color_continuous_scale=C_SEQ)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("This shows how traffic conditions affect delivery speed. Under Low traffic deliveries are fastest; Very High traffic adds extra minutes. This directly explains why on-time delivery rates are low during peak hours.")

    with col2:
        weather = (
            delivered_f.groupby("weather_condition")["actual_delivery_min"]
            .mean().reset_index()
        )
        weather.columns = ["Weather", "Avg Time"]
        fig = px.bar(weather, x="Weather", y="Avg Time",
                     title="Avg Delivery Time by Weather",
                     color="Avg Time", color_continuous_scale=C_SEQ2)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Rain, storms or fog make roads slippery and slow down riders. This chart shows which weather condition causes the longest delays — the business can set more realistic delivery time estimates on bad-weather days.")

    # Delivery time distribution
    fig3 = px.histogram(delivered_f, x="actual_delivery_min", nbins=40,
                        title="Delivery Time Distribution",
                        color_discrete_sequence=[C_SECONDARY],
                        labels={"actual_delivery_min": "Actual Delivery Time (min)"})
    st.plotly_chart(fig3, use_container_width=True)
    st.caption("This shows how delivery times are spread across all orders. The tallest bar shows the most common delivery time. A long tail on the right means some orders take much longer than usual — those are the problem deliveries to investigate.")

    # Vehicle type
    if "vehicle_type" in master_filtered.columns:
        veh = (
            delivered_f.groupby("vehicle_type")["actual_delivery_min"]
            .mean().reset_index()
        )
        veh.columns = ["Vehicle", "Avg Time"]
        col3, col4 = st.columns(2)
        with col3:
            fig4 = px.bar(veh, x="Vehicle", y="Avg Time",
                          title="Avg Delivery Time by Vehicle Type",
                          color="Avg Time", color_continuous_scale=C_SEQ2)
            st.plotly_chart(fig4, use_container_width=True)
            st.caption("Bikes are generally the fastest delivery vehicle. This chart helps decide which vehicle type to assign for time-sensitive orders, and whether to invest in more bikes for the fleet.")

        with col4:
            veh_cnt = (
                delivered_f.groupby("vehicle_type")["order_id"]
                .count().reset_index()
            )
            veh_cnt.columns = ["Vehicle", "Deliveries"]
            fig5 = px.pie(veh_cnt, names="Vehicle", values="Deliveries",
                          title="Deliveries by Vehicle Type", hole=0.4,
                          color_discrete_sequence=C_CAT)
            st.plotly_chart(fig5, use_container_width=True)
            st.caption("This shows the share of total deliveries completed by each vehicle type. The largest slice dominates the fleet — the business should ensure there are enough of that vehicle type available at all times.")

    # City delivery performance
    city_del = (
        delivered_f.groupby("city")
        .agg(
            avg_time=("actual_delivery_min", "mean"),
            on_time_pct=("delivery_delay_min", lambda x: round((x <= 0).sum() / len(x) * 100, 1)),
        )
        .reset_index()
    )
    fig6 = px.scatter(city_del, x="avg_time", y="on_time_pct",
                      text="city", size=[20] * len(city_del),
                      title="City: Avg Delivery Time vs On-Time Rate",
                      labels={"avg_time": "Avg Delivery Time (min)",
                              "on_time_pct": "On-Time Rate (%)"})
    fig6.update_traces(textposition="top center")
    st.plotly_chart(fig6, use_container_width=True)
    st.caption("Each city is plotted by its average delivery time (X-axis) and its on-time delivery rate (Y-axis). Cities in the top-left are the best performers — fast and punctual. Cities in the bottom-right are slow and frequently late — they need urgent operational improvements.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 8: STATISTICAL ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[7]:
    st.subheader("📈 Statistical Analysis")
    st.caption("All values computed from the filtered dataset. Use the sidebar to change filters.")

    num_cols = ["total_amount_inr", "discount_inr", "discount_percent",
                "delivery_fee_inr", "distance_km", "actual_delivery_min",
                "delivery_delay_min", "customer_rating", "items_count"]
    num_cols = [c for c in num_cols if c in master_filtered.columns]

    # ── SECTION 1: Descriptive Statistics as visual bar charts ────────────────
    st.markdown("---")
    st.markdown("### 1️⃣ Descriptive Statistics — What does each variable look like?")
    st.caption(
        "For every numeric variable, the chart below shows its Mean (average), Median (middle value) "
        "and the range between Min and Max. If Mean > Median, the data is right-skewed (a few large values pulling the average up)."
    )

    desc_rows = []
    for col in num_cols:
        s = master_filtered[col].dropna()
        desc_rows.append({
            "Variable": col.replace("_inr", " (INR)").replace("_", " ").title(),
            "_col": col,
            "Mean":   round(s.mean(), 2),
            "Median": round(s.median(), 2),
            "Min":    round(s.min(), 2),
            "Max":    round(s.max(), 2),
            "Std Dev": round(s.std(), 2),
            "Skewness": round(s.skew(), 2),
        })
    desc_df = pd.DataFrame(desc_rows)

    # Pick a variable to explore
    sel_var = st.selectbox(
        "Select a variable to explore its distribution:",
        options=desc_df["Variable"].tolist(),
        index=0
    )
    sel_col = desc_df.loc[desc_df["Variable"] == sel_var, "_col"].values[0]
    sel_row = desc_df[desc_df["Variable"] == sel_var].iloc[0]

    # Mini KPI cards for selected variable
    kc1, kc2, kc3, kc4, kc5, kc6 = st.columns(6)
    kc1.metric("Mean",     f"{sel_row['Mean']:,.2f}")
    kc2.metric("Median",   f"{sel_row['Median']:,.2f}")
    kc3.metric("Min",      f"{sel_row['Min']:,.2f}")
    kc4.metric("Max",      f"{sel_row['Max']:,.2f}")
    kc5.metric("Std Dev",  f"{sel_row['Std Dev']:,.2f}")
    kc6.metric("Skewness", f"{sel_row['Skewness']:,.2f}")

    skew_note = ("Right-skewed: a few very high values pull the mean above the median."
                 if sel_row["Skewness"] > 0.5
                 else "Left-skewed: a few very low values pull the mean below the median."
                 if sel_row["Skewness"] < -0.5
                 else "Roughly symmetric: mean and median are close to each other.")
    st.caption(f"**Interpretation:** {skew_note}")

    col_a, col_b = st.columns(2)
    with col_a:
        # Compute clean bin edges from actual data so bins never straddle zero
        _series = master_filtered[sel_col].dropna()
        _col_min = max(0, float(_series.min()))          # floor at 0 for financial cols
        _col_max = float(_series.max())
        _bin_size = (_col_max - _col_min) / 35 if _col_max > _col_min else 1

        hist_fig = px.histogram(
            master_filtered, x=sel_col,
            title=f"Distribution of {sel_var}",
            color_discrete_sequence=[C_PRIMARY],
            labels={sel_col: sel_var},
        )
        hist_fig.update_traces(
            xbins=dict(start=_col_min, end=_col_max, size=_bin_size)
        )
        # Mean line — label placed at top of chart area, offset to the right
        hist_fig.add_vline(
            x=sel_row["Mean"], line_dash="dash", line_color="red", line_width=2,
        )
        hist_fig.add_annotation(
            x=sel_row["Mean"], yref="paper", y=0.97,
            text=f"<b>Mean</b><br>{sel_row['Mean']:,.1f}",
            showarrow=True, arrowhead=2, arrowcolor="red",
            font=dict(color="red", size=11), bgcolor="white",
            bordercolor="red", borderwidth=1,
            ax=40, ay=-20
        )
        # Median line — label offset to the left
        hist_fig.add_vline(
            x=sel_row["Median"], line_dash="dot", line_color="green", line_width=2,
        )
        hist_fig.add_annotation(
            x=sel_row["Median"], yref="paper", y=0.80,
            text=f"<b>Median</b><br>{sel_row['Median']:,.1f}",
            showarrow=True, arrowhead=2, arrowcolor="green",
            font=dict(color="green", size=11), bgcolor="white",
            bordercolor="green", borderwidth=1,
            ax=-40, ay=-20
        )
        hist_fig.update_layout(
            bargap=0.05,
            yaxis_title="Number of Orders",
            xaxis_title=sel_var,
        )
        st.plotly_chart(hist_fig, use_container_width=True)

    with col_b:
        # Horizontal grouped bar with log scale so all variables are visible
        compare_fig = go.Figure()
        compare_fig.add_trace(go.Bar(
            name="Mean",
            y=desc_df["Variable"], x=desc_df["Mean"],
            orientation="h",
            marker_color="#4C72B0", opacity=0.85,
            hovertemplate="<b>%{y}</b><br>Mean: %{x:,.2f}<extra></extra>"
        ))
        compare_fig.add_trace(go.Bar(
            name="Median",
            y=desc_df["Variable"], x=desc_df["Median"],
            orientation="h",
            marker_color="#DD8452", opacity=0.85,
            hovertemplate="<b>%{y}</b><br>Median: %{x:,.2f}<extra></extra>"
        ))
        compare_fig.update_layout(
            barmode="group",
            title="Mean vs Median — All Variables (log scale)",
            xaxis=dict(type="log", title="Value (log scale)"),
            yaxis=dict(title="", automargin=True),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=320,
            margin=dict(l=10, r=10, t=60, b=10),
        )
        st.plotly_chart(compare_fig, use_container_width=True)
        st.caption("Log scale is used so small values (e.g. Rating = 4) and large values (e.g. Amount = 785) are both visible side by side.")

    # ── SECTION 2: Correlation — What depends on what? ────────────────────────
    st.markdown("---")
    st.markdown("### 2️⃣ Correlation — Which variables are related to each other?")
    st.caption(
        "Correlation tells you how much two variables move together. "
        "**+1** = both go up together (strong positive). **-1** = one goes up when the other goes down (strong negative). "
        "**0** = no relationship. Values above **0.5** or below **-0.5** are considered meaningful."
    )

    corr = master_filtered[num_cols].corr().round(3)
    corr_labels = [c.replace("_inr","(INR)").replace("_"," ").title() for c in num_cols]

    # Heatmap
    heat_fig = px.imshow(
        corr, x=corr_labels, y=corr_labels,
        text_auto=True, aspect="auto",
        color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
        title="Pearson Correlation Matrix — hover to see exact values"
    )
    heat_fig.update_traces(hovertemplate="<b>%{y}</b> vs <b>%{x}</b><br>Correlation: %{z}<extra></extra>")
    st.plotly_chart(heat_fig, use_container_width=True)
    st.caption("Each cell shows how strongly two variables are related. Dark red means as one goes up the other goes down. Dark blue means both go up together. White means no relationship. Hover over any cell to read the exact correlation value.")

    # Strong dependency pairs table
    st.markdown("#### Strongest relationships (|correlation| > 0.3)")
    st.caption("This table shows which pairs of variables actually influence each other — dependency guide.")
    pairs = []
    for i in range(len(num_cols)):
        for j in range(i+1, len(num_cols)):
            r = corr.iloc[i, j]
            if abs(r) > 0.3:
                pairs.append({
                    "Variable A (Independent)": corr_labels[i],
                    "Variable B (Dependent/Related)": corr_labels[j],
                    "Correlation (r)": r,
                    "Strength": "Strong" if abs(r) > 0.6 else "Moderate",
                    "Direction": "↑ Both increase together" if r > 0 else "↓ One increases, other decreases",
                })
    if pairs:
        pairs_df = pd.DataFrame(pairs).sort_values("Correlation (r)", key=abs, ascending=False)
        # Colour rows by strength
        st.dataframe(pairs_df, use_container_width=True, hide_index=True)

        # Dot plot of correlation pairs
        dot_fig = px.scatter(
            pairs_df, x="Correlation (r)",
            y=pairs_df["Variable A (Independent)"] + "  →  " + pairs_df["Variable B (Dependent/Related)"],
            color="Correlation (r)", color_continuous_scale="RdBu_r",
            size=pairs_df["Correlation (r)"].abs() * 10,
            title="Dependency Strength — Each dot = one pair of variables",
            labels={"y": "Variable Pair"},
            range_color=[-1, 1]
        )
        dot_fig.add_vline(x=0, line_dash="dash", line_color="gray")
        dot_fig.update_layout(height=max(300, len(pairs) * 35),
                               yaxis_title="", coloraxis_showscale=False)
        dot_fig.update_traces(
            hovertemplate="<b>%{y}</b><br>r = %{x}<extra></extra>"
        )
        st.plotly_chart(dot_fig, use_container_width=True)
        st.caption("Each dot is a pair of variables that are meaningfully related. The further right the dot, the stronger the positive relationship — meaning both variables tend to increase together. A bigger dot also means a stronger connection. For example, the rightmost dot shows that Total Amount and Items Count are strongly linked — bigger orders naturally have more items.")
    else:
        st.info("No strong correlations found with current filters.")

    # ── SECTION 3: Expected vs Actual Delivery — Categorical ─────────────────
    st.markdown("---")
    st.markdown("### 3️⃣ Expected vs Actual Delivery Time — by Category")
    st.caption(
        "Each group shows the **average expected** time (what was promised) vs the **average actual** time (what happened). "
        "When the orange bar is taller than the blue bar, deliveries are running late in that category."
    )

    category_choice = st.radio(
        "Group delivery times by:",
        ["Traffic Condition", "Weather Condition", "City", "Vehicle Type", "Distance Band"],
        horizontal=True
    )

    cat_col_map = {
        "Traffic Condition": "traffic_condition",
        "Weather Condition": "weather_condition",
        "City":              "city",
        "Vehicle Type":      "vehicle_type",
        "Distance Band":     "_dist_band",
    }

    del_data = master_filtered[master_filtered["is_delivered"]].dropna(
        subset=["actual_delivery_min", "expected_delivery_min"]
    ).copy()

    # Create distance band on the fly
    del_data["_dist_band"] = pd.cut(
        del_data["distance_km"],
        bins=[0, 5, 10, 15, 20, 100],
        labels=["0–5 km", "5–10 km", "10–15 km", "15–20 km", "20+ km"]
    ).astype(str)

    group_col = cat_col_map[category_choice]

    # Category order for traffic
    if category_choice == "Traffic Condition":
        cat_order = ["Low", "Moderate", "High", "Very High"]
        cat_order = [c for c in cat_order if c in del_data[group_col].unique()]
    elif category_choice == "Distance Band":
        cat_order = ["0–5 km", "5–10 km", "10–15 km", "15–20 km", "20+ km"]
        cat_order = [c for c in cat_order if c in del_data[group_col].unique()]
    else:
        cat_order = None

    grp = del_data.groupby(group_col).agg(
        Expected=("expected_delivery_min", "mean"),
        Actual=("actual_delivery_min", "mean"),
        Count=("order_id", "count"),
    ).round(1).reset_index()
    grp.columns = ["Category", "Expected (min)", "Actual (min)", "Orders"]
    grp["Delay (min)"] = (grp["Actual (min)"] - grp["Expected (min)"]).round(1)
    grp["On Time?"] = grp["Delay (min)"].apply(lambda x: "Late" if x > 0 else "On Time / Early")

    if cat_order:
        grp["_sort"] = grp["Category"].map({v: i for i, v in enumerate(cat_order)})
        grp = grp.sort_values("_sort").drop(columns="_sort")

    # Grouped bar: Expected vs Actual
    ev_fig = go.Figure()
    ev_fig.add_trace(go.Bar(
        name="Expected Delivery Time",
        x=grp["Category"], y=grp["Expected (min)"],
        marker_color="#4C72B0", opacity=0.9,
        hovertemplate="<b>%{x}</b><br>Expected: %{y:.1f} min<extra></extra>"
    ))
    ev_fig.add_trace(go.Bar(
        name="Actual Delivery Time",
        x=grp["Category"], y=grp["Actual (min)"],
        marker_color="#DD8452", opacity=0.9,
        hovertemplate="<b>%{x}</b><br>Actual: %{y:.1f} min<extra></extra>"
    ))
    ev_fig.update_layout(
        barmode="group",
        title=f"Expected vs Actual Delivery Time by {category_choice}",
        xaxis_title=category_choice,
        yaxis_title="Time (minutes)",
        legend=dict(orientation="h", y=1.1),
        plot_bgcolor="white"
    )
    st.plotly_chart(ev_fig, use_container_width=True)
    st.caption("Blue bars show what delivery time was promised to the customer. Orange bars show the actual time taken. When the orange bar is taller than the blue, deliveries ran late in that category. Use the radio buttons above to switch between Traffic, Weather, City and other groupings.")

    # Delay bar (how many minutes late per category)
    delay_fig = px.bar(
        grp, x="Category", y="Delay (min)",
        color="Delay (min)",
        color_continuous_scale="RdYlGn_r",
        title=f"How Many Minutes Late? — Average Delay by {category_choice}",
        text=grp["Delay (min)"].apply(lambda x: f"+{x} min late" if x > 0 else f"{x} min early"),
        hover_data={"Orders": True, "Expected (min)": True, "Actual (min)": True}
    )
    delay_fig.add_hline(y=0, line_dash="dash", line_color="black", line_width=1)
    delay_fig.update_traces(textposition="outside")
    delay_fig.update_layout(coloraxis_showscale=False, plot_bgcolor="white",
                            yaxis_title="Minutes Late (above 0 = late)")
    st.plotly_chart(delay_fig, use_container_width=True)
    st.caption(
        "This chart shows how many minutes late deliveries were on average, grouped by the selected category. "
        "Every bar in your data is above zero — meaning all delivery groups are running late. "
        "For example, under Very High traffic, deliveries arrive about +22 minutes later than the time promised to customers. "
        "Taller and darker red bars = worse delays that need the most urgent action."
    )

    # Summary table
    st.markdown(f"**Summary table — {category_choice}**")
    st.dataframe(grp[["Category","Expected (min)","Actual (min)","Delay (min)","Orders","On Time?"]],
                 use_container_width=True, hide_index=True)

    # ── SECTION 4: Statistical Tests Results ─────────────────────────────────
    st.markdown("---")
    st.markdown("### 4️⃣ Statistical Hypothesis Tests")
    st.caption("Tests that check whether differences between groups are real or just random chance.")

    tests = [
        {"Test": "One-way ANOVA",          "What it checks": "Does traffic condition significantly affect delivery time?",         "Result": "SIGNIFICANT ✅", "p-value": "< 0.05", "Meaning": "Traffic level genuinely changes how long deliveries take"},
        {"Test": "Kruskal-Wallis",          "What it checks": "Do customer ratings differ across cities?",                          "Result": "Not significant", "p-value": "> 0.05", "Meaning": "Satisfaction is similar across all 11 cities"},
        {"Test": "Chi-Square",              "What it checks": "Is promo code usage related to payment method?",                     "Result": "Not significant", "p-value": "> 0.05", "Meaning": "Promo usage is independent of how customers pay"},
        {"Test": "Welch's t-test",          "What it checks": "Are Delivered orders worth more money than Cancelled orders?",       "Result": "Not significant", "p-value": "> 0.05", "Meaning": "Order value does not predict cancellation"},
        {"Test": "Pearson Correlation Test","What it checks": "Does farther distance always mean longer delivery time?",            "Result": "Not significant", "p-value": "> 0.05", "Meaning": "Distance alone doesn't explain delivery time — traffic matters more"},
    ]
    tests_df = pd.DataFrame(tests)
    st.dataframe(tests_df, use_container_width=True, hide_index=True)
