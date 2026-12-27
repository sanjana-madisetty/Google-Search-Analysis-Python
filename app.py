
import streamlit as st
import pandas as pd
import plotly.express as px
import os
from pathlib import Path

project_folder = Path(__file__).parent

# Page configuration
st.set_page_config(
    page_title="Google Search Analytics",
    page_icon="🔍",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
.stApp {
    background-color: #10131c;
    color: white;
}
[data-testid="stMetric"] {
    background: #1c2230;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #30394b;
}
h1, h2, h3 {
    color: #60a5fa;
}
</style>
""", unsafe_allow_html=True)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("Google_Search_Analysis.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df

try:
    df = load_data()
except Exception:
    st.error("Dataset not found. Place Google_Search_Analysis.csv beside app.py.")
    st.stop()

keyword = "Cloud Computing"

# Sidebar
st.sidebar.title("🔍 Search Analytics")
st.sidebar.write("Google Trends Dashboard")

min_date = df["date"].min().date()
max_date = df["date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:
    start_date, end_date = date_range
    filtered = df[
        (df["date"].dt.date >= start_date) &
        (df["date"].dt.date <= end_date)
    ]
else:
    filtered = df.copy()

if filtered.empty:
    st.warning("No data available for this date range.")
    st.stop()

# Dashboard title
st.title("🔍 Google Search Trends Analytics")
st.caption("Search interest analysis | India | Last 12 months")

st.divider()

# KPI cards

# Key Insights Section
st.divider()
st.subheader("💡 Key Insights")

peak_row = filtered.loc[filtered[keyword].idxmax()]
lowest_row = filtered.loc[filtered[keyword].idxmin()]

mid = len(filtered) // 2

if mid > 0 and len(filtered) - mid > 0:
    first_avg = filtered.iloc[:mid][keyword].mean()
    second_avg = filtered.iloc[mid:][keyword].mean()

    if second_avg > first_avg:
        trend = "increased"
    elif second_avg < first_avg:
        trend = "decreased"
    else:
        trend = "remained stable"
else:
    trend = "not enough data to compare"

col1, col2 = st.columns(2)

with col1:
    st.info(
        f"📈 Highest search interest was **{int(peak_row[keyword])}** "
        f"on **{peak_row['date'].strftime('%d %b %Y')}**."
    )

    st.info(
        f"📉 Lowest search interest was **{int(lowest_row[keyword])}** "
        f"on **{lowest_row['date'].strftime('%d %b %Y')}**."
    )

with col2:
    st.info(
        f"📊 Average search interest during the selected period "
        f"was **{filtered[keyword].mean():.2f}**."
    )

    st.info(
        f"🔍 Search interest generally **{trend}** "
        f"in the second half compared with the first half "
        f"of the selected period."
    )

st.caption(
    "Note: Google Trends values represent relative search interest "
    "on a scale of 0–100, not actual search volumes."
)


c1, c2, c3, c4 = st.columns(4)

c1.metric("Average Interest", round(filtered[keyword].mean(), 2))
c2.metric("Maximum Interest", int(filtered[keyword].max()))
c3.metric("Minimum Interest", int(filtered[keyword].min()))
c4.metric("Total Records", len(filtered))

st.divider()

# Search interest line chart
st.subheader("📈 Search Interest Over Time")

fig1 = px.line(
    filtered,
    x="date",
    y=keyword,
    markers=True,
    title="Weekly Search Interest",
    template="plotly_dark"
)

fig1.update_layout(
    xaxis_title="Date",
    yaxis_title="Search Interest (0-100)"
)

st.plotly_chart(fig1, use_container_width=True)

# Monthly analysis
st.subheader("📊 Monthly Search Analysis")

monthly = filtered.copy()
monthly["Month-Year"] = monthly["date"].dt.strftime("%b %Y")

monthly_data = (
    monthly.groupby("Month-Year", sort=False)[keyword]
    .mean()
    .reset_index()
)

fig2 = px.bar(
    monthly_data,
    x="Month-Year",
    y=keyword,
    title="Average Monthly Search Interest",
    template="plotly_dark",
    text_auto=".1f"
)

st.plotly_chart(fig2, use_container_width=True)

# Top 10 search periods

st.subheader("🏆 Top 10 Search Periods")

top10 = filtered.nlargest(10, keyword).copy()

# Format dates for better alignment
top10["Date"] = top10["date"].dt.strftime("%d %b %Y")

# Sort values in ascending order
top10 = top10.sort_values(keyword, ascending=True)

fig3 = px.bar(
    top10,
    x=keyword,
    y="Date",
    orientation="h",
    text=keyword,
    title="Top 10 Weeks by Search Interest",
    template="plotly_dark"
)

fig3.update_traces(
    textposition="outside",
    cliponaxis=False
)

fig3.update_layout(
    height=500,
    xaxis_title="Search Interest (0–100)",
    yaxis_title="Date",
    yaxis=dict(
        categoryorder="array",
        categoryarray=top10["Date"].tolist()
    ),
    xaxis=dict(range=[0, 115]),
    margin=dict(l=100, r=60, t=70, b=50),
    showlegend=False
)

st.plotly_chart(fig3, use_container_width=True)


# Interactive Regional Search Analysis
st.divider()
st.subheader("🌍 Regional Search Analysis")

regional_file = project_folder / "regional_search_data.csv"

if regional_file.exists():

    regional_df = pd.read_csv(regional_file)

    regional_df = regional_df.sort_values(
        by="Cloud Computing",
        ascending=True
    )

    fig_region = px.bar(
        regional_df,
        x="Cloud Computing",
        y="geoName",
        orientation="h",
        text="Cloud Computing",
        title="Top 10 Regions for Cloud Computing",
        template="plotly_dark"
    )

    fig_region.update_traces(
        marker_color="#818CF8",
        textposition="outside",
        cliponaxis=False
    )

    fig_region.update_layout(
        height=500,
        bargap=0.35,
        xaxis_title="Search Interest (0–100)",
        yaxis_title="",
        xaxis=dict(range=[0, 115]),
        margin=dict(l=30, r=60, t=70, b=50)
    )

    st.plotly_chart(
        fig_region,
        use_container_width=True
    )

else:
    st.warning(
        "Please add regional_search_data.csv "
        "to your dashboard folder."
    )



# Data table
st.subheader("📋 Search Data")

st.dataframe(filtered, use_container_width=True)

# Download filtered dataset
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered CSV",
    data=csv,
    file_name="Google_Search_Analysis.csv",
    mime="text/csv"
)

st.divider()

st.caption("Developed using Python | Pandas | Plotly | Streamlit")
