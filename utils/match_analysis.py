"""Team vs Opposition dot-ball analysis.

Provides analysis focused on which teams faced high dot balls
against their opposition.
"""

from typing import Optional
import pandas as pd
from utils.dotball_calc import filter_dot_balls


def team_vs_opposition_analysis(df: Optional[pd.DataFrame]) -> pd.DataFrame:
    """Analyze dot balls by batting team against opposition.
    
    Returns DataFrame with columns:
    - batting_team: Team that batted
    - opposition_team: Team that bowled
    - dot_balls: Count of dot balls faced
    - percentage: Dot ball percentage
    
    Sorted by dot_balls descending (high dot balls first).
    """
    if df is None or df.empty:
        return pd.DataFrame(
            columns=["batting_team", "opposition_team", "dot_balls", "percentage"]
        )

    # Filter to only dot balls
    dot_df = filter_dot_balls(df)
    if dot_df.empty:
        return pd.DataFrame(
            columns=["batting_team", "opposition_team", "dot_balls", "percentage"]
        )

    # Ensure opposition_team column exists
    if "opposition_team" not in dot_df.columns:
        return pd.DataFrame(
            columns=["batting_team", "opposition_team", "dot_balls", "percentage"]
        )

    # Group by batting_team and opposition_team
    grouped = (
        dot_df.groupby(["batting_team", "opposition_team"], dropna=False)
        .size()
        .reset_index(name="dot_balls")
    )

    # Calculate percentage for each team-opp pairing
    total_by_team_opp = (
        df.groupby(["batting_team", "opposition_team"], dropna=False)
        .size()
        .reset_index(name="total_balls")
    )

    # Merge to get percentage
    result = grouped.merge(total_by_team_opp, on=["batting_team", "opposition_team"])
    result["percentage"] = (
        (result["dot_balls"] / result["total_balls"]) * 100
    ).round(2)
    result = result.drop("total_balls", axis=1)

    # Sort by dot_balls descending
    result = result.sort_values("dot_balls", ascending=False).reset_index(drop=True)

    return result


def highest_dot_ball_teams(df: Optional[pd.DataFrame], top_n: int = 5) -> pd.DataFrame:
    """Return top N teams that faced the highest dot balls against opposition.
    
    Returns DataFrame with columns:
    - batting_team: Team
    - opposition_team: Opposition
    - dot_balls: Dot ball count
    - percentage: Dot ball percentage
    """
    team_vs_opp = team_vs_opposition_analysis(df)
    
    if team_vs_opp.empty:
        return pd.DataFrame()
    
    return team_vs_opp.head(top_n)
