# Project Plan — Food Delivery Performance & Business Analytics – Karnataka (2025)

## MCA Academic Project | Python-Based Data Analytics
**Student:** Anjleena Charles
**Domain:** Food Delivery Industry
**Region:** Karnataka, India
**Analysis Period:** 1 January 2025 – 31 December 2025
**Data Type:** Synthetic Practice Dataset
**Total Records:** 5,000 orders

---

## 1. Project Objective

To perform a complete end-to-end data analytics project on food delivery operations across 11 cities in Karnataka using Python, covering the period **1 January 2025 to 31 December 2025**. The project uses a synthetic dataset created for academic practice. It aims to uncover business insights, calculate KPIs, perform statistical analysis, and present findings through static visualisations and an interactive dashboard.

---

## 2. Technology Stack

| Category | Tool / Library | Purpose |
|----------|---------------|---------|
| Language | Python 3.14 | Entire project |
| Data manipulation | Pandas, NumPy | Cleaning, aggregation, analysis |
| Statistical analysis | SciPy | Hypothesis tests, correlations |
| Static charts | Matplotlib, Seaborn | 15 PNG visualisations |
| Interactive charts | Plotly | Dashboard charts |
| Dashboard | Streamlit | Web-based interactive dashboard |
| Excel export | OpenPyXL | 27-sheet Excel report |

---

## 3. Datasets

| File | Rows | Columns | Description |
|------|------|---------|-------------|
| orders.csv | 5,000 | 29 | Core transaction data |
| customers.csv | 1,200 | 8 | Customer profiles and segments |
| restaurants.csv | 150 | 10 | Restaurant metadata |
| delivery_partners.csv | 250 | 7 | Delivery partner profiles |

### Key Columns
- **orders.csv** — order_id, order_datetime, customer_id, restaurant_id, delivery_partner_id, city, food_category, order_status, subtotal_inr, discount_percent, discount_inr, delivery_fee_inr, tax_inr, total_amount_inr, payment_method, promo_code, distance_km, traffic_condition, weather_condition, expected_delivery_min, actual_delivery_min, customer_rating
- **customers.csv** — customer_id, city, customer_segment (New / Regular / Loyal / Occasional), signup_date, preferred_payment
- **restaurants.csv** — restaurant_id, city, primary_cuisine, restaurant_type, average_prep_time_min, restaurant_rating, is_active
- **delivery_partners.csv** — delivery_partner_id, city, vehicle_type, partner_experience_months, partner_rating

### City Distribution (Realistic)
| City | Orders | % Share |
|------|--------|---------|
| Bengaluru | ~1,922 | 38% |
| Mysuru | ~578 | 12% |
| Mangaluru | ~439 | 9% |
| Hubballi | ~430 | 8% |
| Belagavi | ~352 | 7% |
| Tumakuru | ~280 | 6% |
| Shivamogga | ~269 | 5% |
| Davanagere | ~251 | 5% |
| Dharwad | ~223 | 4% |
| Ballari | ~159 | 3% |
| Udupi | ~97 | 2% |

---

## 4. Project Phases

### Phase 1 — Dataset Inspection
**Goal:** Understand the data before writing any code.
- Read all 4 CSV files
- Identify column names, data types, and relationships
- Note foreign key links: orders → customers, restaurants, delivery_partners
- Identify data quality issues (missing values, wrong types, etc.)

**Output:** Implementation plan with column mapping

---

### Phase 2 — Data Cleaning and Validation
**File:** `data_cleaning.py`

Tasks:
- Parse datetime columns (order_datetime, delivered_datetime, signup_date)
- Convert numeric columns to correct types
- Strip whitespace from string columns
- Add derived columns:
  - `is_delivered` (True/False)
  - `delivery_delay_min` = actual − expected delivery time
  - `order_month`, `order_hour`, `order_dow`, `order_quarter`
  - `promo_used` (True/False)
  - `days_since_signup`
  - `experience_tier` for delivery partners
- Remove impossible values (negative amounts)
- Report missing values and duplicates

---

### Phase 3 — Exploratory Data Analysis (EDA)
**File:** `eda.py`

Analysis tables produced:
1. Order status distribution
2. City-wise order volume and revenue
3. Monthly order and revenue trends
4. Food category analysis
5. Payment method distribution
6. Order type analysis (Single / Multi-Item / Bulk)
7. Hourly order pattern (24-hour)
8. Day-of-week pattern
9. Promo code usage analysis
10. Traffic and weather impact on delivery

---

### Phase 4 — KPI Calculation
**File:** `revenue_analysis.py`

Key Performance Indicators:
- Total orders, delivered orders, cancelled orders
- Total revenue, delivered revenue
- Average order value (AOV), median order value
- Delivery rate %
- Total discount given, average discount %
- Total delivery fee collected, total tax collected
- Unique customers, restaurants, partners, cities
- Monthly and quarterly revenue breakdown
- City-wise revenue
- Promo code ROI (revenue vs discount cost per promo)

---

### Phase 5 — Statistical Analysis
**File:** `statistical_analysis.py`

#### Descriptive Statistics (per numeric column)
Mean, Median, Mode, Minimum, Maximum, Range, Variance, Standard Deviation, Q1, Q3, IQR, P10, P90, Skewness, Kurtosis

#### Correlation Analysis
- Pearson correlation matrix
- Spearman rank correlation matrix

#### Hypothesis Tests
| # | Test | Variables | Purpose |
|---|------|-----------|---------|
| 1 | One-way ANOVA | Traffic condition vs delivery time | Does traffic level significantly change delivery time? |
| 2 | Kruskal-Wallis | City vs customer rating | Do ratings differ across cities? |
| 3 | Chi-Square | Promo usage vs payment method | Is promo usage independent of payment method? |
| 4 | Welch's t-test | Order value: Delivered vs Cancelled | Are cancelled orders worth more money? |
| 5 | Pearson correlation test | Distance vs delivery time | Does farther distance mean longer delivery? |

---

### Phase 6 — Business Analysis Modules

#### Customer Analysis — `customer_analysis.py`
- Per-customer summary (total spend, orders, favourite category)
- Customer segment analysis (New / Regular / Loyal / Occasional)
- Top 10 customers by spend
- Payment method preference by segment
- Repeat vs one-time customer rate
- City-wise customer segment distribution

#### Restaurant Analysis — `restaurant_analysis.py`
- Per-restaurant KPIs (revenue, orders, avg rating, avg delay)
- Top 10 restaurants by revenue
- Cuisine-wise revenue analysis
- Restaurant type analysis (Cloud Kitchen / Chain / Independent / Family / Cafe)
- Prep time vs restaurant rating relationship
- Active vs inactive restaurants

#### Delivery Analysis — `delivery_analysis.py`
- On-time delivery %, late delivery %, very late (>15 min) %
- Per-partner performance (deliveries, avg time, avg delay, rating)
- Vehicle type performance (Bike / Electric Scooter / Bicycle)
- Traffic condition impact on delivery time
- Weather condition impact on delivery time
- Distance band analysis (0–5, 5–10, 10–15, 15–20, 20+ km)
- City-wise on-time delivery rate

---

### Phase 7 — Visualisations
**File:** `visualizations.py`

15 static PNG charts saved to `outputs/charts/`:

| # | Chart Title | Type |
|---|------------|------|
| 01 | Order Status Distribution | Pie chart |
| 02 | Monthly Order Volume & Revenue | Dual-axis bar + line |
| 03 | Revenue by City | Horizontal bar |
| 04 | Orders by Food Category | Bar chart |
| 05 | Orders by Hour of Day | Bar chart |
| 06 | Delivery Time Distribution | Histogram (2-panel) |
| 07 | Customer Segment Revenue | Pie + bar (2-panel) |
| 08 | Correlation Heatmap | Seaborn heatmap |
| 09 | Delivery Time by Traffic Condition | Box plot |
| 10 | Orders by Payment Method | Bar chart |
| 11 | Revenue by Restaurant Type | Bar chart |
| 12 | Discount Band Analysis | Bar (2-panel) |
| 13 | Orders by Day of Week | Bar chart |
| 14 | Avg Delivery Time by Vehicle Type | Bar chart |
| 15 | Avg Delivery Time by Weather Condition | Bar chart |

---

### Phase 8 — Interactive Dashboard
**File:** `dashboard/app.py`
**Framework:** Streamlit + Plotly

#### Sidebar Filters (apply to all tabs)
- City (multi-select)
- Month (multi-select)
- Order Status (multi-select)
- Customer Segment (multi-select)

#### Dashboard Tabs

| Tab | Content |
|-----|---------|
| 1. Overview | 10 KPI cards, order status pie, payment method bar, food category bar, order type bar |
| 2. Monthly Trends | Dual-axis order/revenue trend, avg order value line, discount bar, hourly pattern, day-of-week |
| 3. City Analysis | Orders bar, revenue bar, AOV vs rating scatter, delivery rate bar, summary table |
| 4. Customer Analysis | Segment revenue pie, avg AOV bar, orders bar, discount bar, payment heatmap, rating histogram |
| 5. Restaurant Analysis | Top 10 revenue bar, cuisine pie, restaurant type bar, prep time vs rating scatter, table |
| 6. Revenue & Discounts | Discount band bars, promo code orders, promo discount cost, quarterly revenue |
| 7. Delivery Performance | KPI cards, traffic bar, weather bar, delivery time histogram, vehicle bars, city scatter |
| 8. Statistical Analysis | Descriptive stats table, correlation heatmap, distance vs time scatter, traffic box plot |

---

### Phase 9 — Export and Reporting
**File:** `main.py` (master pipeline)

Outputs generated:
- **15 PNG charts** in `outputs/charts/`
- **Excel workbook** `outputs/karnataka_food_delivery_analysis.xlsx` with 27 sheets covering all analysis tables

---

### Phase 10 — Testing and Validation
- Execute `main.py` end-to-end — all 7 steps must complete without errors
- Verify all 15 charts are saved
- Verify Excel file has 27 sheets with data
- Confirm dashboard launches at http://localhost:8501
- Confirm all 8 dashboard tabs load correctly
- Confirm sidebar filters update all charts
- Confirm all values come from actual data (no hardcoded numbers)

---

## 5. File Structure

```
Karnataka_Food_Delivery_Analytics_CSVs/
│
├── orders.csv                    ← Raw dataset (5,000 rows)
├── customers.csv                 ← Raw dataset (1,200 rows)
├── restaurants.csv               ← Raw dataset (150 rows)
├── delivery_partners.csv         ← Raw dataset (250 rows)
│
├── data_loading.py               ← Load CSVs, build master merged DataFrame
├── data_cleaning.py              ← Clean, validate, add derived columns
├── eda.py                        ← 10 EDA analysis tables
├── statistical_analysis.py       ← Descriptive stats, correlations, 5 tests
├── customer_analysis.py          ← Customer segmentation and behaviour
├── restaurant_analysis.py        ← Restaurant performance and cuisine analysis
├── revenue_analysis.py           ← KPIs, monthly revenue, promo ROI
├── delivery_analysis.py          ← On-time %, delays, partner/vehicle analysis
├── visualizations.py             ← 15 Matplotlib/Seaborn static charts
├── main.py                       ← Master pipeline (runs everything)
├── regenerate_dataset.py         ← Utility: reset city distribution to realistic
│
├── dashboard/
│   └── app.py                    ← Streamlit + Plotly interactive dashboard
│
├── outputs/
│   ├── charts/                   ← 15 PNG chart files
│   │   ├── 01_order_status.png
│   │   ├── 02_monthly_trend.png
│   │   └── ... (15 total)
│   └── karnataka_food_delivery_analysis.xlsx   ← 27-sheet Excel report
│
├── requirements.txt              ← Python library dependencies
├── README.md                     ← Setup and execution guide
└── plan.md                       ← This file
```

---

## 6. How to Execute

### Step 1 — Install dependencies (first time only)
```
pip install -r requirements.txt
```

### Step 2 — Run the full analysis pipeline
```
python -X utf8 main.py
```
Generates 15 charts + Excel report.

### Step 3 — Launch the interactive dashboard
```
python -m streamlit run dashboard/app.py
```
Opens at: **http://localhost:8501**

### Stop the dashboard
Press **Ctrl + C** in the terminal.

---

## 7. Business Insights Summary

| Area | Key Finding |
|------|-------------|
| City | Bengaluru accounts for ~38% of all orders — highest by far |
| Delivery | On-time rate is only 13.42% — critical operational issue |
| Traffic | ANOVA test confirms traffic significantly increases delivery time |
| Customers | 92.83% repeat rate — excellent retention |
| Discounts | Free delivery promos (FREEDEL) offer best ROI |
| Restaurants | Prep time under 20 min correlates with higher customer ratings |
| Revenue | Average order value INR 785.72; total revenue INR 39.3 Lakh |
| Weather | Heavy rain adds ~6–8 minutes to delivery time |

---

## 8. Concepts Explained (Beginner-Friendly)

| Concept | Simple Explanation |
|---------|-------------------|
| **Mean** | The average — add all values and divide by the count |
| **Median** | The middle value when sorted — not affected by extreme values |
| **Mode** | The most frequently occurring value |
| **Standard Deviation** | How spread out the values are from the average |
| **Skewness** | Whether data leans left or right of the average |
| **Kurtosis** | Whether data has more extreme outliers than a normal distribution |
| **Correlation** | How two variables move together (0 = no relation, 1 = perfect relation) |
| **ANOVA** | Tests if the average of a variable differs across 3+ groups |
| **t-test** | Tests if two group averages are significantly different |
| **Chi-Square** | Tests if two categories are related or independent |
| **KPI** | Key Performance Indicator — a measurable business goal |
| **AOV** | Average Order Value — total revenue divided by total orders |

---

*Plan prepared for MCA Academic Submission | Karnataka Food Delivery Analytics 2025*
