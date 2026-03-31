import streamlit as st
import pandas as pd
import plotly.express as px

# Setup the webpage
st.set_page_config(page_title="Digital Desk LLC - Accounting", layout="wide")
st.title("📊 Monthly P&L Dashboard")
st.write("Upload your monthly Opta POS sales and purchase reports, and enter your overhead expenses to calculate your Net Profit in AED.")

# --- FILE UPLOADS ---
st.markdown("### 1. Upload Reports")
col1, col2 = st.columns(2)
with col1:
    sales_file = st.file_uploader("Upload Sales Report (CSV)", type=['csv'])
with col2:
    purchase_file = st.file_uploader("Upload Purchase Report (CSV)", type=['csv'])

total_sales = 0.0
total_purchases = 0.0

# Process Sales File
if sales_file:
    try:
        sales_df = pd.read_csv(sales_file)
        if 'Grand Total' in sales_df.columns:
            total_sales = pd.to_numeric(sales_df['Grand Total'], errors='coerce').sum()
            st.success("Sales file loaded successfully!")
        else:
            st.error("Could not find 'Grand Total' column in the Sales Report.")
    except Exception as e:
        st.error(f"Error reading sales file: {e}")

# Process Purchase File
if purchase_file:
    try:
        purchase_df = pd.read_csv(purchase_file)
        if 'Grand Total' in purchase_df.columns:
            total_purchases = pd.to_numeric(purchase_df['Grand Total'], errors='coerce').sum()
            st.success("Purchase file loaded successfully!")
        else:
            st.error("Could not find 'Grand Total' column in the Purchase Report.")
    except Exception as e:
        st.error(f"Error reading purchase file: {e}")

st.divider()

# --- EXPENSE INPUTS ---
st.markdown("### 2. Enter Monthly Expenses (AED)")
col3, col4, col5 = st.columns(3)
with col3:
    salaries = st.number_input("Salaries", min_value=0.0, value=0.0, step=100.0)
    utilities = st.number_input("Utilities (DEWA/Internet)", min_value=0.0, value=0.0, step=50.0)
with col4:
    visa_exp = st.number_input("Visa Expenses", min_value=0.0, value=0.0, step=100.0)
    car_exp = st.number_input("Car Renewals / Maintenance", min_value=0.0, value=0.0, step=100.0)
with col5:
    petrol = st.number_input("Petrol", min_value=0.0, value=0.0, step=50.0)
    other_exp = st.number_input("Other / Miscellaneous Expenses", min_value=0.0, value=0.0, step=50.0)

# --- CALCULATIONS ---
total_expenses = salaries + utilities + visa_exp + car_exp + petrol + other_exp
gross_profit = total_sales - total_purchases
net_profit = gross_profit - total_expenses

st.divider()

# --- DASHBOARD SUMMARY ---
st.markdown("### 3. Financial Summary")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Sales", f"AED {total_sales:,.2f}")
m2.metric("Total Purchases", f"AED {total_purchases:,.2f}")
m3.metric("Overhead Expenses", f"AED {total_expenses:,.2f}")
m4.metric("Net Profit", f"AED {net_profit:,.2f}", delta=f"AED {net_profit:,.2f}")

# --- VISUALIZATION ---
if total_sales > 0 or total_purchases > 0 or total_expenses > 0:
    st.subheader("Cash Flow Breakdown")
    
    # Create data for the chart
    chart_data = {
        "Category": ["Purchases (Cost of Goods)", "Salaries", "Utilities", "Visa", "Car", "Petrol", "Other", "Retained Net Profit"],
        "Amount (AED)": [total_purchases, salaries, utilities, visa_exp, car_exp, petrol, other_exp, max(0, net_profit)]
    }
    df_chart = pd.DataFrame(chart_data)
    
    # Filter out categories with 0 AED so the chart looks clean
    df_chart = df_chart[df_chart["Amount (AED)"] > 0]
    
    # Draw a donut chart
    fig = px.pie(df_chart, values="Amount (AED)", names="Category", hole=0.4, 
                 title="Where is the money going?")
    fig.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig, use_container_width=True)
