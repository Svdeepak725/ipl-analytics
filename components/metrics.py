import streamlit as st

def show_metrics(total, dots, percent):
    col1, col2, col3 = st.columns(3)
    col1.metric("Balls", total)
    col2.metric("Dot Balls", dots)
    col3.metric("Dot %", f"{percent:.2f}")
