
import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Retail Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# =====================================
# LOAD DATA
# =====================================

@st.cache_data
def load_data():
    df = pd.read_csv("retail_sales_raw.csv")

    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce"
    )

    for col in ["sales", "quantity", "unit_price", "discount"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(
        subset=["order_date", "sales", "quantity"]
    ).copy()

    df = df[
        (df["sales"] >= 0) &
        (df["quantity"] > 0)
    ].copy()

    return df


df = load_data()

# =====================================
# TITLE
# =====================================

st.title("📊 Retail & E-commerce Analytics")
st.markdown("### Sales Performance Dashboard")
st.caption("Interactive business intelligence and sales analysis")

st.divider()

# =====================================
# SIDEBAR FILTERS
# =====================================

st.sidebar.header("Dashboard Filters")

selected_region = st.sidebar.selectbox(
    "Select Region",
    ["All"] + sorted(df["region"].dropna().unique().tolist())
)

selected_category = st.sidebar.selectbox(
    "Select Category",
    ["All"] + sorted(df["category"].dropna().unique().tolist())
)

selected_channel = st.sidebar.selectbox(
    "Select Sales Channel",
    ["All"] + sorted(df["sales_channel"].dropna().unique().tolist())
)

# =====================================
# FILTER DATA
# =====================================

filtered = df.copy()

if selected_region != "All":
    filtered = filtered[filtered["region"] == selected_region]

if selected_category != "All":
    filtered = filtered[filtered["category"] == selected_category]

if selected_channel != "All":
    filtered = filtered[filtered["sales_channel"] == selected_channel]

if filtered.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# =====================================
# KPI CALCULATIONS
# =====================================

total_sales = filtered["sales"].sum()
total_orders = filtered["order_id"].nunique()
total_customers = filtered["customer_id"].nunique()
total_units = filtered["quantity"].sum()

avg_order_value = (
    total_sales / total_orders if total_orders else 0
)

avg_discount = filtered["discount"].mean() * 100

# =====================================
# KPI CARDS
# =====================================

st.subheader("Business Performance")

c1, c2, c3 = st.columns(3)

c1.metric("Total Sales", f"₹{total_sales:,.2f}")
c2.metric("Total Orders", f"{total_orders:,}")
c3.metric("Total Customers", f"{total_customers:,}")

c4, c5, c6 = st.columns(3)

c4.metric("Units Sold", f"{total_units:,.0f}")
c5.metric("Average Order Value", f"₹{avg_order_value:,.2f}")
c6.metric("Average Discount", f"{avg_discount:.2f}%")

st.divider()

# =====================================
# MONTHLY SALES TREND
# =====================================

st.subheader("Monthly Sales Trend")

monthly_df = filtered.copy()

monthly_df["Month"] = (
    monthly_df["order_date"].dt.to_period("M").astype(str)
)

monthly = monthly_df.groupby(
    "Month", as_index=False
)["sales"].sum()

fig_monthly = px.line(
    monthly,
    x="Month",
    y="sales",
    markers=True,
    title="Monthly Revenue"
)

st.plotly_chart(fig_monthly, use_container_width=True)

# =====================================
# TOP 10 PRODUCTS
# =====================================

st.subheader("Top 10 Products")

top_products = (
    filtered.groupby("product_name", as_index=False)
    ["sales"].sum()
    .nlargest(10, "sales")
    .sort_values("sales")
)

fig_products = px.bar(
    top_products,
    x="sales",
    y="product_name",
    orientation="h",
    title="Top 10 Products by Sales"
)

st.plotly_chart(fig_products, use_container_width=True)

# =====================================
# CATEGORY AND REGION ANALYSIS
# =====================================

col1, col2 = st.columns(2)

with col1:
    category_data = filtered.groupby(
        "category", as_index=False
    )["sales"].sum()

    fig_category = px.pie(
        category_data,
        names="category",
        values="sales",
        hole=0.4,
        title="Sales by Category"
    )

    st.plotly_chart(fig_category, use_container_width=True)

with col2:
    region_data = filtered.groupby(
        "region", as_index=False
    )["sales"].sum()

    fig_region = px.bar(
        region_data,
        x="region",
        y="sales",
        color="region",
        title="Sales by Region"
    )

    st.plotly_chart(fig_region, use_container_width=True)

# =====================================
# SALES CHANNEL ANALYSIS
# =====================================

st.subheader("Sales Channel Analysis")

channel_data = filtered.groupby(
    "sales_channel", as_index=False
)["sales"].sum()

fig_channel = px.bar(
    channel_data,
    x="sales_channel",
    y="sales",
    color="sales_channel",
    title="Revenue by Sales Channel"
)

st.plotly_chart(fig_channel, use_container_width=True)

# =====================================
# DATA TABLE
# =====================================

st.subheader("Sales Data")

st.dataframe(
    filtered,
    use_container_width=True
)

st.caption("Retail & E-commerce Analytics Project")
