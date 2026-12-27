
import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)

# ==================================================
# COLOURS
# ==================================================

DARK_GREEN = "#183D32"
GREEN = "#245C4A"
SAGE = "#DDEBE3"
PEACH = "#F4C4AE"
PINK = "#D98B83"
DARK_TEXT = "#202A25"
WHITE = "#FFFFFF"

# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>
.stApp {
    background-color: #183D32;
    color: #FFFFFF;
}

h1 {
    background-color: #527D70;
    color: #FFFFFF !important;
    padding: 16px;
    border-radius: 7px;
    font-size: 25px !important;
}

h2, h3 {
    color: #FFFFFF !important;
}

/* KPI cards */
[data-testid="stMetric"] {
    background-color: #F4C4AE !important;
    padding: 18px 15px !important;
    border-radius: 10px;
    border: 1px solid #E6A991;
    min-height: 115px;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] * {
    color: #183D32 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    color: #183D32 !important;
    font-size: 25px !important;
    font-weight: 700 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #D98B83;
}

section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p {
    color: #202A25 !important;
}

/* Chart containers */
div[data-testid="stPlotlyChart"] {
    background-color: #DDEBE3;
    border-radius: 9px;
    padding: 5px;
}

hr {
    border-color: #8DB6A2;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# DATA PATH
# ==================================================

DATA = os.path.join(
    os.path.dirname(__file__),
    "Cleaned_Datasets"
)

# ==================================================
# LOAD DATA
# ==================================================

@st.cache_data
def load_data():

    orders = pd.read_csv(
        os.path.join(DATA, "cleaned_orders.csv")
    )

    stores = pd.read_csv(
        os.path.join(DATA, "cleaned_stores.csv")
    )

    rider_cost = pd.read_csv(
        os.path.join(DATA, "cleaned_cost_rider_by_hour.csv")
    )

    orders.columns = orders.columns.str.strip().str.lower()
    stores.columns = stores.columns.str.strip().str.lower()
    rider_cost.columns = rider_cost.columns.str.strip().str.lower()

    return orders, stores, rider_cost


try:
    orders, stores, rider_cost = load_data()

except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()

# ==================================================
# DATA PREPARATION
# ==================================================

orders["created_at"] = pd.to_datetime(
    orders["created_at"],
    errors="coerce"
)

orders["gmv"] = pd.to_numeric(
    orders["gmv"], errors="coerce"
).fillna(0)

orders["discount"] = pd.to_numeric(
    orders["discount"], errors="coerce"
).fillna(0)

orders["hour"] = orders["created_at"].dt.hour
orders["date"] = orders["created_at"].dt.date

orders["Period"] = orders["hour"].apply(
    lambda x: "Night" if pd.notna(x) and x < 4 else "Day"
)

stores["night_enabled"] = (
    stores["night_enabled"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("true")
)

rider_cost["hour"] = pd.to_numeric(
    rider_cost["hour"], errors="coerce"
)

rider_cost["rider_cost_per_order"] = pd.to_numeric(
    rider_cost["rider_cost_per_order"],
    errors="coerce"
).fillna(0)

# Store information
orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

orders["night_enabled"] = (
    orders["night_enabled"].fillna(False)
)

# Rider cost information
orders = orders.merge(
    rider_cost[["hour", "rider_cost_per_order"]],
    on="hour",
    how="left"
)

orders["rider_cost_per_order"] = (
    orders["rider_cost_per_order"].fillna(0)
)

# ==================================================
# DASHBOARD TITLE
# ==================================================

st.title(
    "Zippto Night Owl — Night Operations & Business Performance Dashboard"
)

# ==================================================
# SIDEBAR FILTERS
# ==================================================

st.sidebar.header("Dashboard Filters")

night_filter = st.sidebar.radio(
    "Night Enabled",
    ["All", "True", "False"],
    index=0
)

city_options = sorted(
    orders["city"].dropna().unique().tolist()
)

city_filter = st.sidebar.radio(
    "City",
    ["All"] + city_options,
    index=0
)

# ==================================================
# APPLY FILTERS
# ==================================================

filtered = orders.copy()

if night_filter != "All":
    filtered = filtered[
        filtered["night_enabled"] == (night_filter == "True")
    ]

if city_filter != "All":
    filtered = filtered[
        filtered["city"] == city_filter
    ]

if filtered.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# ==================================================
# KPI CALCULATIONS
# ==================================================

total_orders = filtered["order_id"].nunique()

total_revenue = filtered["gmv"].sum()

total_discounts = filtered["discount"].sum()

night_orders = filtered.loc[
    filtered["Period"] == "Night",
    "order_id"
].nunique()

total_customers = filtered["customer_id"].nunique()

if city_filter == "All":
    night_enabled_count = stores[
        stores["night_enabled"]
    ]["store_id"].nunique()
else:
    night_enabled_count = stores[
        (stores["night_enabled"]) &
        (stores["city"] == city_filter)
    ]["store_id"].nunique()

# ==================================================
# KPI CARDS
# ==================================================

st.subheader("Overall Business Performance")

k1, k2, k3 = st.columns(3)

k1.metric("Night Enabled Stores", f"{night_enabled_count:,}")
k2.metric("Number of Orders", f"{total_orders:,}")
k3.metric("Total Revenue", f"₹{total_revenue / 1_000_000:.2f}M")

k4, k5, k6 = st.columns(3)

k4.metric("Total Discounts", f"₹{total_discounts / 1_000_000:.2f}M")
k5.metric("Night Orders", f"{night_orders:,}")
k6.metric("Number of Customers", f"{total_customers:,}")

st.divider()

# ==================================================
# COMMON CHART STYLING
# ==================================================

def style_chart(fig):

    fig.update_layout(
        plot_bgcolor=SAGE,
        paper_bgcolor=SAGE,
        font=dict(color=DARK_TEXT, size=11),
        title_font=dict(color=DARK_TEXT, size=15),
        margin=dict(l=30, r=20, t=50, b=35),
        legend=dict(font=dict(color=DARK_TEXT))
    )

    fig.update_xaxes(
        tickfont=dict(color=DARK_TEXT),
        title_font=dict(color=DARK_TEXT),
        gridcolor="#C1D8CB"
    )

    fig.update_yaxes(
        tickfont=dict(color=DARK_TEXT),
        title_font=dict(color=DARK_TEXT),
        gridcolor="#C1D8CB"
    )

    return fig

# ==================================================
# DELIVERY PERFORMANCE
# ==================================================

st.subheader("Delivery Performance & Profit by City")

chart1, chart2 = st.columns(2)

with chart1:

    delivery_summary = (
        filtered["delivery_performance"]
        .fillna("Unknown")
        .value_counts()
        .rename_axis("Performance")
        .reset_index(name="Orders")
    )

    fig1 = px.bar(
        delivery_summary,
        x="Performance",
        y="Orders",
        title="Delivery Performance for Orders",
        color_discrete_sequence=[GREEN],
        text="Orders"
    )

    fig1.update_traces(
        texttemplate="%{y:,}",
        textposition="outside"
    )

    fig1.update_layout(
        showlegend=False,
        yaxis_title="Number of Orders",
        xaxis_title="Delivery Performance"
    )

    st.plotly_chart(
        style_chart(fig1),
        use_container_width=True
    )

# ==================================================
# PROFIT BY CITY
# ==================================================

with chart2:

    delivered = filtered[
        (filtered["status"].astype(str).str.lower() == "delivered") &
        (filtered["Period"] == "Night")
    ].copy()

    city_profit = delivered.groupby(
        "city",
        as_index=False
    ).agg(
        GMV=("gmv", "sum"),
        Discounts=("discount", "sum"),
        Rider_Cost=("rider_cost_per_order", "sum")
    )

    operating_days = filtered["date"].nunique()

    fixed_costs = (
        stores[stores["night_enabled"]]
        .groupby("city")["store_id"]
        .nunique()
        * 2300
        * operating_days
    )

    city_profit["Fixed_Cost"] = (
        city_profit["city"]
        .map(fixed_costs)
        .fillna(0)
    )

    city_profit["Profit"] = (
        city_profit["GMV"]
        - city_profit["Discounts"]
        - city_profit["Rider_Cost"]
        - city_profit["Fixed_Cost"]
    )

    fig2 = px.bar(
        city_profit.sort_values("Profit"),
        x="Profit",
        y="city",
        orientation="h",
        title="Profit by City",
        color_discrete_sequence=[GREEN],
        text="Profit"
    )

    fig2.update_traces(
        texttemplate="₹%{x:,.0f}",
        textposition="outside",
        cliponaxis=False
    )

    fig2.update_layout(
        showlegend=False,
        xaxis_title="Profit (₹)",
        yaxis_title="City"
    )

    st.plotly_chart(
        style_chart(fig2),
        use_container_width=True
    )

# ==================================================
# LOWER CHARTS
# ==================================================

st.divider()

st.subheader("GMV & Order Analysis")

chart3, chart4, chart5 = st.columns(3)

# ==================================================
# AVERAGE GMV BY PERIOD
# ==================================================

with chart3:

    avg_gmv = filtered.groupby(
        "Period",
        as_index=False
    ).agg(
        Average_GMV=("gmv", "mean")
    )

    fig3 = px.bar(
        avg_gmv,
        x="Average_GMV",
        y="Period",
        orientation="h",
        title="Average GMV by Order Period",
        color_discrete_sequence=[GREEN],
        text="Average_GMV"
    )

    fig3.update_traces(
        texttemplate="₹%{x:,.0f}",
        textposition="outside",
        cliponaxis=False
    )

    fig3.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig3),
        use_container_width=True
    )

# ==================================================
# GMV BY CITY
# ==================================================

with chart4:

    city_gmv = filtered.groupby(
        "city",
        as_index=False
    ).agg(
        GMV=("gmv", "sum")
    )

    fig4 = px.bar(
        city_gmv,
        x="city",
        y="GMV",
        title="GMV by City",
        color_discrete_sequence=[GREEN],
        text="GMV"
    )

    fig4.update_traces(
        texttemplate="₹%{y:,.0f}",
        textposition="outside"
    )

    fig4.update_layout(
        showlegend=False,
        xaxis_title="City",
        yaxis_title="GMV (₹)"
    )

    st.plotly_chart(
        style_chart(fig4),
        use_container_width=True
    )

# ==================================================
# ORDERS BY DELIVERY STATUS
# ==================================================

with chart5:

    status_summary = filtered.groupby(
        "status",
        as_index=False
    ).agg(
        Orders=("order_id", "nunique")
    )

    fig5 = px.pie(
        status_summary,
        names="status",
        values="Orders",
        title="Orders by Delivery Status",
        hole=0.2,
        color_discrete_sequence=[
            GREEN,
            PEACH,
            PINK,
            "#7185B5"
        ]
    )

    fig5.update_traces(
        textposition="inside",
        textinfo="label+percent",
        marker=dict(line=dict(color=SAGE, width=2))
    )

    fig5.update_layout(
        plot_bgcolor=SAGE,
        paper_bgcolor=SAGE,
        font=dict(color=DARK_TEXT),
        legend=dict(font=dict(color=DARK_TEXT))
    )

    st.plotly_chart(
        fig5,
        use_container_width=True
    )

# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown(
    "<p style='text-align:center;color:white;'>"
    "Zippto Night Owl | Night Operations & Business Performance Analysis"
    "</p>",
    unsafe_allow_html=True
)
