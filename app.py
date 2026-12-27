
# ---------------- COLOURS ----------------
DARK_GREEN = "#245C4A"
SAGE = "#DDEBE3"
PEACH = "#F4C4AE"
PINK = "#D98B83"
WHITE = "#FFFFFF"
DARK = "#202A25"

st.markdown("""
<style>
.stApp {
    background-color: #183D32;
    color: #FFFFFF;
}

/* Main title */
h1 {
    background-color: #527D70;
    color: #FFFFFF !important;
    padding: 16px;
    border-radius: 7px;
}

/* Section headings */
h2, h3, p, label {
    color: #FFFFFF !important;
}

/* KPI cards */
[data-testid="stMetric"] {
    background-color: #F4C4AE;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #E6A991;
}

[data-testid="stMetricLabel"] {
    color: #333333 !important;
}

[data-testid="stMetricValue"] {
    color: #183D32 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #D98B83;
}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p {
    color: #202A25 !important;
}

/* Chart panels */
div[data-testid="stPlotlyChart"] {
    background-color: #DDEBE3;
    border-radius: 9px;
    padding: 5px;
}

/* Dividers */
hr {
    border-color: #8DB6A2;
}
</style>
""", unsafe_allow_html=True)
