"""
Data Loading and Preparation Module

This file contains functions responsible for handling the data, such as
loading from a Parquet file and ensuring all necessary columns are present.
"""
import streamlit as st
import pandas as pd
import io
import config  # Import the configuration file
import numpy as np
@st.cache_data
def load_data(uploaded_file):
    """
    Loads data from an uploaded Parquet file and prepares it for the dashboard.
    It ensures all required investigation columns exist and sorts the data
    to group transactions by card number.
    """
    try:
        buffer = io.BytesIO(uploaded_file.getvalue())
        df = pd.read_parquet(buffer)

        # --- Data Validation and Preparation ---
        
        # Ensure prediction column is integer type for consistent mapping
        if 'prediction' in df.columns:
            df['prediction'] = df['prediction'].astype(int)

        # Ensure standard investigation columns exist, adding them if they are missing.
        if 'investigation_status' not in df.columns:
            df['investigation_status'] = 'Not Started'
        if 'is_fraud' not in df.columns:
            df['is_fraud'] = 'Not Validated'
        if 'validation_date' not in df.columns:
            df['validation_date'] = pd.NaT

        # Force-reset the update tracking columns on every load to ensure a clean start.
        df['last_update_date'] = pd.NaT # Use NaT for dates for proper handling
        df['last_updated_user_ID'] = '--' # Use '--' for text default

        # Convert date columns to datetime objects for proper filtering and display.
        date_cols_to_convert = ['transactiondate', 'prediction_date', 'validation_date', 'last_update_date']
        for col in date_cols_to_convert:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')

        # Initial sort to group transactions by card number and then by date
        df = df.sort_values(by=['cardno', 'transactiondate'], ascending=[True, True]).reset_index(drop=True)

        return df
    except Exception as e:
        st.error(f"Error loading or processing Parquet file: {e}")
        return None

