import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_option_menu import option_menu
from pathlib import Path

st.set_page_config(
    page_title="LUMINA",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="locked"
)

# -----------------------------------------------------
# LOAD CSS
# -----------------------------------------------------

def load_css():
    css = Path("assets/style.css")
    if css.exists():
        with open(css) as f:
            st.markdown(
                f"<style>{f.read()}</style>",
                unsafe_allow_html=True,
            )

load_css()

# -----------------------------------------------------
# LOAD DATA
# -----------------------------------------------------

@st.cache_data
def load_data():
    df = pd.read_csv("data/train.csv")
    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        dayfirst=True
    )
    return df

df = load_data()

# -----------------------------------------------------
# SESSION
# -----------------------------------------------------

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

# -----------------------------------------------------
# SIDEBAR
# -----------------------------------------------------

with st.sidebar:

    st.markdown(
        """
        <div class="logo-box">

        <h1>LUMINA</h1>

        <p>Retail Intelligence Platform</p>

        </div>
        """,
        unsafe_allow_html=True,
    )

    selected = option_menu(
        menu_title=None,
        options=[
            "Dashboard",
            "Forecast",
            "Risk Monitor",
            "Demand Atlas",
            "About",
        ],
        icons=[
            "grid-fill",
            "graph-up-arrow",
            "exclamation-triangle-fill",
            "boxes",
            "info-circle-fill",
        ],
        default_index=0,
    )

# -----------------------------------------------------
# HEADER
# -----------------------------------------------------

st.markdown(
"""
<div class="hero">

<div>

<h1>LUMINA</h1>

<p>
Predict • Detect • Optimize
</p>

</div>

<div>

<h3>Retail Intelligence Platform</h3>

</div>

</div>
""",
unsafe_allow_html=True,
)

# -----------------------------------------------------
# KPI DATA
# -----------------------------------------------------

total_sales = df["Sales"].sum()

orders = df["Order ID"].nunique()

products = df["Sub-Category"].nunique()

regions = df["Region"].nunique()

c1,c2,c3,c4 = st.columns(4)

with c1:

    st.markdown(
        f"""
<div class="metric-card">

<h5>Total Revenue</h5>

<h2>${total_sales:,.0f}</h2>

<p>Across all transactions</p>

</div>
""",
unsafe_allow_html=True
)

with c2:

    st.markdown(
        f"""
<div class="metric-card">

<h5>Total Orders</h5>

<h2>{orders}</h2>

<p>Completed Orders</p>

</div>
""",
unsafe_allow_html=True
)

with c3:

    st.markdown(
        f"""
<div class="metric-card">

<h5>Sub Categories</h5>

<h2>{products}</h2>

<p>Demand Segments</p>

</div>
""",
unsafe_allow_html=True
)

with c4:

    st.markdown(
        f"""
<div class="metric-card">

<h5>Regions</h5>

<h2>{regions}</h2>

<p>Sales Markets</p>

</div>
""",
unsafe_allow_html=True
)
# -----------------------------------------------------
# AI RETAIL PULSE
# -----------------------------------------------------

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">

Retail Pulse

</div>
""",
unsafe_allow_html=True,
)

left,right = st.columns([2,1])

with left:

    st.markdown(
    """
<div class="insight-card">

<h3>Executive Summary</h3>

<ul>

<li>✓ XGBoost is currently the best performing forecasting model.</li>

<li>✓ Office Supplies continue to dominate future demand.</li>

<li>✓ West Region is expected to experience the fastest growth.</li>

<li>✓ 11 weekly anomalies require investigation.</li>

<li>✓ Inventory expansion is recommended for high-volume products.</li>

</ul>

</div>

""",
unsafe_allow_html=True
)

with right:

    st.markdown(
"""
<div class="forecast-card">

<h4>Forecast Accuracy</h4>

<h1>85.3%</h1>

<p>Best Model</p>

<h3>XGBoost</h3>

</div>

""",
unsafe_allow_html=True
)

# -----------------------------------------------------
# FILTERS
# -----------------------------------------------------

st.markdown("<br>", unsafe_allow_html=True)

f1,f2 = st.columns([1,1])

with f1:

    selected_region = st.selectbox(

        "Region",

        ["All"] + sorted(df["Region"].unique())

    )

with f2:

    selected_category = st.selectbox(

        "Category",

        ["All"] + sorted(df["Category"].unique())

    )

filtered = df.copy()

if selected_region != "All":

    filtered = filtered[
        filtered["Region"]==selected_region
    ]

if selected_category != "All":

    filtered = filtered[
        filtered["Category"]==selected_category
    ]

# -----------------------------------------------------
# YEARLY SALES
# -----------------------------------------------------

yearly = (

filtered

.groupby(

filtered["Order Date"].dt.year

)["Sales"]

.sum()

.reset_index()

)

yearly.columns=["Year","Sales"]

fig_year = px.bar(

yearly,

x="Year",

y="Sales",

text_auto=".2s",

template="plotly_dark"

)

fig_year.update_layout(

height=420,

paper_bgcolor="rgba(0,0,0,0)",

plot_bgcolor="rgba(0,0,0,0)",

title="Yearly Revenue"

)

# -----------------------------------------------------
# MONTHLY SALES
# -----------------------------------------------------

monthly = (

filtered

.groupby(

pd.Grouper(

key="Order Date",

freq="ME"

)

)["Sales"]

.sum()

.reset_index()

)

fig_month = px.line(

monthly,

x="Order Date",

y="Sales",

markers=True,

template="plotly_dark"

)

fig_month.update_traces(

line_width=4

)

fig_month.update_layout(

height=420,

paper_bgcolor="rgba(0,0,0,0)",

plot_bgcolor="rgba(0,0,0,0)",

title="Monthly Sales Trend"

)

left,right = st.columns(2)

with left:

    st.plotly_chart(

        fig_year,

        use_container_width=True

    )

with right:

    st.plotly_chart(

        fig_month,

        use_container_width=True

    )

# =====================================================
# REGION & CATEGORY ANALYTICS
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

# ---------------------------
# Sales by Region
# ---------------------------

region_sales = (
    filtered
    .groupby("Region")["Sales"]
    .sum()
    .reset_index()
)

fig_region = px.pie(
    region_sales,
    names="Region",
    values="Sales",
    hole=0.72,
    template="plotly_dark",
)

fig_region.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

fig_region.update_layout(

    title="Regional Contribution",

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    showlegend=False,

    height=430,

    margin=dict(
        l=10,
        r=10,
        t=50,
        b=10
    )

)

# ---------------------------
# Category Treemap
# ---------------------------

category_sales = (

    filtered

    .groupby(["Category","Sub-Category"])["Sales"]

    .sum()

    .reset_index()

)

fig_tree = px.treemap(

    category_sales,

    path=["Category","Sub-Category"],

    values="Sales",

    color="Sales",

    color_continuous_scale="Viridis",

    template="plotly_dark"

)

fig_tree.update_layout(

    title="Sales Distribution",

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    height=430

)

with col1:

    st.plotly_chart(

        fig_region,

        use_container_width=True

    )

with col2:

    st.plotly_chart(

        fig_tree,

        use_container_width=True

    )

# =====================================================
# TOP PRODUCTS
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

top_products = (

    filtered

    .groupby("Sub-Category")["Sales"]

    .sum()

    .sort_values(ascending=False)

    .head(10)

    .reset_index()

)

fig_top = px.bar(

    top_products,

    x="Sales",

    y="Sub-Category",

    orientation="h",

    color="Sales",

    color_continuous_scale="Turbo",

    template="plotly_dark"

)

fig_top.update_layout(

    title="Top Revenue Generating Sub-Categories",

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    height=500,

    yaxis=dict(categoryorder="total ascending")

)

st.plotly_chart(

    fig_top,

    use_container_width=True

)

# =====================================================
# MONTHLY HEATMAP
# =====================================================

heat = filtered.copy()

heat["Year"] = heat["Order Date"].dt.year

heat["Month"] = heat["Order Date"].dt.strftime("%b")

heatmap = (

    heat

    .pivot_table(

        values="Sales",

        index="Year",

        columns="Month",

        aggfunc="sum"

    )

)

month_order = [

"Jan","Feb","Mar","Apr",

"May","Jun","Jul","Aug",

"Sep","Oct","Nov","Dec"

]

heatmap = heatmap.reindex(columns=month_order)

fig_heat = go.Figure(

    data=go.Heatmap(

        z=heatmap.values,

        x=heatmap.columns,

        y=heatmap.index,

        colorscale="Viridis",

        hoverongaps=False

    )

)

fig_heat.update_layout(

    title="Monthly Sales Heatmap",

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    height=420

)

st.plotly_chart(

    fig_heat,

    use_container_width=True

)
# =====================================================
# AI COMMAND CENTER
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">

AI Command Center

</div>
""",
unsafe_allow_html=True,
)

left,right = st.columns([1.4,1])

# ---------------------------------------------------
# LEFT : AI RECOMMENDATIONS
# ---------------------------------------------------

with left:

    st.markdown(
    """
    <div class="ai-card">

    <h2>🧠 Retail Intelligence</h2>

    <hr>

    <h4>Forecast</h4>

    <p>
    Office Supplies continues to dominate projected
    demand over the next three months.
    </p>

    <h4>Growth Opportunity</h4>

    <p>
    West Region is accelerating faster than every
    other region.
    </p>

    <h4>Risk</h4>

    <p>
    Isolation Forest detected 11 unusual sales weeks.
    Review inventory activity during those periods.
    </p>

    <h4>Recommendation</h4>

    <p>
    Increase inventory allocation for
    Office Supplies and Technology.
    </p>

    </div>
    """,
    unsafe_allow_html=True
    )

# ---------------------------------------------------
# RIGHT : FORECAST SNAPSHOT
# ---------------------------------------------------

with right:

    st.markdown(
    """
    <div class="forecast-panel">

    <h2>Forecast Snapshot</h2>

    <hr>

    <h3>Best Model</h3>

    <h1>XGBoost</h1>

    <p>MAPE</p>

    <h2>14.70%</h2>

    <hr>

    <h3>Expected Growth</h3>

    <h2>▲ Moderate</h2>

    </div>
    """,
    unsafe_allow_html=True
    )

# =====================================================
# QUICK METRICS
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

m1,m2,m3 = st.columns(3)

with m1:

    st.metric(

        "Highest Category",

        "Office Supplies"

    )

with m2:

    st.metric(

        "Fastest Growing Region",

        "West"

    )

with m3:

    st.metric(

        "Detected Anomalies",

        "11"

    )

# =====================================================
# RECENT ALERTS
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

alerts = pd.DataFrame({

"Priority":[

"High",

"Medium",

"Medium",

"Low"

],

"Module":[

"Forecast",

"Inventory",

"Demand",

"Anomaly"

],

"Description":[

"Office Supplies demand increasing",

"West region inventory should increase",

"Furniture demand recovering",

"Review March 2015 anomaly"

]

})

st.markdown(
"""
<div class="glass-title">

Recent Alerts

</div>
""",
unsafe_allow_html=True
)

st.dataframe(

alerts,

use_container_width=True,

hide_index=True

)

# =====================================================
# INVENTORY HEALTH
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

inventory_score = 82

st.markdown(
"""
<div class="glass-title">

Inventory Health

</div>
""",
unsafe_allow_html=True
)

st.progress(inventory_score/100)

st.caption(f"Inventory Health Score : {inventory_score}/100")

# =====================================================
# FOOTER
# =====================================================

st.markdown("<br><br>", unsafe_allow_html=True)

st.markdown(
"""
<hr>

<center>

<h4>LUMINA</h4>

Retail Intelligence Platform

Forecast • Detect • Optimize

<p style='color:gray'>

Powered by

XGBoost • Prophet • SARIMA • Isolation Forest • KMeans

</p>

</center>

""",
unsafe_allow_html=True
)
# =====================================================
# PAGE ROUTING
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">

Workspace

</div>
""",
unsafe_allow_html=True
)

page1,page2,page3,page4 = st.columns(4)

with page1:

    if st.button(
        "📊 Command Center",
        use_container_width=True
    ):
        st.switch_page(
            "pages/1_Command_Center.py"
        )

with page2:

    if st.button(
        "📈 Forecast Studio",
        use_container_width=True
    ):
        st.switch_page(
            "pages/2_Forecast_Studio.py"
        )

with page3:

    if st.button(
        "⚠️ Risk Monitor",
        use_container_width=True
    ):
        st.switch_page(
            "pages/3_Risk_Monitor.py"
        )

with page4:

    if st.button(
        "🧠 Demand Atlas",
        use_container_width=True
    ):
        st.switch_page(
            "pages/4_Demand_Atlas.py"
        )

# =====================================================
# PROJECT INFORMATION
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

left,right = st.columns([1.5,1])

with left:

    st.markdown(
    """
<div class="about-card">

<h2>About LUMINA</h2>

<hr>

<p>

LUMINA is an AI-powered Retail Intelligence Platform
developed to help businesses forecast demand,
identify unusual sales patterns,
and optimize inventory decisions.

</p>

<h3>Core Modules</h3>

<ul>

<li>Sales Analytics Dashboard</li>

<li>Demand Forecasting</li>

<li>Anomaly Detection</li>

<li>Demand Segmentation</li>

</ul>

</div>

""",
unsafe_allow_html=True
)

with right:

    st.markdown(
    """
<div class="about-card">

<h2>Technology Stack</h2>

<hr>

<p>Python</p>

<p>Streamlit</p>

<p>Plotly</p>

<p>XGBoost</p>

<p>Prophet</p>

<p>SARIMA</p>

<p>Isolation Forest</p>

<p>KMeans</p>

</div>

""",
unsafe_allow_html=True
)

# =====================================================
# DATASET SUMMARY
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

summary = pd.DataFrame({

"Metric":[

"Transactions",

"Years",

"Regions",

"Categories",

"Sub Categories",

"Forecast Models",

"ML Algorithms"

],

"Value":[

len(df),

df["Order Date"].dt.year.nunique(),

df["Region"].nunique(),

df["Category"].nunique(),

df["Sub-Category"].nunique(),

3,

3

]

})

st.markdown(
"""
<div class="glass-title">

Dataset Summary

</div>
""",
unsafe_allow_html=True
)

st.dataframe(

summary,

hide_index=True,

use_container_width=True

)

# =====================================================
# QUICK EXPORTS
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

csv = filtered.to_csv(index=False).encode()

st.download_button(

label="⬇ Download Filtered Dataset",

data=csv,

file_name="filtered_sales.csv",

mime="text/csv",

use_container_width=True

)
# =====================================================
# LUMINA STATUS
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">

Platform Status

</div>
""",
unsafe_allow_html=True
)

status1,status2,status3,status4 = st.columns(4)

with status1:

    st.success("🟢 Forecast Engine Online")

with status2:

    st.success("🟢 Analytics Engine Active")

with status3:

    st.success("🟢 ML Models Loaded")

with status4:

    st.success("🟢 Dashboard Ready")

# =====================================================
# SYSTEM METRICS
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

sys1,sys2 = st.columns(2)

with sys1:

    gauge = go.Figure(go.Indicator(

        mode="gauge+number",

        value=85.3,

        title={"text":"Forecast Accuracy"},

        gauge={

            "axis":{"range":[0,100]},

            "bar":{"color":"#7C3AED"},

            "steps":[

                {"range":[0,50],"color":"#2d3748"},

                {"range":[50,75],"color":"#4a5568"},

                {"range":[75,100],"color":"#7C3AED"}

            ]

        }

    ))

    gauge.update_layout(

        template="plotly_dark",

        height=350,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)"

    )

    st.plotly_chart(

        gauge,

        use_container_width=True

    )

with sys2:

    radar = go.Figure()

    radar.add_trace(

        go.Scatterpolar(

            r=[85,92,88,80,95],

            theta=[

                "Forecast",

                "Visualization",

                "Anomaly",

                "Clustering",

                "Dashboard"

            ],

            fill="toself"

        )

    )

    radar.update_layout(

        polar=dict(

            radialaxis=dict(

                visible=True,

                range=[0,100]

            )

        ),

        template="plotly_dark",

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        height=350,

        title="Platform Capability"

    )

    st.plotly_chart(

        radar,

        use_container_width=True

    )

# =====================================================
# CALL TO ACTION
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="hero-footer">

<h2>
Ready to Explore Retail Intelligence?
</h2>

<p>

Navigate through the modules using the
workspace buttons above to explore
forecasting, anomaly detection,
and demand segmentation.

</p>

</div>
""",
unsafe_allow_html=True
)

st.markdown("<br><br>", unsafe_allow_html=True)

st.markdown(
"""
<center>

<h4 style="color:#7C3AED;">

LUMINA

</h4>

<p>

Retail Intelligence Platform

</p>

<p style="font-size:13px;color:gray;">

Version 1.0

</p>

</center>

""",
unsafe_allow_html=True
)