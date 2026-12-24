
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

# Dashboard title
st.title("🌙 Zippto Night Owl")
st.subheader("Night Delivery Performance & Business Analytics")


# Load processed dataset
@st.cache_data
def load_data():
    data_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "processed"
        / "dashboard_data.csv"
    )
    return pd.read_csv(data_path)


df = load_data()

# Convert timestamps to Indian Standard Time
df["created_at_ist"] = (
    pd.to_datetime(df["created_at_ist"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
)

# Create week number from launch date
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

df["week_number"] = (
    (df["created_at_ist"] - launch_date).dt.days // 7
) + 1

st.success("Dashboard data loaded successfully!")


# Sidebar filters
st.sidebar.header("Dashboard Filters")

city_options = ["All"] + sorted(df["city_clean"].unique().tolist())

selected_city = st.sidebar.selectbox(
    "Select City",
    city_options
)

selected_period = st.sidebar.selectbox(
    "Select Time Period",
    ["All", "Night", "Day"]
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
    "Select Hour Band",
    list(hour_bands.keys())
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

if selected_hour_band != "All":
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
        filtered_df["week_number"] == selected_week
    ]


# Calculate key business metrics
total_orders = len(filtered_df)
total_gmv = filtered_df["gmv"].sum()
average_order_value = filtered_df["gmv"].mean()
average_margin = filtered_df["cm_before_store_cost"].mean()

on_time_percentage = (
    filtered_df["is_on_time"].mean() * 100
    if total_orders > 0 else 0
)

customer_order_counts = filtered_df.groupby("customer_id").size()

repeat_customers = (
    customer_order_counts.ge(2).mean() * 100
    if len(customer_order_counts) > 0 else 0
)


# Calculate night margin after fixed store costs
night_df = filtered_df[
    filtered_df["time_period"] == "Night"
].copy()

if selected_period == "Day" or selected_hour_band in [
    "Early Morning (04–07)",
    "Morning (08–11)",
    "Afternoon (12–15)",
    "Evening (16–19)",
    "Late Evening (20–23)"
]:
    night_margin_after_fixed = None

else:
    # Fixed store cost per night
    cost_per_store_night = 2300

    # Number of night-enabled stores
    stores_per_city = 4

    if selected_city == "All":
        night_store_count = 16
    else:
        night_store_count = stores_per_city

    # Determine the number of calendar nights in selected period
    if selected_week == "All":
        start_date = pd.Timestamp("2026-09-28").date()
        end_date = df["created_at_ist"].max().date()
        number_of_nights = (end_date - start_date).days + 1
    else:
        week_start = (
            pd.Timestamp("2026-09-28")
            + pd.Timedelta(days=(int(selected_week) - 1) * 7)
        )
        week_end = week_start + pd.Timedelta(days=6)

        actual_end = df["created_at_ist"].max().date()

        number_of_nights = (
            min(week_end.date(), actual_end) - week_start.date()
        ).days + 1

    total_fixed_store_cost = (
        night_store_count
        * number_of_nights
        * cost_per_store_night
    )

    if len(night_df) > 0:
        night_margin_after_fixed = (
            night_df["cm_before_store_cost"].sum()
            - total_fixed_store_cost
        ) / len(night_df)
    else:
        night_margin_after_fixed = None


# Display KPIs
st.header("📊 Key Business Metrics")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Orders", f"{total_orders:,}")
    st.metric("Total GMV", f"₹{total_gmv:,.0f}")

with col2:
    st.metric(
        "Average Order Value",
        f"₹{average_order_value:,.2f}" if total_orders else "N/A"
    )
    st.metric(
        "Average Margin / Order (Before Fixed Cost)",
        f"₹{average_margin:,.2f}" if total_orders else "N/A"
    )

with col3:
    st.metric("On-Time Delivery", f"{on_time_percentage:.2f}%")
    st.metric("Repeat Customers", f"{repeat_customers:.2f}%")

# Separate night profitability KPI
st.subheader("🌙 Night Profitability After Fixed Store Costs")

if night_margin_after_fixed is not None:
    st.metric(
        "Night Margin / Order (After Fixed Cost)",
        f"₹{night_margin_after_fixed:,.2f}"
    )
else:
    st.info("Night margin after fixed cost is not applicable to the selected filters.")


# Hourly order analysis
st.header("⏰ Orders by Hour")

hourly_data = (
    filtered_df.groupby("order_hour")
    .size()
    .reset_index(name="total_orders")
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

st.plotly_chart(fig, use_container_width=True)


# City-wise order analysis
st.header("🏙️ Orders by City")

city_data = (
    filtered_df.groupby("city_clean")
    .size()
    .reset_index(name="total_orders")
    .sort_values("total_orders", ascending=False)
)

city_fig = px.bar(
    city_data,
    x="city_clean",
    y="total_orders",
    title="Order Distribution by City",
    labels={
        "city_clean": "City",
        "total_orders": "Number of Orders"
    },
    text="total_orders"
)

city_fig.update_layout(template="plotly_white")

st.plotly_chart(city_fig, use_container_width=True)


# Night vs Day performance comparison
st.header("🌙 Night vs Day Performance")

period_data = (
    filtered_df.groupby("time_period")
    .agg(
        total_orders=("order_id", "count"),
        average_gmv=("gmv", "mean"),
        average_margin=("cm_before_store_cost", "mean"),
        on_time_percentage=("is_on_time", "mean")
    )
    .reset_index()
)

period_data["on_time_percentage"] *= 100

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

st.plotly_chart(period_fig, use_container_width=True)

st.subheader("Night vs Day Metrics")
st.dataframe(period_data, use_container_width=True)


# Weekly order trend
st.header("📈 Weekly Order Trend")

weekly_data = (
    filtered_df.groupby(["week_number", "time_period"])
    .size()
    .reset_index(name="total_orders")
)

weekly_fig = px.line(
    weekly_data,
    x="week_number",
    y="total_orders",
    color="time_period",
    markers=True,
    title="Weekly Night vs Day Orders",
    labels={
        "week_number": "Week Since Launch",
        "total_orders": "Number of Orders",
        "time_period": "Time Period"
    }
)

weekly_fig.update_layout(template="plotly_white")

st.plotly_chart(weekly_fig, use_container_width=True)

# City-wise night contribution margin
st.header("🏙️ City-wise Night Profitability")

# Filter night orders
city_night_df = df[df["time_period"] == "Night"].copy()

# Calculate contribution margin before fixed costs
city_profitability = (
    city_night_df.groupby("city_clean")
    .agg(
        night_orders=("order_id", "count"),
        margin_before_fixed=("cm_before_store_cost", "sum")
    )
    .reset_index()
)

# Each city has 4 night-enabled stores
# Each store costs ₹2,300 per night
# Analysis period: 56 nights
city_profitability["fixed_store_cost"] = 4 * 56 * 2300

# Calculate total margin after fixed costs
city_profitability["margin_after_fixed"] = (
    city_profitability["margin_before_fixed"]
    - city_profitability["fixed_store_cost"]
)

# Calculate margin per night order
city_profitability["margin_per_order"] = (
    city_profitability["margin_after_fixed"]
    / city_profitability["night_orders"]
)

# Sort from worst to best
city_profitability = city_profitability.sort_values(
    "margin_per_order"
)

# Create chart
city_profit_fig = px.bar(
    city_profitability,
    x="city_clean",
    y="margin_per_order",
    color="margin_per_order",
    title="Night Contribution Margin per Order After Fixed Store Costs",
    labels={
        "city_clean": "City",
        "margin_per_order": "Margin per Night Order (₹)"
    },
    text_auto=".2f"
)

city_profit_fig.update_layout(
    template="plotly_white",
    showlegend=False
)

st.plotly_chart(city_profit_fig, use_container_width=True)

# Display detailed city profitability
st.subheader("City-wise Night Profitability Details")

st.dataframe(
    city_profitability,
    use_container_width=True
)

# Experiment Performance Analysis

# Experiment Performance Analysis
st.header("🧪 Free Delivery Experiment Performance")

# Keep only night orders
night_experiment_df = df[
    df["time_period"] == "Night"
].copy()

# Group-wise night order and margin calculations
experiment_data = (
    night_experiment_df.groupby("experiment_group")
    .agg(
        total_night_orders=("order_id", "count"),
        average_margin=("cm_before_store_cost", "mean")
    )
    .reset_index()
)

# Actual assigned customer counts from experiment assignment
assigned_counts = {
    "control": 20902,
    "free_delivery": 21098
}

experiment_data["assigned_customers"] = (
    experiment_data["experiment_group"].map(assigned_counts)
)

# Calculate night orders per assigned customer
experiment_data["night_orders_per_user"] = (
    experiment_data["total_night_orders"]
    / experiment_data["assigned_customers"]
)

# Calculate percentage lift
control_rate = experiment_data.loc[
    experiment_data["experiment_group"] == "control",
    "night_orders_per_user"
].iloc[0]

free_delivery_rate = experiment_data.loc[
    experiment_data["experiment_group"] == "free_delivery",
    "night_orders_per_user"
].iloc[0]

lift = (
    (free_delivery_rate - control_rate)
    / control_rate
) * 100

# Display lift
st.metric(
    "Night Order Frequency Lift from Free Delivery",
    f"{lift:.2f}%"
)

# Chart
experiment_fig = px.bar(
    experiment_data,
    x="experiment_group",
    y="night_orders_per_user",
    color="experiment_group",
    title="Night Orders per Assigned Customer",
    labels={
        "experiment_group": "Experiment Group",
        "night_orders_per_user": "Night Orders per Customer"
    },
    text_auto=".4f"
)

experiment_fig.update_layout(
    template="plotly_white",
    showlegend=False
)

st.plotly_chart(experiment_fig, use_container_width=True)

# Display metrics
st.subheader("Experiment Group Metrics")

st.dataframe(
    experiment_data,
    use_container_width=True
)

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

# Key findings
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

# City performance
st.subheader("🏙️ City Performance")

st.markdown("""
| City | Night Margin / Order |
|---|---:|
| Bengaluru | ₹-1.77 |
| Mumbai | ₹-9.41 |
| Gurugram | ₹-50.65 |
| Hyderabad | ₹-52.14 |
""")

# Experiment findings
st.subheader("🧪 Free Delivery Experiment")

st.markdown("""
- Free delivery increased night orders per assigned customer by **14.85%**.
- Control group margin per order: **₹61.99**.
- Free delivery group margin per order: **₹37.26**.
- The free delivery group generated more night orders but lower margin per order.
- The weekly lift declined to approximately zero by Week 8.
""")

# Business risks
st.subheader("⚠️ Key Business Risks")

st.markdown("""
1. Fixed night store costs make overall night delivery unprofitable.
2. Hyderabad and Gurugram have the weakest night contribution margins.
3. Free delivery reduces delivery-fee revenue.
4. The experiment's positive order-frequency effect weakened over time.
""")

# Final recommendation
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
    "Note: Financial figures are based on the cleaned dataset and "
    "the project's specified cost assumptions. Experiment margins "
    "are before fixed night store costs."
)
