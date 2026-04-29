"""Analysis helpers for dot-ball statistics.

Functions:
- team_dot_analysis(df): group by batting_team and count dot balls
- player_dot_analysis(df): group by batting_team and striker and count dot balls
- top_team(team_df): return row with highest dot_balls

These functions are safe with empty or malformed inputs and return
clean DataFrames (or an empty DataFrame) as needed.
"""

from typing import Optional

import pandas as pd

from utils.dotball_calc import filter_dot_balls


def team_dot_analysis(df: Optional[pd.DataFrame]) -> pd.DataFrame:
    """Return DataFrame with columns `batting_team` and `dot_balls`.

    Safe with None/empty input. Results are sorted by `dot_balls` desc.
    """
    if df is None:
        return pd.DataFrame(columns=["batting_team", "dot_balls"])

    dot_df = filter_dot_balls(df)
    if dot_df.empty:
        return pd.DataFrame(columns=["batting_team", "dot_balls"])

    grouped = (
        dot_df.groupby("batting_team", dropna=False)
        .size()
        .reset_index(name="dot_balls")
        .sort_values("dot_balls", ascending=False)
        .reset_index(drop=True)
    )

    return grouped


def player_dot_analysis(df: Optional[pd.DataFrame]) -> pd.DataFrame:
    """Return DataFrame grouped by `batting_team` and `striker` with dot counts.

    Safe with None/empty input. Results are sorted by `batting_team` then
    `dot_balls` descending to surface top dot-ball players per team.
    """
    if df is None:
        return pd.DataFrame(columns=["batting_team", "striker", "dot_balls"])

    dot_df = filter_dot_balls(df)
    if dot_df.empty:
        return pd.DataFrame(columns=["batting_team", "striker", "dot_balls"])

    # Ensure `striker` column exists
    if "striker" not in dot_df.columns:
        return pd.DataFrame(columns=["batting_team", "striker", "dot_balls"])

    grouped = (
        dot_df.groupby(["batting_team", "striker"], dropna=False)
        .size()
        .reset_index(name="dot_balls")
        .sort_values(["batting_team", "dot_balls"], ascending=[True, False])
        .reset_index(drop=True)
    )

    return grouped


def top_team(team_df: Optional[pd.DataFrame]) -> pd.DataFrame:
    """Return the row (as a DataFrame) with the highest `dot_balls`.

    Expects `team_df` to have columns `batting_team` and `dot_balls`.
    Returns an empty DataFrame when input is empty or malformed.
    """
    if team_df is None or team_df.empty:
        return pd.DataFrame()

    if "dot_balls" not in team_df.columns:
        return pd.DataFrame()

    top = team_df.sort_values("dot_balls", ascending=False).head(1)
    return top.reset_index(drop=True)
