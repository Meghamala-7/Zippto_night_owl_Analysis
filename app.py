
import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)

DATA = os.path.join(os.path.dirname(__file__), "Cleaned_Datasets")

# ---------------- COLOURS ----------------
DARK_GREEN = "#245C4A"
SAGE = "#A9CDBB"
PEACH = "#F4C4AE"
PINK = "#D98B83"
WHITE = "#FFFFFF"
DARK = "#202A25"

st.markdown("""
<style>
.stApp { background-color: #A9CDBB; color: #202A25; }
h1 { background-color: #527D70; color: white !important;
     padding: 15px; border-radius: 5px; font-size: 25px !important; }
h2, h3 { color: #245C4A; }
[data-testid="stMetric"] {
    background-color: #F4C4AE;
    padding: 14px;
    border-radius: 10px;
    text-align: center;
}
[data-testid="stMetricLabel"] { color: #333333; }
[data-testid="stMetricValue"] { color: #202A25; }
section[data-testid="stSidebar"] { background-color: #D98B83; }
div[data-testid="stPlotlyChart"] {
    background-color: #A9CDBB;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    orders = pd.read_csv(os.path.join(DATA, "cleaned_orders.csv"))
    stores = pd.read_csv(os.path.join(DATA, "cleaned_stores.csv"))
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
    st.error(f"Unable to load the datasets: {e}")
    st.stop()

# ---------------- PREPARE DATA ----------------
orders["created_at"] = pd.to_datetime(
    orders["created_at"], errors="coerce"
)

orders["hour"] = orders["created_at"].dt.hour
orders["date"] = orders["created_at"].dt.date

orders["gmv"] = pd.to_numeric(orders["gmv"], errors="coerce").fillna(0)
orders["discount"] = pd.to_numeric(
    orders["discount"], errors="coerce"
).fillna(0)

stores["night_enabled"] = (
    stores["night_enabled"].astype(str).str.lower() == "true"
)

orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

orders["night_enabled"] = orders["night_enabled"].fillna(False)

orders["Period"] = orders["hour"].apply(
    lambda x: "Night" if pd.notna(x) and x < 4 else "Day"
)

rider_cost["hour"] = pd.to_numeric(rider_cost["hour"], errors="coerce")
rider_cost["rider_cost_per_order"] = pd.to_numeric(
    rider_cost["rider_cost_per_order"], errors="coerce"
).fillna(0)

orders = orders.merge(
    rider_cost[["hour", "rider_cost_per_order"]],
    on="hour",
    how="left"
)

orders["rider_cost_per_order"] = (
    orders["rider_cost_per_order"].fillna(0)
)

# ---------------- FILTERS ----------------
st.title("Zippto Night Owl — Night Operations & Business Performance Dashboard")

left, main = st.columns([1.05, 4.0])

with left:
    st.subheader("Filters")

    night_filter = st.radio(
        "Night Enabled",
        ["All", "True", "False"],
        index=0
    )

    cities = ["All"] + sorted(orders["city"].dropna().unique().tolist())
    city_filter = st.radio("City", cities, index=0)

filtered = orders.copy()

if night_filter != "All":
    filtered = filtered[
        filtered["night_enabled"] == (night_filter == "True")
    ]

if city_filter != "All":
    filtered = filtered[filtered["city"] == city_filter]

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

# ---------------- KPI CALCULATIONS ----------------
total_orders = filtered["order_id"].nunique()
total_revenue = filtered["gmv"].sum()
total_discounts = filtered["discount"].sum()

night_orders = filtered.loc[
    filtered["Period"] == "Night", "order_id"
].nunique()

total_customers = filtered["customer_id"].nunique()
night_enabled_stores = stores["night_enabled"].sum()

# ---------------- DASHBOARD ----------------
with main:
    st.subheader("Overall Business Performance")

    k1, k2, k3, k4, k5, k6 = st.columns(6)

    k1.metric("Night Enabled", f"{night_enabled_stores:,}")
    k2.metric("Number of Orders", f"{total_orders:,}")
    k3.metric("Total Revenue", f"₹{total_revenue / 1e6:.2f}M")
    k4.metric("Total Discounts", f"₹{total_discounts / 1e6:.2f}M")
    k5.metric("Night Orders", f"{night_orders:,}")
    k6.metric("Number of Customers", f"{total_customers:,}")

    st.divider()

    # ---------------- DELIVERY PERFORMANCE ----------------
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
            color_discrete_sequence=[DARK_GREEN]
        )
        fig1.update_layout(
            plot_bgcolor=SAGE,
            paper_bgcolor=SAGE,
            font_color=DARK,
            showlegend=False
        )
        st.plotly_chart(fig1, use_container_width=True)

    # ---------------- PROFIT BY CITY ----------------
    with chart2:
        delivered = filtered[
            filtered["status"].astype(str).str.lower() == "delivered"
        ].copy()

        delivered["rider_expense"] = (
            delivered["rider_cost_per_order"]
        )

        city_profit = delivered.groupby("city", as_index=False).agg(
            GMV=("gmv", "sum"),
            Discounts=("discount", "sum"),
            Rider_Cost=("rider_expense", "sum")
        )

        # Fixed night store cost:
        # ₹2,300 per night-enabled store per operating day
        operating_days = filtered["date"].nunique()

        fixed_costs = (
            stores[stores["night_enabled"]]
            .groupby("city")["store_id"]
            .nunique()
            .mul(2300 * operating_days)
        )

        city_profit["Fixed_Cost"] = (
            city_profit["city"].map(fixed_costs).fillna(0)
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
            color_discrete_sequence=[DARK_GREEN]
        )
        fig2.update_layout(
            plot_bgcolor=SAGE,
            paper_bgcolor=SAGE,
            font_color=DARK,
            showlegend=False
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ---------------- LOWER CHARTS ----------------
    st.divider()
    st.subheader("GMV & Order Analysis")

    chart3, chart4, chart5 = st.columns(3)

    with chart3:
        avg_gmv = filtered.groupby("Period", as_index=False).agg(
            Average_GMV=("gmv", "mean")
        )

        fig3 = px.bar(
            avg_gmv,
            x="Average_GMV",
            y="Period",
            orientation="h",
            title="Average GMV by Order Period",
            color_discrete_sequence=[DARK_GREEN]
        )
        fig3.update_layout(
            plot_bgcolor=SAGE,
            paper_bgcolor=SAGE,
            font_color=DARK,
            showlegend=False
        )
        st.plotly_chart(fig3, use_container_width=True)

    with chart4:
        city_gmv = filtered.groupby("city", as_index=False).agg(
            GMV=("gmv", "sum")
        )

        fig4 = px.bar(
            city_gmv,
            x="city",
            y="GMV",
            title="GMV by City",
            color_discrete_sequence=[DARK_GREEN]
        )
        fig4.update_layout(
            plot_bgcolor=SAGE,
            paper_bgcolor=SAGE,
            font_color=DARK,
            showlegend=False
        )
        st.plotly_chart(fig4, use_container_width=True)

    with chart5:
        status_summary = filtered.groupby("status", as_index=False).agg(
            Orders=("order_id", "nunique")
        )

        fig5 = px.pie(
            status_summary,
            names="status",
            values="Orders",
            title="Orders by Delivery Status",
            color_discrete_sequence=[
                DARK_GREEN, PEACH, "#7185B5"
            ],
            hole=0.25
        )
        fig5.update_layout(
            plot_bgcolor=SAGE,
            paper_bgcolor=SAGE,
            font_color=DARK
        )
        st.plotly_chart(fig5, use_container_width=True)

st.caption(
    "Zippto Night Owl | Night Operations & Business Performance Analysis"
)
