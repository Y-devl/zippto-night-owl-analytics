
from pathlib import Path
import pandas as pd

# Raw data folder
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

# Load orders
orders = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)

print("=" * 65)
print("ZIPPT0 NIGHT OWL - DATA QUALITY AUDIT")
print("=" * 65)

# 1. Total rows
print("\n1. TOTAL ROWS")
print(f"Raw order rows: {len(orders):,}")

# 2. Exact duplicate rows
exact_duplicates = orders.duplicated().sum()
print("\n2. EXACT DUPLICATE ROWS")
print(f"Exact duplicates: {exact_duplicates:,}")

# 3. Duplicate order IDs
duplicate_ids = orders["order_id"].duplicated(keep=False)
print("\n3. DUPLICATE ORDER IDs")
print(f"Rows having duplicate order IDs: {duplicate_ids.sum():,}")
print(f"Unique duplicated order IDs: {orders.loc[duplicate_ids, 'order_id'].nunique():,}")

# 4. Test orders
test_orders = orders["is_test"].astype(str).str.lower().isin(["true", "1", "yes"])
print("\n4. TEST ORDERS")
print(f"Test order rows: {test_orders.sum():,}")

# 5. City spelling variations
print("\n5. CITY VALUES")
city_counts = orders["city"].value_counts(dropna=False)
print(city_counts.to_string())
print(f"Distinct city spellings: {orders['city'].nunique()}")

# 6. Order statuses
print("\n6. ORDER STATUSES")
print(orders["status"].value_counts(dropna=False).to_string())

# 7. Timestamp formats
print("\n7. TIMESTAMP AUDIT")
created_at = orders["created_at"].astype(str).str.strip()

utc_rows = created_at.str.endswith("Z", na=False)
timezone_offset_rows = created_at.str.contains(
    r"[+-]\d{2}:?\d{2}$", regex=True, na=False
)
timezone_less_rows = ~(utc_rows | timezone_offset_rows)

print(f"UTC Z timestamp rows: {utc_rows.sum():,}")
print(f"Explicit timezone offset rows: {timezone_offset_rows.sum():,}")
print(f"Timezone-less timestamp rows: {timezone_less_rows.sum():,}")

print("\nTimestamp examples:")
print(created_at.sample(min(10, len(created_at)), random_state=42).to_string(index=False))

# 8. Missing delivery minutes
missing_delivery = orders["delivered_minutes"].isna().sum()
print("\n8. MISSING DELIVERY MINUTES")
print(f"Rows with missing delivered_minutes: {missing_delivery:,}")

# 9. Refund-related rows
print("\n9. POSSIBLE REFUND ROWS")
print("Status values containing REFUND:")
print(
    orders.loc[
        orders["status"].astype(str).str.contains("refund", case=False, na=False),
        "status"
    ].value_counts().to_string()
)

negative_gmv = orders["gmv"] < 0
print(f"Rows with negative GMV: {negative_gmv.sum():,}")

# 10. Delivered orders
print("\n10. DELIVERED ORDER ROWS")
delivered = orders["status"].astype(str).str.upper().eq("DELIVERED")
print(f"Delivered rows before cleaning: {delivered.sum():,}")

# 11. City normalization preview
print("\n11. CITY NORMALIZATION PREVIEW")
print("Original city values:")
print(sorted(orders["city"].dropna().astype(str).unique()))

# 12. Audit summary
print("\n" + "=" * 65)
print("AUDIT SUMMARY")
print("=" * 65)

summary = {
    "raw_rows": len(orders),
    "exact_duplicate_rows": int(exact_duplicates),
    "duplicate_order_id_rows": int(duplicate_ids.sum()),
    "test_order_rows": int(test_orders.sum()),
    "utc_timestamp_rows": int(utc_rows.sum()),
    "timezone_less_timestamp_rows": int(timezone_less_rows.sum()),
    "missing_delivery_minutes": int(missing_delivery),
    "delivered_rows_before_cleaning": int(delivered.sum()),
}

for issue, count in summary.items():
    print(f"{issue}: {count:,}")

print("\nData quality audit completed!")
