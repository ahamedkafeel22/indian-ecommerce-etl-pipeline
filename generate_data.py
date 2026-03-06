import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random
import os

fake = Faker('en_IN')
np.random.seed(42)
random.seed(42)

# Configuration
START_DATE = datetime(2023, 1, 1)
END_DATE   = datetime(2024, 12, 31)
NUM_ORDERS = 50000

# Indian e-commerce data
CITIES = {
    "Mumbai":    {"state": "Maharashtra", "tier": 1},
    "Delhi":     {"state": "Delhi",       "tier": 1},
    "Bangalore": {"state": "Karnataka",   "tier": 1},
    "Hyderabad": {"state": "Telangana",   "tier": 1},
    "Chennai":   {"state": "Tamil Nadu",  "tier": 1},
    "Pune":      {"state": "Maharashtra", "tier": 2},
    "Ahmedabad": {"state": "Gujarat",     "tier": 2},
    "Kolkata":   {"state": "West Bengal", "tier": 2},
    "Jaipur":    {"state": "Rajasthan",   "tier": 2},
    "Lucknow":   {"state": "Uttar Pradesh","tier": 3},
}

CATEGORIES = {
    "Electronics":   {"avg_price": 15000, "std": 8000,  "return_rate": 0.08},
    "Fashion":       {"avg_price": 1200,  "std": 800,   "return_rate": 0.15},
    "Home & Kitchen":{"avg_price": 2500,  "std": 1500,  "return_rate": 0.06},
    "Books":         {"avg_price": 350,   "std": 200,   "return_rate": 0.03},
    "Sports":        {"avg_price": 1800,  "std": 1000,  "return_rate": 0.07},
    "Beauty":        {"avg_price": 800,   "std": 400,   "return_rate": 0.05},
    "Grocery":       {"avg_price": 600,   "std": 300,   "return_rate": 0.02},
    "Toys":          {"avg_price": 950,   "std": 500,   "return_rate": 0.09},
}

PRODUCTS = {
    "Electronics":    ["iPhone 15", "Samsung TV 43\"", "OnePlus 12", "MacBook Air", "boAt Earphones", "Mi Router"],
    "Fashion":        ["Kurta Set", "Levis Jeans", "Nike Shoes", "Saree", "Formal Shirt", "Ethnic Wear"],
    "Home & Kitchen": ["Prestige Cooker", "Philips Mixer", "Bed Sheet Set", "Steel Utensils", "Air Purifier"],
    "Books":          ["Atomic Habits", "Rich Dad Poor Dad", "Wings of Fire", "NCERT Class 10", "Python Crash Course"],
    "Sports":         ["Cricket Bat", "Yoga Mat", "Dumbbells Set", "Football", "Badminton Racket"],
    "Beauty":         ["Lakme Foundation", "Himalaya Face Wash", "Mamaearth Shampoo", "Nykaa Lipstick"],
    "Grocery":        ["Tata Salt 1kg", "Amul Butter", "Basmati Rice 5kg", "Aashirvaad Atta", "Maggi Noodles"],
    "Toys":           ["LEGO Set", "Remote Car", "Board Game", "Action Figure", "Puzzle 1000pcs"],
}

PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Net Banking", "Cash on Delivery", "EMI"]
PAYMENT_WEIGHTS = [0.40, 0.20, 0.15, 0.08, 0.12, 0.05]

STATUS_OPTIONS = ["Delivered", "Delivered", "Delivered", "Returned", "Cancelled"]

def get_festival_boost(date):
    festivals = [
        (datetime(2023, 10, 24), 14),  # Diwali 2023
        (datetime(2023, 10, 15), 9),   # Navratri 2023
        (datetime(2024, 11, 1),  14),  # Diwali 2024
        (datetime(2024, 10, 3),  9),   # Navratri 2024
        (datetime(2023, 3, 8),   3),   # Holi 2023
        (datetime(2024, 3, 25),  3),   # Holi 2024
    ]
    for fest_date, window in festivals:
        if abs((date - fest_date).days) <= window:
            return 2.5
    return 1.0

# Generate orders
print("🛒 Generating Indian e-commerce orders...")
orders = []
order_id = 10001

date_range = pd.date_range(START_DATE, END_DATE, freq='D')
orders_per_day = NUM_ORDERS // len(date_range)

for date in date_range:
    boost = get_festival_boost(date.to_pydatetime())
    day_orders = int(orders_per_day * boost * np.random.normal(1.0, 0.1))

    for _ in range(day_orders):
        city = random.choice(list(CITIES.keys()))
        category = random.choice(list(CATEGORIES.keys()))
        cat_info = CATEGORIES[category]
        product = random.choice(PRODUCTS[category])

        price = max(50, np.random.normal(cat_info["avg_price"], cat_info["std"]))
        quantity = random.choices([1, 2, 3, 4, 5], weights=[0.60, 0.25, 0.10, 0.03, 0.02])[0]
        discount_pct = random.choices([0, 5, 10, 15, 20, 30], weights=[0.20, 0.25, 0.25, 0.15, 0.10, 0.05])[0]
        gross_amount = round(price * quantity, 2)
        discount_amt = round(gross_amount * discount_pct / 100, 2)
        net_amount = round(gross_amount - discount_amt, 2)
        gst = round(net_amount * 0.18, 2)
        total_amount = round(net_amount + gst, 2)

        is_returned = random.random() < cat_info["return_rate"]
        is_cancelled = random.random() < 0.05
        if is_returned:
            status = "Returned"
        elif is_cancelled:
            status = "Cancelled"
        else:
            status = "Delivered"

        orders.append({
            "order_id":       f"ORD{order_id}",
            "order_date":     date.strftime("%Y-%m-%d"),
            "customer_id":    f"CUST{random.randint(1000, 15000):05d}",
            "customer_name":  fake.name(),
            "city":           city,
            "state":          CITIES[city]["state"],
            "city_tier":      CITIES[city]["tier"],
            "category":       category,
            "product":        product,
            "quantity":       quantity,
            "unit_price":     round(price, 2),
            "gross_amount":   gross_amount,
            "discount_pct":   discount_pct,
            "discount_amt":   discount_amt,
            "net_amount":     net_amount,
            "gst_amount":     gst,
            "total_amount":   total_amount,
            "payment_method": random.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS)[0],
            "status":         status,
            "is_weekend":     1 if date.weekday() >= 5 else 0,
        })
        order_id += 1

df = pd.DataFrame(orders)
os.makedirs("data", exist_ok=True)
df.to_csv("data/raw_orders.csv", index=False)

print(f"✅ Generated {len(df):,} orders")
print(f"📅 Date range: {df['order_date'].min()} → {df['order_date'].max()}")
print(f"🏙️  Cities: {df['city'].nunique()}")
print(f"📦 Categories: {df['category'].nunique()}")
print(f"💰 Total GMV: ₹{df['total_amount'].sum()/1e7:.1f} Crores")
print(df.head(3))