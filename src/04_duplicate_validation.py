
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
orders = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)

print("=" * 65)
print("DUPLICATE RECORD VALIDATION")
print("=" * 65)

# Normalize city spellings for comparison
city_map = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}

orders["city_normalized"] = (
    orders["city"].astype(str).str.strip().str.lower().map(city_map)
)

# Convert timestamps to IST according to source system
def convert_to_ist(row):
    timestamp = pd.Timestamp(row["created_at"])

    if row["source_system"] == "legacy_pos":
        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize("UTC")
        return timestamp.tz_convert("Asia/Kolkata")

    if timestamp.tzinfo is None:
        return timestamp.tz_localize("Asia/Kolkata")

    return timestamp.tz_convert("Asia/Kolkata")


orders["created_at_ist"] = orders.apply(convert_to_ist, axis=1)

# 1. Validate duplicated normal order IDs
normal_orders = orders[
    ~orders["status"].str.upper().eq("REFUNDED")
].copy()

duplicate_ids = normal_orders[
    normal_orders["order_id"].duplicated(keep=False)
]

comparison_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test",
    "city_normalized",
    "created_at_ist",
]

print("\n1. DUPLICATE ORDER FIELD VALIDATION")

mismatch_counts = {}

for column in comparison_columns:
    counts = duplicate_ids.groupby("order_id")[column].nunique(dropna=False)
    mismatch_counts[column] = int((counts > 1).sum())

for column, count in mismatch_counts.items():
    print(f"{column}: {count:,} IDs with conflicting values")

# 2. Exact duplicate rows within refund records
refunds = orders[
    orders["status"].str.upper().eq("REFUNDED")
].copy()

print("\n2. REFUND DUPLICATE VALIDATION")
print(f"Refund rows: {len(refunds):,}")
print(f"Unique refund IDs: {refunds['order_id'].nunique():,}")
print(f"Repeated refund ID rows: {refunds['order_id'].duplicated().sum():,}")
print(f"Exact duplicate refund rows: {refunds.duplicated().sum():,}")

refund_id_counts = refunds["order_id"].value_counts()
print("\nRefund ID group sizes:")
print(refund_id_counts.value_counts().sort_index().to_string())

# 3. Check whether all duplicate normal IDs have exactly two rows
normal_counts = normal_orders["order_id"].value_counts()

print("\n3. NORMAL ORDER ID GROUP SIZES")
print(normal_counts.value_counts().sort_index().to_string())

# 4. Summary
print("\n4. VALIDATION SUMMARY")
print(
    "Duplicate normal IDs with any conflicting business field:",
    sum(mismatch_counts.values())
)

print("\nValidation completed!")
