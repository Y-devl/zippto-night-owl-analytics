
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

orders = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)

print("=" * 65)
print("DUPLICATE ORDER ID INVESTIGATION")
print("=" * 65)

# Find all rows belonging to duplicated order IDs
duplicate_mask = orders["order_id"].duplicated(keep=False)
duplicates = orders[duplicate_mask].copy()

# 1. Status distribution among duplicated IDs
print("\n1. STATUS DISTRIBUTION")
print(duplicates["status"].value_counts().to_string())

# 2. Duplicate ID examples with their records
print("\n2. SAMPLE DUPLICATE ORDER IDs")

sample_ids = duplicates["order_id"].drop_duplicates().head(10)

columns = [
    "order_id", "customer_id", "city", "created_at",
    "source_system", "status", "gmv", "discount", "is_test"
]

print(
    duplicates[duplicates["order_id"].isin(sample_ids)][columns]
    .sort_values("order_id")
    .to_string(index=False)
)

# 3. How many IDs have multiple delivered rows?
delivered = duplicates[
    duplicates["status"].str.upper() == "DELIVERED"
]

delivered_counts = delivered.groupby("order_id").size()

print("\n3. DUPLICATE IDs WITH MULTIPLE DELIVERED ROWS")
print(f"IDs with multiple delivered rows: {(delivered_counts > 1).sum():,}")

# 4. How many IDs contain both delivered and refunded records?
status_counts = duplicates.pivot_table(
    index="order_id",
    columns="status",
    values="gmv",
    aggfunc="count",
    fill_value=0
)

if "DELIVERED" in status_counts.columns and "REFUNDED" in status_counts.columns:
    both = (
        (status_counts["DELIVERED"] > 0) &
        (status_counts["REFUNDED"] > 0)
    )
    print(f"IDs with both DELIVERED and REFUNDED: {both.sum():,}")

# 5. Timestamp format by source system
print("\n5. TIMESTAMP FORMAT BY SOURCE SYSTEM")

timestamp = orders["created_at"].astype(str).str.strip()

orders["timestamp_format"] = "Timezone-less"
orders.loc[timestamp.str.endswith("Z"), "timestamp_format"] = "UTC (Z)"

print(
    pd.crosstab(
        orders["source_system"],
        orders["timestamp_format"],
        margins=True
    ).to_string()
)

# 6. Source system overview
print("\n6. SOURCE SYSTEM DISTRIBUTION")
print(orders["source_system"].value_counts().to_string())



# 7. Number of rows per order ID
print("\n7. DUPLICATE GROUP SIZES")

id_counts = orders["order_id"].value_counts()

print("Rows per order ID:")
print(id_counts.value_counts().sort_index().to_string())

# 8. Refund record examples
print("\n8. REFUND RECORD EXAMPLES")

refunds = orders[
    orders["status"].str.upper().eq("REFUNDED")
]

print(f"Total refund rows: {len(refunds):,}")
print(f"Unique refund order IDs: {refunds['order_id'].nunique():,}")

print(
    refunds[
        ["order_id", "customer_id", "city", "created_at",
         "source_system", "status", "gmv", "discount", "is_test"]
    ].head(10).to_string(index=False)
)

# 9. Do refund IDs exist in delivered records?
delivered_ids = set(
    orders.loc[
        orders["status"].str.upper().eq("DELIVERED"),
        "order_id"
    ]
)

refund_ids = set(refunds["order_id"])

print("\n9. REFUND AND DELIVERED ID OVERLAP")
print(f"Refund IDs also found in delivered rows: {len(refund_ids & delivered_ids):,}")

# 10. Duplicate rows by source system
print("\n10. SOURCE SYSTEM COMPOSITION OF DUPLICATE IDs")

print(
    pd.crosstab(
        duplicates["order_id"].map(
            orders.groupby("order_id")["source_system"].nunique()
        ),
        duplicates["source_system"]
    ).to_string()
)


print("\nInvestigation completed!")
