
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

# Load raw data
raw_orders = pd.read_csv(RAW / "orders.csv")
assignments = pd.read_csv(RAW / "experiment_assignment.csv")
orders = pd.read_csv(PROCESSED / "cleaned_orders.csv")

LAUNCH_DATE = pd.Timestamp("2026-09-28")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)

launch = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

launch["hour"] = launch["created_at_ist"].dt.hour
launch["hour_band"] = launch["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

print("\n" + "=" * 55)
print("M3 REMAINING QUESTIONS")
print("=" * 55)

# Q10: Duplicate order rows removed
duplicate_rows = raw_orders.duplicated(
    subset=["order_id"], keep="first"
).sum()

print("\nQ10. Duplicate order rows:")
print(f"Duplicate rows beyond first occurrence: {duplicate_rows:,}")

print(
    "Exact duplicate rows:",
    f"{raw_orders.duplicated().sum():,}"
)

# Q11: Raw rows with UTC timestamps
utc_rows = (
    raw_orders["created_at"]
    .astype(str)
    .str.strip()
    .str.endswith("Z")
    .sum()
)

print("\nQ11. Raw rows with UTC timestamps:")
print(f"Answer: {utc_rows:,}")

# Q12: Night orders per assigned user by experiment group
night_orders = launch[
    launch["hour_band"] == "Night"
]

night_counts = (
    night_orders.groupby("customer_id")
    .size()
    .rename("night_orders")
    .reset_index()
)

# Keep every assigned user, including users with zero night orders
user_experiment = assignments.merge(
    night_counts,
    left_on="customer_id",
    right_on="customer_id",
    how="left"
)

user_experiment["night_orders"] = (
    user_experiment["night_orders"].fillna(0)
)

experiment_summary = user_experiment.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    users_with_night_orders=(
        "night_orders",
        lambda x: (x > 0).sum()
    ),
    total_night_orders=("night_orders", "sum"),
    avg_night_orders_per_user=("night_orders", "mean")
)

print("\nQ12. Night orders per assigned user:")
print(experiment_summary.round(4))

# Calculate free-delivery lift over control
if {"free_delivery", "control"}.issubset(
    experiment_summary.index
):
    control_avg = experiment_summary.loc[
        "control", "avg_night_orders_per_user"
    ]

    treatment_avg = experiment_summary.loc[
        "free_delivery", "avg_night_orders_per_user"
    ]

    if control_avg != 0:
        lift = (
            (treatment_avg / control_avg) - 1
        ) * 100

        print(
            f"\nFree delivery night-order lift: {lift:.2f}%"
        )
    else:
        print("\nCannot calculate lift: control average is zero.")

print("\n" + "=" * 55)
print("END OF REMAINING M3 CALCULATIONS")
print("=" * 55)
