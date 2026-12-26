
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

orders = pd.read_csv(PROCESSED_DIR / "cleaned_orders.csv")
refunds = pd.read_csv(PROCESSED_DIR / "cleaned_refunds.csv")
customers = pd.read_csv(RAW_DIR / "customers.csv")
experiment = pd.read_csv(RAW_DIR / "experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"])

launch_date = pd.Timestamp("2026-09-28")

orders = orders[orders["created_at_ist"] >= launch_date].copy()

print("=" * 65)
print("M3 — BUSINESS QUESTIONS DATA INSPECTION")
print("=" * 65)

print("\n1. EXPERIMENT GROUP COUNTS")
print(experiment["experiment_group"].value_counts(dropna=False))

print("\n2. EXPERIMENT ASSIGNMENT SAMPLE")
print(experiment.head(10).to_string(index=False))

print("\n3. EXPERIMENT ASSIGNMENT DATE RANGE")
print(experiment["assigned_at"].min())
print(experiment["assigned_at"].max())

print("\n4. CUSTOMER DATA")
print("Customer rows:", len(customers))
print("Unique customers:", customers["customer_id"].nunique())
print("Customer columns:", customers.columns.tolist())

print("\n5. LAUNCH-PERIOD DELIVERED ORDERS")
print("Orders:", len(orders))
print("Unique customers:", orders["customer_id"].nunique())
print("Night orders:", (orders["hour_ist"] < 4).sum())

print("\n6. EXPERIMENT CUSTOMER MATCHING")
matched = experiment["customer_id"].isin(customers["customer_id"])
print("Assigned customers:", len(experiment))
print("Matched to customer table:", matched.sum())
print("Unmatched:", (~matched).sum())

print("\n7. ORDER-TO-EXPERIMENT MATCHING")
order_match = orders["customer_id"].isin(experiment["customer_id"])
print("Orders matched to assigned customers:", order_match.sum())
print("Orders without assignment:", (~order_match).sum())

print("\n8. EXPERIMENT GROUP × ORDER COUNTS")
experiment_orders = orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left"
)

print(
    experiment_orders.groupby("experiment_group")
    .agg(
        orders=("order_id", "nunique"),
        customers=("customer_id", "nunique"),
        gmv=("gmv", "sum")
    )
    .to_string()
)

print("\n9. REFUND DATA")
print("Refund rows:", len(refunds))
print("Refunded GMV:", round(refunds["gmv"].sum(), 2))

print("\nInspection completed!")
