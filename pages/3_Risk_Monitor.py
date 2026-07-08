import streamlit as st
import pandas as pd
import numpy as np

import plotly.express as px
import plotly.graph_objects as go

from sklearn.ensemble import IsolationForest

from scipy.stats import zscore

from utils.data_loader import load_data

# ======================================================
# PAGE CONFIG
# ======================================================

st.set_page_config(

    page_title="Anomaly Report",

    page_icon="🚨",

    layout="wide"

)

# ======================================================
# CSS
# ======================================================

with open("assets/style.css") as f:

    st.markdown(

        f"<style>{f.read()}</style>",

        unsafe_allow_html=True

    )

# ======================================================
# DATA
# ======================================================

df = load_data()

weekly = (

    df

    .groupby(

        pd.Grouper(

            key="Order Date",

            freq="W"

        )

    )["Sales"]

    .sum()

    .reset_index()

)

weekly.columns = [

    "Date",

    "Sales"

]

# ======================================================
# HERO
# ======================================================

st.markdown("""

<div class="hero">

<div>

<h1>Anomaly Report</h1>

<p>

AI Based Sales Monitoring

</p>

</div>

<div>

<h3>

Isolation Forest

</h3>

</div>

</div>

""",

unsafe_allow_html=True
)

# ======================================================
# ISOLATION FOREST
# ======================================================

iso = IsolationForest(

    contamination=0.05,

    random_state=42

)

weekly["Isolation"] = iso.fit_predict(

    weekly[["Sales"]]

)

weekly["Isolation"] = (

    weekly["Isolation"]

    == -1

)

# ======================================================
# Z SCORE
# ======================================================

weekly["ZScore"] = np.abs(

    zscore(

        weekly["Sales"]

    )

)

weekly["Z_Anomaly"] = (

    weekly["ZScore"] > 2

)
# ======================================================
# ISOLATION FOREST CHART
# ======================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Isolation Forest Detection
</div>
""",
unsafe_allow_html=True
)

fig = go.Figure()

fig.add_trace(

    go.Scatter(

        x=weekly["Date"],

        y=weekly["Sales"],

        mode="lines",

        name="Weekly Sales",

        line=dict(

            color="#38BDF8",

            width=3

        )

    )

)

iso_points = weekly[weekly["Isolation"]]

fig.add_trace(

    go.Scatter(

        x=iso_points["Date"],

        y=iso_points["Sales"],

        mode="markers",

        name="Anomaly",

        marker=dict(

            color="#EF4444",

            size=12,

            symbol="diamond"

        )

    )

)

fig.update_layout(

    template="plotly_dark",

    height=500,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    hovermode="x unified"

)

st.plotly_chart(

    fig,

    use_container_width=True

)

# ======================================================
# Z SCORE CHART
# ======================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Z-Score Detection
</div>
""",
unsafe_allow_html=True
)

fig2 = go.Figure()

fig2.add_trace(

    go.Scatter(

        x=weekly["Date"],

        y=weekly["Sales"],

        mode="lines",

        name="Weekly Sales",

        line=dict(

            color="#22C55E",

            width=3

        )

    )

)

z_points = weekly[weekly["Z_Anomaly"]]

fig2.add_trace(

    go.Scatter(

        x=z_points["Date"],

        y=z_points["Sales"],

        mode="markers",

        name="Z-Score",

        marker=dict(

            color="#F97316",

            size=12,

            symbol="x"

        )

    )

)

fig2.update_layout(

    template="plotly_dark",

    height=500,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    hovermode="x unified"

)

st.plotly_chart(

    fig2,

    use_container_width=True
)

# ======================================================
# COUNTS
# ======================================================

c1, c2 = st.columns(2)

with c1:

    st.metric(

        "Isolation Forest",

        int(weekly["Isolation"].sum())

    )

with c2:

    st.metric(

        "Z-Score",

        int(weekly["Z_Anomaly"].sum())

    )
# ======================================================
# ANOMALY TABLES
# ======================================================

st.markdown("<br>", unsafe_allow_html=True)

left, right = st.columns(2)

with left:

    st.markdown(
    """
<div class="glass-title">
Isolation Forest Anomalies
</div>
""",
    unsafe_allow_html=True
    )

    iso_table = weekly.loc[
        weekly["Isolation"],
        ["Date", "Sales"]
    ].copy()

    iso_table["Date"] = iso_table["Date"].dt.strftime("%d-%b-%Y")

    st.dataframe(

        iso_table,

        hide_index=True,

        use_container_width=True

    )

with right:

    st.markdown(
    """
<div class="glass-title">
Z-Score Anomalies
</div>
""",
    unsafe_allow_html=True
    )

    z_table = weekly.loc[
        weekly["Z_Anomaly"],
        ["Date", "Sales", "ZScore"]
    ].copy()

    z_table["Date"] = z_table["Date"].dt.strftime("%d-%b-%Y")

    z_table["ZScore"] = z_table["ZScore"].round(2)

    st.dataframe(

        z_table,

        hide_index=True,

        use_container_width=True

    )

# ======================================================
# METHOD COMPARISON
# ======================================================

common = weekly[
    weekly["Isolation"] & weekly["Z_Anomaly"]
].shape[0]

only_iso = weekly[
    weekly["Isolation"] & ~weekly["Z_Anomaly"]
].shape[0]

only_z = weekly[
    ~weekly["Isolation"] & weekly["Z_Anomaly"]
].shape[0]

comparison = pd.DataFrame({

    "Metric":[

        "Common Anomalies",

        "Isolation Only",

        "Z-Score Only"

    ],

    "Count":[

        common,

        only_iso,

        only_z

    ]

})

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Method Comparison
</div>
""",
unsafe_allow_html=True
)

st.dataframe(

    comparison,

    hide_index=True,

    use_container_width=True

)

# ======================================================
# AI INTERPRETATION
# ======================================================

st.markdown("<br>", unsafe_allow_html=True)

if common > 0:

    verdict = (
        "Both methods agree on several anomalies, "
        "which increases confidence that these weeks "
        "represent genuine unusual sales activity."
    )

else:

    verdict = (
        "The two methods identify different weeks because "
        "Isolation Forest detects unusual patterns while "
        "Z-Score focuses only on extreme statistical values."
    )

st.markdown(

f"""
<div class="ai-card">

<h2>AI Interpretation</h2>

<hr>

<p>

Isolation Forest detected
<b>{int(weekly["Isolation"].sum())}</b>
anomalous weeks.

</p>

<p>

Z-Score detected
<b>{int(weekly["Z_Anomaly"].sum())}</b>
anomalous weeks.

</p>

<p>

{verdict}

</p>

<p>

Business Recommendation:

Investigate promotional campaigns,
seasonal events, inventory shortages,
pricing changes, or unexpected demand
during the highlighted weeks.

</p>

</div>

""",

unsafe_allow_html=True

)
# ======================================================
# DOWNLOAD ANOMALY REPORT
# ======================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Export Report
</div>
""",
unsafe_allow_html=True
)

export_df = weekly.copy()

export_df["Isolation Forest"] = export_df["Isolation"]
export_df["Z-Score Anomaly"] = export_df["Z_Anomaly"]

export_df = export_df[[
    "Date",
    "Sales",
    "Isolation Forest",
    "Z-Score Anomaly",
    "ZScore"
]]

csv = export_df.to_csv(index=False).encode("utf-8")

st.download_button(

    "📥 Download Anomaly Report",

    data=csv,

    file_name="anomaly_report.csv",

    mime="text/csv",

    use_container_width=True

)

# ======================================================
# EXECUTIVE SUMMARY
# ======================================================

st.markdown("<br>", unsafe_allow_html=True)

highest_sale = weekly.loc[
    weekly["Sales"].idxmax(),
    "Sales"
]

highest_date = weekly.loc[
    weekly["Sales"].idxmax(),
    "Date"
].strftime("%d %b %Y")

summary = pd.DataFrame({

    "Metric":[

        "Isolation Forest Anomalies",

        "Z-Score Anomalies",

        "Common Anomalies",

        "Highest Weekly Sales",

        "Peak Week"

    ],

    "Value":[

        int(weekly["Isolation"].sum()),

        int(weekly["Z_Anomaly"].sum()),

        common,

        f"${highest_sale:,.2f}",

        highest_date

    ]

})

st.dataframe(

    summary,

    hide_index=True,

    use_container_width=True

)

# ======================================================
# FOOTER
# ======================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
f"""
<div class="hero-footer">

<h2>Risk Monitor Summary</h2>

<p>

The monitoring system identified
<b>{int(weekly["Isolation"].sum())}</b>
potential anomalies using Isolation Forest and
<b>{int(weekly["Z_Anomaly"].sum())}</b>
using Z-Score analysis.

The agreement between both techniques helps
prioritize the most significant weeks for
business investigation.

These anomalies may correspond to seasonal
sales events, promotional campaigns,
inventory shortages, or unusual customer demand.

</p>

</div>

""",
unsafe_allow_html=True
)

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<center>

<h3 style="color:#7C3AED;">
Risk Monitor
</h3>

<p style="color:#94A3B8;">

Isolation Forest • Z-Score • Streamlit

</p>

</center>
""",
unsafe_allow_html=True
)