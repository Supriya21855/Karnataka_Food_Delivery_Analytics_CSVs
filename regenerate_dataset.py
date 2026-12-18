"""
regenerate_dataset.py
Regenerates all 4 CSVs to cover all 31 districts of Karnataka
with realistic order distribution based on population and food
delivery market size.
Preserves all original column names, data types, and row counts.
"""

import pandas as pd
import numpy as np
import random
import os

random.seed(42)
np.random.seed(42)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── All 31 Karnataka districts with realistic order weights ───────────────────
# Weights based on district population, urbanisation & food delivery penetration.
# Total = 1.0
CITY_WEIGHTS = {
    # Tier 1 — Major urban centres (high delivery penetration)
    "Bengaluru Urban":   0.28,  # Largest city, 12M+ pop, tech hub
    "Mysuru":            0.07,  # 2nd largest, tourism + IT
    "Mangaluru":         0.07,  # Coastal metro, strong cafe culture
    "Hubballi-Dharwad":  0.06,  # Twin-city, commercial + education hub
    "Belagavi":          0.05,  # North Karnataka border city
    # Tier 2 — Mid-sized cities
    "Tumakuru":          0.04,  # Industrial, near Bengaluru
    "Shivamogga":        0.04,  # Malnad region hub
    "Davanagere":        0.04,  # Central Karnataka
    "Ballari":           0.03,  # Mining / steel city
    "Udupi":             0.03,  # Coastal town, famous cuisine
    "Vijayapura":        0.03,  # North Karnataka, historical city
    "Kalaburagi":        0.03,  # Hyderabad-Karnataka region hub
    "Raichur":           0.02,  # North Karnataka
    "Bidar":             0.02,  # Northernmost district
    "Bagalkot":          0.02,  # North Karnataka
    # Tier 3 — Smaller districts
    "Bengaluru Rural":   0.02,  # Peri-urban, spillover from city
    "Ramanagara":        0.01,  # Near Bengaluru
    "Chikkaballapura":   0.01,  # Near Bengaluru
    "Kolar":             0.01,  # Mining district
    "Chitradurga":       0.01,  # Central Karnataka
    "Hassan":            0.01,  # Coffee / tourism region
    "Chikkamagaluru":    0.01,  # Hill station, coffee estates
    "Kodagu":            0.01,  # Tourism, coffee capital
    "Mandya":            0.01,  # Sugar city
    "Chamarajanagar":    0.01,  # Southern border
    "Yadgir":            0.01,  # Hyderabad-Karnataka
    "Gadag":             0.01,  # North Karnataka
    "Haveri":            0.01,  # North Karnataka
    "Dharwad":           0.01,  # Education (standalone from Hubballi)
    "Uttara Kannada":    0.01,  # Coastal / forest district
    "Koppal":            0.01,  # Hampi region
}

# Verify weights sum to 1.0
assert abs(sum(CITY_WEIGHTS.values()) - 1.0) < 0.001, "Weights must sum to 1.0"

# ── District → realistic area/locality names ──────────────────────────────────
CITY_AREAS = {
    "Bengaluru Urban":   ["Koramangala", "Indiranagar", "Whitefield", "HSR Layout",
                          "Jayanagar", "Electronic City", "Marathahalli", "BTM Layout",
                          "Hebbal", "Yeshwanthpur", "Banashankari", "JP Nagar",
                          "Rajajinagar", "Malleshwaram", "Bellandur"],
    "Mysuru":            ["Vijayanagar", "Jayalakshmipuram", "Saraswathipuram",
                          "Kuvempunagar", "Hebbal", "Nazarbad", "Chamundi Hill Road"],
    "Mangaluru":         ["Kadri", "Bejai", "Kankanady", "Urwa", "Attavar",
                          "Falnir", "Hampankatta", "Deralakatte"],
    "Hubballi-Dharwad":  ["Vidyanagar", "Gokul Road", "Navanagar", "Deshpande Nagar",
                          "Keshwapur", "Tarihal", "Malmaddi"],
    "Belagavi":          ["Tilakwadi", "Hindwadi", "Camp Area", "Shahapur",
                          "Udyambag", "Vadgaon"],
    "Tumakuru":          ["SS Puram", "Ashok Nagar", "Kyathsandra", "Gandhi Nagar",
                          "Siddhartha Layout"],
    "Shivamogga":        ["Vinoba Nagar", "Sagar Road", "Durgigudi",
                          "Gandhi Nagar", "Shettihalli Road"],
    "Davanagere":        ["MCC B Block", "Vidyanagar", "P.J. Extension",
                          "Shamanur Road", "Avaragere"],
    "Ballari":           ["Brucepet", "Gandhi Nagar", "Civil Station",
                          "Gandhinagar", "Camp Area"],
    "Udupi":             ["Kunjibettu", "Malpe", "Manipal", "Ajjarakad",
                          "Indrali"],
    "Vijayapura":        ["Managuli", "Shivbasav Nagar", "Azad Nagar",
                          "Devapur", "Mahaveer Nagar"],
    "Kalaburagi":        ["Super Market Area", "Ashok Nagar", "Brundavan Nagar",
                          "Sedam Road", "Kapnoor"],
    "Raichur":           ["Gandhi Nagar", "Station Road", "Deosugur",
                          "Hyderabad Road"],
    "Bidar":             ["Udgir Road", "Naubad", "Chidri", "Ambedkar Nagar"],
    "Bagalkot":          ["Navanagar", "Gandhi Nagar", "Jamkhandi Road"],
    "Bengaluru Rural":   ["Devanahalli", "Doddaballapur", "Nelamangala",
                          "Hoskote"],
    "Ramanagara":        ["Channapatna", "Bidadi", "Magadi"],
    "Chikkaballapura":   ["Gauribidanur", "Chintamani", "Sidlaghatta"],
    "Kolar":             ["KGF", "Srinivaspur", "Malur"],
    "Chitradurga":       ["Holalkere", "Hiriyur", "Molakalmuru"],
    "Hassan":            ["Belur", "Sakaleshpur", "Arsikere", "Channarayapatna"],
    "Chikkamagaluru":    ["Mudigere", "Kadur", "Tarikere", "Birur"],
    "Kodagu":            ["Madikeri", "Kushalnagar", "Somwarpet", "Virajpet"],
    "Mandya":            ["Maddur", "Malavalli", "Pandavapura", "Srirangapatna"],
    "Chamarajanagar":    ["Kollegal", "Gundlupet", "Yelandur"],
    "Yadgir":            ["Shorapur", "Shahpur", "Gurmatkal"],
    "Gadag":             ["Betgeri", "Shirhatti", "Nargund", "Ron"],
    "Haveri":            ["Shiggaon", "Byadagi", "Savanur", "Ranebennur"],
    "Dharwad":           ["Saptapur", "Vidyanagar", "Kalyan Nagar"],
    "Uttara Kannada":    ["Karwar", "Sirsi", "Kumta", "Honnavar"],
    "Koppal":            ["Gangavathi", "Kushtagi", "Yelburga"],
}


# ── Helper ────────────────────────────────────────────────────────────────────
def weighted_cities(n, weights=None):
    if weights is None:
        weights = CITY_WEIGHTS
    cities = list(weights.keys())
    probs  = np.array(list(weights.values()), dtype=float)
    probs  = probs / probs.sum()   # normalise to exactly 1
    return np.random.choice(cities, size=n, p=probs)


def random_area(city):
    areas = CITY_AREAS.get(city, ["Main Area"])
    return random.choice(areas)


# ── Restaurant weights — slightly flatter than orders (every district needs some)
REST_WEIGHTS = {k: max(v * 0.85 + 0.005, 0.005) for k, v in CITY_WEIGHTS.items()}

# ── Partner weights — follow order volume closely
PARTNER_WEIGHTS = CITY_WEIGHTS.copy()


# ── 1. Regenerate orders.csv ──────────────────────────────────────────────────
def regen_orders():
    df = pd.read_csv(os.path.join(BASE_DIR, "orders.csv"))
    n = len(df)
    new_cities = weighted_cities(n)
    df["city"] = new_cities
    df["delivery_area"] = [random_area(c) for c in new_cities]
    df["state"] = "Karnataka"
    df.to_csv(os.path.join(BASE_DIR, "orders.csv"), index=False)
    print(f"orders.csv updated: {n} rows")
    vc = pd.Series(new_cities).value_counts()
    print(vc.to_string())
    return vc


# ── 2. Regenerate customers.csv ───────────────────────────────────────────────
def regen_customers():
    df = pd.read_csv(os.path.join(BASE_DIR, "customers.csv"))
    n = len(df)
    new_cities = weighted_cities(n)
    df["city"] = new_cities
    df["area"]  = [random_area(c) for c in new_cities]
    df["state"] = "Karnataka"
    df.to_csv(os.path.join(BASE_DIR, "customers.csv"), index=False)
    print(f"\ncustomers.csv updated: {n} rows")
    print(pd.Series(new_cities).value_counts().to_string())


# ── 3. Regenerate restaurants.csv ─────────────────────────────────────────────
def regen_restaurants():
    df = pd.read_csv(os.path.join(BASE_DIR, "restaurants.csv"))
    n = len(df)
    new_cities = weighted_cities(n, REST_WEIGHTS)
    df["city"] = new_cities
    df["area"]  = [random_area(c) for c in new_cities]
    df["state"] = "Karnataka"
    df.to_csv(os.path.join(BASE_DIR, "restaurants.csv"), index=False)
    print(f"\nrestaurants.csv updated: {n} rows")
    print(pd.Series(new_cities).value_counts().to_string())


# ── 4. Regenerate delivery_partners.csv ───────────────────────────────────────
def regen_delivery_partners():
    df = pd.read_csv(os.path.join(BASE_DIR, "delivery_partners.csv"))
    n = len(df)
    new_cities = weighted_cities(n, PARTNER_WEIGHTS)
    df["city"] = new_cities
    df["state"] = "Karnataka"
    df.to_csv(os.path.join(BASE_DIR, "delivery_partners.csv"), index=False)
    print(f"\ndelivery_partners.csv updated: {n} rows")
    print(pd.Series(new_cities).value_counts().to_string())


# ── Run all ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("  Regenerating datasets — All 31 Karnataka Districts")
    print("=" * 60)
    vc = regen_orders()
    regen_customers()
    regen_restaurants()
    regen_delivery_partners()
    print("\n" + "=" * 60)
    print(f"  Done! All 4 CSVs updated with {len(CITY_WEIGHTS)} districts.")
    print("  Re-run: python -X utf8 main.py")
    print("=" * 60)
