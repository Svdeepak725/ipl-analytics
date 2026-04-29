"""Orange Cap (top run scorer) analysis for IPL 2026.

The Orange Cap is awarded to the player with the most runs in the tournament.
"""

from typing import Optional
import pandas as pd


def orange_cap_ranking(df: Optional[pd.DataFrame], top_n: int = 10) -> pd.DataFrame:
    """Calculate top run scorers (Orange Cap candidates).
    
    Returns DataFrame with columns:
    - striker: Player name
    - batting_team: Team
    - runs_off_bat: Runs off bat
    - extras: Extras (wides, no-balls, etc.)
    - total_runs: Total runs scored
    
    Sorted by total_runs descending.
    """
    if df is None or df.empty:
        return pd.DataFrame(
            columns=["striker", "batting_team", "runs_off_bat", "extras", "total_runs"]
        )

    try:
        # Group by striker and team to aggregate runs
        player_runs = (
            df.groupby(["striker", "batting_team"])
            .agg(
                {
                    "runs_off_bat": "sum",
                    "extras": "sum",
                }
            )
            .reset_index()
        )

        # Calculate total runs
        player_runs["total_runs"] = player_runs["runs_off_bat"] + player_runs["extras"]

        # Sort by total runs descending
        player_runs = player_runs.sort_values("total_runs", ascending=False).reset_index(
            drop=True
        )

        return player_runs.head(top_n)
    except Exception:
        return pd.DataFrame(
            columns=["striker", "batting_team", "runs_off_bat", "extras", "total_runs"]
        )


def orange_cap_holder(df: Optional[pd.DataFrame]) -> Optional[pd.Series]:
    """Get the current Orange Cap holder (top run scorer)."""
    ranking = orange_cap_ranking(df, top_n=1)
    if ranking.empty:
        return None
    return ranking.iloc[0]
