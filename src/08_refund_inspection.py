
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

orders = pd.read_csv(DATA_DIR / "cleaned_orders.csv")
refunds = pd.read_csv(DATA_DIR / "cleaned_refunds.csv")

print("=" * 65)
print("REFUND AND LAUNCH PERIOD INSPECTION")
print("=" * 65)

print("\n1. CLEANED ORDER DATE RANGE")
print("First order:", orders["created_at_ist"].min())
print("Last order:", orders["created_at_ist"].max())

print("\n2. REFUND DATE RANGE")
print("First refund:", refunds["created_at_ist"].min())
print("Last refund:", refunds["created_at_ist"].max())

print("\n3. REFUND FINANCIAL FIELDS")
print(
    refunds[
        ["gmv", "discount", "delivery_fee"]
    ].describe().to_string()
)

print("\n4. REFUND SAMPLE")
print(
    refunds[
        ["order_id", "customer_id", "store_id", "city_normalized",
         "created_at_ist", "gmv", "discount", "delivery_fee"]
    ].head(10).to_string(index=False)
)

print("\n5. REFUND ORDER ID MATCHING")

refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

matched = refunds["original_order_id"].isin(orders["order_id"])

print("Total refunds:", len(refunds))
print("Matched to cleaned orders:", matched.sum())
print("Not matched:", (~matched).sum())

print("\n6. LAUNCH PERIOD COUNTS")

launch_date = pd.Timestamp("2026-09-28")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])

since_launch = orders[
    orders["created_at_ist"] >= launch_date
]

print("Delivered orders since launch:", len(since_launch))
print("Refunds since launch:", (
    pd.to_datetime(refunds["created_at_ist"]) >= launch_date
).sum())

print("\nInspection completed!")
