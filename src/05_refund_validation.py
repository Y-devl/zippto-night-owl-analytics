
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
orders = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)

refunds = orders[
    orders["status"].str.upper().eq("REFUNDED")
].copy()

# Normalize city names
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

refunds["city_normalized"] = (
    refunds["city"].astype(str).str.strip().str.lower().map(city_map)
)

# Normalize timestamps into IST
def convert_to_ist(row):
    timestamp = pd.Timestamp(row["created_at"])

    if row["source_system"] == "legacy_pos":
        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize("UTC")
        timestamp = timestamp.tz_convert("Asia/Kolkata")
    else:
        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize("Asia/Kolkata")
        else:
            timestamp = timestamp.tz_convert("Asia/Kolkata")

    return timestamp

refunds["created_at_ist"] = refunds.apply(convert_to_ist, axis=1)

print("=" * 65)
print("REFUND DUPLICATE VALIDATION")
print("=" * 65)

# Check duplicated refund IDs
duplicates = refunds[
    refunds["order_id"].duplicated(keep=False)
]

columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "gmv",
    "discount",
    "delivery_fee",
    "is_test",
    "city_normalized",
    "created_at_ist",
]

print("\n1. REFUND BUSINESS FIELD VALIDATION")

for column in columns:
    counts = duplicates.groupby("order_id")[column].nunique(dropna=False)
    print(f"{column}: {(counts > 1).sum():,} IDs with conflicts")

print("\n2. SAMPLE REPEATED REFUND IDs")

sample_ids = duplicates["order_id"].drop_duplicates().head(10)

print(
    duplicates[duplicates["order_id"].isin(sample_ids)][
        ["order_id", "customer_id", "city", "created_at",
         "source_system", "gmv", "is_test"]
    ].sort_values("order_id").to_string(index=False)
)

print("\n3. REFUND TEST ORDER COUNT")
print(f"Refund test rows: {refunds['is_test'].sum():,}")

print("\nRefund validation completed!")
