# Food Delivery Performance & Business Analytics – Karnataka (2025)

## MCA Academic Project — Python-Based Data Analytics
**Domain:** Food Delivery Industry | **Region:** Karnataka, India
**Analysis Period:** 1 January 2025 – 31 December 2025
**Data Type:** Synthetic Practice Dataset

---

## Project Overview

A complete end-to-end data analytics project analysing ~5,000 synthetic food delivery orders covering the full calendar year **January to December 2025**, across 11 cities in Karnataka. The project covers data cleaning, exploratory data analysis, statistical testing, business KPI calculation, customer and restaurant performance analysis, and an interactive Streamlit dashboard.

> **Note:** This project uses a synthetic (simulated) dataset created for academic practice purposes. It is designed to reflect realistic food delivery patterns in Karnataka but does not represent real business data.

---

## Project Structure

```
Karnataka_Food_Delivery_Analytics_CSVs/
├── data_loading.py          # Load all 4 CSVs, build master merged DataFrame
├── data_cleaning.py         # Clean, validate, add derived columns
├── eda.py                   # Exploratory Data Analysis — distributions & trends
├── statistical_analysis.py  # Descriptive stats, correlations, hypothesis tests
├── customer_analysis.py     # Customer segmentation, LTV, repeat orders
├── restaurant_analysis.py   # Restaurant performance, cuisine, prep time
├── revenue_analysis.py      # KPIs, monthly revenue, discounts, promo ROI
├── delivery_analysis.py     # On-time %, delays, partner & vehicle analysis
├── visualizations.py        # 15 Matplotlib/Seaborn static charts
├── main.py                  # Master pipeline — runs everything
├── dashboard/
│   └── app.py               # Interactive Streamlit + Plotly dashboard
├── outputs/
│   ├── charts/              # 15 PNG chart files
│   └── karnataka_food_delivery_analysis.xlsx  # Excel report (27 sheets)
├── requirements.txt
└── README.md
```

---

## Datasets

| File | Rows | Columns | Key Fields |
|------|------|---------|------------|
| orders.csv | 5,000 | 29 | order_id, datetime, city, food_category, status, financials, delivery times, rating |
| customers.csv | 1,200 | 8 | customer_id, city, segment, signup_date, payment preference |
| restaurants.csv | 150 | 10 | restaurant_id, city, cuisine, type, rating, prep time |
| delivery_partners.csv | 250 | 7 | partner_id, city, vehicle type, experience, rating |

---

## Setup & Installation

### Step 1: Install Python
Download Python 3.11+ from [python.org](https://www.python.org)

### Step 2: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the analysis pipeline
```bash
python -X utf8 main.py
```
This generates:
- 15 PNG charts in `outputs/charts/`
- Excel workbook `outputs/karnataka_food_delivery_analysis.xlsx` (27 sheets)

### Step 4: Launch the interactive dashboard
```bash
streamlit run dashboard/app.py
```
Then open your browser at **http://localhost:8501**

---

## Key Results (from actual data)

| KPI | Value |
|-----|-------|
| Total Orders | 5,000 |
| Total Revenue | INR 39,28,576 |
| Avg Order Value | INR 785.72 |
| Delivery Rate | 76.88% |
| On-Time Delivery Rate | 13.42% |
| Avg Delivery Time | 59.59 min |
| Avg Delay | 12.54 min |
| Total Discount Given | INR 6,27,515 |
| Avg Discount % | 11.3% |
| Unique Customers | 1,185 |
| Repeat Customer Rate | 92.83% |
| Active Restaurants | 145 / 150 |
| Cities Covered | 11 |

---

## Statistical Tests Performed

| Test | Variables | Result |
|------|-----------|--------|
| One-way ANOVA | Traffic condition vs Delivery time | **Significant** (p<0.05) |
| Kruskal-Wallis | City vs Customer rating | Not significant |
| Chi-Square | Promo usage vs Payment method | Not significant |
| Welch's t-test | Order value: Delivered vs Cancelled | Not significant |
| Pearson correlation | Distance vs Delivery time | Not significant |

---

## Dashboard Features

The Streamlit dashboard has 8 tabs:
1. **Overview** — KPI cards, order status, payment methods, food categories
2. **Monthly Trends** — dual-axis order/revenue trend, hourly & day-of-week patterns
3. **City Analysis** — city-wise orders, revenue, delivery rate, scatter analysis
4. **Customer Analysis** — segment breakdown, payment preferences, rating distribution
5. **Restaurant Analysis** — top restaurants, cuisine revenue, prep time vs rating
6. **Revenue & Discounts** — discount bands, promo ROI, quarterly revenue
7. **Delivery Performance** — on-time %, traffic/weather impact, vehicle analysis
8. **Statistical Analysis** — descriptive stats, correlation heatmap, scatter with trendline

**Interactive Filters:** City | Month | Order Status | Customer Segment

---

## Libraries Used

| Library | Purpose |
|---------|---------|
| Pandas | Data manipulation |
| NumPy | Numerical operations |
| SciPy | Statistical tests |
| Matplotlib | Static charts |
| Seaborn | Statistical visualisations |
| Plotly | Interactive dashboard charts |
| Streamlit | Dashboard framework |
| OpenPyXL | Excel export |

---

## Academic Notes

- All statistics are computed from the actual 5,000-record dataset
- No data is fabricated or hardcoded
- The pipeline is modular: each module can be run independently
- Descriptive stats include: mean, median, mode, min, max, range, variance, std, Q1, Q3, IQR, P10, P90, skewness, kurtosis

---

*Project by Anjleena Charles | MCA | Karnataka Food Delivery Analytics 2025*
