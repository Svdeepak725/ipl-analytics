"""Data loading helpers for the IPL Dot Ball Analyzer.

Loads ball-by-ball data from KaggleHub or CSV and normalizes common
cricket schemas to a canonical format required by this app.
"""

from typing import Iterable, Optional, Any
import os
import logging

import pandas as pd
from dotenv import load_dotenv

# Load environment variables, preferring .env over stale process values.
load_dotenv(override=True)

# Setup logging
logger = logging.getLogger(__name__)

CANONICAL_COLUMNS = [
    "match_id",
    "season",
    "batting_team",
    "opposition_team",
    "striker",
    "runs_off_bat",
    "extras",
]

KAGGLE_DATASET_ID = os.getenv(
    "KAGGLE_DATASET_ID",
    "anukaggle81/ipl-ball-by-ball-dataset-2008-2025",
)


def _pick_first_column(df: pd.DataFrame, candidates: list[str]) -> Optional[str]:
    """Return the first candidate column that exists in DataFrame."""
    for column in candidates:
        if column in df.columns:
            return column
    return None


def _safe_int(series: pd.Series, default: int = 0) -> pd.Series:
    """Convert a series to integers safely with fallback values."""
    return pd.to_numeric(series, errors="coerce").fillna(default).astype(int)


def _normalize_dataframe(raw_df: pd.DataFrame) -> Optional[pd.DataFrame]:
    """Normalize API dataframe to canonical schema used by analysis."""
    if raw_df is None or raw_df.empty:
        return None

    df = raw_df.copy()
    df.columns = (
        df.columns.astype(str).str.strip().str.lower().str.replace(" ", "_", regex=False)
    )

    match_id_col = _pick_first_column(df, ["match_id", "matchid", "id", "game_id"])
    season_col = _pick_first_column(df, ["season", "year"])
    batting_col = _pick_first_column(df, ["batting_team", "team", "batting"])
    opposition_col = _pick_first_column(
        df,
        ["opposition_team", "bowling_team", "fielding_team", "opposition"],
    )
    striker_col = _pick_first_column(df, ["striker", "batter", "batsman", "batter_name", "player_name"])
    runs_col = _pick_first_column(
        df,
        ["runs_off_bat", "batsman_runs", "batsman_run", "run", "runs_batter", "runs_scored"],
    )
    extras_col = _pick_first_column(df, ["extras", "extras_runs", "extra_runs"])

    required_core = [match_id_col, batting_col, striker_col, runs_col]
    if any(col is None for col in required_core):
        return None

    normalized = pd.DataFrame()
    normalized["match_id"] = df[match_id_col]
    normalized["season"] = df[season_col] if season_col else pd.NA
    normalized["batting_team"] = df[batting_col]
    normalized["opposition_team"] = df[opposition_col] if opposition_col else "Unknown"
    normalized["striker"] = df[striker_col]
    normalized["runs_off_bat"] = _safe_int(df[runs_col], default=0)
    normalized["extras"] = _safe_int(df[extras_col], default=0) if extras_col else 0

    normalized = normalized.dropna(subset=["match_id", "batting_team", "striker"])
    if season_col:
        normalized["season"] = _safe_int(normalized["season"], default=2026)
    else:
        normalized["season"] = pd.NA
    normalized["batting_team"] = normalized["batting_team"].astype(str).str.strip()
    normalized["opposition_team"] = normalized["opposition_team"].astype(str).str.strip()
    normalized["striker"] = normalized["striker"].astype(str).str.strip()

    normalized = normalized[CANONICAL_COLUMNS]
    if normalized.empty:
        return None

    return normalized


def _extract_candidate_ball_rows(payload: Any) -> Optional[list[dict[str, Any]]]:
    """Extract likely ball-level rows from nested JSON payloads."""
    if isinstance(payload, list):
        if payload and isinstance(payload[0], dict):
            return payload
        return None

    if not isinstance(payload, dict):
        return None

    preferred_keys = [
        "balls",
        "deliveries",
        "ball_by_ball",
        "data",
        "records",
        "items",
        "match_data",
        "innings",
        "matches",
    ]

    for key in preferred_keys:
        value = payload.get(key)
        if isinstance(value, list) and value and isinstance(value[0], dict):
            return value

    for value in payload.values():
        rows = _extract_candidate_ball_rows(value)
        if rows:
            return rows

    return None


def _fetch_from_kaggle() -> Optional[pd.DataFrame]:
    """Fetch ball-by-ball data from KaggleHub and normalize it."""
    try:
        import kagglehub
    except ImportError:
        logger.info("kagglehub is not installed; skipping Kaggle fetch.")
        return None

    try:
        dataset_path = kagglehub.dataset_download(KAGGLE_DATASET_ID)
        csv_path = os.path.join(dataset_path, "ball_by_ball_ipl_data.csv")
        info_path = os.path.join(dataset_path, "basic_info.csv")

        if not os.path.exists(csv_path):
            logger.warning(f"Kaggle dataset CSV not found: {csv_path}")
            return None

        df = pd.read_csv(csv_path)
        normalized = _normalize_dataframe(df)
        if normalized is None or normalized.empty:
            logger.warning("Unable to normalize Kaggle dataset.")
            return None

        if os.path.exists(info_path):
            logger.info("Loaded Kaggle match metadata alongside ball data.")

        logger.info(f"Successfully loaded {len(normalized)} rows from KaggleHub.")
        return normalized
    except Exception as e:
        logger.warning(f"KaggleHub fetch failed: {e}")
        return None

def _fetch_from_csv(path: str = "data/ipl_ball_by_ball.csv") -> pd.DataFrame:
    """Fetch cricket data from local CSV file.

    Args:
        path: Path to CSV file (default: "data/ipl_ball_by_ball.csv")

    Returns:
        DataFrame if file exists, empty DataFrame otherwise.
    """
    if not os.path.exists(path):
        logger.warning(f"CSV file not found: {path}")
        return pd.DataFrame()

    try:
        logger.info(f"Loading data from CSV: {path}")
        df = pd.read_csv(path)
        normalized = _normalize_dataframe(df)
        if normalized is None:
            logger.warning("CSV does not match required schema.")
            return pd.DataFrame(columns=CANONICAL_COLUMNS)

        logger.info(f"Successfully loaded {len(normalized)} rows from CSV.")
        return normalized
    except pd.errors.EmptyDataError:
        logger.warning(f"CSV file is empty: {path}")
        return pd.DataFrame()
    except Exception as e:
        logger.error(f"Failed to read CSV: {e}")
        return pd.DataFrame()


def load_data(path: str = "data/ipl_ball_by_ball.csv") -> pd.DataFrame:
    """Load cricket match data from local CSV or KaggleHub (with fallback).

    The checked-in CSV is preferred first. If it is missing or unusable,
    the function falls back to KaggleHub when available.

    Args:
        path: Path to CSV file for fallback (default: "data/ipl_ball_by_ball.csv")

    Returns:
        DataFrame with cricket match data, or empty DataFrame if no source available.
    """
    # Prefer the checked-in dataset when it exists so the app starts quickly
    # and uses the local data users just added.
    local_df = _fetch_from_csv(path)
    if not local_df.empty:
        return local_df

    data_source = os.getenv("DATA_SOURCE", "csv").lower()

    if data_source in {"csv", "kaggle"}:
        df = _fetch_from_kaggle()
        if df is not None and not df.empty:
            return df

    return local_df


def get_latest_match(match_ids: Iterable[Any]) -> Optional[Any]:
    """Return the latest (max) match id from an iterable, or None if empty.

    The function accepts any iterable of comparable values (ints, strings,
    etc.) and returns the maximum value or `None` when the input is empty
    or not comparable.
    """
    try:
        return max(match_ids)
    except (ValueError, TypeError):
        return None
