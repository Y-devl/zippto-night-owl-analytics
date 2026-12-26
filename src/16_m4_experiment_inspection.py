
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

print("=" * 70)
print("M4 - EXPERIMENT DATA INSPECTION")
print("=" * 70)

# Load datasets
assignment = pd.read_csv(RAW / "experiment_assignment.csv")
customers = pd.read_csv(RAW / "customers.csv")
orders = pd.read_csv(PROCESSED / "cleaned_orders.csv")

# Convert date columns
assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"], errors="coerce"
)

customers["signup_date"] = pd.to_datetime(
    customers["signup_date"], errors="coerce"
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)

# Keep experiment-period orders
orders = orders[
    orders["created_at_ist"] >= "2026-09-28"
].copy()

# Merge assignment information with customers
users = assignment.merge(
    customers,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

# Merge experiment group with delivered orders
experiment_orders = orders.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

print("\n1. EXPERIMENT ASSIGNMENT")
print("Total assigned users:", len(assignment))
print("\nGroup counts:")
print(assignment["experiment_group"].value_counts())

print("\n2. ASSIGNMENT DATA QUALITY")
print("Duplicate assigned customer IDs:",
      assignment["customer_id"].duplicated().sum())
print("Missing experiment groups:",
      assignment["experiment_group"].isna().sum())
print("Missing assigned dates:",
      assignment["assigned_at"].isna().sum())

print("\n3. RANDOMIZATION BALANCE BY CITY")
city_balance = pd.crosstab(
    users["city"],
    users["experiment_group"]
)
print(city_balance)

print("\n4. CUSTOMER SIGNUP DATE BALANCE")
users["signup_month"] = users["signup_date"].dt.to_period("M")
signup_balance = pd.crosstab(
    users["signup_month"],
    users["experiment_group"]
)
print(signup_balance)

print("\n5. ORDER MATCHING")
print("Launch-period delivered orders:", len(experiment_orders))
print("Orders without experiment group:",
      experiment_orders["experiment_group"].isna().sum())

print("\n6. OVERALL GROUP METRICS")

group_metrics = experiment_orders.groupby(
    "experiment_group"
).agg(
    total_orders=("order_id", "count"),
    unique_ordering_users=("customer_id", "nunique"),
    total_gmv=("gmv", "sum"),
    total_discounts=("discount", "sum"),
    total_delivery_fees=("delivery_fee", "sum")
)

group_metrics["assigned_users"] = (
    assignment.groupby("experiment_group")["customer_id"].nunique()
)

group_metrics["conversion_pct"] = (
    100 * group_metrics["unique_ordering_users"]
    / group_metrics["assigned_users"]
)

group_metrics["orders_per_assigned_user"] = (
    group_metrics["total_orders"]
    / group_metrics["assigned_users"]
)

group_metrics["aov"] = (
    group_metrics["total_gmv"]
    / group_metrics["total_orders"]
)

print(group_metrics.round(2))

print("\n7. WEEKLY EXPERIMENT PERFORMANCE")

weekly = experiment_orders.groupby(
    ["week_ist", "experiment_group"]
).agg(
    orders=("order_id", "count"),
    ordering_users=("customer_id", "nunique"),
    gmv=("gmv", "sum"),
    discounts=("discount", "sum"),
    delivery_fees=("delivery_fee", "sum")
).reset_index()

weekly["aov"] = weekly["gmv"] / weekly["orders"]

print(weekly.round(2).to_string(index=False))

print("\n8. DELIVERY FEE AND DISCOUNT CHECK")

print(
    experiment_orders.groupby("experiment_group")[
        ["discount", "delivery_fee"]
    ].agg(["mean", "median", "sum"]).round(2)
)

print("\n" + "=" * 70)
print("M4 INSPECTION COMPLETED")
print("=" * 70)
