"""
Global Configuration File

This file contains all the settings for the fraud detection dashboard.
By modifying the variables in this file, you can easily customize the dashboard's
behavior without changing the core application logic.
"""
from datetime import datetime

# --- COLUMN DEFINITIONS WITH ALIASES ---
# Define user-friendly names (aliases) for your raw column names.
# The dashboard will display the alias in the UI.
IDENTIFIERS = {
    'transactionautoid': 'Transaction ID',
    'cardno': 'Card No',
    'transactiondate': 'Transaction Date',
    'transactiontime': 'Transaction Time'
}

BASIC_FEATURES = {
    'transactionmode': 'Transaction Mode',
    'croutletcd': 'Outlet Code',
    'crposid': 'POS ID',
    'tiercodeused': 'Tier Used',
    'amountspend': 'Amount Spend',
    'transactpoints': 'Points',
    'ecardindicator': 'e-Card',
    'channel': 'Channel',
    'custom_points_awarded': 'Custom Points Awarded',
    'currentcardstatus': 'Card Status',
    'airport_staff': 'Airport Staff',
    'outlet_name': 'Outlet Name'
}

ENGINEERED_FEATURES = {
    'daily_txn_count_per_card_outlet_calc': 'Daily Txn Count (Card/Outlet)',
    'daily_net_spend_per_card_outlet_calc': 'Daily Net Spend (Card/Outlet)',
    'spend_ratio_vs_outlet_hist_avg_calc': 'Spend Ratio vs Outlet Avg',
    'card_txn_count_7d_rolling_calc': 'Card Txn Count (7d)',
    'card_txn_count_30d_rolling_calc': 'Card Txn Count (30d)',
    'card_net_spend_30d_rolling_calc': 'Card Net Spend (30d)',
    'days_since_last_txn_per_card_calc': 'Days Since Last Txn',
    'is_first_ever_txn_per_card_flag_calc': 'First Ever Txn',
    'card_txn_count_1hr_calc': 'Card Txn Count (1hr)',
    'card_spend_1hr_calc': 'Card Spend (1hr)',
    'card_txn_count_6hr_calc': 'Card Txn Count (6hr)',
    'card_spend_6hr_calc': 'Card Spend (6hr)',
    'card_txn_count_24hr_calc': 'Card Txn Count (24hr)',
    'card_spend_24hr_calc': 'Card Spend (24hr)',
    'minutes_since_last_txn_calc': 'Minutes Since Last Txn',
    'time_of_day_calc': 'Time of Day',
    'is_first_txn_at_outlet_calc': 'First Txn at Outlet'
}

MODEL_OUTPUT = {
    'prediction': 'Prediction',
    'suspicion_score': 'Suspicion Score',
    'prediction_date': 'Prediction Date'
}

INVESTIGATION_COLUMNS = {
    'investigation_status': 'Investigation Status',
    'is_fraud': 'Is Fraud?',
    'validation_date': 'Validation Date',
    'last_update_date': 'Last Update Date',
    'last_updated_user_ID': 'Last Updated By'
}

# --- MASTER ALIAS DICTIONARY ---
# This combines all column dictionaries into a single one for easy lookups.
ALL_ALIASES = {
    **IDENTIFIERS,
    **BASIC_FEATURES,
    **ENGINEERED_FEATURES,
    **MODEL_OUTPUT,
    **INVESTIGATION_COLUMNS
}

# --- UI SETTINGS ---
# Define the columns to display in the main transaction overview table.
MAIN_VIEW_COLS = [
    'transactionautoid',
    'cardno',
    'amountspend',
    'transactpoints',
    'currentcardstatus',
    'prediction',
    'suspicion_score',
    'investigation_status',
    'is_fraud',
    'last_update_date',
    'last_updated_user_ID'
]

# Define relative widths for the columns in the main view table.
# The numbers represent a ratio. For example, a column with width 2 will be twice as wide as a column with width 1.
# The list must have one more item than MAIN_VIEW_COLS to account for the 'Expand' button column.
# MAIN_VIEW_COLUMN_WIDTHS = [
#     0.5,  # Expand button
#     2.0,  # Transaction ID
#     1.5,  # Card No
#     1.0,  # Amount Spend
#     1.0,  # Points
#     1.5,  # Card Status
#     0.8,  # Prediction
#     1.0,  # Suspicion Score
#     1.5,  # Investigation Status
#     1.5,  # Is Fraud?
#     1.5,  # Last Update Date
#     1.5   # Last Updated By
# ]

MAIN_VIEW_COLUMN_WIDTHS = [
    1.0,  # Expand button
    2.0,  # Transaction ID
    2.0,  # Card No
    1.5,  # Amount Spend
    1.0,  # Points
    1.5,  # Card Status
    1.5,  # Prediction
    1.5,  # Suspicion Score
    2.5,  # Investigation Status
    2.5,  # Is Fraud?
    2.0,  # Last Update Date
    2.0   # Last Updated By
]



# Define the options that appear in the dropdown menus in the main table.
STATUS_OPTIONS = ["Pending", "In Progress", "Completed"]
FRAUD_OPTIONS = ["Pending", "Fraud", "Not Fraud"]

# Define a mapping for the prediction column's integer values to user-friendly strings.
PREDICTION_MAPPING = {
    1: 'Fraud',
    0: 'Not Fraud'
}

# Define global font sizes for different views
MAIN_VIEW_FONT_SIZE = '14px'
DETAIL_VIEW_FONT_SIZE = '15px'


# --- DATA UPDATE LOGIC ---
# Define rules for how changes made in the UI propagate through the data.
PROPAGATION_RULES = {
    'investigation_status': {
        'scope': 'cardno',  # Any status change applies to the whole card
        'updates': {
            'last_update_date': datetime.now,
            'last_updated_user_ID': 'analyst_id'
        }
    },
    'is_fraud': {
        'scope': 'cardno',  # Any fraud label change applies to the whole card
        'updates': {
            'validation_date': datetime.now,
            'last_update_date': datetime.now,
            'last_updated_user_ID': 'analyst_id'
        }
    }
}

