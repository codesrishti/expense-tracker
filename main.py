import streamlit as st
from src.ui import setup_ui, view_add_expense, view_expenses, view_dashboard

def main():
    setup_ui()
    
    st.sidebar.title("💳 Expense Tracker")
    st.sidebar.markdown("Manage your personal finances with ease.")
    
    page = st.sidebar.radio(
        "Navigation",
        ["➕ Add Expense", "📋 View Expenses", "📊 Summary Dashboard"]
    )
    
    st.sidebar.write("---")
    st.sidebar.subheader("⚙️ Settings")
    budget_limit = st.sidebar.number_input("Monthly Budget Limit ($)", min_value=0.0, value=1000.0, step=50.0)
    st.session_state.budget_limit = budget_limit
    
    st.sidebar.write("---")
    st.sidebar.caption("Built with Python & Streamlit")
    
    if page == "➕ Add Expense":
        view_add_expense()
    elif page == "📋 View Expenses":
        view_expenses()
    elif page == "📊 Summary Dashboard":
        view_dashboard()

if __name__ == "__main__":
    main()
