import streamlit as st
import pandas as pd
import plotly.express as px
import os
from src import sheets, categorizer, recurring_detector, predictor, llm_assistant, notifications

st.set_page_config(page_title="AI Personal Finance Manager", layout="wide")
SHEET_ID = st.secrets.get("sheets_id", None)

@st.cache_data
def load_transactions():
    try:
        if SHEET_ID:
            df = sheets.read_sheet(SHEET_ID, sheet_name="transactions")
            if df is None or df.empty:
                raise Exception("Empty sheet")
            return df
    except Exception:
        local = os.path.join(os.path.dirname(__file__), "..", "data", "simulated_transactions.csv")
        if os.path.exists(local):
            return pd.read_csv(local)
        return pd.DataFrame(columns=["date","time","amount","type","category","description","payment_method","tags","recurring_flag","recurring_interval","next_due_date","predicted_flag","user_id"])

def save_to_sheets(df):
    try:
        if SHEET_ID:
            sheets.write_rows(SHEET_ID, df, sheet_name="transactions", clear_first=True)
    except Exception as e:
        st.error(f"Failed to save to Google Sheets: {e}")

df = load_transactions()
st.sidebar.title("Menu")
page = st.sidebar.radio("Go to", ["Dashboard","Transactions","Recurring Items","Predictions","Assistant","Settings"])

if page == "Dashboard":
    st.title("Dashboard — AI Personal Finance Manager")
    if df.empty:
        st.info("No transactions found. Use the Transactions tab or load simulated data.")
    else:
        start_date = st.sidebar.date_input("Start date", pd.to_datetime(df['date']).min())
        end_date = st.sidebar.date_input("End date", pd.to_datetime(df['date']).max())
        filtered = df[(pd.to_datetime(df['date'])>=pd.to_datetime(start_date)) & (pd.to_datetime(df['date'])<=pd.to_datetime(end_date))]
        total_income = filtered[filtered['type']=='income']['amount'].sum()
        total_expense = filtered[filtered['type']=='expense']['amount'].sum()
        total_savings = total_income - total_expense
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Income", f"₹{total_income:,.2f}")
        c2.metric("Total Expense", f"₹{total_expense:,.2f}")
        c3.metric("Net Savings", f"₹{total_savings:,.2f}")
        filtered['date'] = pd.to_datetime(filtered['date'])
        net_monthly = filtered.groupby(pd.Grouper(key='date', freq='M')).apply(lambda x: x[x['type']=='income']['amount'].sum() - x[x['type']=='expense']['amount'].sum()).reset_index(name='net')
        fig = px.line(net_monthly, x='date', y='net', title="Monthly Net Savings")
        st.plotly_chart(fig, use_container_width=True)
        cat_sum = filtered[filtered['type']=='expense'].groupby('category')['amount'].sum().reset_index()
        if not cat_sum.empty:
            fig2 = px.pie(cat_sum, names='category', values='amount', title="Expense by Category")
            st.plotly_chart(fig2, use_container_width=True)

if page == "Transactions":
    st.title("Transactions")
    with st.expander("Add transaction"):
        with st.form("add_txn"):
            d = st.date_input("Date")
            t = st.time_input("Time")
            amount = st.number_input("Amount (₹)", min_value=0.0, step=1.0)
            ttype = st.selectbox("Type", ["expense","income"])
            desc = st.text_input("Description")
            method = st.selectbox("Payment Method", ["UPI","Card","Cash","NetBanking"])
            submitted = st.form_submit_button("Add")
            if submitted:
                cat, conf, source = categorizer.categorize_transaction(desc, amount)
                new = {
                    "date": d.strftime("%Y-%m-%d"),
                    "time": t.strftime("%H:%M:%S"),
                    "amount": amount,
                    "type": ttype,
                    "category": cat,
                    "description": desc,
                    "payment_method": method,
                    "tags": "",
                    "recurring_flag": False,
                    "recurring_interval": "",
                    "next_due_date": "",
                    "predicted_flag": False,
                    "user_id": "user_1"
                }
                df = pd.concat([df, pd.DataFrame([new])], ignore_index=True)
                save_to_sheets(df)
                st.success(f"Added transaction (categorized as {cat})")
    st.dataframe(df.sort_values('date', ascending=False))

if page == "Recurring Items":
    st.title("Recurring Transactions")
    if df.empty:
        st.info("No transactions to analyze.")
    else:
        rec_df = recurring_detector.detect_recurring(df)
        recs = rec_df[rec_df['recurring_flag']==True][['date','description','amount','recurring_interval','next_due_date']].drop_duplicates()
        st.table(recs)

if page == "Predictions":
    st.title("Predictions & Savings Projection")
    months = st.slider("Forecast months", 1, 6, 3)
    forecast = predictor.forecast_monthly(df, periods=months)
    if forecast is None:
        st.warning("Not enough data for Prophet. Use at least 6 months of data.")
    else:
        st.plotly_chart(px.line(forecast, x='ds', y='yhat', title="Forecasted monthly net (income - expense)"))
    sp = predictor.project_savings(df, months=months)
    st.plotly_chart(px.line(sp, x='ds', y='savings_pred', title="Projected Savings"))

if page == "Assistant":
    st.title("Ask your Finance Assistant")
    question = st.text_input("Ask a question about your finances (e.g., 'Why did my groceries increase last month?')")
    if st.button("Ask") and question.strip():
        resp = llm_assistant.ask_assistant(df, question)
        st.write(resp)

if page == "Settings":
    st.title("Settings")
    st.write("Google Sheet ID:", SHEET_ID)
    st.write("You can configure SMTP and API keys in .streamlit/secrets.toml")    
