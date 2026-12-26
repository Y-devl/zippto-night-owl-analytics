
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# ZIPPTO NIGHT OWL ANALYTICS
# PUBLIC DASHBOARD
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "public"

PURPLE = "#21113D"
PURPLE_LIGHT = "#54278F"
PURPLE_MID = "#8B5CF6"
YELLOW = "#FFD84D"
LAVENDER = "#B794F4"


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# PROFESSIONAL THEME
# ============================================================

st.html("""
<style>
    .stApp {
        background-color: #F7F5FA;
        color: #24143A;
    }

    [data-testid="stHeader"] {
        background: rgba(247,245,250,0.95);
    }

    [data-testid="stSidebar"] {
        background-color: #21113D;
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    [data-testid="stSidebar"] input {
        color: #21113D;
    }

    h1, h2, h3 {
        color: #291747;
        font-weight: 750;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #E9E2F1;
        padding: 18px;
        border-radius: 14px;
        box-shadow: 0 3px 12px rgba(35,17,61,0.06);
    }

    [data-testid="stMetricValue"] {
        color: #54278F;
        font-weight: 750;
    }

    [data-testid="stMetricLabel"] {
        color: #6B5A7D;
    }

    .hero {
        background: linear-gradient(120deg,#21113D,#54278F);
        padding: 30px;
        border-radius: 18px;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: #FFD84D;
        font-size: 34px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #E9DDF7;
        font-size: 15px;
        margin-bottom: 4px;
    }

    .hero-tag {
        color: #FFD84D;
        font-weight: 700;
        letter-spacing: 2px;
        font-size: 12px;
    }

    .zippto-footer {
        background: #21113D;
        color: white;
        padding: 28px 15px;
        border-radius: 16px;
        text-align: center;
        margin-top: 35px;
    }

    .zippto-footer h2 {
        color: #FFD84D;
        margin-bottom: 8px;
    }

    .zippto-footer p {
        color: #E5D9F2;
        font-size: 13px;
        margin: 6px;
    }

    .zippto-footer .brand {
        color: #FFD84D;
        font-weight: 700;
    }

    .section-note {
        color: #766687;
        font-size: 13px;
    }

    .stButton button,
    .stDownloadButton button {
        background-color: #FFD84D;
        color: #21113D;
        border-radius: 10px;
        font-weight: 700;
        border: none;
    }

    hr {
        border-color: #E6DDED;
    }
</style>
""")

px.defaults.template = "plotly_white"


# ============================================================
# LOAD PUBLIC DATA
# ============================================================

@st.cache_data
def load_public_data():

    detail = pd.read_csv(
        DATA_DIR / "public_detail.csv"
    )

    city_hour = pd.read_csv(
        DATA_DIR / "public_city_hour.csv"
    )

    weekly = pd.read_csv(
        DATA_DIR / "public_weekly.csv"
    )

    experiment = pd.read_csv(
        DATA_DIR / "public_experiment.csv"
    )

    summary = pd.read_csv(
        DATA_DIR / "public_summary.csv"
    )

    detail["week_ist"] = detail["week_ist"].astype(str)

    return detail, city_hour, weekly, experiment, summary


try:

    df, city_hour, weekly, experiment, summary = (
        load_public_data()
    )

except FileNotFoundError as error:

    st.error(
        f"Public dataset not found: {error.filename}"
    )

    st.info(
        "Run: python .\\src\\19_prepare_public_dashboard_data.py"
    )

    st.stop()


# ============================================================
# HEADER
# ============================================================

st.html("""
<div class="hero">
    <div class="hero-tag">
        BUSINESS INTELLIGENCE • UNIT ECONOMICS
    </div>

    <h1>🌙 ZIPPTO NIGHT OWL ANALYTICS</h1>

    <p>Are late-night orders making or losing money?</p>

    <p>
        Customer Behaviour | Profitability | Experiment Analytics
    </p>
</div>
""")


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.markdown("## 🌙 ZIPPTO")
st.sidebar.caption("NIGHT OWL ANALYTICS")
st.sidebar.divider()

st.sidebar.subheader("Dashboard Filters")

cities = sorted(df["city_normalized"].unique())

selected_cities = st.sidebar.multiselect(
    "Select City",
    cities,
    default=cities
)

hours = sorted(df["hour_band"].unique())

selected_hours = st.sidebar.multiselect(
    "Select Hour Band",
    hours,
    default=hours
)

weeks = sorted(df["week_ist"].unique())

selected_weeks = st.sidebar.multiselect(
    "Select Week",
    weeks,
    default=weeks
)

groups = sorted(df["experiment_group"].unique())

selected_groups = st.sidebar.multiselect(
    "Experiment Group",
    groups,
    default=groups
)

st.sidebar.divider()

st.sidebar.caption("Data period: 28 Sep – 22 Nov 2026")
st.sidebar.caption("Currency: Indian Rupee (₹)")
st.sidebar.caption("Source: Aggregated analysis dataset")


# ============================================================
# FILTER DATA
# ============================================================

filtered = df[
    df["city_normalized"].isin(selected_cities)
    & df["hour_band"].isin(selected_hours)
    & df["week_ist"].isin(selected_weeks)
    & df["experiment_group"].isin(selected_groups)
].copy()

if filtered.empty:

    st.warning("No data available for selected filters.")
    st.stop()


# ============================================================
# KPI CALCULATIONS
# ============================================================

total_orders = filtered["orders"].sum()

total_gmv = filtered["gmv"].sum()

total_revenue = filtered["net_revenue"].sum()

total_contribution = filtered["contribution"].sum()

aov = (
    total_gmv / total_orders
    if total_orders else 0
)

margin_per_order = (
    total_contribution / total_orders
    if total_orders else 0
)


# ============================================================
# BUSINESS KPIs
# ============================================================

st.subheader("📊 Business Performance")

st.caption(
    "Metrics reflect the selected city, hour, week and experiment filters."
)

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Total Orders",
    f"{total_orders:,.0f}"
)

k2.metric(
    "Gross Merchandise Value",
    f"₹{total_gmv / 100000:.2f} L"
)

k3.metric(
    "Average Order Value",
    f"₹{aov:.2f}"
)

k4.metric(
    "Contribution Margin",
    f"₹{total_contribution / 100000:.2f} L"
)

k5, k6 = st.columns(2)

k5.metric(
    "Net Revenue",
    f"₹{total_revenue / 100000:.2f} L"
)

k6.metric(
    "Contribution / Order",
    f"₹{margin_per_order:.2f}"
)

st.divider()


# ============================================================
# EXECUTIVE SUMMARY
# ============================================================

st.subheader("💼 Executive Summary")

night_data = filtered[
    filtered["hour_band"] == "Night"
]

day_data = filtered[
    filtered["hour_band"] == "Day"
]

night_orders = night_data["orders"].sum()
day_orders = day_data["orders"].sum()

night_contribution = night_data["contribution"].sum()
day_contribution = day_data["contribution"].sum()

night_per_order = (
    night_contribution / night_orders
    if night_orders else 0
)

day_per_order = (
    day_contribution / day_orders
    if day_orders else 0
)

s1, s2, s3 = st.columns(3)

s1.metric(
    "Night Contribution / Order",
    f"₹{night_per_order:.2f}"
)

s2.metric(
    "Day Contribution / Order",
    f"₹{day_per_order:.2f}"
)

s3.metric(
    "Night Orders",
    f"{night_orders:,.0f}"
)

if night_orders and night_per_order < 0:

    st.error(
        "CFO ALERT: Night operations are contribution-negative "
        "after allocated store costs."
    )

elif night_orders:

    st.success(
        "Night operations are contribution-positive."
    )

st.caption(
    "The contribution figures include allocated operating costs."
)

st.divider()


# ============================================================
# CITY PERFORMANCE
# ============================================================

st.subheader("🏙️ City-wise Business Performance")

city_summary = (
    filtered.groupby("city_normalized", as_index=False)
    .agg(
        orders=("orders", "sum"),
        gmv=("gmv", "sum"),
        contribution=("contribution", "sum")
    )
)

city_summary["margin_per_order"] = (
    city_summary["contribution"]
    / city_summary["orders"]
)

fig_city = px.bar(
    city_summary,
    x="city_normalized",
    y="contribution",
    color="city_normalized",
    color_discrete_sequence=[
        PURPLE_LIGHT,
        YELLOW,
        PURPLE_MID,
        LAVENDER
    ],
    title="Contribution Margin by City",
    labels={
        "city_normalized": "City",
        "contribution": "Contribution Margin (₹)"
    },
    text_auto=".2s"
)

fig_city.update_layout(
    showlegend=False,
    plot_bgcolor="white",
    paper_bgcolor="white"
)

st.plotly_chart(fig_city, width="stretch")


# ============================================================
# DAY VS NIGHT ECONOMICS
# ============================================================

st.subheader("🌙 Day vs Night Economics")

hour_summary = (
    filtered.groupby("hour_band", as_index=False)
    .agg(
        orders=("orders", "sum"),
        contribution=("contribution", "sum"),
        net_revenue=("net_revenue", "sum")
    )
)

hour_summary["margin_per_order"] = (
    hour_summary["contribution"]
    / hour_summary["orders"]
)

col1, col2 = st.columns(2)

with col1:

    fig_hour = px.bar(
        hour_summary,
        x="hour_band",
        y="contribution",
        color="hour_band",
        color_discrete_map={
            "Day": PURPLE_LIGHT,
            "Night": YELLOW
        },
        title="Total Contribution: Day vs Night",
        labels={
            "hour_band": "Hour Band",
            "contribution": "Contribution (₹)"
        },
        text_auto=".2s"
    )

    fig_hour.update_layout(
        showlegend=False,
        plot_bgcolor="white"
    )

    st.plotly_chart(fig_hour, width="stretch")


with col2:

    fig_margin = px.bar(
        hour_summary,
        x="hour_band",
        y="margin_per_order",
        color="hour_band",
        color_discrete_map={
            "Day": PURPLE_LIGHT,
            "Night": YELLOW
        },
        title="Contribution per Order",
        labels={
            "hour_band": "Hour Band",
            "margin_per_order": "Margin per Order (₹)"
        },
        text_auto=".2f"
    )

    fig_margin.update_layout(
        showlegend=False,
        plot_bgcolor="white"
    )

    st.plotly_chart(fig_margin, width="stretch")


# ============================================================
# WEEKLY TRENDS
# ============================================================

st.subheader("📈 Weekly Performance Trends")

weekly_filtered = weekly[
    weekly["week_ist"].isin(selected_weeks)
    & weekly["hour_band"].isin(selected_hours)
].copy()

fig_weekly = px.line(
    weekly_filtered,
    x="week_ist",
    y="orders",
    color="hour_band",
    markers=True,
    color_discrete_map={
        "Day": PURPLE_LIGHT,
        "Night": "#E4B900"
    },
    title="Weekly Order Trend",
    labels={
        "week_ist": "Week",
        "orders": "Orders",
        "hour_band": "Hour Band"
    }
)

fig_weekly.update_layout(
    plot_bgcolor="white"
)

st.plotly_chart(fig_weekly, width="stretch")


fig_weekly_margin = px.bar(
    weekly_filtered,
    x="week_ist",
    y="contribution",
    color="hour_band",
    barmode="group",
    color_discrete_map={
        "Day": PURPLE_LIGHT,
        "Night": YELLOW
    },
    title="Weekly Contribution Margin",
    labels={
        "week_ist": "Week",
        "contribution": "Contribution (₹)",
        "hour_band": "Hour Band"
    }
)

fig_weekly_margin.update_layout(
    plot_bgcolor="white"
)

st.plotly_chart(fig_weekly_margin, width="stretch")


# ============================================================
# EXPERIMENT ANALYSIS
# ============================================================

st.subheader("🧪 Free Delivery Experiment")

st.caption(
    "Overall experiment results use the complete assigned cohort, "
    "including users with zero orders."
)

exp = experiment.copy()

exp["experiment_group"] = (
    exp["experiment_group"].astype(str)
)

if set(["control", "free_delivery"]).issubset(
    set(exp["experiment_group"])
):

    control = exp[
        exp["experiment_group"] == "control"
    ].iloc[0]

    treatment = exp[
        exp["experiment_group"] == "free_delivery"
    ].iloc[0]

    difference = (
        treatment["contribution_per_assigned_user"]
        - control["contribution_per_assigned_user"]
    )

    percentage_difference = (
        difference
        / control["contribution_per_assigned_user"]
        * 100
        if control["contribution_per_assigned_user"] else 0
    )

    e1, e2, e3 = st.columns(3)

    e1.metric(
        "Control / Assigned User",
        f"₹{control['contribution_per_assigned_user']:.2f}"
    )

    e2.metric(
        "Free Delivery / Assigned User",
        f"₹{treatment['contribution_per_assigned_user']:.2f}"
    )

    e3.metric(
        "Treatment Difference",
        f"₹{difference:.2f}",
        delta=f"{percentage_difference:.2f}%",
        delta_color="inverse"
    )

    st.info(
        "Recommendation: Avoid unconditional free-delivery rollout. "
        "Test targeted offers and monitor incremental contribution "
        "per assigned user."
    )

else:

    st.warning("Experiment groups are incomplete.")

# Filtered order-level aggregate comparison

experiment_filtered = (
    filtered.groupby("experiment_group", as_index=False)
    .agg(
        orders=("orders", "sum"),
        contribution=("contribution", "sum")
    )
)

experiment_filtered["contribution_per_order"] = (
    experiment_filtered["contribution"]
    / experiment_filtered["orders"]
)

fig_experiment = px.bar(
    experiment_filtered,
    x="experiment_group",
    y="contribution_per_order",
    color="experiment_group",
    color_discrete_map={
        "control": PURPLE_LIGHT,
        "free_delivery": YELLOW
    },
    title="Contribution per Order: Filtered Experiment Groups",
    labels={
        "experiment_group": "Experiment Group",
        "contribution_per_order": "Contribution per Order (₹)"
    },
    text_auto=".2f"
)

fig_experiment.update_layout(
    showlegend=False,
    plot_bgcolor="white"
)

st.plotly_chart(fig_experiment, width="stretch")


# ============================================================
# CITY PROFITABILITY TABLE
# ============================================================

st.subheader("📋 City Profitability Summary")

city_table = city_summary.copy()

city_table.columns = [
    "City",
    "Orders",
    "GMV (₹)",
    "Contribution (₹)",
    "Contribution / Order (₹)"
]

st.dataframe(
    city_table.round(2),
    width="stretch",
    hide_index=True
)


# ============================================================
# OVERALL BUSINESS SUMMARY
# ============================================================

st.subheader("📌 Overall Business Snapshot")

overall = summary.iloc[0]

a1, a2, a3, a4 = st.columns(4)

a1.metric(
    "Total Customers",
    f"{overall['total_customers']:,.0f}"
)

a2.metric(
    "Repeat Customer Rate",
    f"{overall['repeat_customer_rate']:.2f}%"
)

a3.metric(
    "On-Time Delivery",
    f"{overall['on_time_delivery_rate']:.2f}%"
)

a4.metric(
    "Overall Margin / Order",
    f"₹{overall['contribution_per_order']:.2f}"
)

st.caption(
    "Overall snapshot represents the complete analysis cohort "
    "and is independent of sidebar filters."
)


# ============================================================
# DATA TRANSPARENCY
# ============================================================

with st.expander("About this dashboard and methodology"):

    st.markdown("""
    **Business question:** Are late-night orders making or losing money?

    **Night definition:** Orders placed during 00:00–03:59 IST.

    **Day definition:** Orders outside the night window.

    **Contribution margin includes:**
    - Net revenue
    - Rider costs
    - Packaging costs
    - Allocated night store costs

    **Experiment:** Control vs Free Delivery.

    Experiment contribution per assigned user includes users
    who placed zero orders.

    All charts and tables use aggregated datasets. Individual
    customer and order records are not displayed.
    """)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.html("""
<div class="zippto-footer">

    <h2>🌙 ZIPPTO NIGHT OWL ANALYTICS</h2>

    <p>Turning Data Into Smarter Business Decisions</p>

    <p>
        Business Intelligence · Unit Economics · Experiment Analytics
    </p>

    <p>
        Built with Python · Pandas · Streamlit · Plotly
    </p>

    <p>
        Created by <span class="brand">Yogyata (Y-devl)</span>
    </p>

    <p>
        © 2026 Yogyata (Y-devl). All rights reserved.
    </p>

    <p>
        Independent portfolio project. Not affiliated with Zepto.
    </p>

</div>
""")
