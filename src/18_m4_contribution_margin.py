
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


# ============================================================
# M4 - EXPERIMENT CONTRIBUTION MARGIN ANALYSIS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
RAW_DIR = BASE_DIR / "data" / "raw"

LAUNCH_DATE = pd.Timestamp("2026-09-28")
GROSS_MARGIN_RATE = 0.22
PACKAGING_COST = 7.0

print("=" * 75)
print("M4 - EXPERIMENT CONTRIBUTION MARGIN ANALYSIS")
print("=" * 75)


# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

orders = pd.read_csv(PROCESSED_DIR / "cleaned_orders.csv")
refunds = pd.read_csv(PROCESSED_DIR / "cleaned_refunds.csv")
night_audit = pd.read_csv(
    PROCESSED_DIR / "night_store_cost_audit.csv"
)
rider_costs = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")
assignment = pd.read_csv(RAW_DIR / "experiment_assignment.csv")

print("\n1. DATA LOADED")
print("Delivered orders:", len(orders))
print("Refund rows:", len(refunds))
print("Experiment users:", len(assignment))


# ------------------------------------------------------------
# 2. FILTER EXPERIMENT PERIOD ORDERS
# ------------------------------------------------------------

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

orders = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

orders["store_id"] = orders["store_id"].astype(str)
orders["date_ist"] = orders["date_ist"].astype(str)
orders["hour_ist"] = orders["hour_ist"].astype(int)

assignment["customer_id"] = assignment["customer_id"].astype(str)
orders["customer_id"] = orders["customer_id"].astype(str)

orders = orders.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

if orders["experiment_group"].isna().any():
    raise ValueError("Some experiment orders have no assigned group.")

print("\n2. EXPERIMENT PERIOD")
print("Launch-period delivered orders:", len(orders))
print(orders["experiment_group"].value_counts())


# ------------------------------------------------------------
# 3. ATTRIBUTE REFUNDS TO ORIGINAL ORDERS
# ------------------------------------------------------------

# Refund IDs have an -R suffix.
refunds["original_order_id"] = (
    refunds["order_id"]
    .astype(str)
    .str.replace(r"-R$", "", regex=True)
)

refunds["gmv"] = pd.to_numeric(
    refunds["gmv"], errors="coerce"
).fillna(0)

# Only refunds linked to experiment-period orders are included.
experiment_order_ids = set(orders["order_id"].astype(str))

experiment_refunds = refunds[
    refunds["original_order_id"].isin(experiment_order_ids)
].copy()

refund_by_order = (
    experiment_refunds
    .groupby("original_order_id")["gmv"]
    .sum()
    .rename("refund_gmv")
)

orders["order_id"] = orders["order_id"].astype(str)

orders = orders.merge(
    refund_by_order,
    left_on="order_id",
    right_index=True,
    how="left"
)

orders["refund_gmv"] = orders["refund_gmv"].fillna(0)

print("\n3. REFUND ATTRIBUTION")
print("Experiment-period refund rows:", len(experiment_refunds))
print("Orders with refunds:", (orders["refund_gmv"] < 0).sum())
print("Refund GMV:", round(orders["refund_gmv"].sum(), 2))


# ------------------------------------------------------------
# 4. ADD RIDER COST
# ------------------------------------------------------------

orders = orders.merge(
    rider_costs,
    left_on="hour_ist",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

if orders["rider_cost_per_order"].isna().any():
    raise ValueError("Rider cost missing for some order hours.")

orders["rider_cost"] = orders["rider_cost_per_order"]


# ------------------------------------------------------------
# 5. ALLOCATE NIGHT STORE COST
# ------------------------------------------------------------

orders["night_store_cost_allocated"] = 0.0

night_orders = orders[
    orders["hour_band"].astype(str).str.lower() == "night"
].copy()

night_audit["store_id"] = night_audit["store_id"].astype(str)
night_audit["date_ist"] = night_audit["date_ist"].astype(str)

night_orders = night_orders.merge(
    night_audit[
        ["store_id", "date_ist", "night_orders", "store_cost"]
    ],
    on=["store_id", "date_ist"],
    how="left",
    validate="many_to_one"
)

if night_orders["store_cost"].isna().any():
    raise ValueError(
        "Night store cost audit missing for some night orders."
    )

if (night_orders["night_orders"] <= 0).any():
    raise ValueError("Invalid night_orders value in cost audit.")

# Allocate each store-night's fixed cost across its orders.
night_orders["night_store_cost_allocated"] = (
    night_orders["store_cost"] / night_orders["night_orders"]
)

orders = orders.drop(columns=["night_store_cost_allocated"])

orders = orders.merge(
    night_orders[
        ["order_id", "night_store_cost_allocated"]
    ],
    on="order_id",
    how="left",
    validate="one_to_one"
)

orders["night_store_cost_allocated"] = (
    orders["night_store_cost_allocated"].fillna(0)
)

print("\n4. NIGHT STORE COST ALLOCATION")
print("Night orders:", len(night_orders))
print(
    "Allocated night store cost:",
    round(orders["night_store_cost_allocated"].sum(), 2)
)


# ------------------------------------------------------------
# 6. CALCULATE ORDER-LEVEL CONTRIBUTION MARGIN
# ------------------------------------------------------------

for col in ["gmv", "discount", "delivery_fee"]:
    orders[col] = pd.to_numeric(
        orders[col], errors="coerce"
    ).fillna(0)

# Refund GMV is negative and reduces goods revenue.
orders["net_revenue"] = (
    GROSS_MARGIN_RATE
    * (
        orders["gmv"]
        - orders["discount"]
        + orders["refund_gmv"]
    )
    + orders["delivery_fee"]
)

orders["packaging_cost"] = PACKAGING_COST

orders["contribution_before_night_cost"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
)

orders["contribution_margin"] = (
    orders["contribution_before_night_cost"]
    - orders["night_store_cost_allocated"]
)

print("\n5. ORDER-LEVEL ECONOMICS")
print("Total net revenue:", round(orders["net_revenue"].sum(), 2))
print("Total rider cost:", round(orders["rider_cost"].sum(), 2))
print("Total packaging cost:", round(orders["packaging_cost"].sum(), 2))
print(
    "Night store cost:",
    round(orders["night_store_cost_allocated"].sum(), 2)
)
print(
    "Total contribution margin:",
    round(orders["contribution_margin"].sum(), 2)
)


# ------------------------------------------------------------
# 7. GROUP-LEVEL EXPERIMENT COMPARISON
# ------------------------------------------------------------

group_summary = (
    orders.groupby("experiment_group")
    .agg(
        orders=("order_id", "count"),
        customers=("customer_id", "nunique"),
        gmv=("gmv", "sum"),
        discounts=("discount", "sum"),
        refund_gmv=("refund_gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        night_store_cost=("night_store_cost_allocated", "sum"),
        contribution_margin=("contribution_margin", "sum")
    )
)

group_summary["contribution_per_order"] = (
    group_summary["contribution_margin"]
    / group_summary["orders"]
)

group_summary["revenue_per_order"] = (
    group_summary["net_revenue"]
    / group_summary["orders"]
)

print("\n6. CONTRIBUTION MARGIN BY EXPERIMENT GROUP")
print(group_summary.round(2).to_string())


# ------------------------------------------------------------
# 8. CUSTOMER-LEVEL CONTRIBUTION
# Include assigned users with zero orders.
# ------------------------------------------------------------

customer_margin = (
    orders.groupby("customer_id")["contribution_margin"]
    .sum()
    .rename("customer_contribution")
)

customer_data = assignment.copy()

customer_data["customer_id"] = (
    customer_data["customer_id"].astype(str)
)

customer_data = customer_data.merge(
    customer_margin,
    left_on="customer_id",
    right_index=True,
    how="left",
    validate="one_to_one"
)

customer_data["customer_contribution"] = (
    customer_data["customer_contribution"].fillna(0)
)

print("\n7. CUSTOMER-LEVEL CONTRIBUTION")
customer_summary = (
    customer_data.groupby("experiment_group")
    ["customer_contribution"]
    .agg(["count", "mean", "median", "std", "sum"])
)

print(customer_summary.round(2).to_string())


# ------------------------------------------------------------
# 9. STATISTICAL TEST: CONTRIBUTION PER ASSIGNED USER
# ------------------------------------------------------------

control = customer_data.loc[
    customer_data["experiment_group"] == "control",
    "customer_contribution"
].to_numpy()

treatment = customer_data.loc[
    customer_data["experiment_group"] == "free_delivery",
    "customer_contribution"
].to_numpy()

difference = treatment.mean() - control.mean()

welch_result = stats.ttest_ind(
    treatment,
    control,
    equal_var=False
)

# Welch confidence interval
var_control = control.var(ddof=1)
var_treatment = treatment.var(ddof=1)

se = np.sqrt(
    var_control / len(control)
    + var_treatment / len(treatment)
)

df_num = (
    var_control / len(control)
    + var_treatment / len(treatment)
) ** 2

df_den = (
    (var_control / len(control)) ** 2 / (len(control) - 1)
    + (var_treatment / len(treatment)) ** 2 / (len(treatment) - 1)
)

degrees_freedom = df_num / df_den

critical_value = stats.t.ppf(
    0.975, degrees_freedom
)

ci_lower = difference - critical_value * se
ci_upper = difference + critical_value * se

print("\n8. CONTRIBUTION PER ASSIGNED USER TEST")
print("Control mean:", round(control.mean(), 2))
print("Free delivery mean:", round(treatment.mean(), 2))
print("Absolute difference:", round(difference, 2))
print("Welch t-statistic:", round(welch_result.statistic, 4))
print("P-value:", round(welch_result.pvalue, 6))
print(
    "95% CI:",
    (round(ci_lower, 2), round(ci_upper, 2))
)

if welch_result.pvalue < 0.05:
    print("Result: Statistically significant difference.")
else:
    print("Result: No statistically significant difference.")


# ------------------------------------------------------------
# 10. SAVE RESULTS
# ------------------------------------------------------------

group_summary.to_csv(
    PROCESSED_DIR / "m4_contribution_by_group.csv"
)

customer_summary.to_csv(
    PROCESSED_DIR / "m4_customer_contribution_summary.csv"
)

orders.to_csv(
    PROCESSED_DIR / "m4_order_level_contribution.csv",
    index=False
)

print("\n9. OUTPUT FILES SAVED")
print("- m4_contribution_by_group.csv")
print("- m4_customer_contribution_summary.csv")
print("- m4_order_level_contribution.csv")

print("\n" + "=" * 75)
print("M4 CONTRIBUTION MARGIN ANALYSIS COMPLETED")
print("=" * 75)
