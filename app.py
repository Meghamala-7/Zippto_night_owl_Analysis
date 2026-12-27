import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

# Theme
st.markdown("""
<style>
.stApp { background-color: #101814; color: white; }
[data-testid="stMetric"] {
    background-color: #1B2A22;
    border: 1px solid #306C57;
    padding: 20px;
    border-radius: 12px;
}
h1, h2, h3 { color: #8FD3A8; }
</style>
""", unsafe_allow_html=True)

DATA = "Cleaned_Datasets"

@st.cache_data
def load_data(file):
    path = os.path.join(DATA, file)
    return pd.read_csv(path)

orders = load_data("cleaned_orders.csv")

st.title("🌙 Zippto Night Owl Analytics")
st.caption("Night Delivery Operations | Business Performance Dashboard")

if "hour" in orders.columns:
    orders["Period"] = orders["hour"].apply(
        lambda x: "Night" if x < 4 else "Day"
    )
elif "created_at" in orders.columns:
    orders["created_at"] = pd.to_datetime(
        orders["created_at"], errors="coerce"
    )
    orders["Hour"] = orders["created_at"].dt.hour
    orders["Period"] = orders["Hour"].apply(
        lambda x: "Night" if x < 4 else "Day"
    )
else:
    st.error("Could not find hour or created_at column in orders dataset.")
    st.stop()

st.subheader("Overall Order Performance")

c1, c2, c3 = st.columns(3)

c1.metric("Total Orders", f"{len(orders):,}")
c2.metric("Night Orders", f"{(orders['Period'] == 'Night').sum():,}")
c3.metric("Night Order Share",
          f"{(orders['Period'] == 'Night').mean() * 100:.2f}%")

st.divider()

st.subheader("Day vs Night Analysis")

period_summary = orders.groupby("Period").size().reset_index(name="Orders")

fig = px.bar(
    period_summary,
    x="Period",
    y="Orders",
    color="Period",
    color_discrete_map={
        "Night": "#306C57",
        "Day": "#8FD3A8"
    },
    title="Order Volume: Day vs Night"
)

fig.update_layout(
    plot_bgcolor="#101814",
    paper_bgcolor="#101814",
    font_color="white"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Explore Orders")

period = st.selectbox("Select Period", ["All", "Night", "Day"])

if period != "All":
    filtered = orders[orders["Period"] == period]
else:
    filtered = orders

st.write(f"Records displayed: {len(filtered):,}")
st.dataframe(filtered.head(1000), use_container_width=True)

st.caption("Zippto Night Owl Analytics | Data Analyst Portfolio Project")
