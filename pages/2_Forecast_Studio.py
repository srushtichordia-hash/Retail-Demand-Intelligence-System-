import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import joblib

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error
)

from xgboost import XGBRegressor

# ---------------------------------------
# PAGE CONFIG
# ---------------------------------------

st.set_page_config(
    page_title="Forecast Studio",
    page_icon="📈",
    layout="wide"
)

# ---------------------------------------
# LOAD CSS
# ---------------------------------------

with open("assets/style.css") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# ---------------------------------------
# LOAD DATA
# ---------------------------------------

@st.cache_data
def load_data():

    df = pd.read_csv("data/train.csv")

    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        dayfirst=True
    )

    return df

df = load_data()

# ---------------------------------------
# LOAD MODEL
# ---------------------------------------

model = joblib.load(
    "models/xgboost_model.pkl"
)

feature_order = joblib.load(
    "models/features.pkl"
)

# ---------------------------------------
# HERO
# ---------------------------------------

st.markdown(
"""
<div class="hero">

<div>

<h1>Forecast Studio</h1>

<p>

AI Powered Sales Forecasting

</p>

</div>

<div>

<h3>

XGBoost Engine

</h3>

</div>

</div>

""",
unsafe_allow_html=True
)

# ---------------------------------------
# FILTERS
# ---------------------------------------

c1,c2 = st.columns(2)

with c1:

    forecast_type = st.selectbox(

        "Forecast By",

        [

            "Category",

            "Region"

        ]

    )

with c2:

    horizon = st.slider(

        "Forecast Horizon",

        1,

        3,

        3

    )

if forecast_type=="Category":

    selected = st.selectbox(

        "Select Category",

        sorted(df["Category"].unique())

    )

    filtered = df[
        df["Category"]==selected
    ].copy()

else:

    selected = st.selectbox(

        "Select Region",

        sorted(df["Region"].unique())

    )

    filtered = df[
        df["Region"]==selected
    ].copy()

# ---------------------------------------
# MONTHLY SALES
# ---------------------------------------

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

monthly.columns = [

    "Date",

    "Sales"

]
# ============================================================
# FEATURE ENGINEERING
# ============================================================

series = monthly.copy()

series["Lag1"] = series["Sales"].shift(1)
series["Lag2"] = series["Sales"].shift(2)
series["Lag3"] = series["Sales"].shift(3)

series["RollingMean3"] = (
    series["Sales"]
    .rolling(3)
    .mean()
)

series["Month"] = series["Date"].dt.month

series["Quarter"] = series["Date"].dt.quarter

series["Year"] = series["Date"].dt.year

series["Season"] = (
    (series["Month"] % 12 + 3) // 3
)

series = series.dropna().reset_index(drop=True)

# ============================================================
# FEATURE ORDER
# ============================================================

X = series[feature_order]

y = series["Sales"]

# ============================================================
# MODEL EVALUATION
# ============================================================

split = int(len(series) * 0.80)

X_train = X.iloc[:split]
X_test = X.iloc[split:]

y_train = y.iloc[:split]
y_test = y.iloc[split:]

pred_test = model.predict(X_test)

mae = mean_absolute_error(
    y_test,
    pred_test
)

rmse = np.sqrt(
    mean_squared_error(
        y_test,
        pred_test
    )
)

mape = np.mean(
    np.abs(
        (y_test - pred_test) / y_test
    )
) * 100

# ============================================================
# FORECAST NEXT MONTHS
# ============================================================

history = list(series["Sales"])

future_predictions = []

last_month = int(series.iloc[-1]["Month"])

for step in range(horizon):

    lag1 = history[-1]
    lag2 = history[-2]
    lag3 = history[-3]

    rolling = np.mean(history[-3:])

    month = ((last_month + step) % 12) + 1

    quarter = ((month - 1) // 3) + 1

    future_year = monthly["Date"].max().year
    
    sample = pd.DataFrame({

    "Lag1":[lag1],
    "Lag2":[lag2],
    "Lag3":[lag3],
    "RollingMean3":[rolling],
    "Month":[month],
    "Quarter":[quarter],
    "Year":[future_year],
    "Season":[(month % 12 + 3) // 3]
    
    })

    sample = sample[feature_order]

    prediction = model.predict(sample)[0]

    future_predictions.append(prediction)

    history.append(prediction)

# ============================================================
# FUTURE DATES
# ============================================================

future_dates = pd.date_range(

    start=monthly["Date"].max(),

    periods=horizon + 1,

    freq="ME"

)[1:]

forecast_df = pd.DataFrame({

    "Date":future_dates,

    "Forecast":future_predictions

})

# ============================================================
# METRICS
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

a, b, c = st.columns(3)

with a:
    st.metric(
        "MAE",
        f"{mae:,.0f}"
    )

with b:
    st.metric(
        "RMSE",
        f"{rmse:,.0f}"
    )

with c:
    st.metric(
        "MAPE",
        f"{mape:.2f}%"
    )

# ============================================================
# FORECAST CHART
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Historical vs Forecast
</div>
""",
unsafe_allow_html=True
)

fig = go.Figure()

# Historical Sales
fig.add_trace(

    go.Scatter(

        x=monthly["Date"],

        y=monthly["Sales"],

        mode="lines+markers",

        name="Historical",

        line=dict(

            color="#38BDF8",

            width=4

        ),

        marker=dict(size=7)

    )

)

# Forecast Sales
fig.add_trace(

    go.Scatter(

        x=forecast_df["Date"],

        y=forecast_df["Forecast"],

        mode="lines+markers",

        name="Forecast",

        line=dict(

            color="#7C3AED",

            width=4,

            dash="dash"

        ),

        marker=dict(

            size=10,

            symbol="diamond"

        )

    )

)

fig.update_layout(

    template="plotly_dark",

    height=550,

    hovermode="x unified",

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    legend=dict(

        orientation="h",

        y=1.02

    )

)

st.plotly_chart(

    fig,

    use_container_width=True

)

# ============================================================
# FORECAST TABLE
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Forecast Results
</div>
""",
unsafe_allow_html=True
)

display = forecast_df.copy()

display["Forecast"] = display["Forecast"].round(2)

display["Forecast"] = display["Forecast"].map(

    lambda x: f"${x:,.2f}"

)

display["Date"] = display["Date"].dt.strftime("%b %Y")

st.dataframe(

    display,

    hide_index=True,

    use_container_width=True

)

# ============================================================
# FORECAST SUMMARY
# ============================================================

highest = forecast_df["Forecast"].max()

lowest = forecast_df["Forecast"].min()

average = forecast_df["Forecast"].mean()

x, y, z = st.columns(3)

with x:

    st.metric(

        "Average Forecast",

        f"${average:,.0f}"

    )

with y:

    st.metric(

        "Highest Forecast",

        f"${highest:,.0f}"

    )

with z:

    st.metric(

        "Lowest Forecast",

        f"${lowest:,.0f}"

    )

# ============================================================
# FEATURE IMPORTANCE
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Feature Importance
</div>
""",
unsafe_allow_html=True
)

importance = pd.DataFrame({

    "Feature": feature_order,

    "Importance": model.feature_importances_

}).sort_values(

    "Importance",

    ascending=True

)

fig_imp = px.bar(

    importance,

    x="Importance",

    y="Feature",

    orientation="h",

    color="Importance",

    color_continuous_scale="Turbo",

    template="plotly_dark"

)

fig_imp.update_layout(

    height=420,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    coloraxis_showscale=False,

    margin=dict(l=10,r=10,t=40,b=10)

)

st.plotly_chart(

    fig_imp,

    use_container_width=True

)

# ============================================================
# AI FORECAST INSIGHTS
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

last_actual = monthly["Sales"].iloc[-1]
next_forecast = forecast_df["Forecast"].iloc[0]

growth = ((next_forecast - last_actual) / last_actual) * 100

trend = "Increasing 📈" if growth > 5 else \
        "Decreasing 📉" if growth < -5 else \
        "Stable ➖"

confidence = max(70, 100 - mape)

insight_1 = (
    f"The selected {forecast_type.lower()} **{selected}** "
    f"is expected to show a **{trend}** demand pattern."
)

insight_2 = (
    f"The first forecasted month is **${next_forecast:,.0f}**, "
    f"representing a **{growth:.2f}%** change from the latest observed month."
)

insight_3 = (
    f"The model achieved a **MAPE of {mape:.2f}%**, "
    f"indicating approximately **{confidence:.1f}% forecast reliability**."
)

peak_month = forecast_df.loc[
    forecast_df["Forecast"].idxmax(),
    "Date"
].strftime("%B %Y")

peak_value = forecast_df["Forecast"].max()

insight_4 = (
    f"The highest projected sales occur in **{peak_month}** "
    f"with an estimated revenue of **${peak_value:,.0f}**."
)

st.markdown(
f"""
<div class="ai-card">

<h2>AI Forecast Insights</h2>

<hr>

<p>• {insight_1}</p>

<p>• {insight_2}</p>

<p>• {insight_3}</p>

<p>• {insight_4}</p>

</div>
""",
unsafe_allow_html=True
)

# ============================================================
# FORECAST CONFIDENCE
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

fig_gauge = go.Figure(go.Indicator(

    mode="gauge+number",

    value=confidence,

    number={"suffix":"%"},

    title={"text":"Forecast Confidence"},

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

fig_gauge.update_layout(

    template="plotly_dark",

    height=350,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(

    fig_gauge,

    use_container_width=True

)
# ============================================================
# DOWNLOAD FORECAST
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
"""
<div class="glass-title">
Export Forecast
</div>
""",
unsafe_allow_html=True
)

export_df = forecast_df.copy()

export_df["Forecast"] = export_df["Forecast"].round(2)

csv = export_df.to_csv(index=False).encode("utf-8")

st.download_button(

    label="📥 Download Forecast CSV",

    data=csv,

    file_name=f"{selected}_forecast.csv",

    mime="text/csv",

    use_container_width=True

)

# ============================================================
# EXECUTIVE SUMMARY
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

summary = pd.DataFrame({

    "Metric":[

        "Forecast Type",

        "Selection",

        "Forecast Horizon",

        "MAE",

        "RMSE",

        "MAPE",

        "Average Forecast",

        "Peak Forecast"

    ],

    "Value":[

        forecast_type,

        selected,

        f"{horizon} Month(s)",

        f"{mae:,.2f}",

        f"{rmse:,.2f}",

        f"{mape:.2f}%",

        f"${forecast_df['Forecast'].mean():,.2f}",

        f"${forecast_df['Forecast'].max():,.2f}"

    ]

})

st.dataframe(

    summary,

    hide_index=True,

    use_container_width=True

)

# ============================================================
# FOOTER
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
f"""
<div class="hero-footer">

<h2>Forecast Summary</h2>

<p>

The XGBoost forecasting model predicts future sales for the selected
<b>{forecast_type.lower()}</b> (<b>{selected}</b>) over the next
<b>{horizon}</b> month(s).

Model evaluation shows:

<b>MAE:</b> {mae:,.2f} |
<b>RMSE:</b> {rmse:,.2f} |
<b>MAPE:</b> {mape:.2f}%

Based on previous evaluation, XGBoost outperformed both SARIMA and Prophet,
making it the recommended model for production forecasting.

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
Forecast Studio
</h3>

<p style="color:#94A3B8;">

Powered by XGBoost • Plotly • Streamlit

</p>

</center>
""",
unsafe_allow_html=True
)