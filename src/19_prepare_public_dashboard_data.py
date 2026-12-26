
from pathlib import Path

import pandas as pd


# ============================================================
# ZIPPTO NIGHT OWL
# PUBLIC-SAFE DATASET GENERATOR
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "public"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():

    print("=" * 65)
    print("ZIPPTO PUBLIC DATASET GENERATOR")
    print("=" * 65)

    # --------------------------------------------------------
    # 1. LOAD SOURCE DATA
    # --------------------------------------------------------

    orders = pd.read_csv(
        PROCESSED_DIR / "m4_order_level_contribution.csv"
    )

    assignment = pd.read_csv(
        RAW_DIR / "experiment_assignment.csv"
    )

    print("\nSource orders:", f"{len(orders):,}")
    print(
        "Assigned users:",
        f"{assignment['customer_id'].nunique():,}"
    )

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"]
    )

    orders["on_time"] = (
        orders["delivered_minutes"]
        <= orders["promised_minutes"]
    )

    # --------------------------------------------------------
    # 2. PUBLIC DASHBOARD DETAIL AGGREGATES
    # --------------------------------------------------------

    public_detail = (
        orders.groupby(
            [
                "city_normalized",
                "hour_band",
                "week_ist",
                "experiment_group"
            ],
            as_index=False
        )
        .agg(
            orders=("order_id", "count"),
            customers=("customer_id", "nunique"),
            gmv=("gmv", "sum"),
            net_revenue=("net_revenue", "sum"),
            rider_cost=("rider_cost", "sum"),
            packaging_cost=("packaging_cost", "sum"),
            night_store_cost=("night_store_cost_allocated", "sum"),
            contribution=("contribution_margin", "sum")
        )
    )

    public_detail["contribution_per_order"] = (
        public_detail["contribution"]
        / public_detail["orders"]
    )

    public_detail.to_csv(
        OUTPUT_DIR / "public_detail.csv",
        index=False
    )

    print("\nCreated public_detail.csv")

    # --------------------------------------------------------
    # 3. PUBLIC CITY + HOUR AGGREGATES
    # --------------------------------------------------------

    city_hour = (
        orders.groupby(
            ["city_normalized", "hour_band"],
            as_index=False
        )
        .agg(
            orders=("order_id", "count"),
            gmv=("gmv", "sum"),
            net_revenue=("net_revenue", "sum"),
            rider_cost=("rider_cost", "sum"),
            packaging_cost=("packaging_cost", "sum"),
            night_store_cost=("night_store_cost_allocated", "sum"),
            contribution=("contribution_margin", "sum"),
            on_time_orders=("on_time", "sum"),
            valid_delivery_orders=("delivered_minutes", "count")
        )
    )

    city_hour["contribution_per_order"] = (
        city_hour["contribution"]
        / city_hour["orders"]
    )

    city_hour["on_time_rate"] = (
        city_hour["on_time_orders"]
        / city_hour["valid_delivery_orders"].replace(0, pd.NA)
        * 100
    )

    city_hour.to_csv(
        OUTPUT_DIR / "public_city_hour.csv",
        index=False
    )

    print("Created public_city_hour.csv")

    # --------------------------------------------------------
    # 4. PUBLIC WEEKLY AGGREGATES
    # --------------------------------------------------------

    weekly = (
        orders.groupby(
            ["week_ist", "hour_band"],
            as_index=False
        )
        .agg(
            orders=("order_id", "count"),
            gmv=("gmv", "sum"),
            net_revenue=("net_revenue", "sum"),
            contribution=("contribution_margin", "sum")
        )
    )

    weekly.to_csv(
        OUTPUT_DIR / "public_weekly.csv",
        index=False
    )

    print("Created public_weekly.csv")

    # --------------------------------------------------------
    # 5. PUBLIC EXPERIMENT SUMMARY
    # --------------------------------------------------------

    customer_contribution = (
        orders.groupby("customer_id", as_index=False)
        .agg(
            contribution=("contribution_margin", "sum")
        )
    )

    cohort = (
        assignment[
            ["customer_id", "experiment_group"]
        ]
        .drop_duplicates("customer_id")
        .copy()
    )

    cohort = cohort.merge(
        customer_contribution,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    cohort["contribution"] = (
        cohort["contribution"].fillna(0)
    )

    experiment = (
        cohort.groupby("experiment_group", as_index=False)
        .agg(
            assigned_users=("customer_id", "nunique"),
            total_contribution=("contribution", "sum"),
            contribution_per_assigned_user=("contribution", "mean")
        )
    )

    experiment.to_csv(
        OUTPUT_DIR / "public_experiment.csv",
        index=False
    )

    print("Created public_experiment.csv")

    # --------------------------------------------------------
    # 6. PUBLIC OVERALL SUMMARY
    # --------------------------------------------------------

    total_orders = len(orders)

    total_customers = orders["customer_id"].nunique()

    customer_order_counts = (
        orders.groupby("customer_id")["order_id"].nunique()
    )

    repeat_customers = (
        customer_order_counts >= 2
    ).sum()

    valid_delivery = orders[
        orders["delivered_minutes"].notna()
        & orders["promised_minutes"].notna()
    ]

    on_time_count = (
        valid_delivery["delivered_minutes"]
        <= valid_delivery["promised_minutes"]
    ).sum()

    summary = pd.DataFrame([{
        "total_orders": total_orders,
        "total_customers": total_customers,
        "total_gmv": orders["gmv"].sum(),
        "total_net_revenue": orders["net_revenue"].sum(),
        "total_contribution": orders["contribution_margin"].sum(),
        "average_order_value": (
            orders["gmv"].sum() / total_orders
        ),
        "contribution_per_order": (
            orders["contribution_margin"].sum() / total_orders
        ),
        "repeat_customer_rate": (
            repeat_customers / total_customers * 100
        ),
        "on_time_delivery_rate": (
            on_time_count / len(valid_delivery) * 100
            if len(valid_delivery) else 0
        )
    }])

    summary.to_csv(
        OUTPUT_DIR / "public_summary.csv",
        index=False
    )

    print("Created public_summary.csv")

    # --------------------------------------------------------
    # 7. PRIVACY VALIDATION
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("PUBLIC DATA PRIVACY VALIDATION")
    print("=" * 65)

    forbidden_columns = {
        "customer_id",
        "order_id",
        "store_id",
        "rider_id",
        "promo_code",
        "source_system"
    }

    all_passed = True

    for file in sorted(OUTPUT_DIR.glob("*.csv")):

        public_df = pd.read_csv(file, nrows=1)

        leaked = forbidden_columns.intersection(
            set(public_df.columns)
        )

        if leaked:

            all_passed = False

            print(
                f"FAILED: {file.name} contains {leaked}"
            )

        else:

            print(
                f"PASSED: {file.name:<30} "
                f"{file.stat().st_size:>10,} bytes"
            )

    if not all_passed:
        raise ValueError(
            "Privacy validation failed. "
            "Do not publish these files."
        )

    print("\n" + "=" * 65)
    print("SUCCESS: ALL PUBLIC FILES GENERATED")
    print("=" * 65)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
