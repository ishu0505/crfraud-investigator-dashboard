"""
Main Application File (Driver File)

This is the entry point for the Streamlit fraud detection dashboard.
To run the application, execute `streamlit run fraud_dashboard.py` in your terminal.

This file ties together the different modules:
- config.py: Holds all configurations and settings.
- data_handler.py: Manages data loading and preparation.
- ui_components.py: Contains functions to render the user interface.
"""
import streamlit as st
from ui_components import render_sidebar, render_main_view, render_detail_view

def init_session_state():
    """Initializes session state variables if they don't already exist."""
    if 'df' not in st.session_state:
        st.session_state.df = None
    if 'view_mode' not in st.session_state:
        st.session_state.view_mode = 'main'  # Can be 'main' or 'detail'
    if 'selected_card' not in st.session_state:
        st.session_state.selected_card = None
    if 'sort_by_cardno' not in st.session_state:
        st.session_state.sort_by_cardno = False

def main():
    """
    The main function that orchestrates the application flow.
    It initializes the session state and then calls the appropriate
    rendering function based on the current view mode.
    """
    # Set page config as the first Streamlit command
    st.set_page_config(layout="wide")
    
    init_session_state()
    render_sidebar()

    # Routing logic to display the correct view
    if st.session_state.view_mode == 'main':
        render_main_view()
    elif st.session_state.view_mode == 'detail':
        render_detail_view()

if __name__ == '__main__':
    main()

