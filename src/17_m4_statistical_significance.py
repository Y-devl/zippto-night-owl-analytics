
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

assignment = pd.read_csv(RAW / "experiment_assignment.csv")
customers = pd.read_csv(RAW / "customers.csv")
orders = pd.read_csv(PROCESSED / "cleaned_orders.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)

orders = orders[
    orders["created_at_ist"] >= "2026-09-28"
].copy()

groups = ["control", "free_delivery"]

print("=" * 70)
print("M4 - STATISTICAL SIGNIFICANCE ANALYSIS")
print("=" * 70)

# ---------------------------------------------------------
# 1. RANDOMIZATION BALANCE
# ---------------------------------------------------------

users = assignment.merge(
    customers,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

print("\n1. CITY RANDOMIZATION BALANCE")

city_table = pd.crosstab(
    users["city"],
    users["experiment_group"]
)

chi2, p_value, dof, expected = stats.chi2_contingency(city_table)

print(city_table)
print(f"Chi-square statistic: {chi2:.4f}")
print(f"P-value: {p_value:.6f}")

print("\n2. SIGNUP MONTH RANDOMIZATION BALANCE")

users["signup_month"] = pd.to_datetime(
    users["signup_date"], errors="coerce"
).dt.to_period("M").astype(str)

month_table = pd.crosstab(
    users["signup_month"],
    users["experiment_group"]
)

chi2_month, p_month, dof_month, expected_month = (
    stats.chi2_contingency(month_table)
)

print(month_table)
print(f"Chi-square statistic: {chi2_month:.4f}")
print(f"P-value: {p_month:.6f}")

# ---------------------------------------------------------
# 2. BUILD CUSTOMER-LEVEL EXPERIMENT DATA
# ---------------------------------------------------------

order_counts = orders.groupby("customer_id").agg(
    total_orders=("order_id", "count"),
    total_gmv=("gmv", "sum")
).reset_index()

user_data = assignment.merge(
    order_counts,
    on="customer_id",
    how="left"
)

user_data[["total_orders", "total_gmv"]] = (
    user_data[["total_orders", "total_gmv"]].fillna(0)
)

user_data["converted"] = (
    user_data["total_orders"] > 0
).astype(int)

control = user_data[
    user_data["experiment_group"] == "control"
].copy()

treatment = user_data[
    user_data["experiment_group"] == "free_delivery"
].copy()

n_control = len(control)
n_treatment = len(treatment)

print("\n3. CUSTOMER-LEVEL SAMPLE SIZES")
print("Control:", n_control)
print("Free delivery:", n_treatment)

# ---------------------------------------------------------
# 3. CONVERSION RATE SIGNIFICANCE
# ---------------------------------------------------------

successes = np.array([
    control["converted"].sum(),
    treatment["converted"].sum()
])

sample_sizes = np.array([
    n_control,
    n_treatment
])

z_stat, conversion_p = proportions_ztest(
    successes,
    sample_sizes
)

p_control = successes[0] / n_control
p_treatment = successes[1] / n_treatment

conversion_diff = p_treatment - p_control

se_conversion = np.sqrt(
    p_control * (1 - p_control) / n_control
    + p_treatment * (1 - p_treatment) / n_treatment
)

conversion_ci = (
    conversion_diff - 1.96 * se_conversion,
    conversion_diff + 1.96 * se_conversion
)

print("\n4. CONVERSION RATE TEST")
print(f"Control conversion: {p_control * 100:.4f}%")
print(f"Free delivery conversion: {p_treatment * 100:.4f}%")
print(f"Absolute lift: {conversion_diff * 100:.4f} percentage points")
print(f"Z statistic: {z_stat:.4f}")
print(f"P-value: {conversion_p:.6f}")
print(
    "95% CI for conversion difference:",
    tuple(round(x * 100, 4) for x in conversion_ci),
    "percentage points"
)

# ---------------------------------------------------------
# 4. ORDERS PER ASSIGNED USER
# ---------------------------------------------------------

control_orders = control["total_orders"].to_numpy()
treatment_orders = treatment["total_orders"].to_numpy()

mean_control = control_orders.mean()
mean_treatment = treatment_orders.mean()

order_diff = mean_treatment - mean_control

welch_result = stats.ttest_ind(
    treatment_orders,
    control_orders,
    equal_var=False
)

se_orders = np.sqrt(
    treatment_orders.var(ddof=1) / n_treatment
    + control_orders.var(ddof=1) / n_control
)

df_num = (
    treatment_orders.var(ddof=1) / n_treatment
    + control_orders.var(ddof=1) / n_control
) ** 2

df_den = (
    (treatment_orders.var(ddof=1) / n_treatment) ** 2
    / (n_treatment - 1)
    + (control_orders.var(ddof=1) / n_control) ** 2
    / (n_control - 1)
)

welch_df = df_num / df_den
critical_t = stats.t.ppf(0.975, welch_df)

orders_ci = (
    order_diff - critical_t * se_orders,
    order_diff + critical_t * se_orders
)

print("\n5. ORDERS PER ASSIGNED USER TEST")
print(f"Control mean: {mean_control:.4f}")
print(f"Free delivery mean: {mean_treatment:.4f}")
print(f"Absolute difference: {order_diff:.4f}")
print(f"Relative lift: {order_diff / mean_control * 100:.2f}%")
print(f"Welch t-statistic: {welch_result.statistic:.4f}")
print(f"P-value: {welch_result.pvalue:.6f}")
print(
    "95% CI for difference:",
    tuple(round(x, 4) for x in orders_ci)
)

# ---------------------------------------------------------
# 6. WEEKLY NOVELTY EFFECT
# ---------------------------------------------------------

orders["week_ist"] = orders["week_ist"].astype(str)

weekly_counts = (
    orders.merge(
        assignment[["customer_id", "experiment_group"]],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )
    .groupby(["week_ist", "experiment_group"])
    .size()
    .unstack(fill_value=0)
    .reindex(columns=groups, fill_value=0)
)

weekly_counts["control_per_user"] = (
    weekly_counts["control"] / n_control
)

weekly_counts["free_delivery_per_user"] = (
    weekly_counts["free_delivery"] / n_treatment
)

weekly_counts["lift_pct"] = (
    (
        weekly_counts["free_delivery_per_user"]
        / weekly_counts["control_per_user"]
    ) - 1
) * 100

print("\n6. WEEKLY ORDERS PER ASSIGNED USER")
print(weekly_counts.round(4).to_string())

first_week_lift = weekly_counts["lift_pct"].iloc[0]
last_week_lift = weekly_counts["lift_pct"].iloc[-1]

print(f"\nFirst week lift: {first_week_lift:.2f}%")
print(f"Last week lift: {last_week_lift:.2f}%")

print("\n" + "=" * 70)
print("M4 STATISTICAL ANALYSIS COMPLETED")
print("=" * 70)
print("Significance threshold: 0.05")
