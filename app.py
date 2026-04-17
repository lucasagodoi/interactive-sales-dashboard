import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from sklearn.linear_model import LinearRegression

st.set_page_config(page_title="Sales Dashboard", layout="wide")

st.title("Interactive Sales Dashboard")

df = pd.read_csv("data/sales_data.csv")

month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
df['Month'] = pd.Categorical(df['Month'], categories=month_order, ordered=True)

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

st.header("📊 Key Performance Indicators")

if len(filtered_df) > 0:
    total_sales = filtered_df["Revenue"].sum()
    avg_sales = filtered_df["Revenue"].mean()
    max_sales = filtered_df["Revenue"].max()
    min_sales = filtered_df["Revenue"].min()
    total_transactions = len(filtered_df)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Sales", f"${total_sales:,.0f}")
    with col2:
        st.metric("Average Sale", f"${avg_sales:,.0f}")
    with col3:
        st.metric("Highest Sale", f"${max_sales:,.0f}")
    with col4:
        st.metric("Lowest Sale", f"${min_sales:,.0f}")
    with col5:
        st.metric("Total Transactions", f"{total_transactions}")

st.header("📈 Revenue Trends")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Revenue by Month")
    
    monthly = filtered_df.groupby("Month")["Revenue"].sum().reset_index()
    monthly = monthly.sort_values("Month")
    
    fig = px.line(monthly, x="Month", y="Revenue", markers=True,
                  title="Monthly Revenue Trend")
    fig.update_layout(xaxis_title="Month", yaxis_title="Revenue ($)")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Revenue by Region")
    
    region_chart = filtered_df.groupby("Region")["Revenue"].sum().reset_index()
    
    fig2 = px.bar(region_chart, x="Region", y="Revenue",
                  title="Revenue by Region",
                  color="Region",
                  color_discrete_sequence=px.colors.qualitative.Pastel)
    fig2.update_layout(xaxis_title="Region", yaxis_title="Revenue ($)", showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

st.header("🏷️ Sales by Category and Product")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Revenue by Product Category")
    
    category_chart = filtered_df.groupby("Category")["Revenue"].sum().reset_index()
    
    fig3 = px.pie(category_chart, values="Revenue", names="Category",
                  title="Revenue Distribution by Category",
                  color_discrete_sequence=px.colors.qualitative.Set2)
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    st.subheader("Top Products by Revenue")
    
    product_chart = filtered_df.groupby("Product")["Revenue"].sum().reset_index()
    product_chart = product_chart.sort_values("Revenue", ascending=False)
    
    fig4 = px.bar(product_chart, x="Product", y="Revenue",
                  title="Top Products by Revenue",
                  color="Product",
                  color_discrete_sequence=px.colors.qualitative.Viridis)
    fig4.update_layout(xaxis_title="Product", yaxis_title="Revenue ($)", showlegend=False)
    st.plotly_chart(fig4, use_container_width=True)

st.header("📊 Region and Category Summary")

st.subheader("Sales by Region and Category")

cross_tab = pd.crosstab(
    index=filtered_df["Region"],
    columns=filtered_df["Category"],
    values=filtered_df["Revenue"],
    aggfunc="sum",
    margins=True,
    margins_name="Total"
)

st.dataframe(cross_tab, use_container_width=True)

st.subheader("Average Sale by Region and Category")

avg_cross_tab = pd.crosstab(
    index=filtered_df["Region"],
    columns=filtered_df["Category"],
    values=filtered_df["Revenue"],
    aggfunc="mean"
)

st.dataframe(avg_cross_tab.style.format("${:,.0f}"), use_container_width=True)

st.header("📈 Trend Analysis (Growth Rates)")

monthly = filtered_df.groupby("Month")["Revenue"].sum().reset_index()
monthly = monthly.sort_values("Month")

if len(monthly) > 1:
    monthly["MoM_Growth"] = monthly["Revenue"].pct_change() * 100
    
    monthly["MoM_Growth_Display"] = monthly["MoM_Growth"].apply(
        lambda x: f"{x:.1f}%" if not np.isnan(x) else "N/A"
    )
    
    st.subheader("Month-over-Month Growth")
    
    fig_growth = go.Figure()
    fig_growth.add_trace(go.Bar(
        x=monthly["Month"][1:],
        y=monthly["MoM_Growth"][1:],
        marker_color=["green" if x >= 0 else "red" for x in monthly["MoM_Growth"][1:]],
        text=monthly["MoM_Growth_Display"][1:],
        textposition="auto"
    ))
    fig_growth.update_layout(
        title="Month-over-Month Revenue Growth Rate",
        xaxis_title="Month",
        yaxis_title="Growth Rate (%)",
        yaxis_zeroline=True,
        yaxis_zerolinecolor="black"
    )
    st.plotly_chart(fig_growth, use_container_width=True)
    
    st.subheader("Growth Metrics Summary")
    
    if len(monthly) >= 2:
        latest_month = monthly.iloc[-1]["Month"]
        latest_revenue = monthly.iloc[-1]["Revenue"]
        previous_month = monthly.iloc[-2]["Month"]
        previous_revenue = monthly.iloc[-2]["Revenue"]
        mom_growth = ((latest_revenue - previous_revenue) / previous_revenue) * 100
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label=f"{latest_month} Revenue",
                value=f"${latest_revenue:,.0f}",
                delta=f"{mom_growth:.1f}% vs {previous_month}"
            )
        
        with col2:
            first_month_revenue = monthly.iloc[0]["Revenue"]
            total_growth = ((latest_revenue - first_month_revenue) / first_month_revenue) * 100
            st.metric(
                label="Total Period Growth",
                value=f"{total_growth:.1f}%",
                delta=f"From {monthly.iloc[0]['Month']} to {latest_month}"
            )
        
        with col3:
            avg_growth = monthly["MoM_Growth"].mean()
            st.metric(
                label="Average MoM Growth",
                value=f"{avg_growth:.1f}%",
                delta="Period Average"
            )

st.header("🔮 Sales Forecast (Linear Regression)")

monthly = filtered_df.groupby("Month")["Revenue"].sum().reset_index()
monthly = monthly.sort_values("Month")

if len(monthly) >= 2:
    month_to_num = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
                    'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
    
    historical_months = monthly["Month"].tolist()
    historical_months_num = np.array([month_to_num[m] for m in historical_months]).reshape(-1, 1)
    historical_revenue = monthly["Revenue"].values
    
    model = LinearRegression()
    model.fit(historical_months_num, historical_revenue)
    
    next_month_num = max(historical_months_num)[0] + 1
    num_to_month = {v: k for k, v in month_to_num.items()}
    next_month_name = num_to_month.get(next_month_num, f"Month {next_month_num}")
    
    next_month_pred = model.predict(np.array([[next_month_num]]))[0]
    
    slope = model.coef_[0]
    intercept = model.intercept_
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label=f"Predicted {next_month_name} Revenue",
            value=f"${next_month_pred:,.0f}",
            delta=f"Based on linear trend"
        )
    
    with col2:
        last_month_revenue = historical_revenue[-1]
        predicted_change = ((next_month_pred - last_month_revenue) / last_month_revenue) * 100
        st.metric(
            label="Predicted Change vs Last Month",
            value=f"{predicted_change:,.1f}%",
            delta=f"From ${last_month_revenue:,.0f}"
        )
    
    with col3:
        trend_direction = "Upward" if slope > 0 else "Downward"
        st.metric(
            label="Overall Trend",
            value=trend_direction,
            delta=f"Slope: ${slope:,.0f}/month"
        )
    
    st.subheader("Historical Data vs Prediction")
    
    all_months_num = np.concatenate([historical_months_num, np.array([[next_month_num]])])
    all_months_name = historical_months + [next_month_name]
    
    trend_line = model.predict(all_months_num)
    
    fig_forecast = go.Figure()
    
    fig_forecast.add_trace(go.Scatter(
        x=historical_months,
        y=historical_revenue,
        mode='lines+markers',
        name='Actual Revenue',
        line=dict(color='blue', width=2),
        marker=dict(size=8)
    ))
    
    fig_forecast.add_trace(go.Scatter(
        x=all_months_name,
        y=trend_line,
        mode='lines',
        name='Trend Line',
        line=dict(color='red', width=2, dash='dash')
    ))
    
    fig_forecast.add_trace(go.Scatter(
        x=[next_month_name],
        y=[next_month_pred],
        mode='markers',
        name='Prediction',
        marker=dict(color='red', size=12, symbol='diamond')
    ))
    
    fig_forecast.update_layout(
        title="Sales Trend and Prediction",
        xaxis_title="Month",
        yaxis_title="Revenue ($)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig_forecast, use_container_width=True)
    
    st.subheader("Linear Regression Model Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"""
        **Regression Equation:**
        Revenue = {slope:,.0f} × Month + {intercept:,.0f}
        
        **Interpretation:**
        - The model predicts an average change of ${slope:,.0f} in revenue per month
        - Starting from a base of ${intercept:,.0f}
        """)
    
    with col2:
        if len(historical_revenue) >= 2:
            r_squared = model.score(historical_months_num, historical_revenue)
            st.success(f"""
            **Model Quality (R²):** {r_squared:.2f}
            
            **R² Interpretation:**
            - R² = 1.0: Perfect prediction
            - R² = 0.0: No linear relationship
            - Current score: {'Excellent' if r_squared > 0.8 else 'Good' if r_squared > 0.6 else 'Moderate' if r_squared > 0.4 else 'Weak'} fit
            """)

st.header("📋 Detailed Data View")

st.subheader("Filtered Sales Data")
st.dataframe(filtered_df, use_container_width=True)

st.subheader("Data Summary Statistics")
st.write(filtered_df["Revenue"].describe())
