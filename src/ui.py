import streamlit as st
import pandas as pd
from datetime import datetime
import altair as alt
from src.storage import load_data, save_data
from src.logic import CATEGORY_EMOJIS, create_expense, filter_expenses, get_budget_status, get_category_totals

def setup_ui():
    """Sets up global streamlit configurations and CSS"""
    st.set_page_config(page_title="Expense Tracker", page_icon="💳", layout="wide")
    st.markdown("""
    <style>
        .metric-card { background-color: #ffffff; border-radius: 10px; padding: 20px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06); text-align: center; margin-bottom: 20px; border: 1px solid #e5e7eb; }
        .metric-title { color: #6b7280; font-size: 1rem; font-weight: 500; margin-bottom: 5px; }
        .metric-value { color: #111827; font-size: 2rem; font-weight: 700; margin: 0; }
        @media (prefers-color-scheme: dark) { .metric-card { background-color: #1f2937; border-color: #374151; } .metric-title { color: #9ca3af; } .metric-value { color: #f9fafb; } }
        .stButton > button { border-radius: 8px; transition: all 0.2s ease; }
        .stButton > button:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3); }
    </style>
    """, unsafe_allow_html=True)

def view_add_expense():
    """Handles logic for adding an expense"""
    st.header("➕ Add New Expense")
    st.markdown("Enter the details of your expense below.")
    
    with st.form("add_expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input("Amount ($)", min_value=0.01, step=0.01, format="%.2f")
            date = st.date_input("Date", max_value=datetime.today())
        with col2:
            category = st.selectbox("Category", options=list(CATEGORY_EMOJIS.keys()), format_func=lambda x: f"{CATEGORY_EMOJIS[x]} {x}")
            description = st.text_input("Description (Optional)")
            
        st.write("") 
        submitted = st.form_submit_button("Record Expense", use_container_width=True)
        
        if submitted:
            new_expense = create_expense(amount, date, category, description)
            expenses = load_data()
            expenses.append(new_expense)
            save_data(expenses)
            st.success(f"Successfully added expense of ${amount:.2f} for {category}!")

def view_expenses():
    """UI related tracking constraints for data view"""
    st.header("📋 View Expenses")
    
    expenses = load_data()
    if not expenses:
        st.info("No expenses recorded yet. Go to 'Add Expense' to add one.")
        return
        
    st.markdown("### 🔎 Filter & Search")
    df = pd.DataFrame(expenses)
    df['date'] = pd.to_datetime(df['date'])

    col_search1, col_search2, col_search3 = st.columns(3)
    with col_search1:
        search_query = st.text_input("Search description or category", placeholder="Enter keyword...")
    with col_search2:
        month_filter = st.selectbox("Filter by Month", ["All"] + list(df['date'].dt.strftime('%B %Y').unique()))
    with col_search3:
        cat_filter = st.selectbox("Filter by Category", ["All"] + list(CATEGORY_EMOJIS.keys()))

    df, filtered_df = filter_expenses(expenses, search_query, month_filter, cat_filter)
    
    if filtered_df.empty:
        st.warning("No expenses match your filters.")
        return

    display_df = filtered_df.copy()
    display_df['Category'] = display_df['category'].apply(lambda x: f"{CATEGORY_EMOJIS.get(x, '📝')} {x}")
    display_df['Amount'] = display_df['amount'].apply(lambda x: f"${float(x):.2f}")
    display_df['Date'] = display_df['date'].dt.strftime('%Y-%m-%d')
    display_df['Description'] = display_df['description']
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.dataframe(display_df[['Date', 'Category', 'Amount', 'Description']], use_container_width=True, hide_index=True)
    with col2:
        st.markdown(f"**Total Records:** {len(filtered_df)}")
        csv = display_df[['Date', 'Category', 'Amount', 'Description']].to_csv(index=False).encode('utf-8')
        st.download_button("📥 Export to CSV", data=csv, file_name='expenses.csv', mime='text/csv', use_container_width=True)
        
        if st.button("Clear All Data", type="secondary", use_container_width=True):
            st.session_state.confirm_clear = True
            
    if st.session_state.get('confirm_clear', False):
        st.warning("Are you sure you want to delete all expenses? This cannot be undone.")
        col_y, col_n = st.columns(2)
        if col_y.button("Yes, Delete All", type="primary"):
            save_data([])
            st.session_state.confirm_clear = False
            st.rerun()
        if col_n.button("Cancel"):
            st.session_state.confirm_clear = False
            st.rerun()

    st.write("---")
    st.subheader("🗑️ Delete an Expense")
    expense_options = {exp.get('id', str(i)): f"{exp['date']} - {CATEGORY_EMOJIS.get(exp['category'], '📝')} {exp['category']} - ${float(exp['amount']):.2f} - {exp.get('description', '')}" for i, exp in enumerate(expenses)}
    
    col_del1, col_del2 = st.columns([3, 1])
    with col_del1:
        selected_id = st.selectbox("Select expense to delete:", options=list(expense_options.keys()), format_func=lambda x: expense_options[x], label_visibility="collapsed")
    with col_del2:
        if st.button("Delete Expense", type="primary", use_container_width=True):
            expenses = [exp for i, exp in enumerate(expenses) if exp.get('id', str(i)) != selected_id]
            save_data(expenses)
            st.success("Expense deleted successfully!")
            st.rerun()

def view_dashboard():
    """Generates analytical dashboards layout and plots"""
    st.header("📊 Summary Dashboard")
    
    expenses = load_data()
    if not expenses:
        st.info("No expenses recorded yet. Cannot generate dashboard.")
        return
        
    df = pd.DataFrame(expenses)
    df['amount'] = pd.to_numeric(df['amount'])
    df['date'] = pd.to_datetime(df['date'])
    
    budget_limit = st.session_state.get('budget_limit', 1000.0)
    current_month_expenses, total_expenses, status = get_budget_status(df, budget_limit)

    if status == "exceeded":
        st.error(f"⚠️ Budget Exceeded! You have spent ${current_month_expenses:,.2f} this month against your limit of ${budget_limit:,.2f}.")
    elif status == "nearing":
        st.warning(f"⚠️ Nearing Budget Limit! You have spent ${current_month_expenses:,.2f} this month against your limit of ${budget_limit:,.2f}.")
    else:
        st.success(f"✅ On track! You have spent ${current_month_expenses:,.2f} this month out of your ${budget_limit:,.2f} monthly budget.")

    st.markdown(f'''
        <div class="metric-card">
            <div class="metric-title">Total Expenses</div>
            <div class="metric-value">${total_expenses:,.2f}</div>
        </div>
    ''', unsafe_allow_html=True)
    
    st.subheader("Expenses by Category")
    category_totals = get_category_totals(df)
    
    cols = st.columns(len(CATEGORY_EMOJIS))
    for i, cat in enumerate(CATEGORY_EMOJIS.keys()):
        with cols[i % len(cols)]:
            cat_sum = category_totals[category_totals['category'] == cat]['amount'].sum() if cat in category_totals['category'].values else 0
            st.markdown(f'''
                <div class="metric-card" style="padding: 15px;">
                    <div class="metric-title">{CATEGORY_EMOJIS[cat]} {cat}</div>
                    <div class="metric-value" style="font-size: 1.5rem;">${cat_sum:,.2f}</div>
                </div>
            ''', unsafe_allow_html=True)
            
    st.write("---")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Expenses by Category (Pie Chart)")
        if not category_totals.empty:
            pie_chart = alt.Chart(category_totals).mark_arc(innerRadius=50).encode(
                theta=alt.Theta(field="amount", type="quantitative"),
                color=alt.Color(field="category", type="nominal"),
                tooltip=["category", "amount"]
            ).properties(height=350)
            st.altair_chart(pie_chart, use_container_width=True)
        else:
            st.info("No categorical data available.")
            
    with col2:
        st.subheader("Expense Timeline")
        timeline = df.groupby('date')['amount'].sum().reset_index()
        st.line_chart(timeline.set_index('date'), height=350)

    st.write("---")
    st.subheader("Recent Transactions")
    recent_df = df.sort_values(by="date", ascending=False).head(5)
    recent_display = recent_df.copy()
    recent_display['Category'] = recent_display['category'].apply(lambda x: f"{CATEGORY_EMOJIS.get(x, '📝')} {x}")
    recent_display['Amount'] = recent_display['amount'].apply(lambda x: f"${x:.2f}")
    
    st.dataframe(recent_display[['date', 'Category', 'Amount', 'description']].rename(columns={'date': 'Date', 'description': 'Description'}), use_container_width=True, hide_index=True)
