import pandas as pd
from datetime import datetime
import uuid

CATEGORY_EMOJIS = {
    "Food": "🍔",
    "Travel": "✈️",
    "Bills": "💡",
    "Shopping": "🛍️",
    "Others": "📝"
}

def create_expense(amount, date, category, description):
    """Processes input and creates a new expense dict object"""
    return {
        "id": str(uuid.uuid4()),
        "date": date.strftime("%Y-%m-%d"),
        "category": category,
        "amount": amount,
        "description": description
    }

def filter_expenses(expenses, search_query="", month_filter="All", cat_filter="All"):
    """Filters data based on search queries and category/date"""
    if not expenses:
        return pd.DataFrame(), pd.DataFrame()
        
    df = pd.DataFrame(expenses)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values(by="date", ascending=False)
    
    filtered_df = df.copy()
    if search_query:
        filtered_df = filtered_df[
            filtered_df['description'].str.contains(search_query, case=False, na=False) |
            filtered_df['category'].str.contains(search_query, case=False, na=False)
        ]
    if month_filter != "All":
        filtered_df = filtered_df[filtered_df['date'].dt.strftime('%B %Y') == month_filter]
    if cat_filter != "All":
        filtered_df = filtered_df[filtered_df['category'] == cat_filter]
    
    return df, filtered_df

def get_budget_status(df, budget_limit):
    """Calculates whether current month logic exceeds the inputted budget logic."""
    if df.empty:
        return 0, 0, "on_track"
        
    current_month = datetime.now().strftime('%Y-%m')
    current_month_expenses = df[df['date'].dt.strftime('%Y-%m') == current_month]['amount'].sum()
    
    status = "on_track"
    if current_month_expenses > budget_limit:
        status = "exceeded"
    elif current_month_expenses > budget_limit * 0.8:
        status = "nearing"
        
    return current_month_expenses, df['amount'].sum(), status

def get_category_totals(df):
    """Grabs mathematical sums across different categories"""
    if df.empty:
        return pd.DataFrame()
    category_totals = df.groupby('category')['amount'].sum().reset_index()
    return category_totals.sort_values(by='amount', ascending=False)
