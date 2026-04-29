"""Enhanced UI components for team vs opposition analysis."""

from typing import Optional
import pandas as pd
import streamlit as st


def show_team_vs_opposition(team_vs_opp_df: Optional[pd.DataFrame]) -> None:
    """Display teams that faced high dot balls against opposition.
    
    Shows which batting teams faced the most dot balls and against whom.
    """
    st.subheader("⚾ Teams Facing High Dot Balls in IPL 2026")

    if team_vs_opp_df is None or team_vs_opp_df.empty:
        st.info("No data available.")
        return

    try:
        # Display as formatted table
        display_df = team_vs_opp_df.copy()
        display_df.columns = ["Batting Team", "Opposition Team", "Dot Balls", "Dot %"]

        # Show header row with columns
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🏏 Batting Team", display_df.iloc[0]["Batting Team"])
        with col2:
            st.metric("🆚 vs Opposition", display_df.iloc[0]["Opposition Team"])
        with col3:
            st.metric("🎾 Dot Balls", int(display_df.iloc[0]["Dot Balls"]))
        with col4:
            st.metric("📊 Dot %", f"{display_df.iloc[0]['Dot %']:.1f}%")

        # Show remaining rows
        if len(display_df) > 1:
            st.subheader("More Teams:")
            for idx in range(1, len(display_df)):
                row = display_df.iloc[idx]
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.write(row["Batting Team"])
                with col2:
                    st.write(row["Opposition Team"])
                with col3:
                    st.write(str(int(row["Dot Balls"])))
                with col4:
                    st.write(f"{row['Dot %']:.1f}%")

        # Show as dataframe for detailed view
        st.divider()
        st.write("**Detailed View:**")
        st.dataframe(display_df, width="stretch", hide_index=True)

    except Exception as e:
        st.error(f"Unable to display analysis: {str(e)}")


def show_live_stats(df: Optional[pd.DataFrame]) -> None:
    """Display live match statistics."""
    st.subheader("📊 Live Match Statistics")

    if df is None or df.empty:
        st.info("No live data available.")
        return

    try:
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Total Matches",
                df["match_id"].nunique() if "match_id" in df.columns else 0,
            )

        with col2:
            st.metric(
                "Total Balls",
                len(df),
            )

        with col3:
            st.metric(
                "Teams Playing",
                df["batting_team"].nunique() if "batting_team" in df.columns else 0,
            )

    except Exception as e:
        st.error(f"Unable to display stats: {str(e)}")
