"""
UI Components Module

This file contains the functions that render the different parts of the
Streamlit user interface, such as the sidebar, the main transaction view,
and the detailed card investigation view.
"""
import streamlit as st
import pandas as pd
from datetime import datetime
import config # Import the configuration file
import numpy as np
def render_sidebar():
    """Renders the sidebar, which contains the file uploader."""
    with st.sidebar:
        st.title("🔎 Fraud Investigation Hub")
        uploaded_file = st.file_uploader("Upload Transaction Data", type=["parquet"])
        if uploaded_file and st.session_state.df is None:
            from data_handler import load_data
            st.session_state.df = load_data(uploaded_file)
        if st.session_state.df is not None:
             st.sidebar.success(f"{len(st.session_state.df)} transactions loaded.")

def trigger_external_update(updated_rows_df, updated_column, new_value):
    """
    Dummy function to simulate triggering an external process after an update.
    This function receives the updated transaction data and logs it to the console.
    In a real-world scenario, this could be an API call to a case management system.
    """
    st.info(f"Triggering external update for {len(updated_rows_df)} transaction(s).")
    
    # Convert the DataFrame slice to a list of dictionaries (a Python object)
    records_to_send = updated_rows_df.to_dict('records')
    
    # For this dummy function, we'll just print the data to the console.
    print(f"--- DUMMY UPDATE TRIGGERED ---")
    print(f"Column Updated: {updated_column}")
    print(f"New Value: {new_value}")
    print(f"Number of Records Affected: {len(records_to_send)}")
    # To avoid flooding the console, we'll print details for the first record only
    if records_to_send:
        print("Details of the first affected record:")
        print(records_to_send[0])
    print(f"---------------------------------")


def update_data(column, new_value, tid, cardno):
    """
    Applies updates to the DataFrame based on propagation rules and triggers the external update function.
    """
    rule = config.PROPAGATION_RULES.get(column)
    if not rule: return

    # Determine the scope of the update based on the rule
    scope_col = rule['scope']
    scope_val = cardno if scope_col == 'cardno' else tid
    
    update_mask = (st.session_state.df[scope_col] == scope_val)
    
    # Apply the primary update
    st.session_state.df.loc[update_mask, column] = new_value

    # Apply any secondary updates defined in the config
    for col_to_update, value_generator in rule['updates'].items():
        st.session_state.df.loc[update_mask, col_to_update] = value_generator() if callable(value_generator) else value_generator

    # --- Trigger the external function ---
    all_columns = list(config.ALL_ALIASES.keys())
    updated_rows_df = st.session_state.df.loc[update_mask, all_columns].copy()
    trigger_external_update(updated_rows_df, column, new_value)
    # --- End of trigger ---

    st.toast(f"Updated '{config.ALL_ALIASES.get(column, column)}' for card {cardno}.")
    st.rerun()


def render_main_view():
    """Renders the main table view with specified columns, filtering, sorting, and interactive elements."""
    st.header("Transaction Overview")
    if st.session_state.df is None:
        st.info("👋 Welcome! Upload a Parquet file using the sidebar to begin.")
        return

    df_display = st.session_state.df.copy()

    # --- Simplified Filters and Sorters ---
    with st.container(border=True):
        st.write("### Filter and Sort Data")
        f1, f2, f3 = st.columns(3)
        
        with f1:
            prediction_display_options = ['All'] + list(config.PREDICTION_MAPPING.values())
            selected_prediction_display = st.selectbox("Filter by Prediction", options=prediction_display_options)

            if selected_prediction_display != 'All':
                # Reverse mapping to find the integer key (0 or 1) from the display value ("Fraud" or "Not Fraud")
                prediction_key_to_filter = None
                for key, value in config.PREDICTION_MAPPING.items():
                    if value == selected_prediction_display:
                        prediction_key_to_filter = key
                        break
                if prediction_key_to_filter is not None:
                    df_display = df_display[df_display['prediction'] == prediction_key_to_filter]

        with f2:
            sort_order = st.radio("Sort Order for Suspicion Score", options=['Descending', 'Ascending'], horizontal=True)

        with f3:
            # Use a toggle to control the sorting state
            st.session_state.sort_by_cardno = st.toggle('Group by Card Number', value=st.session_state.get('sort_by_cardno', False))

        # Apply sorting based on the toggle state
        if st.session_state.sort_by_cardno:
            # When grouped, sort by card number first, then by suspicion score
            df_display = df_display.sort_values(by=['cardno', 'suspicion_score'], ascending=[True, (sort_order == 'Ascending')])
        else:
            # Default sort is by suspicion score only
            df_display = df_display.sort_values(by='suspicion_score', ascending=(sort_order == 'Ascending'))

    st.markdown("---")
    st.write(f"Displaying **{len(df_display)}** transactions.")

    # --- Dynamic Interactive Scrollable Table ---
    # Inject CSS for font size, scrollable container, and single-line content.
    st.markdown(f"""
        <style>
            .table-container {{
                overflow-x: auto; /* Enables horizontal scrolling */
            }}
            .table-container > div > div > div {{ 
                /* Targets the individual cells created by st.columns */
                white-space: nowrap; /* Prevents content from wrapping to the next line */
                display: flex;
                align-items: center; /* Vertical alignment for all cells */
                font-size: {config.MAIN_VIEW_FONT_SIZE}; /* Apply font size from config */
            }}
            /* Target the first column (expand button container) in each row to center its content */
            .table-container > div > div:first-child > div {{
                justify-content: center; /* Horizontal alignment for the button */
            }}
        </style>
    """, unsafe_allow_html=True)

    # Wrap the table in a div with the custom class
    st.markdown('<div class="table-container">', unsafe_allow_html=True)

    cols_to_render = ['expand'] + config.MAIN_VIEW_COLS
    headers = ["Expand"] + [config.ALL_ALIASES.get(col, col.title()) for col in config.MAIN_VIEW_COLS]
    
    header_cols = st.columns(config.MAIN_VIEW_COLUMN_WIDTHS)
    for col, header in zip(header_cols, headers):
        col.markdown(f"**{header}**")

    for _, row in df_display.head(50).iterrows():
        row_cols = st.columns(config.MAIN_VIEW_COLUMN_WIDTHS)
        tid, cardno = row['transactionautoid'], row['cardno']

        for i, col_name in enumerate(cols_to_render):
            target_col = row_cols[i]
            if col_name == 'expand':
                if target_col.button("➕", key=f"expand_{tid}", help="View all transactions for this card"):
                    st.session_state.selected_card, st.session_state.view_mode = cardno, 'detail'
                    st.rerun()
            elif col_name == 'investigation_status':
                current_val = row[col_name]
                idx = config.STATUS_OPTIONS.index(current_val) if current_val in config.STATUS_OPTIONS else 0
                new_val = target_col.selectbox(col_name, config.STATUS_OPTIONS, index=idx, key=f"status_{tid}", label_visibility="collapsed")
                if new_val != current_val:
                    update_data(col_name, new_val, tid, cardno)
            elif col_name == 'is_fraud':
                current_val = row[col_name]
                idx = config.FRAUD_OPTIONS.index(current_val) if current_val in config.FRAUD_OPTIONS else 0
                new_val = target_col.selectbox(col_name, config.FRAUD_OPTIONS, index=idx, key=f"fraud_{tid}", label_visibility="collapsed")
                if new_val != current_val:
                    update_data(col_name, new_val, tid, cardno)
            elif col_name == 'last_update_date':
                display_val = row[col_name].strftime('%Y-m-%d %H:%M') if pd.notna(row[col_name]) else "--"
                target_col.write(display_val)
            elif col_name == 'prediction':
                display_val = config.PREDICTION_MAPPING.get(row.get(col_name), 'Unknown')
                target_col.write(display_val)
            elif isinstance(row.get(col_name), datetime):
                 target_col.write(row[col_name].strftime('%Y-m-%d %H:%M') if pd.notna(row[col_name]) else "--")
            elif isinstance(row.get(col_name), float):
                target_col.write(f"{row.get(col_name, 0):.4f}") # Format to 4 decimal places
            else:
                target_col.write(str(row.get(col_name, "")))
    
    # Close the custom div
    st.markdown('</div>', unsafe_allow_html=True)
            
    if len(df_display) > 50:
        st.warning("Displaying first 50 rows. Use filters to narrow results.")

def render_detail_view():
    """Renders the detailed view for a selected card, showing all its transactions."""
    card_no = st.session_state.selected_card
    st.header(f"Investigation Details for Card: `{card_no}`")

    # Inject CSS for detail view font size
    st.markdown(f"<style>div[data-testid='stExpander'] div[role='button'] + div {{ font-size: {config.DETAIL_VIEW_FONT_SIZE}; }}</style>", unsafe_allow_html=True)


    if st.button("⬅️ Back to Main View"):
        st.session_state.view_mode, st.session_state.selected_card = 'main', None
        st.rerun()

    card_df = st.session_state.df[st.session_state.df['cardno'] == card_no].copy()

    st.subheader("Transaction History")
    for _, row in card_df.iterrows():
        tid = row['transactionautoid']
        title = f"Txn: {tid} | Date: {row.get('transactiondate', pd.NaT).strftime('%Y-m-%d')} | Amount: {row.get('amountspend', 0):.4f}"
        with st.expander(title):
            c1, c2, c3 = st.columns(3)
            categories = {
                "Identifiers & Basic Features": {**config.IDENTIFIERS, **config.BASIC_FEATURES},
                "Engineered Features & Model": {**config.ENGINEERED_FEATURES, **config.MODEL_OUTPUT},
                "Investigation Status": config.INVESTIGATION_COLUMNS
            }
            for i, (title, cols_dict) in enumerate(categories.items()):
                container = [c1, c2, c3][i]
                container.markdown(f"##### {title}")
                for raw_col, alias in cols_dict.items():
                    if raw_col in row and pd.notna(row[raw_col]) and raw_col != 'cardno':
                        if raw_col == 'investigation_status':
                            current_val = row[raw_col]
                            idx = config.STATUS_OPTIONS.index(current_val) if current_val in config.STATUS_OPTIONS else 0
                            new_val = container.selectbox(alias, config.STATUS_OPTIONS, index=idx, key=f"detail_status_{tid}")
                            if new_val != current_val:
                                update_data(raw_col, new_val, tid, card_no)
                        elif raw_col == 'is_fraud':
                            current_val = row[raw_col]
                            idx = config.FRAUD_OPTIONS.index(current_val) if current_val in config.FRAUD_OPTIONS else 0
                            new_val = container.selectbox(alias, config.FRAUD_OPTIONS, index=idx, key=f"detail_fraud_{tid}")
                            if new_val != current_val:
                                update_data(raw_col, new_val, tid, card_no)
                        else:
                            value = row[raw_col]
                            if raw_col == 'last_update_date':
                                value_str = value.strftime('%Y-%m-%d %H:%M') if pd.notna(value) else "--"
                            elif raw_col == 'prediction':
                                value_str = config.PREDICTION_MAPPING.get(value, 'Unknown')
                            elif isinstance(value, float):
                                value_str = f"{value:.4f}"
                            else:
                                value_str = str(value)
                            container.markdown(f"**{alias}:** {value_str}")

