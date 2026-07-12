# 📊 Retail Demand Intelligence System — Forecasting, Anomaly Detection & Demand Segmentation

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-ML-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/status-active-brightgreen)

An AI-powered Retail Analytics platform that combines **sales forecasting**, **anomaly detection**, and **product demand segmentation** to help businesses make data-driven inventory and demand planning decisions.

Live Project Link : https://lumina-retail-intelligence.streamlit.app/

![Dashboard Screenshot](charts/Dashboard.png)

---

# Table of Contents

- Features
- Folder Structure
- Installation
- Dataset
- Project Workflow
- Forecasting Models
- Anomaly Detection
- Demand Segmentation
- Interactive Dashboard
- Results
- Future Work
- Technologies Used
- License
- Author

---

# Features

- 📈 Sales forecasting using **SARIMA**, **Prophet**, and **XGBoost**
- 🏆 Automatic selection of the best forecasting model based on evaluation metrics
- 🚨 Weekly anomaly detection using:
  - Isolation Forest
  - Z-Score Analysis
- 📦 Product demand segmentation using K-Means Clustering
- 📊 Interactive Streamlit dashboard with premium UI
- 🌍 Sales analytics by Region and Category
- 📉 Monthly and yearly sales trend analysis
- 📌 Inventory recommendations for different demand segments
- 📥 Downloadable reports directly from the dashboard

---

# Folder Structure

```text
.
├── app.py
├── requirements.txt
├── README.md
│
├── assets/
│   ├── style.css
│   └── dashboard.png
│
├── data/
│   └── train.csv
│
├── models/
│   ├── xgboost_model.pkl
│   └── features.pkl
│
├── notebooks/
│   └── analysis.ipynb
│
├── outputs/
│   ├── forecasts/
│   ├── anomalies/
│   └── clusters/
│
├── pages/
│   ├── 1_Command_Center.py
│   ├── 2_Forecast_Studio.py
│   ├── 3_Risk_Monitor.py
│   ├── 4_Demand_Atlas.py
│   └── 5_About.py
│
├── utils/
│   └── data_loader.py
│
└── LICENSE
```

---

# Installation

```bash
git clone https://github.com/YOUR_USERNAME/Retail-Demand-Intelligence-System.git

cd Retail-Demand-Intelligence-System

python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Run the application

```bash
streamlit run app.py
```

---

# Dataset

This project uses the **Superstore Sales Dataset**, which contains historical retail transaction records including:

- Order Date
- Sales
- Category
- Sub-Category
- Region
- State
- Customer
- Product
- Quantity
- Discount
- Profit

The data is aggregated at weekly and monthly levels for forecasting and demand analysis.

---

# Project Workflow

```
Raw Sales Data
        │
        ▼
Data Cleaning & Feature Engineering
        │
        ├───────────────┐
        ▼               ▼
Forecasting      Anomaly Detection
        │               │
        ▼               ▼
Demand Segmentation (K-Means)
        │
        ▼
Interactive Streamlit Dashboard
```

---

# Forecasting Models

Three forecasting models were evaluated:

- SARIMA
- Prophet
- XGBoost

Performance comparison:

| Model | MAE | RMSE | MAPE |
|-------|------:|------:|------:|
| SARIMA | 19,244 | 19,950 | 20.53% |
| Prophet | 20,250 | 22,318 | 21.86% |
| **XGBoost** | **15,135** | **19,177** | **14.70%** |

**Best Model:** XGBoost

The trained XGBoost model is saved in:

```
models/xgboost_model.pkl
```

and is used by the Forecast Studio dashboard.

---

# Anomaly Detection

Two independent anomaly detection methods were implemented.

### Isolation Forest
![Isolation Forest](charts/Isolation_Forest_Detection.png)
Detects unusual sales behaviour using unsupervised machine learning.

### Z-Score Detection
![Z-Score Detection](charts/Z-Score_Detection.png)
Flags weeks where sales deviate more than two standard deviations from the expected pattern.

The dashboard compares both methods and highlights common anomalies for business investigation.

Possible causes include:

- Seasonal demand spikes
- Promotional campaigns
- Inventory shortages
- Unexpected customer behaviour

---

# Demand Segmentation

Products are clustered using **K-Means Clustering** based on:

- Total Sales
- Growth Rate
- Sales Volatility
- Average Order Value

Clusters are visualized using PCA and categorized into demand groups such as:

- High Volume
- Growing Demand
- Stable Products
- Volatile Products

The dashboard also provides inventory recommendations for each segment.

---

# Interactive Dashboard

The Streamlit application consists of four major modules.

### 📊 Command Center

- Executive dashboard
- KPI cards
- Yearly sales
- Monthly trends
- Regional analytics
- Category analytics
- Business insights

### 📈 Forecast Studio

- Category forecasting
- Region forecasting
- XGBoost predictions
- Model evaluation metrics
- Feature importance
- Forecast export

### 🚨 Risk Monitor

- Isolation Forest anomalies
- Z-Score anomalies
- Comparison analysis
- Executive anomaly report

### 📦 Demand Atlas

- K-Means clustering
- Elbow Method
- PCA visualization
- Inventory recommendations
- Cluster report download

---

# Results

The project successfully demonstrates how machine learning can support retail decision making through:

- Accurate demand forecasting
- Early anomaly detection
- Intelligent inventory planning
- Product demand segmentation
- Interactive business analytics

XGBoost consistently outperformed SARIMA and Prophet on the evaluation dataset and achieved the lowest forecasting error.

---

# Future Work

- Deploy forecasting as a REST API
- Real-time forecasting using streaming data
- Automated inventory optimization
- Customer segmentation
- Sales recommendation engine
- Deep learning-based forecasting using LSTM
- Cloud deployment with Docker and AWS

---

# Technologies Used

### Machine Learning

- XGBoost
- SARIMA
- Prophet
- Isolation Forest
- K-Means

### Data Analysis

- Pandas
- NumPy
- Scikit-learn

### Visualization

- Plotly
- Matplotlib

### Dashboard

- Streamlit

---

# License

MIT License

---

# Author

**Srushti Chordiya**

- GitHub: https://github.com/srushtichordia-hash
- LinkedIn: https://www.linkedin.com/in/srushti-chordiya/
- Email: srushtichordia@gmail.com
