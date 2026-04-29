"""Streamlit UI display functions for dot-ball analytics.

Provides clean, focused display functions for:
- Top team metrics
- Team-level statistics
- Player-level statistics
"""

from typing import Optional

import pandas as pd
import streamlit as st


def show_top_team(top: Optional[pd.DataFrame]) -> None:
    """Display the top team and its dot-ball count using metrics.

    Args:
        top: DataFrame row with columns `batting_team` and `dot_balls`.
             If None or empty, displays a placeholder message.
    """
    st.subheader("🏆 Top Team by Dot Balls")

    if top is None or top.empty:
        st.info("No team data available.")
        return

    try:
        team_name = top.iloc[0]["batting_team"]
        dot_balls = top.iloc[0]["dot_balls"]

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Team", team_name)
        with col2:
            st.metric("Dot Balls", int(dot_balls))
    except (KeyError, IndexError, TypeError):
        st.error("Unable to display team data: malformed input.")


def show_team_stats(team_df: Optional[pd.DataFrame]) -> None:
    """Display team-level dot-ball statistics as a dataframe table.

    Args:
        team_df: DataFrame with columns `batting_team` and `dot_balls`.
                 If None or empty, displays a placeholder message.
    """
    st.subheader("📊 Team Statistics")

    if team_df is None or team_df.empty:
        st.info("No team statistics available.")
        return

    try:
        st.dataframe(team_df, use_container_width=True)
    except Exception as e:
        st.error(f"Unable to display team statistics: {str(e)}")


def show_player_stats(player_df: Optional[pd.DataFrame]) -> None:
    """Display top 5 players by dot balls using a table.

    Args:
        player_df: DataFrame with columns `batting_team`, `striker`, `dot_balls`.
                   If None or empty, displays a placeholder message.
    """
    st.subheader("⭐ Top Players by Dot Balls")

    if player_df is None or player_df.empty:
        st.info("No player statistics available.")
        return

    try:
        # Sort by dot_balls descending and take top 5
        top_5 = (
            player_df.sort_values("dot_balls", ascending=False)
            .head(5)
            .reset_index(drop=True)
        )

        if top_5.empty:
            st.info("No player data available.")
        else:
            st.table(top_5)
    except Exception as e:
        st.error(f"Unable to display player statistics: {str(e)}")
