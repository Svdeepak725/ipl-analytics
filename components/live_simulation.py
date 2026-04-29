import streamlit as st
import time
from utils.dotball_calc import calculate_dot_balls

def run_live(df):
    placeholder = st.empty()
    dot_history = []

    for i in range(1, len(df)+1):
        current = df.iloc[:i]

        total, dots, percent = calculate_dot_balls(current)
        dot_history.append(percent)

        with placeholder.container():
            st.metric("Balls", total)
            st.metric("Dot Balls", dots)
            st.metric("Dot %", f"{percent:.2f}")
            st.line_chart(dot_history)

        time.sleep(0.3)
