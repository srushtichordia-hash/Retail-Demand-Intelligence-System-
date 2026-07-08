import pandas as pd
import streamlit as st

DATA_PATH = "data/train.csv"


@st.cache_data(show_spinner=False)
def load_data():

    df = pd.read_csv(DATA_PATH)

    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        dayfirst=True
    )

    df["Ship Date"] = pd.to_datetime(
        df["Ship Date"],
        dayfirst=True
    )

    return df


@st.cache_data(show_spinner=False)
def yearly_sales(df):

    return (

        df

        .groupby(

            df["Order Date"].dt.year

        )["Sales"]

        .sum()

        .reset_index(name="Sales")

        .rename(columns={"Order Date":"Year"})

    )


@st.cache_data(show_spinner=False)
def monthly_sales(df):

    return (

        df

        .groupby(

            pd.Grouper(

                key="Order Date",

                freq="ME"

            )

        )["Sales"]

        .sum()

        .reset_index()

    )


@st.cache_data(show_spinner=False)
def region_sales(df):

    return (

        df

        .groupby("Region")["Sales"]

        .sum()

        .reset_index()

    )


@st.cache_data(show_spinner=False)
def category_sales(df):

    return (

        df

        .groupby("Category")["Sales"]

        .sum()

        .reset_index()

    )


@st.cache_data(show_spinner=False)
def subcategory_sales(df):

    return (

        df

        .groupby("Sub-Category")["Sales"]

        .sum()

        .sort_values(

            "Sales",

            ascending=False

        )

        .reset_index()

    )


@st.cache_data(show_spinner=False)
def top_products(df):

    return (

        df

        .groupby("Product Name")["Sales"]

        .sum()

        .sort_values(

            ascending=False

        )

        .head(10)

        .reset_index()

    )


@st.cache_data(show_spinner=False)
def sales_heatmap(df):

    heat = df.copy()

    heat["Year"] = heat["Order Date"].dt.year

    heat["Month"] = heat["Order Date"].dt.strftime("%b")

    month_order = [

        "Jan","Feb","Mar","Apr",

        "May","Jun","Jul","Aug",

        "Sep","Oct","Nov","Dec"

    ]

    table = heat.pivot_table(

        values="Sales",

        index="Year",

        columns="Month",

        aggfunc="sum"

    )

    table = table.reindex(columns=month_order)

    return table


@st.cache_data(show_spinner=False)
def dashboard_metrics(df):

    return {

        "sales":df["Sales"].sum(),

        "orders":df["Order ID"].nunique(),

        "customers":df["Customer ID"].nunique(),

        "products":df["Sub-Category"].nunique(),

        "regions":df["Region"].nunique(),

        "categories":df["Category"].nunique()

    }