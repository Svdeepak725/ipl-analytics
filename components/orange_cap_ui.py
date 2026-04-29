"""UI components for displaying Orange Cap (top run scorer) data."""

from typing import Optional
import pandas as pd
import streamlit as st


def show_orange_cap_holder(holder: Optional[pd.Series]) -> None:
    """Display the current Orange Cap holder prominently."""
    st.markdown("---")
    st.markdown("### 🧡 Orange Cap Holder (Top Run Scorer)")

    if holder is None or holder.empty:
        st.info("No Orange Cap data available.")
        return

    try:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("🏏 Player", holder["striker"])

        with col2:
            st.metric("👕 Team", holder["batting_team"])

        with col3:
            st.metric("🎯 Total Runs", int(holder["total_runs"]))

        with col4:
            st.metric(
                "📊 Breakdown",
                f"{int(holder['runs_off_bat'])} + {int(holder['extras'])}",
            )

    except Exception as e:
        st.error(f"Unable to display Orange Cap: {str(e)}")


def show_orange_cap_ranking(ranking_df: Optional[pd.DataFrame]) -> None:
    """Display top 10 run scorers in a table format."""
    st.markdown("---")
    st.markdown("### 🏆 Orange Cap Top 10 Run Scorers")

    if ranking_df is None or ranking_df.empty:
        st.info("No ranking data available.")
        return

    try:
        display_df = ranking_df.copy()
        display_df.columns = ["Player", "Team", "Runs (Bat)", "Runs (Extra)", "Total Runs"]

        # Format with rank column
        display_df.insert(0, "Rank", range(1, len(display_df) + 1))

        # Convert to display format
        for col in ["Runs (Bat)", "Runs (Extra)", "Total Runs"]:
            display_df[col] = display_df[col].astype(int)

        st.dataframe(display_df, use_container_width=True, hide_index=True)

        # Show top player highlight
        st.divider()
        top = ranking_df.iloc[0]
        st.success(
            f"🥇 **{top['striker']}** ({top['batting_team']}) leads with **{int(top['total_runs'])} runs** this season!"
        )

    except Exception as e:
        st.error(f"Unable to display ranking: {str(e)}")
