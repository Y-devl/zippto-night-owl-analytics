
from pathlib import Path
import pandas as pd

# =========================================================
# 1. LOAD DATA
# =========================================================

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

orders = pd.read_csv(DATA / "cleaned_orders.csv")
refunds = pd.read_csv(DATA / "cleaned_refunds.csv")
unit_economics = pd.read_csv(
    DATA / "unit_economics_by_city_hour.csv"
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)

refunds["created_at_ist"] = pd.to_datetime(
    refunds["created_at_ist"], errors="coerce"
)

LAUNCH_DATE = pd.Timestamp("2026-09-28")

# =========================================================
# 2. CITY NORMALIZATION
# =========================================================

city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city_normalized"] = (
    orders["city"].astype(str).str.strip().str.lower()
    .map(city_mapping)
)

# =========================================================
# 3. LAUNCH PERIOD AND HOUR CLASSIFICATION
# =========================================================

launch = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

launch["hour"] = launch["created_at_ist"].dt.hour

launch["hour_band"] = launch["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

# =========================================================
# Q3: NIGHT ORDER SHARE
# =========================================================

night_orders = launch[
    launch["hour_band"] == "Night"
].copy()

night_share = len(night_orders) / len(launch) * 100

print("\nQ3. Night order share:")
print(
    f"Answer: {night_share:.2f}% "
    f"({len(night_orders):,} night orders)"
)

# =========================================================
# Q4: DAY VS NIGHT AOV
# =========================================================

aov = launch.groupby("hour_band").agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum")
)

aov["aov"] = aov["gmv"] / aov["orders"]

print("\nQ4. Day vs Night AOV:")
print(aov.round(2))

# Original order ID from refund ID
refunds["original_order_id"] = (
    refunds["order_id"].astype(str)
    .str.replace(r"-R$", "", regex=True)
)

print("\n" + "=" * 55)
print("M3 BUSINESS QUESTIONS")
print("=" * 55)

# =========================================================
# Q1: CLEANED DELIVERED ORDERS
# =========================================================

print("\nQ1. Cleaned delivered orders across all 16 weeks:")
print(f"Answer: {len(orders):,}")

# =========================================================
# Q2: NET GMV BY CITY AFTER REFUNDS
# =========================================================

# Keep a unique city column name during merge
launch_refunds = refunds.merge(
    launch[["order_id", "city_normalized"]].rename(
        columns={"city_normalized": "order_city"}
    ),
    left_on="original_order_id",
    right_on="order_id",
    how="inner"
)

refund_by_city = (
    launch_refunds.groupby("order_city")["gmv"]
    .sum()
    .rename("refund_gmv")
)

city_gmv = (
    launch.groupby("city_normalized")["gmv"]
    .sum()
    .to_frame("gross_gmv")
)

city_gmv["refund_gmv"] = refund_by_city
city_gmv["refund_gmv"] = city_gmv["refund_gmv"].fillna(0)

city_gmv["net_gmv"] = (
    city_gmv["gross_gmv"] + city_gmv["refund_gmv"]
)

print("\nQ2. Net GMV by city (highest first):")
print(
    city_gmv.sort_values("net_gmv", ascending=False).round(2)
)

# =========================================================
# Q5: ON-TIME DELIVERY PERCENTAGE
# =========================================================

launch["on_time"] = (
    launch["delivered_minutes"] <= launch["promised_minutes"]
)

on_time = launch.groupby("hour_band").agg(
    eligible_orders=("on_time", "count"),
    on_time_orders=("on_time", "sum")
)

on_time["on_time_pct"] = (
    on_time["on_time_orders"]
    / on_time["eligible_orders"] * 100
)

print("\nQ5. On-time delivery percentage:")
print(on_time.round(2))

# =========================================================
# Q6: CONTRIBUTION MARGIN BY HOUR BAND
# =========================================================

margin_summary = unit_economics.groupby("hour_band").agg(
    orders=("orders", "sum"),
    contribution_margin=("contribution_margin", "sum")
)

margin_summary["margin_per_order"] = (
    margin_summary["contribution_margin"]
    / margin_summary["orders"]
)

print("\nQ6. Contribution margin by hour band:")
print(margin_summary.round(2))

# =========================================================
# Q7: LOWEST NIGHT MARGIN CITY
# =========================================================

night_economics = unit_economics[
    unit_economics["hour_band"] == "Night"
].sort_values("contribution_margin_per_order")

print("\nQ7. City with lowest night contribution margin per order:")

print(
    night_economics[
        [
            "city_normalized",
            "orders",
            "contribution_margin",
            "contribution_margin_per_order"
        ]
    ].to_string(index=False)
)

# =========================================================
# Q8: NIGHT REPEAT RATE
# =========================================================

night_customer_orders = (
    night_orders.groupby("customer_id")["order_id"].count()
)

repeat_customers = (night_customer_orders >= 2).sum()
total_night_customers = len(night_customer_orders)

night_repeat_rate = (
    repeat_customers / total_night_customers * 100
    if total_night_customers else 0
)

print("\nQ8. Night repeat rate:")
print(
    f"Answer: {night_repeat_rate:.2f}% "
    f"({repeat_customers:,} repeat customers out of "
    f"{total_night_customers:,} night customers)"
)

# =========================================================
# Q9: REFUND RATE BY DAY/NIGHT
# =========================================================

# Attribute refunds to the original delivered order
order_refunds = refunds.merge(
    orders[
        ["order_id", "created_at_ist", "city_normalized"]
    ],
    left_on="original_order_id",
    right_on="order_id",
    how="inner",
    suffixes=("_refund", "_order")
)

# Only original orders from launch period
order_refunds = order_refunds[
    order_refunds["created_at_ist_order"] >= LAUNCH_DATE
].copy()

order_refunds["hour"] = (
    order_refunds["created_at_ist_order"].dt.hour
)

order_refunds["hour_band"] = order_refunds["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

refund_summary = (
    order_refunds.groupby("hour_band")["gmv"].sum()
)

gross_gmv = launch.groupby("hour_band")["gmv"].sum()

refund_rate = pd.DataFrame({
    "gross_gmv": gross_gmv,
    "refund_gmv": refund_summary
}).fillna(0)

refund_rate["refund_rate_pct"] = (
    refund_rate["refund_gmv"].abs()
    / refund_rate["gross_gmv"] * 100
)

print("\nQ9. Refund rate by day/night:")
print(refund_rate.round(2))

# =========================================================
# FINAL
# =========================================================

print("\n" + "=" * 55)
print("END OF M3 CALCULATIONS")
print("=" * 55)
