import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Retail Business Intelligence",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>

[data-testid="stMetric"] {
    background-color: #F1F5F9 !important;
    border: 1px solid #E2E8F0;
    border-top: 4px solid #2563EB;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 3px 8px rgba(0,0,0,0.05);
}

[data-testid="stMetricValue"] {
    color: #0F172A;
    font-weight: 700;
}

[data-testid="stMetricLabel"] {
    color: #64748B;
}

</style>
""", unsafe_allow_html=True)

st.divider()
st.markdown("""
<div style="background: linear-gradient(120deg, #0F172A, #1E3A8A);
            padding: 32px;
            border-radius: 15px;
            margin-bottom: 20px;">

<h1 style="color: #FFFFFF;">
    Retail Business Intelligence Dashboard
</h1>

<p style="color: #CBD5E1; font-size: 18px;">
    Sales Performance & Customer Intelligence
</p>

<p style="color: #CBD5E1; font-size: 13px;">
    December 2010 – December 2011 | UCI Online Retail Dataset
</p>

</div>
""", unsafe_allow_html=True)
st.header("Executive Overview")


### read the CSV data
@st.cache_data
def load_data():
    sales = pd.read_csv(
    "retail_sales_cleaned.csv",
    parse_dates=["InvoiceDate"],
    dtype={"InvoiceNo": str}
)
    rfm = pd.read_csv("rfm_customer_segments.csv")

    segments = pd.read_csv("rfm_segment_summary.csv")

    return sales, rfm, segments
sales, rfm, segments = load_data()

##互動式
st.sidebar.header("Dashboard Filters")

st.sidebar.subheader("Market Selection")

countries = sorted(sales["Country"].dropna().unique())

selected_countries = st.sidebar.multiselect(
    "Select Markets",
    options=countries,
    default=[]
)

st.sidebar.caption("Leave empty to include all markets.")
##排除英國市場
exclude_uk = st.sidebar.checkbox(
    "Exclude United Kingdom",
    value=False
)
##
st.sidebar.subheader("Date Range")

min_date = sales["InvoiceDate"].min().date()
max_date = sales["InvoiceDate"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

st.sidebar.divider()

st.sidebar.caption(
    "Filters apply to sales analysis only. "
    "Customer segmentation covers the full dataset period."
)
##

##
filtered_sales = sales.copy()
if exclude_uk:
    filtered_sales = filtered_sales[
        filtered_sales["Country"] != "United Kingdom"
    ]

if selected_countries:
    filtered_sales = filtered_sales[
        filtered_sales["Country"].isin(selected_countries)
    ]

if len(selected_dates) == 2:
    start_date, end_date = selected_dates

    filtered_sales = filtered_sales[
        (filtered_sales["InvoiceDate"].dt.date >= start_date) &
        (filtered_sales["InvoiceDate"].dt.date <= end_date)
    ]
##

### caculate KPI
gross_sales = filtered_sales["Revenue"].sum()

total_orders = filtered_sales["InvoiceNo"].nunique()

unique_customers = filtered_sales["CustomerID"].nunique()

average_order_value = (
     gross_sales / total_orders if total_orders > 0 else 0
)

### show the KPI on the webside

col1, col2, col3, col4 = st.columns(4)

col1.metric("Gross Sales", f"£{gross_sales:,.0f}")

col2.metric("Total Orders", f"{total_orders:,}")

col3.metric("Unique Customers", f"{unique_customers:,}")

col4.metric("Average Order Value", f"£{average_order_value:,.2f}")

### Mnthly Sales Trend

st.divider()

st.header("Sales & Market Analysis")

monthly_sales = (
    filtered_sales.groupby(
        filtered_sales["InvoiceDate"].dt.to_period("M")
    )["Revenue"]
    .sum()
    .reset_index()
)

monthly_sales["InvoiceDate"] = (
    monthly_sales["InvoiceDate"].astype(str)
)

fig_monthly = px.line(
    monthly_sales,
    x="InvoiceDate",
    y="Revenue",
    markers=True,
    title="Monthly Gross Sales Trend",
    labels={
        "InvoiceDate": "Month",
        "Revenue": "Gross Sales (GBP)"
    }
)
fig_monthly.update_traces(
    line=dict(color="#2563EB", width=3),
    marker=dict(size=7),
    fill="tozeroy",
    fillcolor="rgba(37, 99, 235, 0.08)"
)

fig_monthly.update_layout(
    height=380,
    xaxis_title=None,
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF"
)
st.plotly_chart(fig_monthly, width="stretch")

st.caption("December 2011 contains partial-month data.")

###Top 10 Products

non_products = ["DOTCOM POSTAGE", "POSTAGE", "Manual"]

products = filtered_sales[
    (~filtered_sales["Description"].isin(non_products)) &
    (filtered_sales["InvoiceNo"].astype(str) != "581483")
].copy()

top_products = (
    products.groupby("Description")["Revenue"]
    .sum()
    .nlargest(10)
    .reset_index()
)

### 互動式長條圖

fig_products = px.bar(
    top_products,
    x="Revenue",
    y="Description",
    orientation="h",
    title="Top 10 Products by Sales",
    labels={
        "Revenue": "Sales (GBP)",
        "Description": "Product"
    }
)

fig_products.update_layout(
    height=500,
    yaxis=dict(
        autorange="reversed",
        automargin=True,
        tickfont=dict(size=11),
        title=None
    ),
    margin=dict(l=20, r=20, t=60, b=40),
    plot_bgcolor="#FFFFFF"
)

fig_products.update_traces(
    marker_color="#2563EB"
)

sales_col1, sales_col2 = st.columns(2)

sales_col1.plotly_chart(fig_products, width="stretch")

st.caption(
    "Selected non-product charges and one verified "
    "fully cancelled order are excluded."
)

### country revenue

top_markets = (
    filtered_sales.groupby("Country")["Revenue"]
    .sum()
    .nlargest(10)
    .reset_index()
)


###建立互動式圖表

fig_markets = px.bar(
    top_markets,
    x="Revenue",
    y="Country",
    orientation="h",
    title="Top 10 Markets by Gross Sales",
    labels={
        "Revenue": "Gross Sales (GBP)",
        "Country": "Market"
    },
    color="Revenue",
    color_discrete_sequence=["#2563EB"]
)

fig_markets.update_layout(
    height=500,
    yaxis=dict(
        autorange="reversed",
        automargin=True,
        tickfont=dict(size=11),
        title=None
    ),
    margin=dict(l=20, r=20, t=60, b=40),
    coloraxis_showscale=False,
    plot_bgcolor="#FFFFFF"
)

fig_markets.update_traces(
    marker_color="#2563EB",
    marker_coloraxis=None
)

sales_col2.plotly_chart(fig_markets, width="stretch")

### customer circle graph

st.divider()

st.header("Customer Intelligence")

st.caption(
    "Full-period RFM analysis. "
    "Not affected by market or date filters."
)

st.markdown("RFM-Based Customer Segmentation")

st.metric("Customers Analyzed", f"{len(rfm):,}")

fig_segments = px.pie(
    segments,
    names="Segment",
    values="Customers",
    hole=0.5,
    title="Customer Segment Distribution",
    color="Segment",
    color_discrete_map={
        "Champions": "#16A34A",
        "Loyal Customers": "#2563EB",
        "At Risk": "#F59E0B",
        "Hibernating": "#94A3B8",
        "Others": "#8B5CF6"
    }
)

fig_segments.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

customer_col1, customer_col2 = st.columns(2)
fig_segments.update_layout(
    height=420,
    margin=dict(l=20, r=20, t=60, b=40),
    showlegend=False,
    paper_bgcolor="#FFFFFF"
)

fig_segments.update_traces(
    textfont_size=12,
    marker=dict(
        line=dict(color="#FFFFFF", width=2)
    )
)
customer_col1.plotly_chart(fig_segments, width="stretch")

### revenue contribution
revenue_segments = segments.sort_values(
    "Revenue_Share", ascending=False
)

fig_revenue = px.bar(
    revenue_segments,
    x="Revenue_Share",
    y="Segment",
    orientation="h",
    title="Revenue Contribution by Customer Segment",
    color="Segment",
    text="Revenue_Share",
    color_discrete_map={
        "Champions": "#16A34A",
        "Loyal Customers": "#2563EB",
        "At Risk": "#F59E0B",
        "Hibernating": "#94A3B8",
        "Others": "#8B5CF6"
    },
    labels={
        "Revenue_Share": "Net Transaction Value Share (%)",
        "Segment": "Customer Segment"
    }
)

fig_revenue.update_traces(
    texttemplate="%{x:.2f}%",
    textposition="outside",
    cliponaxis=False
)

fig_revenue.update_layout(
    height=420,
    yaxis=dict(
        categoryorder="total ascending",
        title=None,
        tickfont=dict(size=12)
    ),
    xaxis=dict(
        range=[0, 80],
        ticksuffix="%"
    ),
    showlegend=False,
    margin=dict(l=20, r=20, t=60, b=40),
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF"
)

customer_col2.plotly_chart(fig_revenue, width="stretch")

###
st.info(
    "Key Insight: Champions represent only 21.8% "
    "of analyzed customers but contribute 66.95% "
    "of their net transaction value."
)

st.caption(
    "Based on 4,322 eligible RFM customers. "
    "Returns are reflected in Monetary, but cancelled "
    "orders are not fully matched."
)



### customer segment summary
st.subheader("Customer Segment Summary")

st.dataframe(
    revenue_segments,
    hide_index=True,
    width="stretch",
    column_config={
        "Segment": "Customer Segment",
        "Customers": st.column_config.NumberColumn(
            "Customers", format="%d"
        ),
        "Total_Revenue": st.column_config.NumberColumn(
            "Net Transaction Value", format="£%.2f"
        ),
        "Avg_Revenue": st.column_config.NumberColumn(
            "Value per Customer", format="£%.2f"
        ),
        "Revenue_Share": st.column_config.NumberColumn(
            "Value Share", format="%.2f%%"
        )
    }
)

### Business Recommendations
st.subheader("Business Recommendations")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("#### :green[Retain Champions]")
    st.metric("Value Contribution", "66.95%")
    st.write(
        "Prioritize VIP programs, exclusive offers "
        "and personalized customer experiences."
    )

with col2:
    st.markdown("#### :orange[Recover At-Risk Customers]")
    st.metric("Customers at Risk", "662")
    st.write(
        "Test personalized win-back campaigns "
        "and targeted repurchase incentives."
    )

with col3:
    st.markdown("#### :gray[Optimize Marketing Costs]")
    st.metric("Hibernating Customers", "1,067")
    st.write(
        "Use low-cost reactivation campaigns "
        "and prioritize higher-value customers."
    )

st.caption(
    "Recommendations are based on descriptive analysis "
    "and require further testing to validate effectiveness."
)

###加入資料來源及分析方法
st.divider()

with st.expander("About the Data & Methodology"):

    st.markdown("""
    ### Data Source

    - Dataset: UCI Online Retail Dataset
    - Period: December 2010 – December 2011
    - Original Records: 541,909
    - Currency: British Pound (GBP)

    ### Data Cleaning

    - Removed cancelled invoices from gross sales analysis.
    - Excluded non-positive quantities and unit prices.
    - Retained duplicate records due to uncertainty
      about their transaction validity.
    - Excluded selected non-product charges from
      product rankings.

    ### Customer Segmentation

    RFM analysis evaluates customers based on:

    - **Recency:** Days since the last purchase.
    - **Frequency:** Number of purchase invoices.
    - **Monetary:** Net transaction value.

    ### Limitations

    - Gross sales do not deduct returns.
    - December 2011 contains partial-month data.
    - Missing customer IDs limit customer-level analysis.
    - Cancelled orders are not fully matched.
    - Customer segmentation covers the full dataset period.
    - Business recommendations require further validation.

    ### Reference

    [UCI Online Retail Dataset](https://archive.ics.uci.edu/dataset/352/online+retail)
    """)

st.caption(
    "Retail Business Intelligence Dashboard | "
    "Developed with Python, Pandas, Plotly and Streamlit"
)
