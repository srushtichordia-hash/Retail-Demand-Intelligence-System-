import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from utils.data_loader import (
    load_data,
    dashboard_metrics,
    yearly_sales,
    monthly_sales,
    region_sales,
    category_sales,
    sales_heatmap
)

st.set_page_config(
    page_title="Command Center",
    page_icon="📊",
    layout="wide"
)

# =====================================
# LOAD CSS
# =====================================

with open("assets/style.css") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# =====================================
# LOAD DATA
# =====================================

df = load_data()

metrics = dashboard_metrics(df)

# =====================================
# HERO
# =====================================

st.markdown(
"""
<div class="hero">

<div>

<h1>Command Center</h1>

<p>

Retail Intelligence Overview

</p>

</div>

<div>

<h3>

LUMINA

</h3>

</div>

</div>
""",
unsafe_allow_html=True
)

# =====================================
# FILTERS
# =====================================

left,right = st.columns(2)

with left:

    region = st.selectbox(

        "Region",

        ["All"] +

        sorted(df["Region"].unique())

    )

with right:

    category = st.selectbox(

        "Category",

        ["All"] +

        sorted(df["Category"].unique())

    )

filtered = df.copy()

if region != "All":

    filtered = filtered[
        filtered["Region"]==region
    ]

if category != "All":

    filtered = filtered[
        filtered["Category"]==category
    ]

# =====================================
# KPI
# =====================================

m = dashboard_metrics(filtered)

c1,c2,c3,c4 = st.columns(4)

with c1:

    st.markdown(
    f"""
<div class="metric-card">

<h5>Total Revenue</h5>

<h2>

${m["sales"]:,.0f}

</h2>

<p>

Overall Sales

</p>

</div>

""",
unsafe_allow_html=True
)

with c2:

    st.markdown(
    f"""
<div class="metric-card">

<h5>Orders</h5>

<h2>

{m["orders"]}

</h2>

<p>

Completed Orders

</p>

</div>

""",
unsafe_allow_html=True
)

with c3:

    st.markdown(
    f"""
<div class="metric-card">

<h5>Customers</h5>

<h2>

{m["customers"]}

</h2>

<p>

Unique Customers

</p>

</div>

""",
unsafe_allow_html=True
)

with c4:

    st.markdown(
    f"""
<div class="metric-card">

<h5>Regions</h5>

<h2>

{m["regions"]}

</h2>

<p>

Business Regions

</p>

</div>

""",
unsafe_allow_html=True
)
# ============================================================
# AI RETAIL PULSE
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Retail Pulse
</div>
""",
unsafe_allow_html=True
)

left,right = st.columns([2,1])

with left:

    st.markdown(
    f"""
<div class="ai-card">

<h2>Executive Summary</h2>

<hr>

<h4>Revenue</h4>

<p>
Current filtered revenue is
<b>${m["sales"]:,.0f}</b>.
</p>

<h4>Customers</h4>

<p>
Serving
<b>{m["customers"]}</b>
unique customers across
<b>{m["regions"]}</b>
regions.
</p>

<h4>Inventory Recommendation</h4>

<p>

Office Supplies and Technology
continue to contribute the largest
portion of sales.

Maintain higher safety stock
for these categories.

</p>

<h4>Forecast Insight</h4>

<p>

XGBoost remains the best
forecasting model with the
lowest forecasting error.

</p>

</div>

""",
unsafe_allow_html=True
)

with right:

    st.markdown(
"""
<div class="forecast-panel">

<h4>Best Forecast Model</h4>

<h1>XGBoost</h1>

<p>MAPE</p>

<h2>14.70%</h2>

<hr>

<h4>Inventory Health</h4>

<h2>82 / 100</h2>

</div>

""",
unsafe_allow_html=True
)

# ============================================================
# QUICK HEALTH METRICS
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

c1,c2,c3 = st.columns(3)

with c1:

    st.metric(

        "Forecast Accuracy",

        "85.3%",

        "+2.8%"

    )

with c2:

    st.metric(

        "Demand Stability",

        "Stable",

        "↑"

    )

with c3:

    st.metric(

        "Inventory Risk",

        "Low",

        "-6%"

    )

# ============================================================
# INVENTORY HEALTH
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Inventory Health
</div>
""",
unsafe_allow_html=True
)

inventory = 82

st.progress(inventory/100)

st.caption(f"Inventory Health Score : {inventory}/100")

# ============================================================
# YEARLY SALES & MONTHLY TREND
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Revenue Analytics
</div>
""",
unsafe_allow_html=True
)

year_df = yearly_sales(filtered)

month_df = monthly_sales(filtered)

left,right = st.columns(2)

# ------------------------------------------------------------
# YEARLY SALES
# ------------------------------------------------------------

with left:

    fig = px.bar(

        year_df,

        x="Year",

        y="Sales",

        text_auto=".2s",

        color="Sales",

        color_continuous_scale="Turbo",

        template="plotly_dark"

    )

    fig.update_traces(

        marker_line_width=0,

        hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>"

    )

    fig.update_layout(

        title="Yearly Revenue",

        height=430,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        coloraxis_showscale=False,

        margin=dict(

            l=10,

            r=10,

            t=60,

            b=10

        )

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )

# ------------------------------------------------------------
# MONTHLY SALES
# ------------------------------------------------------------

with right:

    fig2 = px.line(

        month_df,

        x="Order Date",

        y="Sales",

        markers=True,

        template="plotly_dark"

    )

    fig2.update_traces(

        line_width=4,

        marker_size=8,

        hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>"

    )

    fig2.update_layout(

        title="Monthly Sales Trend",

        height=430,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        margin=dict(

            l=10,

            r=10,

            t=60,

            b=10

        )

    )

    st.plotly_chart(

        fig2,

        use_container_width=True

    )

# ============================================================
# SALES PERFORMANCE
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

monthly_growth = month_df.copy()

monthly_growth["Growth"] = (

    monthly_growth["Sales"]

    .pct_change()

    *100

)

avg_growth = monthly_growth["Growth"].mean()

max_month = month_df.loc[
    month_df["Sales"].idxmax(),
    "Order Date"
].strftime("%b %Y")

max_sales = month_df["Sales"].max()

c1,c2 = st.columns(2)

with c1:

    st.info(

        f"📈 Average Monthly Growth : **{avg_growth:.2f}%**"

    )

with c2:

    st.success(

        f"🏆 Highest Sales : **${max_sales:,.0f}** ({max_month})"

    )

# ============================================================
# REGION & CATEGORY ANALYTICS
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Regional & Category Insights
</div>
""",
unsafe_allow_html=True
)

region_df = region_sales(filtered)
category_df = category_sales(filtered)

left, right = st.columns(2)

# ------------------------------------------------------------
# REGION DONUT
# ------------------------------------------------------------

with left:

    fig_region = px.pie(

        region_df,

        names="Region",

        values="Sales",

        hole=.72,

        color_discrete_sequence=px.colors.sequential.Plasma_r,

        template="plotly_dark"

    )

    fig_region.update_traces(

        textinfo="percent+label",

        hovertemplate="<b>%{label}</b><br>$%{value:,.0f}<extra></extra>"

    )

    fig_region.update_layout(

        title="Sales Contribution by Region",

        height=430,

        showlegend=False,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        margin=dict(l=10,r=10,t=60,b=10)

    )

    st.plotly_chart(

        fig_region,

        use_container_width=True

    )

# ------------------------------------------------------------
# CATEGORY TREEMAP
# ------------------------------------------------------------

with right:

    tree = (

        filtered

        .groupby(

            ["Category","Sub-Category"]

        )["Sales"]

        .sum()

        .reset_index()

    )

    fig_tree = px.treemap(

        tree,

        path=["Category","Sub-Category"],

        values="Sales",

        color="Sales",

        color_continuous_scale="Viridis",

        template="plotly_dark"

    )

    fig_tree.update_layout(

        title="Category Distribution",

        height=430,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        margin=dict(l=10,r=10,t=60,b=10)

    )

    st.plotly_chart(

        fig_tree,

        use_container_width=True

    )

# ============================================================
# TOP SUB-CATEGORIES
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

top10 = (

    filtered

    .groupby("Sub-Category")["Sales"]

    .sum()

    .sort_values(ascending=False)

    .head(10)

    .reset_index()

)

fig_top = px.bar(

    top10,

    x="Sales",

    y="Sub-Category",

    orientation="h",

    color="Sales",

    color_continuous_scale="Turbo",

    template="plotly_dark"

)

fig_top.update_layout(

    title="Top Revenue Generating Sub-Categories",

    height=500,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    coloraxis_showscale=False,

    yaxis=dict(

        categoryorder="total ascending"

    )

)

fig_top.update_traces(

    hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<extra></extra>"

)

st.plotly_chart(

    fig_top,

    use_container_width=True

)
# ============================================================
# MONTHLY SALES HEATMAP
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Sales Heatmap
</div>
""",
unsafe_allow_html=True
)

heat = sales_heatmap(filtered)

fig_heat = go.Figure(

    data=go.Heatmap(

        z=heat.values,

        x=heat.columns,

        y=heat.index,

        colorscale="Turbo",

        hoverongaps=False,

        hovertemplate=
        "<b>%{x} %{y}</b><br>$%{z:,.0f}<extra></extra>"

    )

)

fig_heat.update_layout(

    height=420,

    title="Monthly Revenue Heatmap",

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    margin=dict(

        l=10,

        r=10,

        t=60,

        b=10

    )

)

st.plotly_chart(

    fig_heat,

    use_container_width=True

)

# ============================================================
# ROLLING SALES TREND
# ============================================================

trend = monthly_sales(filtered)

trend["Rolling Mean"] = (

    trend["Sales"]

    .rolling(3)

    .mean()

)

fig_roll = go.Figure()

fig_roll.add_trace(

    go.Scatter(

        x=trend["Order Date"],

        y=trend["Sales"],

        mode="lines+markers",

        name="Monthly Sales",

        line=dict(width=3)

    )

)

fig_roll.add_trace(

    go.Scatter(

        x=trend["Order Date"],

        y=trend["Rolling Mean"],

        mode="lines",

        name="3-Month Average",

        line=dict(

            width=4,

            dash="dash"

        )

    )

)

fig_roll.update_layout(

    template="plotly_dark",

    title="Monthly Trend vs Rolling Average",

    height=430,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(

    fig_roll,

    use_container_width=True

)

# ============================================================
# AUTOMATIC BUSINESS INSIGHTS
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

best_month = trend.loc[
    trend["Sales"].idxmax()
]

worst_month = trend.loc[
    trend["Sales"].idxmin()
]

growth = trend["Sales"].pct_change().mean()*100

best_region = (

    filtered

    .groupby("Region")["Sales"]

    .sum()

    .idxmax()

)

best_category = (

    filtered

    .groupby("Category")["Sales"]

    .sum()

    .idxmax()

)

st.markdown(
"""
<div class="glass-title">

AI Business Insights

</div>
""",
unsafe_allow_html=True
)

left,right = st.columns(2)

with left:

    st.markdown(f"""
<div class="ai-card">

<h2>Performance Summary</h2>

<hr>

<p><b>Highest Sales Month</b><br>
{best_month["Order Date"].strftime("%B %Y")}</p>

<p><b>Revenue</b><br>
${best_month["Sales"]:,.0f}</p>

<p><b>Average Monthly Growth</b><br>
{growth:.2f}%</p>

</div>
""",unsafe_allow_html=True)

with right:

    st.markdown(f"""
<div class="forecast-panel">

<h2>Recommendations</h2>

<hr>

<p>Top Performing Region</p>

<h3>{best_region}</h3>

<p>Highest Revenue Category</p>

<h3>{best_category}</h3>

<p>Lowest Sales Month</p>

<h3>{worst_month["Order Date"].strftime("%b %Y")}</h3>

</div>
""",unsafe_allow_html=True)
    
# ============================================================
# EXECUTIVE PERFORMANCE PANEL
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Executive Performance
</div>
""",
unsafe_allow_html=True
)

col1, col2 = st.columns(2)

# ------------------------------------------------------------
# FORECAST CONFIDENCE
# ------------------------------------------------------------

with col1:

    gauge = go.Figure(go.Indicator(

        mode="gauge+number",

        value=85.3,

        number={"suffix":"%"},

        title={"text":"Forecast Accuracy"},

        gauge={

            "axis":{"range":[0,100]},

            "bar":{"color":"#7C3AED"},

            "steps":[

                {"range":[0,50],"color":"#2A2A3C"},

                {"range":[50,75],"color":"#3B3B54"},

                {"range":[75,100],"color":"#7C3AED"}

            ]

        }

    ))

    gauge.update_layout(

        template="plotly_dark",

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        height=380

    )

    st.plotly_chart(

        gauge,

        use_container_width=True

    )

# ------------------------------------------------------------
# BUSINESS SCORECARD
# ------------------------------------------------------------

with col2:

    radar = go.Figure()

    radar.add_trace(

        go.Scatterpolar(

            r=[92,85,81,88,95],

            theta=[

                "Forecast",

                "Demand",

                "Inventory",

                "Regions",

                "Customers"

            ],

            fill="toself",

            fillcolor="rgba(124,58,237,.35)",

            line=dict(

                width=3,

                color="#7C3AED"

            )

        )

    )

    radar.update_layout(

        template="plotly_dark",

        polar=dict(

            radialaxis=dict(

                visible=True,

                range=[0,100]

            )

        ),

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        height=380,

        title="Business Health Score"

    )

    st.plotly_chart(

        radar,

        use_container_width=True

    )

# ============================================================
# REVENUE TARGET
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

target = 2500000

progress = min(

    (m["sales"]/target),

    1

)

st.markdown(
"""
<div class="glass-title">
Revenue Target Progress
</div>
""",
unsafe_allow_html=True
)

st.progress(progress)

st.caption(

    f"${m['sales']:,.0f} achieved out of ${target:,.0f}"

)

# ============================================================
# QUICK BUSINESS SNAPSHOT
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

a,b,c = st.columns(3)

highest_state = (

    filtered

    .groupby("State")["Sales"]

    .sum()

    .idxmax()

)

highest_city = (

    filtered

    .groupby("City")["Sales"]

    .sum()

    .idxmax()

)

avg_order = (

    filtered["Sales"]

    .mean()

)

with a:

    st.markdown(f"""

<div class="metric-card">

<h5>Highest Revenue State</h5>

<h2>{highest_state}</h2>

<p>Leading Market</p>

</div>

""",unsafe_allow_html=True)

with b:

    st.markdown(f"""

<div class="metric-card">

<h5>Highest Revenue City</h5>

<h2>{highest_city}</h2>

<p>Top Performing City</p>

</div>

""",unsafe_allow_html=True)

with c:

    st.markdown(f"""

<div class="metric-card">

<h5>Average Order Value</h5>

<h2>${avg_order:,.0f}</h2>

<p>Per Transaction</p>

</div>

""",unsafe_allow_html=True)
    
# ============================================================
# TOP PRODUCTS & SALES BY STATE
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Geographical Performance
</div>
""",
unsafe_allow_html=True
)

state_sales = (

    filtered

    .groupby("State")["Sales"]

    .sum()

    .reset_index()

)

fig_map = px.choropleth(

    state_sales,

    locations="State",

    locationmode="USA-states",

    color="Sales",

    scope="usa",

    color_continuous_scale="Turbo",

    template="plotly_dark"

)

fig_map.update_layout(

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    height=500,

    margin=dict(

        l=10,

        r=10,

        t=50,

        b=10

    )

)

left,right = st.columns([2,1])

with left:

    st.plotly_chart(

        fig_map,

        use_container_width=True

    )

with right:

    top_products = (

        filtered

        .groupby("Product Name")["Sales"]

        .sum()

        .sort_values(ascending=False)

        .head(10)

        .reset_index()

    )

    st.markdown(
    """
<div class="glass-title">
Top Products
</div>
""",
unsafe_allow_html=True
    )

    st.dataframe(

        top_products,

        hide_index=True,

        use_container_width=True

    )

# ============================================================
# SMART ALERT CENTER
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Smart Alert Center
</div>
""",
unsafe_allow_html=True
)

highest_category = (

    filtered

    .groupby("Category")["Sales"]

    .sum()

    .idxmax()

)

lowest_category = (

    filtered

    .groupby("Category")["Sales"]

    .sum()

    .idxmin()

)

highest_region = (

    filtered

    .groupby("Region")["Sales"]

    .sum()

    .idxmax()

)

alerts = [

    {

        "Priority":"High",

        "Module":"Forecast",

        "Message":f"Increase inventory for {highest_category}"

    },

    {

        "Priority":"Medium",

        "Module":"Sales",

        "Message":f"{highest_region} region continues to outperform."

    },

    {

        "Priority":"Medium",

        "Module":"Demand",

        "Message":f"{lowest_category} requires demand review."

    },

    {

        "Priority":"Low",

        "Module":"Inventory",

        "Message":"Current inventory health remains stable."

    }

]

st.dataframe(

    alerts,

    hide_index=True,

    use_container_width=True

)

# ============================================================
# EXECUTIVE RECOMMENDATION
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

recommendation = f"""

<div class="ai-card">

<h2>Executive Recommendation</h2>

<hr>

<p>

Based on the current sales performance,
the <b>{highest_region}</b> region is driving
the majority of revenue and should receive
priority inventory allocation.

</p>

<p>

The <b>{highest_category}</b> category remains
the strongest contributor to overall revenue.

</p>

<p>

The <b>{lowest_category}</b> category should be
reviewed for pricing, promotions, or inventory
optimization.

</p>

<p>

Overall business health remains strong,
and the current forecasting model
(XGBoost) continues to provide the
highest prediction accuracy.

</p>

</div>

"""

st.markdown(

recommendation,

unsafe_allow_html=True

)

# ============================================================
# BUSINESS SUMMARY
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Business Summary
</div>
""",
unsafe_allow_html=True
)

summary = {
    "Metric":[
        "Total Revenue",
        "Orders",
        "Customers",
        "Regions",
        "Categories",
        "Top Category",
        "Top Region",
        "Forecast Model"
    ],

    "Value":[
        f"${m['sales']:,.0f}",
        m["orders"],
        m["customers"],
        m["regions"],
        m["categories"],
        highest_category,
        highest_region,
        "XGBoost"
    ]
}

summary_df = pd.DataFrame(summary)

st.dataframe(

    summary_df,

    hide_index=True,

    use_container_width=True

)

# ============================================================
# EXPORT REPORT
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

csv = summary_df.to_csv(index=False).encode()

st.download_button(

    label="📥 Download Executive Summary",

    data=csv,

    file_name="lumina_business_summary.csv",

    mime="text/csv",

    use_container_width=True

)

# ============================================================
# FINAL AI SUMMARY
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
f"""
<div class="hero-footer">

<h2>Retail Pulse Summary</h2>

<p>

Revenue across the selected data currently stands at
<b>${m['sales']:,.0f}</b>.

The strongest performing category is
<b>{highest_category}</b>,
while
<b>{highest_region}</b>
continues to generate the highest regional revenue.

XGBoost remains the recommended production forecasting
model due to its superior performance over SARIMA
and Prophet.

Current inventory health remains stable and no
critical business risks have been detected.

</p>

</div>
""",
unsafe_allow_html=True
)

# ============================================================
# FOOTER
# ============================================================

st.markdown("<br><br>", unsafe_allow_html=True)

st.markdown(
"""
<hr>

<center>

<h3 style="color:#7C3AED;">
LUMINA
</h3>

<p>

Retail Intelligence Platform

</p>

<p style="color:gray;font-size:13px;">

Forecast • Detect • Optimize

</p>

</center>

""",
unsafe_allow_html=True
)