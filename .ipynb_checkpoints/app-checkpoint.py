
from pathlib import Path
import warnings

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

warnings.filterwarnings("ignore")

# ==========================================================
# CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="RetailScope 3D",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "output" / "retail_sales_cleaned.csv"

# ==========================================================
# THEME: BLACK + HOT PINK + YELLOW + WHITE
# ==========================================================

BLACK = "#080808"
PANEL = "#151515"
PANEL2 = "#202020"
PINK = "#FF1493"
DARK_PINK = "#C90068"
YELLOW = "#FFD700"
WHITE = "#FFFFFF"
GREY = "#A1A1AA"
GREEN = "#35D39A"
PURPLE = "#B58AFF"

PLOT_COLORS = [PINK, YELLOW, WHITE, GREEN, PURPLE, "#FF75B8"]

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #080808;
    color: #FFFFFF;
}

[data-testid="stHeader"] {
    background: rgba(8,8,8,0.95);
}

[data-testid="stSidebar"] {
    background: #111111;
    border-right: 1px solid #333333;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

[data-testid="stSidebar"] label {
    color: #E5E5E5 !important;
}

.main-title {
    font-size: 38px;
    font-weight: 900;
    color: #FFFFFF;
    letter-spacing: -1.5px;
    margin-bottom: 2px;
}

.subtitle {
    font-size: 13px;
    color: #A1A1AA;
    margin-bottom: 25px;
}

.section-heading {
    background: linear-gradient(100deg, #C90068, #FF1493);
    color: #FFFFFF;
    padding: 13px 20px;
    border-radius: 9px;
    font-size: 19px;
    font-weight: 800;
    margin-top: 24px;
    margin-bottom: 17px;
    box-shadow: 0 4px 18px rgba(255,20,147,0.12);
}

.kpi-card {
    background: linear-gradient(145deg, #202020, #111111);
    border: 1px solid #373737;
    border-radius: 13px;
    padding: 19px;
    min-height: 120px;
    border-bottom: 3px solid #FF1493;
}

.kpi-label {
    font-size: 12px;
    color: #B5B5B5;
    font-weight: 600;
    letter-spacing: 0.8px;
}

.kpi-value {
    font-size: 25px;
    font-weight: 900;
    color: #FFD700;
    margin-top: 10px;
}

.kpi-note {
    font-size: 11px;
    color: #A1A1AA;
    margin-top: 5px;
}

.insight-card {
    background: #171717;
    border: 1px solid #333333;
    border-left: 4px solid #FF1493;
    border-radius: 9px;
    padding: 17px;
    margin-bottom: 13px;
    color: #FFFFFF;
    line-height: 1.7;
}

.insight-number {
    color: #FFD700;
    font-weight: 800;
}

div[data-testid="stMetric"] {
    background: #171717;
    border: 1px solid #333333;
    padding: 14px;
    border-radius: 10px;
}

div[data-testid="stMetricValue"] {
    color: #FFD700;
}

div[data-testid="stMetricLabel"] {
    color: #BBBBBB;
}

.stButton > button {
    background: #FF1493;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 700;
}

.stButton > button:hover {
    background: #C90068;
    color: white;
    border: none;
}

hr {
    border-color: #333333;
}

[data-testid="stDataFrame"] {
    border: 1px solid #333333;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# CHART HELPERS
# ==========================================================

def chart_style(fig, height=400):

    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color=WHITE,
            family="Inter"
        ),
        margin=dict(l=20, r=20, t=65, b=25),
        legend=dict(
            orientation="h",
            y=1.12,
            x=0
        )
    )

    return fig


def heading(text):

    st.markdown(
        f'<div class="section-heading">{text}</div>',
        unsafe_allow_html=True
    )


def money(value):

    return f"₹{value:,.2f}"


def kpi_card(label, value, note):

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================================
# LOAD DATA
# ==========================================================

@st.cache_data
def load_data(path):

    data = pd.read_csv(path)

    data["OrderDate"] = pd.to_datetime(
        data["OrderDate"], errors="coerce"
    )

    numeric_columns = [
        "UnitPrice", "Quantity", "Discount",
        "Sales", "Profit", "CustomerRating"
    ]

    for col in numeric_columns:

        if col in data.columns:

            data[col] = pd.to_numeric(
                data[col], errors="coerce"
            )

    return data


if not DATA_PATH.exists():

    st.error("Cleaned dataset not found.")

    st.write(
        "Expected location: output/retail_sales_cleaned.csv"
    )

    st.stop()


df = load_data(str(DATA_PATH))

required_columns = [
    "OrderID", "OrderDate", "CustomerName",
    "Region", "Category", "SubCategory",
    "ShipMode", "PaymentMode", "UnitPrice",
    "Quantity", "Discount", "Sales",
    "Profit", "CustomerRating"
]

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:

    st.error(f"Missing required columns: {missing}")
    st.stop()


# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.markdown(
    """
    <div style="padding:10px 0 15px 0;">
        <div style="font-size:27px;font-weight:900;color:#FF1493;">
            RETAILSCOPE
        </div>
        <div style="font-size:12px;color:#FFD700;letter-spacing:2px;">
            3D ANALYTICS
        </div>
        <div style="font-size:11px;color:#AAAAAA;margin-top:8px;">
            RETAIL INTELLIGENCE PLATFORM
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown("---")

pages = [
    "Overview",
    "Sales Analytics",
    "Product & Regional Analysis",
    "Customer Insights",
    "Profitability Analysis",
    "Business Insights"
]

page = st.sidebar.radio(
    "EXPLORE DASHBOARD",
    pages
)

st.sidebar.markdown("---")
st.sidebar.markdown("### FILTERS")

filtered = df.copy()

# DATE FILTER

valid_dates = df["OrderDate"].dropna()

if not valid_dates.empty:

    start_date = valid_dates.min().date()
    end_date = valid_dates.max().date()

    date_range = st.sidebar.date_input(
        "Order Date",
        value=(start_date, end_date),
        min_value=start_date,
        max_value=end_date
    )

    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

        filtered = filtered[
            filtered["OrderDate"].dt.date.between(
                date_range[0],
                date_range[1]
            )
        ]


# REGION FILTER

regions = sorted(df["Region"].dropna().unique())

selected_regions = st.sidebar.multiselect(
    "Region",
    regions,
    default=regions
)

filtered = filtered[
    filtered["Region"].isin(selected_regions)
]


# CATEGORY FILTER

categories = sorted(df["Category"].dropna().unique())

selected_categories = st.sidebar.multiselect(
    "Category",
    categories,
    default=categories
)

filtered = filtered[
    filtered["Category"].isin(selected_categories)
]


# SHIPPING FILTER

shipping_modes = sorted(
    df["ShipMode"].dropna().unique()
)

selected_shipping = st.sidebar.multiselect(
    "Shipping Mode",
    shipping_modes,
    default=shipping_modes
)

filtered = filtered[
    filtered["ShipMode"].isin(selected_shipping)
]

st.sidebar.markdown("---")

st.sidebar.caption(
    f"Showing {len(filtered):,} / {len(df):,} records"
)


if filtered.empty:

    st.warning("No records match your selected filters.")
    st.stop()


# ==========================================================
# GLOBAL METRICS
# ==========================================================

sales = filtered["Sales"].sum()
profit = filtered["Profit"].sum()
orders = filtered["OrderID"].nunique()
quantity = filtered["Quantity"].sum()

customers = filtered["CustomerName"].nunique()

aov = sales / orders if orders else 0

margin = sales and profit / sales * 100 or 0

rating = filtered["CustomerRating"].mean()


# ==========================================================
# HEADER
# ==========================================================

st.markdown(
    '<div class="main-title">RETAILSCOPE 3D</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Explore retail performance through data, '
    'interactive analytics and business intelligence.'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================================
# PAGE 1: OVERVIEW
# ==========================================================

if page == "Overview":

    heading("01  |  BUSINESS OVERVIEW")

    cols = st.columns(5)

    kpis = [
        ("TOTAL SALES", money(sales), "Revenue generated"),
        ("TOTAL PROFIT", money(profit), "Recorded profit"),
        ("TOTAL ORDERS", f"{orders:,}", "Unique orders"),
        ("UNITS SOLD", f"{quantity:,}", "Products sold"),
        ("PROFIT MARGIN", f"{margin:.2f}%", "Profit / Revenue")
    ]

    for col, item in zip(cols, kpis):

        with col:
            kpi_card(*item)

    heading("02  |  SALES PERFORMANCE")

    monthly = (
        filtered.dropna(subset=["OrderDate"])
        .assign(
            Month=lambda x:
            x["OrderDate"].dt.to_period("M").astype(str)
        )
        .groupby("Month", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        )
        .sort_values("Month")
    )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=monthly["Month"],
            y=monthly["Sales"],
            mode="lines+markers",
            name="Sales",
            line=dict(color=PINK, width=3)
        )
    )

    fig.add_trace(
        go.Scatter(
            x=monthly["Month"],
            y=monthly["Profit"],
            mode="lines+markers",
            name="Profit",
            line=dict(color=YELLOW, width=3)
        )
    )

    fig.update_layout(
        title="Monthly Sales & Profit Trend",
        xaxis_title="Month",
        yaxis_title="Amount"
    )

    st.plotly_chart(
        chart_style(fig),
        use_container_width=True
    )

    heading("03  |  CATEGORY CONTRIBUTION")

    c1, c2 = st.columns(2)

    category = (
        filtered.groupby("Category", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        )
    )

    with c1:

        fig = px.pie(
            category,
            names="Category",
            values="Sales",
            hole=0.55,
            title="Sales Distribution",
            color_discrete_sequence=PLOT_COLORS
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    with c2:

        fig = px.bar(
            category,
            x="Category",
            y="Profit",
            color="Category",
            title="Profit by Category",
            color_discrete_sequence=PLOT_COLORS
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    # 3D OVERVIEW CHART

    heading("04  |  INTERACTIVE 3D BUSINESS VIEW")

    three_d = (
        filtered.groupby(
            ["Category", "Region"],
            as_index=False
        )
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum")
        )
    )

    fig = px.scatter_3d(
        three_d,
        x="Sales",
        y="Profit",
        z="Quantity",
        color="Category",
        symbol="Region",
        size="Quantity",
        hover_name="Category",
        hover_data=["Region"],
        color_discrete_sequence=PLOT_COLORS,
        title="Sales vs Profit vs Quantity"
    )

    fig.update_layout(
        scene=dict(
            xaxis_title="Sales",
            yaxis_title="Profit",
            zaxis_title="Quantity",
            bgcolor="#111111"
        )
    )

    st.plotly_chart(
        chart_style(fig, 620),
        use_container_width=True
    )

    heading("05  |  QUICK PERFORMANCE SUMMARY")

    c1, c2, c3 = st.columns(3)

    c1.metric("Average Order Value", money(aov))

    c2.metric(
        "Customer Rating",
        f"{rating:.2f}" if pd.notna(rating) else "N/A"
    )

    c3.metric("Unique Customers", f"{customers:,}")


# ==========================================================
# PAGE 2: SALES ANALYTICS
# ==========================================================

elif page == "Sales Analytics":

    heading("01  |  SALES ANALYTICS")

    cols = st.columns(4)

    metrics = [
        ("TOTAL SALES", money(sales)),
        ("TOTAL PROFIT", money(profit)),
        ("ORDERS", f"{orders:,}"),
        ("AVERAGE ORDER VALUE", money(aov))
    ]

    for col, (label, value) in zip(cols, metrics):

        with col:
            kpi_card(label, value, "Based on active filters")

    monthly = (
        filtered.dropna(subset=["OrderDate"])
        .assign(
            Month=lambda x:
            x["OrderDate"].dt.to_period("M").astype(str)
        )
        .groupby("Month", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum")
        )
        .sort_values("Month")
    )

    heading("02  |  REVENUE TRENDS")

    fig = px.area(
        monthly,
        x="Month",
        y="Sales",
        title="Monthly Revenue",
        color_discrete_sequence=[PINK]
    )

    st.plotly_chart(
        chart_style(fig, 430),
        use_container_width=True
    )

    c1, c2 = st.columns(2)

    with c1:

        fig = px.bar(
            monthly,
            x="Month",
            y="Profit",
            title="Monthly Profit",
            color_discrete_sequence=[YELLOW]
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    with c2:

        fig = px.histogram(
            filtered,
            x="Sales",
            nbins=30,
            title="Sales Distribution",
            color_discrete_sequence=[PINK]
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    heading("03  |  SALES INTERPRETATION")

    if not monthly.empty:

        highest_month = monthly.loc[
            monthly["Sales"].idxmax()
        ]

        st.markdown(
            f"""
            <div class="insight-card">
                <span class="insight-number">Key Finding:</span>
                The highest revenue month in the selected period
                is <b>{highest_month['Month']}</b>, with sales of
                <b>{money(highest_month['Sales'])}</b>.
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write(
        f"The selected records generated {money(sales)} "
        f"with a recorded profit of {money(profit)}."
    )


# ==========================================================
# PAGE 3: PRODUCT & REGIONAL ANALYSIS
# ==========================================================

elif page == "Product & Regional Analysis":

    heading("01  |  PRODUCT & REGIONAL PERFORMANCE")

    category = (
        filtered.groupby("Category", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum")
        )
    )

    regional = (
        filtered.groupby("Region", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("OrderID", "nunique")
        )
    )

    c1, c2 = st.columns(2)

    with c1:

        fig = px.bar(
            category,
            x="Category",
            y="Sales",
            color="Category",
            title="Category-wise Sales",
            color_discrete_sequence=PLOT_COLORS
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    with c2:

        fig = px.bar(
            regional,
            x="Region",
            y="Sales",
            color="Region",
            title="Regional Sales",
            color_discrete_sequence=PLOT_COLORS
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    heading("02  |  PRODUCT PROFITABILITY")

    fig = px.scatter(
        category,
        x="Sales",
        y="Profit",
        size="Quantity",
        color="Category",
        hover_name="Category",
        title="Product Category: Sales vs Profit",
        color_discrete_sequence=PLOT_COLORS
    )

    st.plotly_chart(
        chart_style(fig, 450),
        use_container_width=True
    )

    heading("03  |  SUBCATEGORY PERFORMANCE")

    subcategory = (
        filtered.groupby("SubCategory", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        )
        .sort_values("Sales", ascending=True)
    )

    fig = px.bar(
        subcategory,
        x="Sales",
        y="SubCategory",
        orientation="h",
        color="Sales",
        title="Subcategory Revenue Comparison",
        color_continuous_scale=["#C90068", "#FFD700"]
    )

    st.plotly_chart(
        chart_style(fig, 500),
        use_container_width=True
    )

    heading("04  |  REGIONAL PROFIT COMPARISON")

    fig = px.bar(
        regional,
        x="Region",
        y="Profit",
        color="Profit",
        title="Profit Contribution by Region",
        color_continuous_scale=["#FF1493", "#FFD700"]
    )

    st.plotly_chart(
        chart_style(fig),
        use_container_width=True
    )


# ==========================================================
# PAGE 4: CUSTOMER INSIGHTS
# ==========================================================

elif page == "Customer Insights":

    heading("01  |  CUSTOMER OVERVIEW")

    customer_count = filtered["CustomerName"].nunique()

    average_customer_sales = (
        sales / customer_count if customer_count else 0
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi_card("TOTAL CUSTOMERS", f"{customer_count:,}", "Unique customers")

    with c2:
        kpi_card("AVERAGE CUSTOMER SALES", money(average_customer_sales), "Revenue per customer")

    with c3:
        kpi_card(
            "AVERAGE RATING",
            f"{rating:.2f}" if pd.notna(rating) else "N/A",
            "Customer feedback"
        )

    customer = (
        filtered.groupby("CustomerName", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("OrderID", "nunique"),
            Quantity=("Quantity", "sum"),
            Rating=("CustomerRating", "mean")
        )
        .sort_values("Sales", ascending=False)
    )

    heading("02  |  TOP CUSTOMERS")

    fig = px.bar(
        customer.head(10).sort_values("Sales"),
        x="Sales",
        y="CustomerName",
        orientation="h",
        color="Sales",
        title="Top 10 Customers by Revenue",
        color_continuous_scale=["#C90068", "#FFD700"]
    )

    st.plotly_chart(
        chart_style(fig, 480),
        use_container_width=True
    )

    heading("03  |  CUSTOMER BEHAVIOUR")

    c1, c2 = st.columns(2)

    with c1:

        fig = px.histogram(
            filtered.dropna(subset=["CustomerRating"]),
            x="CustomerRating",
            nbins=10,
            title="Customer Rating Distribution",
            color_discrete_sequence=[PINK]
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    with c2:

        fig = px.scatter(
            customer,
            x="Orders",
            y="Sales",
            size="Quantity",
            color="Profit",
            hover_name="CustomerName",
            title="Purchase Frequency vs Revenue",
            color_continuous_scale=["#FF1493", "#FFD700"]
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    if not customer.empty:

        top = customer.iloc[0]

        st.markdown(
            f"""
            <div class="insight-card">
                <span class="insight-number">Customer Highlight:</span>
                <b>{top['CustomerName']}</b> is the highest-revenue
                customer in the selected dataset, contributing
                {money(top['Sales'])} across {int(top['Orders'])} orders.
            </div>
            """,
            unsafe_allow_html=True
        )


# ==========================================================
# PAGE 5: PROFITABILITY ANALYSIS
# ==========================================================

elif page == "Profitability Analysis":

    heading("01  |  PROFITABILITY OVERVIEW")

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi_card("TOTAL PROFIT", money(profit), "Recorded profit")

    with c2:
        kpi_card("PROFIT MARGIN", f"{margin:.2f}%", "Profit / Sales")

    with c3:
        kpi_card(
            "LOSS-MAKING RECORDS",
            f"{(filtered['Profit'] < 0).sum():,}",
            "Transactions with negative profit"
        )

    heading("02  |  DISCOUNT IMPACT")

    discount_data = filtered.dropna(
        subset=["Discount", "Profit", "Sales"]
    ).copy()

    if not discount_data.empty:

        discount_data["Discount Band"] = pd.cut(
            discount_data["Discount"],
            bins=[-np.inf, 0, 0.1, 0.2, 0.3, np.inf],
            labels=[
                "No Discount",
                "0–10%",
                "10–20%",
                "20–30%",
                "Above 30%"
            ],
            include_lowest=True
        )

        bands = (
            discount_data.groupby(
                "Discount Band",
                observed=True,
                as_index=False
            )
            .agg(
                Sales=("Sales", "sum"),
                Profit=("Profit", "sum")
            )
        )

        c1, c2 = st.columns(2)

        with c1:

            fig = px.bar(
                bands,
                x="Discount Band",
                y="Sales",
                color="Discount Band",
                title="Sales by Discount Level",
                color_discrete_sequence=PLOT_COLORS
            )

            st.plotly_chart(
                chart_style(fig),
                use_container_width=True
            )

        with c2:

            fig = px.bar(
                bands,
                x="Discount Band",
                y="Profit",
                color="Discount Band",
                title="Profit by Discount Level",
                color_discrete_sequence=PLOT_COLORS
            )

            st.plotly_chart(
                chart_style(fig),
                use_container_width=True
            )

        heading("03  |  DISCOUNT VS PROFIT")

        fig = px.scatter(
            discount_data,
            x="Discount",
            y="Profit",
            size="Sales",
            color="Category",
            hover_data=["OrderID"],
            title="Relationship Between Discount and Profit",
            color_discrete_sequence=PLOT_COLORS
        )

        st.plotly_chart(
            chart_style(fig, 460),
            use_container_width=True
        )

        heading("04  |  CORRELATION HEATMAP")

        corr = filtered[
            ["UnitPrice", "Quantity", "Discount", "Sales", "Profit"]
        ].corr()

        fig = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale=[
                "#C90068",
                "#202020",
                "#FFD700"
            ],
            zmin=-1,
            zmax=1,
            title="Relationship Between Numerical Variables"
        )

        st.plotly_chart(
            chart_style(fig, 470),
            use_container_width=True
        )

        correlation = discount_data[
            ["Discount", "Profit"]
        ].corr().iloc[0, 1]

        st.info(
            f"Discount and profit have a Pearson correlation "
            f"of {correlation:.2f}. This indicates their linear "
            f"association, not necessarily a causal relationship."
        )

    else:

        st.warning("No valid discount records available.")


# ==========================================================
# PAGE 6: BUSINESS INSIGHTS
# ==========================================================

elif page == "Business Insights":

    heading("01  |  BUSINESS INTELLIGENCE")

    st.markdown(
        "A concise summary of what the data reveals "
        "about the overall retail business."
    )

    category = (
        filtered.groupby("Category")
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        )
    )

    regional = (
        filtered.groupby("Region")
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        )
    )

    customer = (
        filtered.groupby("CustomerName")
        .agg(Sales=("Sales", "sum"))
    )

    monthly = (
        filtered.dropna(subset=["OrderDate"])
        .assign(
            Month=lambda x:
            x["OrderDate"].dt.to_period("M").astype(str)
        )
        .groupby("Month")
        .agg(Sales=("Sales", "sum"))
    )

    loss_count = int((filtered["Profit"] < 0).sum())

    # FINDING 1

    if not category.empty:

        best_category = category["Sales"].idxmax()

        finding1 = (
            f"{best_category} is the leading product category "
            f"by revenue, generating "
            f"{money(category.loc[best_category, 'Sales'])}."
        )

    else:
        finding1 = "Category performance data is unavailable."

    # FINDING 2

    if not regional.empty:

        best_region = regional["Sales"].idxmax()

        finding2 = (
            f"{best_region} is the highest-revenue region, "
            f"contributing {money(regional.loc[best_region, 'Sales'])}."
        )

    else:
        finding2 = "Regional performance data is unavailable."

    # FINDING 3

    if not customer.empty:

        top_customer = customer["Sales"].idxmax()

        finding3 = (
            f"{top_customer} is the highest-revenue customer, "
            f"with purchases worth "
            f"{money(customer.loc[top_customer, 'Sales'])}."
        )

    else:
        finding3 = "Customer data is unavailable."

    # FINDING 4

    if not monthly.empty:

        best_month = monthly["Sales"].idxmax()

        finding4 = (
            f"{best_month} recorded the highest monthly sales, "
            f"with revenue of {money(monthly.loc[best_month, 'Sales'])}."
        )

    else:
        finding4 = "Monthly sales data is unavailable."

    # FINDING 5

    finding5 = (
        f"{loss_count:,} transactions recorded negative profit. "
        "These should be investigated to identify potential "
        "pricing, discount or cost-related issues."
    )

    findings = [
        finding1,
        finding2,
        finding3,
        finding4,
        finding5
    ]

    heading("02  |  WHAT DID WE DISCOVER?")

    for i, finding in enumerate(findings, 1):

        st.markdown(
            f"""
            <div class="insight-card">
                <span class="insight-number">
                    FINDING {i:02d}
                </span>
                <br>
                {finding}
            </div>
            """,
            unsafe_allow_html=True
        )

    heading("03  |  BUSINESS RECOMMENDATIONS")

    recommendations = [
        (
            "PRODUCT STRATEGY",
            "Prioritize strong-performing categories while "
            "investigating weaker product segments."
        ),
        (
            "REGIONAL GROWTH",
            "Study successful regions and identify opportunities "
            "to improve performance in other regions."
        ),
        (
            "CUSTOMER RETENTION",
            "Focus on high-value customers and encourage repeat purchases."
        ),
        (
            "PROFIT MANAGEMENT",
            "Review loss-making transactions, discount levels "
            "and pricing strategies."
        ),
        (
            "SALES PLANNING",
            "Use monthly sales patterns to improve inventory "
            "and future sales planning."
        )
    ]

    for title, recommendation in recommendations:

        st.markdown(
            f"""
            <div class="insight-card">
                <span class="insight-number">{title}</span>
                <br>
                {recommendation}
            </div>
            """,
            unsafe_allow_html=True
        )

    heading("04  |  OVERALL BUSINESS PERFORMANCE")

    c1, c2, c3 = st.columns(3)

    c1.metric("Revenue", money(sales))
    c2.metric("Profit", money(profit))
    c3.metric("Profit Margin", f"{margin:.2f}%")

    st.caption(
        "Findings are descriptive and based on the currently "
        "selected dataset and filters. They do not establish causation."
    )

