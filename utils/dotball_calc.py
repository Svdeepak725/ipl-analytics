"""Dot-ball calculation helpers.

Provides two clean functions:
- `filter_dot_balls(df)` -> DataFrame with only dot-ball rows
- `calculate_stats(df)` -> (total_balls, dot_count, dot_percentage)

Functions handle empty or None inputs safely.
"""

from typing import Tuple

import pandas as pd


def filter_dot_balls(df: pd.DataFrame) -> pd.DataFrame:
    """Return rows where runs_off_bat == 0 and extras == 0.

    If `df` is None or empty, returns an empty DataFrame with the same
    columns (if available) or an empty DataFrame.
    """
    if df is None:
        return pd.DataFrame()

    if df.empty:
        # preserve columns when possible
        return df.iloc[0:0]

    mask = (df.get('runs_off_bat') == 0) & (df.get('extras') == 0)
    return df[mask]


def calculate_stats(df: pd.DataFrame) -> Tuple[int, int, float]:
    """Calculate total balls, dot-ball count and dot percentage.

    Returns a tuple: (total_balls, dot_count, dot_percentage).
    For empty or None input returns (0, 0, 0.0).
    """
    if df is None or df.empty:
        return 0, 0, 0.0

    total = len(df)
    dot_df = filter_dot_balls(df)
    dots = len(dot_df)
    percent = (dots / total) * 100.0 if total > 0 else 0.0

    return total, dots, percent
