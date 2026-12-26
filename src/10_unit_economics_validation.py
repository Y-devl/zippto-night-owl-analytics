
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

orders = pd.read_csv(DATA_DIR / "cleaned_orders.csv")
refunds = pd.read_csv(DATA_DIR / "cleaned_refunds.csv")
summary = pd.read_csv(DATA_DIR / "unit_economics_by_city_hour.csv")
store_nights = pd.read_csv(DATA_DIR / "night_store_cost_audit.csv")

LAUNCH_DATE = pd.Timestamp("2026-09-28")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"])

print("=" * 65)
print("UNIT ECONOMICS VALIDATION")
print("=" * 65)

# 1. Contribution before and after fixed store costs
night = summary[summary["hour_band"] == "Night"]
day = summary[summary["hour_band"] == "Day"]

print("\n1. NIGHT CONTRIBUTION RECONCILIATION")
print("Night orders:", night["orders"].sum())
print(
    "Contribution before store costs:",
    round(night["contribution_before_store_cost"].sum(), 2)
)
print("Night store costs:", round(night["night_store_cost"].sum(), 2))
print("Final night contribution:", round(night["contribution_margin"].sum(), 2))

print("\n2. NIGHT MARGIN PER ORDER")
print(
    round(
        night["contribution_margin"].sum() / night["orders"].sum(), 2
    )
)

# 2. Check all store-nights
print("\n3. STORE-NIGHT COVERAGE")
print("Total store-nights:", len(store_nights))
print("Zero-order store-nights:", (
    store_nights["night_orders"] == 0
).sum())
print("Maximum orders per store-night:", store_nights["night_orders"].max())

# 3. Refund timing vs original order timing
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

order_dates = orders[
    ["order_id", "created_at_ist"]
].rename(
    columns={"created_at_ist": "original_order_date"}
)

refund_check = refunds.merge(
    order_dates,
    left_on="original_order_id",
    right_on="order_id",
    how="left"
)

refunds_since_launch = refund_check[
    refund_check["created_at_ist"] >= LAUNCH_DATE
]

refunds_for_launch_orders = refund_check[
    refund_check["original_order_date"] >= LAUNCH_DATE
]

print("\n4. REFUND TIMING CHECK")
print("Refunds dated since launch:", len(refunds_since_launch))
print("Refunds linked to launch-period orders:", len(refunds_for_launch_orders))
print(
    "Post-launch refunds for pre-launch orders:",
    (
        (refund_check["created_at_ist"] >= LAUNCH_DATE)
        & (refund_check["original_order_date"] < LAUNCH_DATE)
    ).sum()
)

print("\n5. DAY VS NIGHT COMPARISON")
for label, data in [("Day", day), ("Night", night)]:
    count = data["orders"].sum()
    margin = data["contribution_margin"].sum()
    print(
        f"{label}: orders={count:,}, "
        f"margin=₹{margin:,.2f}, "
        f"margin/order=₹{margin/count:,.2f}"
    )

print("\nValidation completed!")
