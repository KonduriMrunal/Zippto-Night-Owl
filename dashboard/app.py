
import requests
from io import BytesIO
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl")
st.subheader("Night Delivery Performance & Business Analytics")


# Load aggregated dashboard dataset from the private GitHub data repository
@st.cache_data(ttl=3600)
# Load aggregated dashboard dataset from the private GitHub data repository
@st.cache_data(ttl=3600)
def load_data():
    token = st.secrets.get("GITHUB_TOKEN")

    if not token:
        st.error("GitHub access token is missing. Add GITHUB_TOKEN to Streamlit Cloud Secrets.")
        st.stop()

    url = (
        "https://api.github.com/repos/"
        "KonduriMrunal/Zippto-Night-Owl-Data/contents/"
        "dashboard_summary.csv"
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.raw+json",
    }

    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        return pd.read_csv(BytesIO(response.content))

    except requests.RequestException as error:
        st.error(f"Could not load the private dashboard dataset: {error}")
        st.stop()

    except pd.errors.ParserError as error:
        st.error(f"The dashboard CSV could not be parsed: {error}")
        st.stop()


df = load_data()

# Ensure numeric columns have correct types
numeric_columns = [
    "order_hour",
    "week_number",
    "total_orders",
    "total_gmv",
    "total_margin",
    "average_gmv",
    "average_margin",
    "on_time_orders"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df["order_hour"] = df["order_hour"].astype(int)
df["week_number"] = df["week_number"].astype(int)

st.success("Aggregated dashboard data loaded successfully!")


# Sidebar filters
st.sidebar.header("Dashboard Filters")

city_options = ["All"] + sorted(df["city_clean"].unique().tolist())

selected_city = st.sidebar.selectbox(
    "Select City", city_options
)

selected_period = st.sidebar.selectbox(
    "Select Time Period", ["All", "Night", "Day"]
)

hour_bands = {
    "All": (0, 23),
    "Night (00–03)": (0, 3),
    "Early Morning (04–07)": (4, 7),
    "Morning (08–11)": (8, 11),
    "Afternoon (12–15)": (12, 15),
    "Evening (16–19)": (16, 19),
    "Late Evening (20–23)": (20, 23)
}

selected_hour_band = st.sidebar.selectbox(
    "Select Hour Band", list(hour_bands.keys())
)

selected_group = st.sidebar.selectbox(
    "Select Experiment Group",
    ["All", "free_delivery", "control"]
)

selected_week = st.sidebar.selectbox(
    "Select Week",
    ["All"] + sorted(df["week_number"].unique().tolist())
)


# Apply filters
filtered_df = df.copy()

if selected_city != "All":
    filtered_df = filtered_df[
        filtered_df["city_clean"] == selected_city
    ]

if selected_period != "All":
    filtered_df = filtered_df[
        filtered_df["time_period"] == selected_period
    ]

start_hour, end_hour = hour_bands[selected_hour_band]

filtered_df = filtered_df[
    filtered_df["order_hour"].between(start_hour, end_hour)
]

if selected_group != "All":
    filtered_df = filtered_df[
        filtered_df["experiment_group"] == selected_group
    ]

if selected_week != "All":
    filtered_df = filtered_df[
        filtered_df["week_number"] == int(selected_week)
    ]


# Calculate weighted business metrics
total_orders = filtered_df["total_orders"].sum()
total_gmv = filtered_df["total_gmv"].sum()
total_margin = filtered_df["total_margin"].sum()
on_time_orders = filtered_df["on_time_orders"].sum()

average_order_value = (
    total_gmv / total_orders if total_orders else 0
)

average_margin = (
    total_margin / total_orders if total_orders else 0
)

on_time_percentage = (
    on_time_orders / total_orders * 100
    if total_orders else 0
)


# Night profitability after fixed store costs
night_df = filtered_df[
    filtered_df["time_period"] == "Night"
]

night_orders = night_df["total_orders"].sum()
night_margin = night_df["total_margin"].sum()

night_margin_after_fixed = None

if (
    selected_period != "Day"
    and selected_hour_band in ["All", "Night (00–03)"]
    and night_orders > 0
):
    store_count = 16 if selected_city == "All" else 4
    nights = 56 if selected_week == "All" else 7

    fixed_cost = store_count * nights * 2300

    night_margin_after_fixed = (
        night_margin - fixed_cost
    ) / night_orders


# Display KPIs
st.header("📊 Key Business Metrics")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Orders", f"{total_orders:,.0f}")
    st.metric("Total GMV", f"₹{total_gmv:,.0f}")

with col2:
    st.metric(
        "Average Order Value",
        f"₹{average_order_value:,.2f}"
        if total_orders else "N/A"
    )

    st.metric(
        "Average Margin / Order (Before Fixed Cost)",
        f"₹{average_margin:,.2f}"
        if total_orders else "N/A"
    )

with col3:
    st.metric(
        "On-Time Delivery",
        f"{on_time_percentage:.2f}%"
    )

    st.metric(
        "Repeat Customers",
        "Not available",
        help="Customer-level identifiers are excluded from this aggregated public dataset."
    )


# Night profitability KPI
st.subheader("🌙 Night Profitability After Fixed Store Costs")

if night_margin_after_fixed is not None:
    st.metric(
        "Night Margin / Order (After Fixed Cost)",
        f"₹{night_margin_after_fixed:,.2f}"
    )
else:
    st.info(
        "Night profitability is unavailable for these filters."
    )


# Orders by hour
st.header("⏰ Orders by Hour")

hourly_data = (
    filtered_df.groupby("order_hour")["total_orders"]
    .sum()
    .reset_index()
)

fig = px.bar(
    hourly_data,
    x="order_hour",
    y="total_orders",
    title="Order Distribution by Hour",
    labels={
        "order_hour": "Hour of Day",
        "total_orders": "Number of Orders"
    }
)

fig.update_layout(
    xaxis=dict(dtick=1),
    template="plotly_white"
)

st.plotly_chart(fig, width="stretch")


# City-wise orders
st.header("🏙️ Orders by City")

city_data = (
    filtered_df.groupby("city_clean")["total_orders"]
    .sum()
    .reset_index()
    .sort_values("total_orders", ascending=False)
)

city_fig = px.bar(
    city_data,
    x="city_clean",
    y="total_orders",
    title="Order Distribution by City",
    text_auto=True
)

city_fig.update_layout(template="plotly_white")

st.plotly_chart(city_fig, width="stretch")


# Night vs Day performance
st.header("🌙 Night vs Day Performance")

period_data = (
    filtered_df.groupby("time_period")
    .agg(
        total_orders=("total_orders", "sum"),
        total_gmv=("total_gmv", "sum"),
        total_margin=("total_margin", "sum"),
        on_time_orders=("on_time_orders", "sum")
    )
    .reset_index()
)

period_data["average_gmv"] = (
    period_data["total_gmv"] / period_data["total_orders"]
)

period_data["average_margin"] = (
    period_data["total_margin"] / period_data["total_orders"]
)

period_data["on_time_percentage"] = (
    period_data["on_time_orders"]
    / period_data["total_orders"] * 100
)

period_fig = px.bar(
    period_data,
    x="time_period",
    y="average_margin",
    color="time_period",
    title="Average Contribution Margin Before Fixed Store Costs",
    labels={
        "time_period": "Time Period",
        "average_margin": "Average Margin per Order (₹)"
    },
    text_auto=".2f"
)

period_fig.update_layout(
    template="plotly_white",
    showlegend=False
)

st.plotly_chart(period_fig, width="stretch")

st.subheader("Night vs Day Metrics")
st.dataframe(period_data, width="stretch")


# Weekly order trend
st.header("📈 Weekly Order Trend")

weekly_data = (
    filtered_df.groupby(["week_number", "time_period"])
    ["total_orders"].sum()
    .reset_index()
)

weekly_fig = px.line(
    weekly_data,
    x="week_number",
    y="total_orders",
    color="time_period",
    markers=True,
    title="Weekly Night vs Day Orders"
)

weekly_fig.update_layout(template="plotly_white")

st.plotly_chart(weekly_fig, width="stretch")


# City-wise night profitability
st.header("🏙️ City-wise Night Profitability")

city_night_df = df[
    df["time_period"] == "Night"
]

city_profitability = (
    city_night_df.groupby("city_clean")
    .agg(
        night_orders=("total_orders", "sum"),
        margin_before_fixed=("total_margin", "sum")
    )
    .reset_index()
)

city_profitability["fixed_store_cost"] = (
    4 * 56 * 2300
)

city_profitability["margin_after_fixed"] = (
    city_profitability["margin_before_fixed"]
    - city_profitability["fixed_store_cost"]
)

city_profitability["margin_per_order"] = (
    city_profitability["margin_after_fixed"]
    / city_profitability["night_orders"]
)

city_profitability = city_profitability.sort_values(
    "margin_per_order"
)

city_profit_fig = px.bar(
    city_profitability,
    x="city_clean",
    y="margin_per_order",
    color="margin_per_order",
    title="Night Contribution Margin per Order After Fixed Store Costs",
    text_auto=".2f"
)

city_profit_fig.update_layout(
    template="plotly_white",
    showlegend=False
)

st.plotly_chart(city_profit_fig, width="stretch")

st.subheader("City-wise Night Profitability Details")

st.dataframe(
    city_profitability,
    width="stretch"
)


# Free delivery experiment
st.header("🧪 Free Delivery Experiment Performance")

night_experiment_df = df[
    df["time_period"] == "Night"
]

experiment_data = (
    night_experiment_df.groupby("experiment_group")
    .agg(
        total_night_orders=("total_orders", "sum"),
        total_margin=("total_margin", "sum")
    )
    .reset_index()
)

experiment_data["average_margin"] = (
    experiment_data["total_margin"]
    / experiment_data["total_night_orders"]
)

assigned_counts = {
    "control": 20902,
    "free_delivery": 21098
}

experiment_data["assigned_customers"] = (
    experiment_data["experiment_group"].map(assigned_counts)
)

experiment_data["night_orders_per_user"] = (
    experiment_data["total_night_orders"]
    / experiment_data["assigned_customers"]
)

control_rows = experiment_data[
    experiment_data["experiment_group"] == "control"
]

free_delivery_rows = experiment_data[
    experiment_data["experiment_group"] == "free_delivery"
]

if not control_rows.empty and not free_delivery_rows.empty:
    control_rate = control_rows["night_orders_per_user"].iloc[0]
    free_delivery_rate = free_delivery_rows["night_orders_per_user"].iloc[0]

    lift = (
        (free_delivery_rate - control_rate)
        / control_rate
    ) * 100 if control_rate else 0

    st.metric(
        "Night Order Frequency Lift from Free Delivery",
        f"{lift:.2f}%"
    )
else:
    st.warning("Experiment group data is unavailable for this analysis.")

experiment_fig = px.bar(
    experiment_data,
    x="experiment_group",
    y="night_orders_per_user",
    color="experiment_group",
    title="Night Orders per Assigned Customer",
    text_auto=".4f"
)

experiment_fig.update_layout(
    template="plotly_white",
    showlegend=False
)

st.plotly_chart(experiment_fig, width="stretch")

st.subheader("Experiment Group Metrics")
st.dataframe(experiment_data, width="stretch")


# CFO Executive Summary
st.header("📋 CFO Executive Summary")

st.markdown(
    "### Business Decision: Improve Night Delivery Economics Before Expanding"
)

st.info(
    "Night delivery has strong customer demand and repeat usage, "
    "but currently generates negative contribution margin after "
    "fixed store costs."
)

st.subheader("🔍 Key Business Findings")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Night Orders",
        "29,343",
        "16.89% of launch-period orders"
    )

with col2:
    st.metric(
        "Night Repeat Customers",
        "85.72%"
    )

with col3:
    st.metric(
        "Night Margin / Order",
        "₹-21.52",
        "After fixed store costs",
        delta_color="inverse"
    )

st.subheader("🏙️ City Performance")

st.markdown("""
| City | Night Margin / Order |
|---|---:|
| Bengaluru | ₹-1.77 |
| Mumbai | ₹-9.41 |
| Gurugram | ₹-50.65 |
| Hyderabad | ₹-52.14 |
""")

st.subheader("🧪 Free Delivery Experiment")

st.markdown("""
- Free delivery increased night orders per assigned customer by **14.85%**.
- Control group margin per order: **₹61.99**.
- Free delivery group margin per order: **₹37.26**.
- The free delivery group generated more night orders but lower margin per order.
- The weekly lift declined to approximately zero by Week 8.
""")

st.subheader("⚠️ Key Business Risks")

st.markdown("""
1. Fixed night store costs make overall night delivery unprofitable.
2. Hyderabad and Gurugram have the weakest night contribution margins.
3. Free delivery reduces delivery-fee revenue.
4. The experiment's positive order-frequency effect weakened over time.
""")

st.subheader("💡 CFO Recommendation")

st.success("""
**Recommended decision: Continue selectively, but do not expand night delivery yet.**

- Prioritize Bengaluru as the first city for a controlled profitability improvement pilot.
- Review operating costs and demand in Hyderabad and Gurugram.
- Avoid blanket free-delivery promotions.
- Monitor contribution margin, repeat usage, and order frequency over time.
- Expand only when night delivery demonstrates sustainable positive contribution margin after fixed costs.
""")

st.caption(
    "Financial figures are based on the cleaned dataset and "
    "the project's specified cost assumptions. "
    "Customer-level metrics are not recalculated in this public dashboard."
)
