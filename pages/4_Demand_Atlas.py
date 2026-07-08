import streamlit as st
import pandas as pd
import numpy as np

import plotly.express as px
import plotly.graph_objects as go

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

from utils.data_loader import load_data

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(

    page_title="Demand Atlas",

    page_icon="📦",

    layout="wide"

)

# =====================================================
# CSS
# =====================================================

with open("assets/style.css") as f:

    st.markdown(

        f"<style>{f.read()}</style>",

        unsafe_allow_html=True

    )

# =====================================================
# LOAD DATA
# =====================================================

df = load_data()

# =====================================================
# HERO
# =====================================================

st.markdown("""

<div class="hero">

<div>

<h1>Demand Atlas</h1>

<p>

AI Product Segmentation

</p>

</div>

<div>

<h3>

K-Means Clustering

</h3>

</div>

</div>

""",

unsafe_allow_html=True)

# =====================================================
# FEATURE ENGINEERING
# =====================================================

yearly = (

    df

    .groupby(

        [

            "Sub-Category",

            df["Order Date"].dt.year

        ]

    )["Sales"]

    .sum()

    .reset_index()

)

pivot = yearly.pivot(

    index="Sub-Category",

    columns="Order Date",

    values="Sales"

).fillna(0)

growth = (

    (pivot.iloc[:, -1] - pivot.iloc[:, 0])

    / (pivot.iloc[:, 0] + 1)

) * 100

monthly = (

    df

    .groupby(

        [

            "Sub-Category",

            pd.Grouper(

                key="Order Date",

                freq="ME"

            )

        ]

    )["Sales"]

    .sum()

    .reset_index()

)

volatility = (

    monthly

    .groupby("Sub-Category")["Sales"]

    .std()

)

summary = (

    df

    .groupby("Sub-Category")

    .agg(

        TotalSales=("Sales","sum"),

        AvgOrderValue=("Sales","mean")

    )

)

summary["GrowthRate"] = growth

summary["Volatility"] = volatility

summary = summary.fillna(0)

# =====================================================
# SCALE FEATURES
# =====================================================

features = summary[[

    "TotalSales",

    "GrowthRate",

    "Volatility",

    "AvgOrderValue"

]]

scaler = StandardScaler()

scaled = scaler.fit_transform(features)
# =====================================================
# ELBOW METHOD
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown("""
<div class="glass-title">
Optimal Number of Clusters
</div>
""", unsafe_allow_html=True)

inertia = []

for k in range(1, 9):

    km = KMeans(

        n_clusters=k,

        random_state=42,

        n_init=10

    )

    km.fit(scaled)

    inertia.append(km.inertia_)

fig = px.line(

    x=list(range(1, 9)),

    y=inertia,

    markers=True,

    labels={

        "x":"Number of Clusters",

        "y":"Inertia"

    },

    template="plotly_dark"

)

fig.update_traces(

    line=dict(

        width=4,

        color="#7C3AED"

    ),

    marker=dict(size=10)

)

fig.update_layout(

    height=420,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(

    fig,

    use_container_width=True

)

# =====================================================
# KMEANS
# =====================================================

kmeans = KMeans(

    n_clusters=4,

    random_state=42,

    n_init=10

)

summary["Cluster"] = kmeans.fit_predict(scaled)

# =====================================================
# PCA
# =====================================================

pca = PCA(n_components=2)

components = pca.fit_transform(scaled)

summary["PC1"] = components[:,0]

summary["PC2"] = components[:,1]

cluster_names = {

    0:"High Volume",

    1:"Growing Demand",

    2:"Stable Products",

    3:"Volatile Products"

}

summary["Segment"] = summary["Cluster"].map(cluster_names)

# =====================================================
# PCA VISUALIZATION
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown("""
<div class="glass-title">
Demand Segments
</div>
""", unsafe_allow_html=True)

fig = px.scatter(

    summary.reset_index(),

    x="PC1",

    y="PC2",

    color="Segment",

    hover_name="Sub-Category",

    size="TotalSales",

    template="plotly_dark"

)

fig.update_layout(

    height=600,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(

    fig,

    use_container_width=True

)
# =====================================================
# CLUSTER SUMMARY
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown("""
<div class="glass-title">
Cluster Summary
</div>
""", unsafe_allow_html=True)

display = summary.reset_index()[[
    "Sub-Category",
    "Segment",
    "TotalSales",
    "GrowthRate",
    "Volatility",
    "AvgOrderValue"
]]

display["TotalSales"] = display["TotalSales"].round(2)
display["GrowthRate"] = display["GrowthRate"].round(2)
display["Volatility"] = display["Volatility"].round(2)
display["AvgOrderValue"] = display["AvgOrderValue"].round(2)

st.dataframe(

    display,

    hide_index=True,

    use_container_width=True

)

# =====================================================
# SEGMENT COUNTS
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

segment_count = (

    summary["Segment"]

    .value_counts()

    .reset_index()

)

segment_count.columns = [

    "Segment",

    "Products"

]

fig = px.bar(

    segment_count,

    x="Segment",

    y="Products",

    color="Segment",

    template="plotly_dark",

    text="Products"

)

fig.update_layout(

    height=420,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    showlegend=False

)

st.plotly_chart(

    fig,

    use_container_width=True

)

# =====================================================
# STOCKING STRATEGY
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(f"""

<div class="ai-card">

<h2>Inventory Recommendations</h2>

<hr>

<h4>📦 High Volume</h4>

<p>
Maintain high inventory levels and prioritize
continuous replenishment to avoid stockouts.
</p>

<h4>📈 Growing Demand</h4>

<p>
Increase inventory gradually and monitor
future demand trends closely.
</p>

<h4>⚖ Stable Products</h4>

<p>
Keep safety stock at moderate levels with
regular inventory reviews.
</p>

<h4>⚠ Volatile Products</h4>

<p>
Avoid overstocking. Replenish based on
recent demand patterns and monitor frequently.
</p>

</div>

""",

unsafe_allow_html=True
)
# =====================================================
# DOWNLOAD CLUSTER DATA
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Export Cluster Report
</div>
""",
unsafe_allow_html=True
)

export = summary.reset_index()

csv = export.to_csv(index=False).encode("utf-8")

st.download_button(

    label="📥 Download Cluster Report",

    data=csv,

    file_name="demand_segments.csv",

    mime="text/csv",

    use_container_width=True

)

# =====================================================
# EXECUTIVE SUMMARY
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

best_segment = (

    summary["Segment"]

    .value_counts()

    .idxmax()

)

best_product = (

    summary["TotalSales"]

    .idxmax()

)

summary_df = pd.DataFrame({

    "Metric":[

        "Number of Segments",

        "Largest Segment",

        "Top Performing Sub-Category",

        "Average Growth Rate",

        "Average Volatility"

    ],

    "Value":[

        summary["Segment"].nunique(),

        best_segment,

        best_product,

        f"{summary['GrowthRate'].mean():.2f}%",

        f"{summary['Volatility'].mean():,.2f}"

    ]

})

st.dataframe(

    summary_df,

    hide_index=True,

    use_container_width=True

)

# =====================================================
# FINAL INSIGHTS
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(

f"""

<div class="hero-footer">

<h2>Demand Atlas Summary</h2>

<p>

The K-Means clustering model segmented all product
sub-categories into four meaningful demand groups.

The largest segment is
<b>{best_segment}</b>,
indicating the dominant inventory behavior within the dataset.

The highest-performing sub-category is
<b>{best_product}</b>,
making it a priority for inventory planning and replenishment.

These segments can support smarter inventory allocation,
reduce stockouts, and improve demand-driven decision making.

</p>

</div>

""",

unsafe_allow_html=True

)

# =====================================================
# FOOTER
# =====================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<center>

<h3 style="color:#7C3AED;">
Demand Atlas
</h3>

<p style="color:#94A3B8;">

K-Means • PCA • Streamlit

</p>

</center>
""",
unsafe_allow_html=True
)