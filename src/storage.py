import json
import os
import streamlit as st

DATA_FILE = "data/expenses.json"

def load_data():
    """Reads the JSON file and returns data"""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        st.error("Error reading data file. The file might be corrupted.")
        return []
    except Exception as e:
        st.error(f"An unexpected error occurred: {e}")
        return []

def save_data(data):
    """Writes the data to the JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)
