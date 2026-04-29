"""AI insights using OpenAI API.

Provides `generate_insight(top_team, player_df)` to generate 2-line cricket
analysis based on team dot-ball stats and top players with highest dot balls.

Requires OPENAI_API_KEY environment variable (loaded from .env if present).
"""

import os
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd

# Load environment variables from .env (if present), overriding stale process values.
load_dotenv(override=True)


def _get_client() -> Optional[OpenAI]:
    """Return OpenAI client if API key is set, else None."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def generate_insight(top_team: pd.DataFrame, player_df: pd.DataFrame) -> str:
    """Generate a 2-line cricket insight based on team and player dot-ball stats.

    Args:
        top_team: DataFrame row with columns `batting_team` and `dot_balls`.
        player_df: DataFrame with columns `batting_team`, `striker`, `dot_balls`.

    Returns:
        Generated 2-line insight text, or a fallback message if API unavailable
        or input is malformed.

    Handles errors gracefully by returning a placeholder message.
    """
    # Validate inputs
    if top_team is None or top_team.empty:
        return "Unable to generate insight: no team data available."

    if player_df is None or player_df.empty:
        return "Unable to generate insight: no player data available."

    # Extract team info
    try:
        team_name = top_team.iloc[0]["batting_team"]
        dot_balls = top_team.iloc[0]["dot_balls"]
    except (KeyError, IndexError, TypeError):
        return "Unable to generate insight: malformed team data."

    # Extract top 3 players
    try:
        # Filter player_df to just this team
        team_players = player_df[player_df["batting_team"] == team_name].copy()
        top_3 = (
            team_players.nlargest(3, "dot_balls")[["striker", "dot_balls"]]
            .to_dict("records")
        )

        if not top_3:
            players_str = "No player data."
        else:
            players_str = ", ".join(
                [f"{p['striker']} ({int(p['dot_balls'])})" for p in top_3]
            )
    except (KeyError, TypeError):
        players_str = "No player data."

    # Build prompt
    prompt = f"""
You are a cricket analyst. Analyze the following team's dot-ball statistics
and provide a 2-line insight.

Team: {team_name}
Total Dot Balls: {int(dot_balls)}
Top Dot-Ball Players: {players_str}

Provide a concise 2-line cricket insight on this team's performance.
    """.strip()

    # Get OpenAI client
    client = _get_client()
    if client is None:
        return "Set OPENAI_API_KEY to generate an AI insight."

    # Call OpenAI API with error handling
    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=150,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error generating insight: {str(e)}"
