import streamlit as st
import pandas as pd
import plotly.express as px

st.title("Interactive Sales Dashboard")

df = pd.read_csv("data/sales_data.csv")

st.sidebar.header("Filters")

region = st.sidebar.multiselect(
    "Select Region",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)

category = st.sidebar.multiselect(
    "Select Category",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)

filtered_df = df[
    (df["Region"].isin(region)) &
    (df["Category"].isin(category))
]

st.subheader("Revenue by Month")

monthly = filtered_df.groupby("Month")["Revenue"].sum().reset_index()

fig = px.line(monthly, x="Month", y="Revenue", markers=True)

st.plotly_chart(fig)

st.subheader("Revenue by Region")

region_chart = filtered_df.groupby("Region")["Revenue"].sum().reset_index()

fig2 = px.bar(region_chart, x="Region", y="Revenue")

st.plotly_chart(fig2)

st.subheader("Top Products")

product_chart = filtered_df.groupby("Product")["Revenue"].sum().reset_index()

fig3 = px.bar(product_chart, x="Product", y="Revenue")

st.plotly_chart(fig3)