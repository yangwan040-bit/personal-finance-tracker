import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date
from pathlib import Path

DATA_FILE = Path("transactions.csv")

st.title("Personal Finance Tracker")
st.write("Record your income and expenses")


def load_data():
    if DATA_FILE.exists():
        df = pd.read_csv(DATA_FILE)
        if not df.empty:
            df["Date"] = pd.to_datetime(df["Date"]).dt.date
        return df.to_dict("records")
    return []


def save_data(transactions):
    df = pd.DataFrame(transactions)
    df.to_csv(DATA_FILE, index=False)


if "transactions" not in st.session_state:
    st.session_state.transactions = load_data()

st.header("Add a Transaction")

transaction_type = st.selectbox("Type", ["Expense", "Income"])
amount = st.number_input("Amount", min_value=0.0, step=1.0)
category = st.selectbox(
    "Category",
    ["Food", "Transport", "Shopping", "Entertainment", "Salary", "Other"]
)
transaction_date = st.date_input("Date", value=date.today())
note = st.text_input("Note")

if st.button("Add Transaction"):
    new_transaction = {
        "Type": transaction_type,
        "Amount": amount,
        "Category": category,
        "Date": transaction_date,
        "Note": note
    }
    st.session_state.transactions.append(new_transaction)
    save_data(st.session_state.transactions)
    st.success("Transaction added successfully!")

st.header("Manage Records")

col_a, col_b = st.columns(2)

if col_a.button("Delete Last Transaction"):
    if st.session_state.transactions:
        st.session_state.transactions.pop()
        save_data(st.session_state.transactions)
        st.warning("Last transaction deleted.")
    else:
        st.info("No transaction to delete.")

if col_b.button("Clear All Records"):
    st.session_state.transactions = []
    save_data(st.session_state.transactions)
    st.warning("All records cleared.")

st.header("Transaction Records")

if st.session_state.transactions:
    df = pd.DataFrame(st.session_state.transactions)

    total_income = df[df["Type"] == "Income"]["Amount"].sum()
    total_expense = df[df["Type"] == "Expense"]["Amount"].sum()
    balance = total_income - total_expense

    st.subheader("Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Income", f"${total_income:.2f}")
    col2.metric("Total Expense", f"${total_expense:.2f}")
    col3.metric("Balance", f"${balance:.2f}")

    st.dataframe(df)

    expense_df = df[df["Type"] == "Expense"]

    if not expense_df.empty:
        st.subheader("Expense by Category")
        category_summary = expense_df.groupby("Category")["Amount"].sum()

        fig, ax = plt.subplots()
        ax.pie(category_summary, labels=category_summary.index, autopct="%1.1f%%")
        ax.set_title("Expense Distribution")
        st.pyplot(fig)
else:
    st.info("No transactions yet.")