
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# ZIPPTO NIGHT OWL - ANALYTICS DASHBOARD
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)


# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------

@st.cache_data
def load_data():
    orders = pd.read_csv(
        DATA_DIR / "m4_order_level_contribution.csv"
    )

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"]
    )

    orders["gmv"] = pd.to_numeric(orders["gmv"], errors="coerce")
    orders["discount"] = pd.to_numeric(
        orders["discount"], errors="coerce"
    )
    orders["delivered_minutes"] = pd.to_numeric(
        orders["delivered_minutes"], errors="coerce"
    )
    orders["promised_minutes"] = pd.to_numeric(
        orders["promised_minutes"], errors="coerce"
    )

    orders["week_ist"] = orders["week_ist"].astype(str)
    orders["city_normalized"] = orders["city_normalized"].astype(str)
    orders["hour_band"] = orders["hour_band"].astype(str)
    orders["experiment_group"] = orders["experiment_group"].astype(str)

    return orders


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "Required data file not found. "
        "Please run src/18_m4_contribution_margin.py first."
    )
    st.stop()


# ------------------------------------------------------------
# HEADER
# ------------------------------------------------------------

st.title("🌙 Zippto Night Owl Analytics")
st.subheader("Are late-night orders making or losing money?")
st.caption(
    "Business performance | Unit Economics | Customer Behaviour | Experiment Analysis"
)

st.divider()


# ------------------------------------------------------------
# SIDEBAR FILTERS
# ------------------------------------------------------------

st.sidebar.title("Dashboard Filters")

cities = sorted(df["city_normalized"].dropna().unique())
city_options = st.sidebar.multiselect(
    "Select City",
    cities,
    default=cities
)

hour_options = sorted(df["hour_band"].dropna().unique())
selected_hours = st.sidebar.multiselect(
    "Select Hour Band",
    hour_options,
    default=hour_options
)

weeks = sorted(df["week_ist"].dropna().unique())
selected_weeks = st.sidebar.multiselect(
    "Select Week",
    weeks,
    default=weeks
)

groups = sorted(df["experiment_group"].dropna().unique())
selected_groups = st.sidebar.multiselect(
    "Experiment Group",
    groups,
    default=groups
)


# ------------------------------------------------------------
# APPLY FILTERS
# ------------------------------------------------------------

filtered = df[
    df["city_normalized"].isin(city_options)
    & df["hour_band"].isin(selected_hours)
    & df["week_ist"].isin(selected_weeks)
    & df["experiment_group"].isin(selected_groups)
].copy()

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()


# ------------------------------------------------------------
# KPI METRICS
# ------------------------------------------------------------

total_orders = len(filtered)
total_gmv = filtered["gmv"].sum()
total_revenue = filtered["net_revenue"].sum()
total_margin = filtered["contribution_margin"].sum()

aov = total_gmv / total_orders if total_orders else 0

margin_per_order = (
    total_margin / total_orders if total_orders else 0
)

unique_customers = filtered["customer_id"].nunique()

customer_order_counts = (
    filtered.groupby("customer_id")["order_id"].nunique()
)

repeat_customers = (customer_order_counts >= 2).sum()

repeat_rate = (
    repeat_customers / unique_customers * 100
    if unique_customers else 0
)

on_time_orders = filtered[
    filtered["delivered_minutes"].notna()
    & filtered["promised_minutes"].notna()
    & (
        filtered["delivered_minutes"]
        <= filtered["promised_minutes"]
    )
]

on_time_rate = (
    len(on_time_orders) / len(filtered) * 100
    if len(filtered) else 0
)


# ------------------------------------------------------------
# KPI CARDS
# ------------------------------------------------------------

st.subheader("Business Performance")

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Orders", f"{total_orders:,}")
k2.metric("GMV", f"₹{total_gmv / 100000:.2f} L")
k3.metric("Average Order Value", f"₹{aov:.2f}")
k4.metric("Contribution Margin", f"₹{total_margin / 100000:.2f} L")

k5, k6, k7, k8 = st.columns(4)

k5.metric("Net Revenue", f"₹{total_revenue / 100000:.2f} L")
k6.metric("Margin / Order", f"₹{margin_per_order:.2f}")
k7.metric("Repeat Customer Rate", f"{repeat_rate:.2f}%")
k8.metric("On-Time Delivery", f"{on_time_rate:.2f}%")


# ------------------------------------------------------------
# EXECUTIVE SUMMARY - CFO INSIGHTS
# ------------------------------------------------------------

st.subheader("Executive Summary")

night_data = filtered[
    filtered["hour_band"].str.lower() == "night"
]

day_data = filtered[
    filtered["hour_band"].str.lower() == "day"
]

night_margin = night_data["contribution_margin"].sum()
day_margin = day_data["contribution_margin"].sum()

night_margin_per_order = (
    night_margin / len(night_data) if len(night_data) else 0
)

day_margin_per_order = (
    day_margin / len(day_data) if len(day_data) else 0
)

insight1, insight2, insight3 = st.columns(3)

with insight1:
    st.metric(
        "Night Contribution / Order",
        f"₹{night_margin_per_order:.2f}"
    )

with insight2:
    st.metric(
        "Day Contribution / Order",
        f"₹{day_margin_per_order:.2f}"
    )

with insight3:
    st.metric(
        "Night Orders",
        f"{len(night_data):,}"
    )

if len(night_data) and night_margin_per_order < 0:
    st.error(
        "CFO ALERT: Night operations are contribution-negative "
        "after allocated night store costs."
    )
elif len(night_data):
    st.success("Night operations are contribution-positive.")

st.markdown("### Free Delivery Experiment Impact")

experiment_customers = (
    filtered.groupby("experiment_group")["customer_id"]
    .nunique()
)

experiment_contribution = (
    filtered.groupby("experiment_group")["contribution_margin"]
    .sum()
)

if (
    "control" in experiment_customers.index
    and "free_delivery" in experiment_customers.index
):
    control_per_customer = (
        experiment_contribution["control"]
        / experiment_customers["control"]
    )

    free_per_customer = (
        experiment_contribution["free_delivery"]
        / experiment_customers["free_delivery"]
    )

    difference = free_per_customer - control_per_customer

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Control Contribution / Customer",
        f"₹{control_per_customer:.2f}"
    )

    c2.metric(
        "Free Delivery Contribution / Customer",
        f"₹{free_per_customer:.2f}"
    )

    c3.metric(
        "Difference",
        f"₹{difference:.2f}",
        delta=f"{difference:.2f} vs control",
        delta_color="normal"
    )

    st.info(
        "Business recommendation: Evaluate targeted free-delivery "
        "offers instead of a universal rollout. Monitor contribution "
        "per assigned user, not just order growth."
    )


st.divider()


# ------------------------------------------------------------
# CITY PERFORMANCE
# ------------------------------------------------------------

st.subheader("City-wise Business Performance")

city_summary = (
    filtered.groupby("city_normalized")
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

city_summary["margin_per_order"] = (
    city_summary["contribution"] / city_summary["orders"]
)

fig_city = px.bar(
    city_summary,
    x="city_normalized",
    y="contribution",
    color="city_normalized",
    title="Contribution Margin by City",
    labels={
        "city_normalized": "City",
        "contribution": "Contribution Margin (₹)"
    },
    text_auto=".2s"
)

st.plotly_chart(fig_city, width="stretch")


# ------------------------------------------------------------
# DAY VS NIGHT PERFORMANCE
# ------------------------------------------------------------

st.subheader("Day vs Night Economics")

hour_summary = (
    filtered.groupby("hour_band")
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        contribution=("contribution_margin", "sum"),
        net_revenue=("net_revenue", "sum")
    )
    .reset_index()
)

hour_summary["margin_per_order"] = (
    hour_summary["contribution"] / hour_summary["orders"]
)

col1, col2 = st.columns(2)

with col1:
    fig_hours = px.bar(
        hour_summary,
        x="hour_band",
        y="contribution",
        color="hour_band",
        title="Total Contribution: Day vs Night",
        labels={
            "hour_band": "Hour Band",
            "contribution": "Contribution (₹)"
        },
        text_auto=".2s"
    )
    st.plotly_chart(fig_hours, use_container_width=True)

with col2:
    fig_margin = px.bar(
        hour_summary,
        x="hour_band",
        y="margin_per_order",
        color="hour_band",
        title="Contribution Margin per Order",
        labels={
            "hour_band": "Hour Band",
            "margin_per_order": "Margin per Order (₹)"
        },
        text_auto=".2f"
    )
    st.plotly_chart(fig_margin, use_container_width=True)


# ------------------------------------------------------------
# WEEKLY TREND
# ------------------------------------------------------------

st.subheader("Weekly Order and Contribution Trends")

weekly = (
    filtered.groupby("week_ist")
    .agg(
        orders=("order_id", "count"),
        contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

fig_weekly = px.line(
    weekly,
    x="week_ist",
    y="orders",
    markers=True,
    title="Weekly Order Trend",
    labels={
        "week_ist": "Week",
        "orders": "Orders"
    }
)

st.plotly_chart(fig_weekly, use_container_width=True)

fig_weekly_margin = px.bar(
    weekly,
    x="week_ist",
    y="contribution",
    title="Weekly Contribution Margin",
    labels={
        "week_ist": "Week",
        "contribution": "Contribution (₹)"
    }
)

st.plotly_chart(fig_weekly_margin, use_container_width=True)


# ------------------------------------------------------------
# EXPERIMENT COMPARISON
# ------------------------------------------------------------

st.subheader("Free Delivery Experiment")

experiment_summary = (
    filtered.groupby("experiment_group")
    .agg(
        orders=("order_id", "count"),
        customers=("customer_id", "nunique"),
        gmv=("gmv", "sum"),
        contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

experiment_summary["contribution_per_order"] = (
    experiment_summary["contribution"]
    / experiment_summary["orders"]
)

fig_experiment = px.bar(
    experiment_summary,
    x="experiment_group",
    y="contribution_per_order",
    color="experiment_group",
    title="Contribution per Order: Control vs Free Delivery",
    labels={
        "experiment_group": "Experiment Group",
        "contribution_per_order": "Contribution per Order (₹)"
    },
    text_auto=".2f"
)

st.plotly_chart(fig_experiment, use_container_width=True)


# ------------------------------------------------------------
# DETAILED DATA TABLE
# ------------------------------------------------------------

st.subheader("Order-Level Drill-down")

display_columns = [
    "order_id",
    "customer_id",
    "city_normalized",
    "created_at_ist",
    "hour_band",
    "experiment_group",
    "gmv",
    "net_revenue",
    "rider_cost",
    "packaging_cost",
    "night_store_cost_allocated",
    "contribution_margin"
]

st.dataframe(
    filtered[display_columns].sort_values(
        "created_at_ist", ascending=False
    ),
    use_container_width=True,
    hide_index=True
)

csv_data = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Filtered Data (CSV)",
    data=csv_data,
    file_name="zippto_filtered_analysis.csv",
    mime="text/csv"
)


# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------

st.divider()

st.caption(
    "Zippto Night Owl Analytics | Built with Python, Pandas, "
    "Streamlit and Plotly"
)

st.caption(
    "Contribution margin includes refunds, rider cost, packaging "
    "cost and allocated night store cost."
)
