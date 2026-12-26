
from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# Load cleaned datasets and cost assumptions
orders = pd.read_csv(PROCESSED_DIR / "cleaned_orders.csv")
refunds = pd.read_csv(PROCESSED_DIR / "cleaned_refunds.csv")
stores = pd.read_csv(RAW_DIR / "stores.csv")
rider_costs = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")

with open(RAW_DIR / "cost_sheet.json", "r") as file:
    costs = json.load(file)

# Constants
LAUNCH_DATE = pd.Timestamp("2026-09-28")
GROSS_MARGIN = costs["gross_margin_on_goods"]
PACKAGING_COST = costs["packaging_cost_per_order"]
NIGHT_STORE_COST = costs["night_store_cost_per_store_per_night_inr"]

# Parse timestamps
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"])

# Keep delivered orders since launch
orders = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

# Attribute refunds to their original orders
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

refund_totals = (
    refunds.groupby("original_order_id", as_index=False)
    .agg(refund_gmv=("gmv", "sum"))
)

orders = orders.merge(
    refund_totals,
    left_on="order_id",
    right_on="original_order_id",
    how="left"
)

orders["refund_gmv"] = orders["refund_gmv"].fillna(0)

# Add hour and date
orders["hour_ist"] = orders["created_at_ist"].dt.hour
orders["date_ist"] = orders["created_at_ist"].dt.normalize()

orders["hour_band"] = orders["hour_ist"].apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

# Attach rider cost
orders = orders.merge(
    rider_costs,
    left_on="hour_ist",
    right_on="hour",
    how="left"
)

# Calculate revenue and variable costs
orders["net_revenue"] = (
    GROSS_MARGIN * (
        orders["gmv"] - orders["discount"] + orders["refund_gmv"]
    )
    + orders["delivery_fee"]
)

orders["packaging_cost"] = PACKAGING_COST
orders["rider_cost"] = orders["rider_cost_per_order"]

orders["contribution_before_store_cost"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
)

# Create every night-enabled store-night since launch.
# This includes nights with zero orders.
stores["city_normalized"] = stores["city"].str.strip()

night_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(["true", "1"])
].copy()

last_date = orders["date_ist"].max()

all_nights = pd.date_range(
    start=LAUNCH_DATE,
    end=last_date,
    freq="D"
)

store_nights = pd.MultiIndex.from_product(
    [night_stores["store_id"], all_nights],
    names=["store_id", "date_ist"]
).to_frame(index=False)

store_nights = store_nights.merge(
    night_stores[["store_id", "city_normalized"]],
    on="store_id",
    how="left"
)

# Count night orders per store-night
night_orders = orders[
    orders["hour_band"].eq("Night")
].groupby(
    ["store_id", "date_ist"]
).size().reset_index(name="night_orders")

store_nights = store_nights.merge(
    night_orders,
    on=["store_id", "date_ist"],
    how="left"
)

store_nights["night_orders"] = (
    store_nights["night_orders"].fillna(0).astype(int)
)

store_nights["store_cost"] = NIGHT_STORE_COST

# City-wise fixed night store costs
city_store_cost = (
    store_nights.groupby("city_normalized")
    .agg(
        store_nights=("store_id", "size"),
        zero_order_store_nights=("night_orders", lambda x: (x == 0).sum()),
        night_store_cost=("store_cost", "sum")
    )
    .reset_index()
)

# Aggregate order economics by city and hour band
summary = (
    orders.groupby(["city_normalized", "hour_band"])
    .agg(
        orders=("order_id", "nunique"),
        gmv=("gmv", "sum"),
        discounts=("discount", "sum"),
        refunds_gmv=("refund_gmv", "sum"),
        delivery_fees=("delivery_fee", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        contribution_before_store_cost=(
            "contribution_before_store_cost", "sum"
        )
    )
    .reset_index()
)

# Add fixed store costs to night rows.
summary = summary.merge(
    city_store_cost[
        ["city_normalized", "night_store_cost"]
    ],
    on="city_normalized",
    how="left"
)

summary["night_store_cost"] = summary["night_store_cost"].fillna(0)

summary.loc[
    summary["hour_band"].eq("Day"), "night_store_cost"
] = 0

summary["contribution_margin"] = (
    summary["contribution_before_store_cost"]
    - summary["night_store_cost"]
)

summary["contribution_margin_per_order"] = (
    summary["contribution_margin"] / summary["orders"]
)

summary["contribution_margin_pct"] = (
    summary["contribution_margin"] / summary["net_revenue"] * 100
)

# Save detailed outputs
summary.to_csv(
    PROCESSED_DIR / "unit_economics_by_city_hour.csv",
    index=False
)

store_nights.to_csv(
    PROCESSED_DIR / "night_store_cost_audit.csv",
    index=False
)

# Print results
print("=" * 75)
print("ZIPPTO UNIT ECONOMICS — SINCE LAUNCH")
print("=" * 75)

print("\n1. ANALYSIS PERIOD")
print("Launch date:", LAUNCH_DATE.date())
print("Last order date:", last_date.date())
print("Delivered orders:", f"{len(orders):,}")

print("\n2. REFUND MATCHING")
print("Orders with refunds:", (orders["refund_gmv"] < 0).sum())
print("Total refund GMV:", round(orders["refund_gmv"].sum(), 2))

print("\n3. CITY × HOUR BAND CONTRIBUTION MARGIN")
print(
    summary[
        [
            "city_normalized",
            "hour_band",
            "orders",
            "net_revenue",
            "rider_cost",
            "packaging_cost",
            "night_store_cost",
            "contribution_margin",
            "contribution_margin_per_order"
        ]
    ].round(2).to_string(index=False)
)

print("\n4. NIGHT STORE COST AUDIT")
print(city_store_cost.to_string(index=False))

print("\nTotal store-nights:", len(store_nights))
print(
    "Zero-order store-nights:",
    (store_nights["night_orders"] == 0).sum()
)
print("Total night store cost:", round(store_nights["store_cost"].sum(), 2))

print("\n5. OVERALL NIGHT VS DAY")
print(
    summary.groupby("hour_band")[
        ["orders", "net_revenue", "contribution_margin"]
    ].sum().round(2).to_string()
)


print("\nSaved:")
print("unit_economics_by_city_hour.csv")
print("night_store_cost_audit.csv")

print("\nUnit economics calculation completed!")
