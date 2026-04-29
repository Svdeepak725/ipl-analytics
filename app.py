from __future__ import annotations

import html
import textwrap
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd
import streamlit as st


st.set_page_config(page_title="IPL Analytics Dashboard", layout="wide")

st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at top left, #0c1a2b 0%, #07111f 38%, #040b16 100%);
            color: #e8eef8;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0a1626 0%, #08111d 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }
        [data-testid="stSidebar"] .stSelectbox,
        [data-testid="stSidebar"] .stTextInput,
        [data-testid="stSidebar"] .stButton {
            margin-bottom: 0.75rem;
        }
        .hero-wrap {
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            gap: 1rem;
            margin-bottom: 1rem;
            padding: 1rem 1.1rem;
            border-radius: 18px;
            background: linear-gradient(135deg, rgba(14, 25, 43, 0.96), rgba(7, 16, 29, 0.88));
            border: 1px solid rgba(255, 255, 255, 0.08);
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.28);
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            line-height: 1.1;
            color: #f5f8ff;
            margin-bottom: 0.25rem;
        }
        .hero-subtitle {
            color: rgba(232, 238, 248, 0.72);
            font-size: 0.95rem;
        }
        .section-title {
            margin: 1.2rem 0 0.8rem;
            color: #f5f8ff;
            font-weight: 700;
            letter-spacing: 0.02em;
        }
        .summary-card {
            border-radius: 18px;
            padding: 1rem 1rem 0.9rem;
            min-height: 92px;
            border: 1px solid rgba(255, 255, 255, 0.08);
            background: linear-gradient(135deg, rgba(16, 26, 43, 0.92), rgba(10, 17, 30, 0.96));
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.2);
            display: flex;
            gap: 0.85rem;
            align-items: center;
        }
        .summary-icon {
            width: 44px;
            height: 44px;
            border-radius: 14px;
            display: grid;
            place-items: center;
            font-size: 1.2rem;
            flex: 0 0 auto;
        }
        .summary-label {
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: rgba(232, 238, 248, 0.72);
            margin-bottom: 0.2rem;
        }
        .summary-value {
            font-size: 1.8rem;
            font-weight: 800;
            color: #ffffff;
            line-height: 1;
        }
        .summary-subtitle {
            font-size: 0.86rem;
            color: rgba(232, 238, 248, 0.72);
            margin-top: 0.15rem;
        }
        .panel-card {
            border-radius: 18px;
            padding: 0.95rem 0.95rem 0.3rem;
            background: linear-gradient(180deg, rgba(13, 22, 36, 0.98), rgba(9, 14, 26, 0.98));
            border: 1px solid rgba(255, 255, 255, 0.08);
            box-shadow: 0 16px 34px rgba(0, 0, 0, 0.24);
            height: 100%;
        }
        .panel-title {
            font-size: 0.92rem;
            font-weight: 800;
            letter-spacing: 0.02em;
            margin-bottom: 0.45rem;
        }
        .accent-orange { color: #ff9d1c; }
        .accent-purple { color: #c16bff; }
        .accent-blue { color: #46a6ff; }
        .accent-cyan { color: #37d6ff; }
        .accent-green { color: #59d98e; }
        .accent-red { color: #ff6464; }
        .accent-gold { color: #ffd166; }
        .accent-teal { color: #3de4b8; }
        .pill-note {
            display: inline-block;
            padding: 0.28rem 0.65rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.08);
            color: rgba(232, 238, 248, 0.84);
            font-size: 0.78rem;
        }
        div[data-testid="stDataFrame"] {
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.08);
        }
        [data-testid="stMetric"] {
            background: linear-gradient(135deg, rgba(17, 28, 45, 0.94), rgba(11, 18, 31, 0.98));
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 0.7rem 0.9rem;
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.18);
        }
        .stButton button {
            background: linear-gradient(135deg, #1f6cff 0%, #0d4ed8 100%);
            color: #ffffff;
            border: 0;
            border-radius: 12px;
            font-weight: 700;
        }
        .stButton button:hover {
            filter: brightness(1.05);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

DATA_DIR = Path(__file__).resolve().parent / "data"
DELIVERIES_CANDIDATES = [
    DATA_DIR / "deliveries.csv",
    DATA_DIR / "ipl_ball_by_ball.csv",
    DATA_DIR / "ball_by_ball.csv",
]
MATCHES_CANDIDATES = [DATA_DIR / "matches.csv"]
METRIC_OPTIONS = [
    "Highest Run Scorer (Orange Cap)",
    "Highest Individual Score",
    "Highest Strike Rate",
    "Best Economy Bowler",
    "Most Dot Balls",
    "Most Wickets (Purple Cap)",
]
DATA_CACHE_VERSION = 2
WINNERS_DATA = [
    {"Year": 2008, "Winner": "Rajasthan Royals", "Runner-Up": "Chennai Super Kings"},
    {"Year": 2009, "Winner": "Deccan Chargers", "Runner-Up": "RCB"},
    {"Year": 2010, "Winner": "CSK", "Runner-Up": "Mumbai Indians"},
    {"Year": 2011, "Winner": "CSK", "Runner-Up": "RCB"},
    {"Year": 2012, "Winner": "KKR", "Runner-Up": "CSK"},
    {"Year": 2013, "Winner": "Mumbai Indians", "Runner-Up": "CSK"},
    {"Year": 2014, "Winner": "KKR", "Runner-Up": "KXIP"},
    {"Year": 2015, "Winner": "Mumbai Indians", "Runner-Up": "CSK"},
    {"Year": 2016, "Winner": "SRH", "Runner-Up": "RCB"},
    {"Year": 2017, "Winner": "Mumbai Indians", "Runner-Up": "RPS"},
    {"Year": 2018, "Winner": "CSK", "Runner-Up": "SRH"},
    {"Year": 2019, "Winner": "Mumbai Indians", "Runner-Up": "CSK"},
    {"Year": 2020, "Winner": "Mumbai Indians", "Runner-Up": "DC"},
    {"Year": 2021, "Winner": "CSK", "Runner-Up": "KKR"},
    {"Year": 2022, "Winner": "GT", "Runner-Up": "RR"},
    {"Year": 2023, "Winner": "CSK", "Runner-Up": "GT"},
    {"Year": 2024, "Winner": "KKR", "Runner-Up": "SRH"},
    {"Year": 2025, "Winner": "RCB", "Runner-Up": "PBKS"},
]


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    normalized = df.copy()
    normalized.columns = (
        normalized.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"[^0-9a-z]+", "_", regex=True)
        .str.replace(r"_+", "_", regex=True)
        .str.strip("_")
    )
    return normalized


def _first_existing(df: pd.DataFrame, candidates: list[str]) -> Optional[str]:
    return next((column for column in candidates if column in df.columns), None)


def _to_numeric(series: pd.Series, default: int = 0) -> pd.Series:
    return pd.to_numeric(series, errors="coerce").fillna(default)


def _season_year_series(series: pd.Series) -> pd.Series:
    parsed = series.astype(str).str.extract(r"(\d{4})", expand=False)
    return pd.to_numeric(parsed, errors="coerce").astype("Int64")


def _safe_text(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().replace({"nan": pd.NA, "None": pd.NA, "<NA>": pd.NA})


def _load_csv(path: Path) -> Optional[pd.DataFrame]:
    if not path.exists():
        return None
    df = pd.read_csv(path)
    return _normalize_columns(df)


def _merge_season_from_matches(deliveries: pd.DataFrame, matches: pd.DataFrame) -> pd.DataFrame:
    delivery_match_col = _first_existing(deliveries, ["match_id", "matchid", "id", "game_id"])
    match_match_col = _first_existing(matches, ["match_id", "matchid", "id", "game_id"])
    match_season_col = _first_existing(matches, ["season", "year"])

    if not delivery_match_col or not match_match_col or not match_season_col:
        return deliveries

    season_map = (
        matches[[match_match_col, match_season_col]]
        .rename(columns={match_season_col: "_match_season"})
        .dropna(subset=[match_match_col])
        .drop_duplicates(subset=[match_match_col])
        .assign(season=lambda frame: _season_year_series(frame["_match_season"]))
        .drop(columns=["_match_season"])
        .rename(columns={match_match_col: delivery_match_col})
    )

    merged = deliveries.merge(season_map, on=delivery_match_col, how="left", suffixes=("", "_match"))
    if "season" in deliveries.columns:
        merged["season"] = merged["season"].where(merged["season"].notna(), merged.get("season_match"))
        if "season_match" in merged.columns:
            merged = merged.drop(columns=["season_match"])
    return merged


def _normalize_ipl_schema(df: pd.DataFrame) -> pd.DataFrame:
    normalized = pd.DataFrame(index=df.index)

    match_col = _first_existing(df, ["match_id", "matchid", "id", "game_id"])
    season_col = _first_existing(df, ["season", "year"])
    batting_col = _first_existing(df, ["batting_team", "team", "batting"])
    bowling_col = _first_existing(df, ["bowling_team", "bowling", "opposition_team", "opposition", "fielding_team"])
    batter_col = _first_existing(df, ["batter", "striker", "batsman", "player", "player_name", "batter_name"])
    bowler_col = _first_existing(df, ["bowler", "bowler_name", "bowling_player", "player"])
    runs_col = _first_existing(df, ["batsman_runs", "runs_off_bat", "runs_scored", "bat_runs", "run"])
    extras_col = _first_existing(df, ["extras", "extra_runs", "extras_runs"])
    dismissed_col = _first_existing(df, ["player_dismissed", "dismissed_player", "wicket_player"])
    dismissal_kind_col = _first_existing(df, ["dismissal_kind", "wicket_type", "kind"])

    if match_col:
        normalized["match_id"] = df[match_col]
    else:
        normalized["match_id"] = pd.NA

    if season_col:
        normalized["season"] = _season_year_series(df[season_col])
    else:
        normalized["season"] = pd.Series([pd.NA] * len(df), dtype="Int64")

    normalized["batting_team"] = _safe_text(df[batting_col]) if batting_col else pd.NA
    normalized["bowling_team"] = _safe_text(df[bowling_col]) if bowling_col else pd.NA
    normalized["batter"] = _safe_text(df[batter_col]) if batter_col else pd.NA
    normalized["striker"] = normalized["batter"]
    normalized["bowler"] = _safe_text(df[bowler_col]) if bowler_col else pd.NA

    if runs_col:
        runs = _to_numeric(df[runs_col], default=0).fillna(0).astype(int)
    else:
        runs = pd.Series([0] * len(df), index=df.index)
    normalized["batsman_runs"] = runs
    normalized["runs_off_bat"] = runs

    if extras_col:
        extras = _to_numeric(df[extras_col], default=0).fillna(0).astype(int)
    else:
        extras = pd.Series([0] * len(df), index=df.index)
    normalized["extras"] = extras

    normalized["player_dismissed"] = _safe_text(df[dismissed_col]) if dismissed_col else pd.NA
    normalized["dismissal_kind"] = _safe_text(df[dismissal_kind_col]) if dismissal_kind_col else pd.NA

    normalized["bowling_unit"] = normalized["bowler"]
    normalized["bowling_unit"] = normalized["bowling_unit"].where(
        normalized["bowling_unit"].notna(), normalized["bowling_team"]
    )
    normalized["bowling_unit"] = normalized["bowling_unit"].where(
        normalized["bowling_unit"].notna(), df.get("opposition_team")
    )

    normalized["batting_team"] = normalized["batting_team"].where(
        normalized["batting_team"].notna(), df.get("team")
    )

    normalized["batter"] = normalized["batter"].where(normalized["batter"].notna(), normalized["striker"])
    normalized["bowler"] = normalized["bowler"].where(normalized["bowler"].notna(), normalized["bowling_unit"])

    if match_col:
        normalized["match_id"] = normalized["match_id"].where(
            normalized["match_id"].notna(), pd.Series(df.index, index=df.index)
        )
    else:
        normalized["match_id"] = pd.Series(df.index, index=df.index)
    normalized["season"] = _season_year_series(normalized["season"])

    return normalized


@st.cache_data(show_spinner=False)
def load_ipl_data(_cache_version: int = DATA_CACHE_VERSION) -> pd.DataFrame:
    deliveries = next((frame for frame in (_load_csv(path) for path in DELIVERIES_CANDIDATES) if frame is not None), None)
    if deliveries is None:
        return pd.DataFrame()

    matches = next((frame for frame in (_load_csv(path) for path in MATCHES_CANDIDATES) if frame is not None), None)
    if matches is not None:
        deliveries = _merge_season_from_matches(deliveries, matches)

    return _normalize_ipl_schema(deliveries)


@st.cache_data(show_spinner=False)
def get_year_options(df: pd.DataFrame) -> list:
    if "season" not in df.columns:
        return ["All Years"]
    seasons = _season_year_series(df["season"]).dropna().astype(int)
    if seasons.empty:
        return ["All Years"]
    return ["All Years"] + sorted(seasons.unique().tolist())


@st.cache_data(show_spinner=False)
def get_team_options(df: pd.DataFrame) -> list[str]:
    team_columns = [column for column in ["batting_team", "bowling_team"] if column in df.columns]
    if not team_columns:
        return ["All Teams"]
    teams = pd.Index([])
    for column in team_columns:
        teams = teams.union(pd.Index(df[column].dropna().astype(str).str.strip().unique()))
    teams = sorted([team for team in teams.tolist() if team])
    return ["All Teams"] + teams


def _filter_data(df: pd.DataFrame, selected_year, selected_team: str) -> pd.DataFrame:
    filtered = df.copy()

    if selected_year != "All Years" and "season" in filtered.columns:
        filtered = filtered[_season_year_series(filtered["season"]) == int(selected_year)]

    if selected_team != "All Teams":
        team_mask = pd.Series(False, index=filtered.index)
        if "batting_team" in filtered.columns:
            team_mask = team_mask | filtered["batting_team"].astype(str).str.strip().eq(selected_team)
        if "bowling_team" in filtered.columns:
            team_mask = team_mask | filtered["bowling_team"].astype(str).str.strip().eq(selected_team)
        filtered = filtered[team_mask]

    return filtered


def _player_search_filter(df: pd.DataFrame, search_text: str) -> pd.DataFrame:
    if not search_text:
        return df

    query = search_text.strip().lower()
    if not query:
        return df

    text_columns = [column for column in ["Player", "Team", "Match ID"] if column in df.columns]
    if not text_columns:
        return df

    mask = pd.Series(False, index=df.index)
    for column in text_columns:
        mask = mask | df[column].astype(str).str.lower().str.contains(query, na=False)
    return df[mask]


def _bowling_unit(df: pd.DataFrame) -> pd.Series:
    if "bowler" in df.columns and df["bowler"].notna().any():
        return df["bowler"].fillna(df.get("bowling_team")).fillna(df.get("opposition_team")).fillna("Unknown")
    if "bowling_team" in df.columns and df["bowling_team"].notna().any():
        return df["bowling_team"].fillna(df.get("opposition_team")).fillna("Unknown")
    if "opposition_team" in df.columns:
        return df["opposition_team"].fillna("Unknown")
    return pd.Series(["Unknown"] * len(df), index=df.index)


def compute_highest_run_scorer(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "batter" not in df.columns:
        return pd.DataFrame()

    if "season" in df.columns:
        result = (
            df.dropna(subset=["season"])
            .assign(season=_season_year_series(df["season"]))
            .dropna(subset=["season"])
            .groupby(["season", "batter"], dropna=False)
            .agg(Runs=("runs_off_bat", "sum"))
            .reset_index()
            .rename(columns={"batter": "Player"})
            .sort_values(["Runs", "Player"], ascending=[False, True])
            .reset_index(drop=True)
        )
        return result

    result = (
        df.groupby("batter", dropna=False)
        .agg(Runs=("runs_off_bat", "sum"))
        .reset_index()
        .rename(columns={"batter": "Player"})
        .sort_values(["Runs", "Player"], ascending=[False, True])
        .reset_index(drop=True)
    )
    return result


def compute_orange_cap_by_season(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "season" not in df.columns or "batter" not in df.columns:
        return pd.DataFrame()

    season_runs = (
        df.dropna(subset=["season"])
        .assign(season=_season_year_series(df["season"]))
        .dropna(subset=["season"])
        .groupby(["season", "batter"], dropna=False)
        .agg(Runs=("runs_off_bat", "sum"))
        .reset_index()
    )

    if season_runs.empty:
        return pd.DataFrame()

    winners = season_runs.loc[season_runs.groupby("season")["Runs"].idxmax()].copy()
    winners = winners.rename(columns={"batter": "Player"}).sort_values("season", ascending=True).reset_index(drop=True)
    return winners[["season", "Player", "Runs"]]


def compute_orange_cap_for_year(df: pd.DataFrame, selected_year) -> pd.DataFrame:
    if df.empty or "batter" not in df.columns:
        return pd.DataFrame()

    filtered = df.copy()
    if selected_year != "All Years" and "season" in filtered.columns:
        filtered = filtered[_season_year_series(filtered["season"]) == int(selected_year)]

    if filtered.empty:
        return pd.DataFrame()

    result = (
        filtered.groupby("batter", dropna=False)
        .agg(Runs=("runs_off_bat", "sum"))
        .reset_index()
        .rename(columns={"batter": "Player"})
        .sort_values(["Runs", "Player"], ascending=[False, True])
        .reset_index(drop=True)
    )
    return result


def compute_highest_individual_score(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "batter" not in df.columns:
        return pd.DataFrame()

    match_col = "match_id" if "match_id" in df.columns else None
    if match_col is None:
        return pd.DataFrame()

    grouping_columns = [match_col, "batter", "_team"]
    if "season" in df.columns:
        grouping_columns = ["season"] + grouping_columns

    working_df = df.assign(_team=df.get("batting_team", pd.NA))
    if "season" in working_df.columns:
        working_df = working_df.assign(season=_season_year_series(working_df["season"]))

    result = (
        working_df.groupby(grouping_columns, dropna=False)
        .agg(Value=("runs_off_bat", "sum"), Balls=("runs_off_bat", "size"))
        .reset_index()
        .rename(columns={match_col: "Match ID", "batter": "Player", "_team": "Team"})
        .sort_values(["Value", "Balls"], ascending=[False, False])
        .reset_index(drop=True)
    )
    return result


def compute_highest_strike_rate(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "batter" not in df.columns:
        return pd.DataFrame()

    working_df = df.assign(_team=df.get("batting_team", pd.NA))
    if "season" in working_df.columns:
        working_df = working_df.assign(season=_season_year_series(working_df["season"]))
        group_columns = ["season", "batter", "_team"]
    else:
        group_columns = ["batter", "_team"]

    result = (
        working_df.groupby(group_columns, dropna=False)
        .agg(Runs=("runs_off_bat", "sum"), Balls=("runs_off_bat", "size"))
        .reset_index()
        .query("Balls >= 50")
        .assign(Value=lambda frame: (frame["Runs"] / frame["Balls"] * 100).round(2))
        .rename(columns={"batter": "Player", "_team": "Team"})
        .sort_values(["Value", "Runs"], ascending=[False, False])
        .reset_index(drop=True)
    )
    return result


def compute_best_economy_bowler(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()

    bowling_unit = _bowling_unit(df)
    total_runs = df["runs_off_bat"].fillna(0) + df["extras"].fillna(0)
    working_df = df.assign(_unit=bowling_unit, _runs_conceded=total_runs)
    if "season" in working_df.columns:
        working_df = working_df.assign(season=_season_year_series(working_df["season"]))
        group_columns = ["season", "_unit"]
    else:
        group_columns = ["_unit"]
    result = (
        working_df.groupby(group_columns, dropna=False)
        .agg(**{"Runs Conceded": ("_runs_conceded", "sum"), "Balls": ("_runs_conceded", "size")})
        .reset_index()
        .assign(Overs=lambda frame: (frame["Balls"] / 6).round(2))
        .assign(Value=lambda frame: (frame["Runs Conceded"] / frame["Overs"]).round(2))
        .rename(columns={"_unit": "Player"})
        .sort_values(["Value", "Runs Conceded"], ascending=[True, True])
        .reset_index(drop=True)
    )
    return result


def compute_most_dot_balls(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "batter" not in df.columns:
        return pd.DataFrame()

    dot_mask = (df["runs_off_bat"].fillna(0) == 0) & (df["extras"].fillna(0) == 0)
    working_df = df.loc[dot_mask].assign(_team=df.get("batting_team", pd.NA))
    if "season" in working_df.columns:
        working_df = working_df.assign(season=_season_year_series(working_df["season"]))
        group_columns = ["season", "batter", "_team"]
    else:
        group_columns = ["batter", "_team"]
    result = (
        working_df.groupby(group_columns, dropna=False)
        .size()
        .reset_index(name="Value")
        .rename(columns={"batter": "Player", "_team": "Team"})
        .sort_values(["Value", "Player"], ascending=[False, True])
        .reset_index(drop=True)
    )
    return result


def compute_most_wickets(df: pd.DataFrame) -> Tuple[pd.DataFrame, Optional[str]]:
    required = {"player_dismissed", "dismissal_kind"}
    if df.empty or not required.issubset(df.columns):
        return pd.DataFrame(), "Wicket columns not available in the current dataset. Add deliveries.csv with player_dismissed and dismissal_kind to enable this metric."

    dismissal_kind = df["dismissal_kind"].astype(str).str.strip().str.lower()
    dismissal_mask = df["player_dismissed"].notna() & df["player_dismissed"].astype(str).str.strip().ne("") & dismissal_kind.ne("run out")
    wicket_rows = df.loc[dismissal_mask].copy()
    if wicket_rows.empty:
        return pd.DataFrame(), "No non-run-out dismissals were found for the selected filters."

    if "season" in wicket_rows.columns:
        wicket_rows = wicket_rows.assign(season=_season_year_series(wicket_rows["season"]))
        group_columns = ["season", "_unit"]
    else:
        group_columns = ["_unit"]

    result = (
        wicket_rows.assign(_unit=_bowling_unit(wicket_rows))
        .groupby(group_columns, dropna=False)
        .size()
        .reset_index(name="Value")
        .rename(columns={"_unit": "Player"})
        .sort_values(["Value", "Player"], ascending=[False, True])
        .reset_index(drop=True)
    )
    return result, None


METRIC_FUNCTIONS = {
    "Highest Run Scorer (Orange Cap)": compute_highest_run_scorer,
    "Highest Individual Score": compute_highest_individual_score,
    "Highest Strike Rate": compute_highest_strike_rate,
    "Best Economy Bowler": compute_best_economy_bowler,
    "Most Dot Balls": compute_most_dot_balls,
    "Most Wickets (Purple Cap)": compute_most_wickets,
}


def _to_int(value) -> int:
    try:
        if pd.isna(value):
            return 0
    except TypeError:
        pass
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def _safe_number(value, digits: int = 0) -> str:
    try:
        if pd.isna(value):
            return "N/A"
    except TypeError:
        pass
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if digits == 0:
        return f"{int(round(number)):,}"
    return f"{number:.{digits}f}"


def _summary_metrics(df: pd.DataFrame) -> dict[str, str]:
    matches = _to_int(df["match_id"].nunique()) if "match_id" in df.columns else 0
    innings = _to_int(df.groupby(["match_id", "batting_team"], dropna=False).ngroups) if {"match_id", "batting_team"}.issubset(df.columns) else matches * 2
    total_runs = _to_int((df["runs_off_bat"].fillna(0) + df["extras"].fillna(0)).sum()) if {"runs_off_bat", "extras"}.issubset(df.columns) else 0
    wickets = 0
    if {"player_dismissed", "dismissal_kind"}.issubset(df.columns):
        dismissal_kind = df["dismissal_kind"].astype(str).str.strip().str.lower()
        wickets = _to_int((df["player_dismissed"].notna() & df["player_dismissed"].astype(str).str.strip().ne("") & dismissal_kind.ne("run out")).sum())
    teams = set()
    for column in ["batting_team", "bowling_team"]:
        if column in df.columns:
            teams.update(df[column].dropna().astype(str).str.strip().tolist())
    return {
        "matches": f"{matches:,}",
        "innings": f"{innings:,}",
        "runs": f"{total_runs:,}",
        "wickets": f"{wickets:,}" if wickets else "N/A",
        "teams": f"{len({team for team in teams if team}):,}",
    }


def _team_totals(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "batting_team" not in df.columns:
        return pd.DataFrame(columns=["Team", "Total Runs"])
    totals = (
        df.assign(_runs=df["runs_off_bat"].fillna(0) + df["extras"].fillna(0))
        .groupby("batting_team", dropna=False)
        .agg(**{"Total Runs": ("_runs", "sum")})
        .reset_index()
        .rename(columns={"batting_team": "Team"})
        .sort_values("Total Runs", ascending=False)
        .reset_index(drop=True)
    )
    return totals


def _dot_balls_by_team(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "batting_team" not in df.columns:
        return pd.DataFrame(columns=["Team", "Dot Balls"])
    dot_mask = (df["runs_off_bat"].fillna(0) == 0) & (df["extras"].fillna(0) == 0)
    return (
        df.loc[dot_mask]
        .groupby("batting_team", dropna=False)
        .size()
        .reset_index(name="Dot Balls")
        .rename(columns={"batting_team": "Team"})
        .sort_values("Dot Balls", ascending=False)
        .reset_index(drop=True)
    )


def _get_winners_df(selected_year) -> pd.DataFrame:
    winners_df = pd.DataFrame(WINNERS_DATA)
    if selected_year != "All Years":
        winners_df = winners_df[winners_df["Year"] == int(selected_year)]
    return winners_df.sort_values("Year", ascending=True).reset_index(drop=True)


def _display_table(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    if df.empty:
        return df
    available = [column for column in columns if column in df.columns]
    return df[available].copy()


def _add_year_column(df: pd.DataFrame, selected_year=None) -> pd.DataFrame:
    display_df = df.copy()
    if "Year" in display_df.columns:
        return display_df

    year_source = None
    if "season" in display_df.columns:
        year_source = display_df["season"]
    elif "Season" in display_df.columns:
        year_source = display_df["Season"]

    if year_source is not None:
        display_df.insert(0, "Year", _season_year_series(year_source))
    elif selected_year not in (None, "All Years"):
        display_df.insert(0, "Year", selected_year)

    return display_df


def _render_table_with_view_more(df: pd.DataFrame, columns: Optional[list[str]] = None, default_rows: int = 5, selected_year=None) -> None:
    if df.empty:
        st.dataframe(df, width="stretch", hide_index=True)
        return

    display_df = _display_table(df, columns) if columns else df.copy()
    display_df = display_df.drop(columns=["Match ID", "match_id"], errors="ignore")
    display_df = _add_year_column(display_df, selected_year=selected_year)
    st.dataframe(display_df.head(default_rows), width="stretch", hide_index=True)

    remaining_rows = len(display_df) - default_rows
    if remaining_rows > 0:
        with st.expander("View more"):
            st.dataframe(display_df, width="stretch", hide_index=True)


def _top_metric_row(df: pd.DataFrame) -> Optional[pd.Series]:
    if df.empty:
        return None
    return df.iloc[0]


def _render_summary_card(label: str, value: str, subtitle: str, accent: str, icon: str) -> None:
    st.markdown(
        f"""
        <div class="summary-card">
            <div class="summary-icon" style="background: {accent};">{icon}</div>
            <div>
                <div class="summary-label">{label}</div>
                <div class="summary-value">{value}</div>
                <div class="summary-subtitle">{subtitle}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_top_player_card(title: str, player: str, value_label: str, value: str, accent: str, season_label: Optional[str] = None) -> None:
    season_text = f"Season {season_label}" if season_label else None
    subtitle = f"{value_label}: {value}"
    if season_text:
        subtitle = f"{season_text} • {subtitle}"
    st.markdown(
        f"""
        <div class="summary-card" style="margin-top: 0.45rem;">
            <div class="summary-icon" style="background: {accent};">⭐</div>
            <div>
                <div class="summary-label">{title}</div>
                <div class="summary-value" style="font-size: 1.35rem;">{player}</div>
                <div class="summary-subtitle">{subtitle}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_ranked_leaderboard(df: pd.DataFrame, value_column: str, label_column: str = "Player", accent: str = "#ff9d1c") -> None:
    if df.empty or value_column not in df.columns or label_column not in df.columns:
        return

    top_rows = df.head(5).copy()
    if top_rows.empty:
        return

    rows_html = []
    for idx, (_, row) in enumerate(top_rows.iterrows(), start=1):
        label = html.escape(str(row[label_column]))
        raw_value = row[value_column]
        numeric_value = float(pd.to_numeric(pd.Series([raw_value]), errors="coerce").fillna(0).iloc[0])
        rows_html.append(
            f"""
            <div style="display:flex; align-items:center; justify-content:space-between; gap:0.9rem; margin:0.45rem 0; padding:0.7rem 0.85rem; border-radius:14px; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.07);">
                <div style="display:flex; align-items:center; gap:0.7rem; min-width:0;">
                    <div style="width:30px; height:30px; border-radius:10px; display:grid; place-items:center; background:{accent}; color:#fff; font-weight:800; font-size:0.8rem;">{idx}</div>
                    <div style="color: rgba(232,238,248,0.96); font-size: 0.9rem; font-weight: 800; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">{label}</div>
                </div>
                <div style="color:#ffffff; font-weight:800; font-size:0.95rem;">{numeric_value:g}</div>
            </div>
            """
        )

    st.markdown(
        textwrap.dedent(
            f"""
            <div style="margin-top: 0.65rem; padding: 0.85rem 0.95rem; border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);">
                <div class="summary-label" style="margin-bottom: 0.55rem;">Top score leaderboard</div>
                {''.join(rows_html)}
            </div>
            """
        ).strip(),
        unsafe_allow_html=True,
    )


def _render_season_winner_cards(df: pd.DataFrame) -> None:
    if df.empty:
        return

    rows = []
    for _, row in df.head(12).iterrows():
        season = html.escape(str(row.get("Season", row.get("season", ""))))
        player = html.escape(str(row.get("Player", "")))
        runs = html.escape(str(row.get("Runs", "")))
        rows.append(
            f"""
            <div style="padding:0.8rem 0.9rem; border-radius:14px; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.07); display:flex; justify-content:space-between; gap:0.85rem; align-items:center; margin-bottom:0.45rem;">
                <div>
                    <div style="font-size:0.78rem; text-transform:uppercase; letter-spacing:0.08em; color: rgba(232,238,248,0.72);">Season {season}</div>
                    <div style="font-size:1rem; font-weight:800; color:#ffffff;">{player}</div>
                </div>
                <div style="min-width:74px; text-align:right; font-size:0.95rem; font-weight:800; color:#ff9d1c;">{runs} runs</div>
            </div>
            """
        )

    st.markdown(
        textwrap.dedent(
            f"""
            <div style="margin-top: 0.75rem; padding: 0.85rem 0.95rem; border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);">
                <div class="summary-label" style="margin-bottom: 0.55rem;">Season winners</div>
                {''.join(rows)}
            </div>
            """
        ).strip(),
        unsafe_allow_html=True,
    )


def _render_metric_cards(df: pd.DataFrame, value_column: str, label_column: str = "Player", title: str = "Top results", season_label: Optional[str] = None) -> None:
    if df.empty or value_column not in df.columns or label_column not in df.columns:
        return

    rows = []
    for _, row in df.head(10).iterrows():
        label = html.escape(str(row[label_column]))
        value = html.escape(str(row[value_column]))
        season_value = row.get("season", row.get("Season", row.get("Year", None)))
        if pd.notna(season_value):
            season_text = f"Season {html.escape(str(season_value))}"
        else:
            season_text = season_label or "Result"
        extras = []
        for key in ["Team", "Match ID"]:
            if key in row.index and pd.notna(row[key]):
                extras.append(f"{html.escape(str(row[key]))}")
        extra_text = " • ".join(extras)
        subtitle = season_text if not extra_text else f"{season_text} • {extra_text}"
        rows.append(
            f"""
            <div style="padding:0.8rem 0.9rem; border-radius:14px; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.07); display:flex; justify-content:space-between; gap:0.85rem; align-items:center; margin-bottom:0.45rem;">
                <div style="min-width:0;">
                    <div style="font-size:0.78rem; text-transform:uppercase; letter-spacing:0.08em; color: rgba(232,238,248,0.72);">{subtitle}</div>
                    <div style="font-size:1rem; font-weight:800; color:#ffffff; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">{label}</div>
                </div>
                <div style="min-width:74px; text-align:right; font-size:0.95rem; font-weight:800; color:#46a6ff;">{value}</div>
            </div>
            """
        )

    st.markdown(
        textwrap.dedent(
            f"""
            <div style="margin-top: 0.75rem; padding: 0.85rem 0.95rem; border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);">
                <div class="summary-label" style="margin-bottom: 0.55rem;">{title}</div>
                {''.join(rows)}
            </div>
            """
        ).strip(),
        unsafe_allow_html=True,
    )


def _render_panel(title: str, accent_class: str, subtitle: str, table_df: pd.DataFrame, note: str, columns: list[str], empty_message: str, selected_year=None) -> None:
    st.markdown(
        f'<div class="panel-card"><div class="panel-title {accent_class}">{title}</div><div class="pill-note">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )
    if table_df.empty:
        st.caption(empty_message)
        return
    st.markdown("<div style='height: 0.55rem;'></div>", unsafe_allow_html=True)
    _render_table_with_view_more(table_df, columns=columns, default_rows=5, selected_year=selected_year)


def _render_orange_cap_focus(selected_year, filtered_df: pd.DataFrame, player_search: str) -> None:
    st.markdown('<div class="section-title">Orange Cap Focus</div>', unsafe_allow_html=True)
    if selected_year == "All Years":
        winners = compute_orange_cap_by_season(filtered_df)
        if player_search.strip():
            winners = _player_search_filter(winners, player_search)
        _render_season_winner_cards(winners.rename(columns={"season": "Season"}))
        return

    ranking = compute_orange_cap_for_year(filtered_df, selected_year)
    ranking = _player_search_filter(ranking, player_search)
    if ranking.empty:
        st.warning("No Orange Cap rows matched the selected filters.")
        return

    top_five = ranking.head(5).copy()
    ranking = ranking.head(1).reset_index(drop=True)
    top_row = _top_metric_row(ranking)
    if top_row is not None:
        season_label = str(selected_year) if selected_year != "All Years" else None
        _render_top_player_card("Top Player", str(top_row["Player"]), "Runs", _safe_number(top_row["Runs"]), "linear-gradient(135deg, #ff9d1c, #ff6f1c)", season_label=season_label)
    _render_ranked_leaderboard(top_five, "Runs", label_column="Player", accent="#ff9d1c")


def _render_metric_result(selected_metric: str, filtered_df: pd.DataFrame, selected_year, player_search: str) -> None:
    if selected_metric == "Highest Run Scorer (Orange Cap)":
        _render_orange_cap_focus(selected_year, filtered_df, player_search)
        return

    result = METRIC_FUNCTIONS[selected_metric](filtered_df)
    note = None
    if isinstance(result, tuple):
        result_df, note = result
    else:
        result_df = result

    result_df = _player_search_filter(result_df, player_search)
    if result_df.empty:
        st.warning("No rows matched this metric after applying the selected filters.")
        return

    st.markdown(f'<div class="section-title">{selected_metric}</div>', unsafe_allow_html=True)

    top_row = _top_metric_row(result_df)
    if top_row is not None:
        value_column = "Value" if "Value" in top_row.index else "Runs"
        _render_top_player_card(
            "Top Player",
            str(top_row["Player"]),
            "Top Value",
            _safe_number(top_row[value_column], 2 if value_column == "Value" and selected_metric in {"Highest Strike Rate", "Best Economy Bowler"} else 0),
            "linear-gradient(135deg, #1f6cff, #0f53d9)",
            season_label=str(selected_year) if selected_year != "All Years" else None,
        )

    value_column = "Value" if "Value" in result_df.columns else "Runs"
    _render_metric_cards(result_df, value_column=value_column, label_column="Player", title="Search results", season_label=str(selected_year) if selected_year != "All Years" else None)


def _render_dashboard_grid(filtered_df: pd.DataFrame, selected_year, player_search: str) -> None:
    orange_cap_df = compute_orange_cap_by_season(filtered_df) if selected_year == "All Years" else compute_orange_cap_for_year(filtered_df, selected_year)
    if player_search.strip() and "Player" in orange_cap_df.columns:
        orange_cap_df = _player_search_filter(orange_cap_df, player_search)

    purple_cap_result = compute_most_wickets(filtered_df)
    purple_cap_df = purple_cap_result[0] if isinstance(purple_cap_result, tuple) else purple_cap_result
    purple_cap_note = purple_cap_result[1] if isinstance(purple_cap_result, tuple) else None
    if player_search.strip() and not purple_cap_df.empty:
        purple_cap_df = _player_search_filter(purple_cap_df, player_search)

    top_runs = _player_search_filter(compute_highest_run_scorer(filtered_df), player_search)
    top_wickets = purple_cap_df.copy()
    top_strike = _player_search_filter(compute_highest_strike_rate(filtered_df), player_search)
    low_economy = _player_search_filter(compute_best_economy_bowler(filtered_df), player_search)
    highest_individual = _player_search_filter(compute_highest_individual_score(filtered_df), player_search)
    lowest_individual = _player_search_filter(compute_highest_individual_score(filtered_df).sort_values(["Value", "Player"], ascending=[True, True]).reset_index(drop=True), player_search)

    st.markdown('<div class="section-title">Key Rankings</div>', unsafe_allow_html=True)
    row_one = st.columns(2)
    with row_one[0]:
        _render_panel(
            "ORANGE CAP HOLDER",
            "accent-orange",
            "Top run scorer",
            orange_cap_df,
            "Season winners are shown in All Years mode.",
            ["season", "Player", "Runs"],
            "No Orange Cap data for the selected filters.",
            selected_year=selected_year,
        )
    with row_one[1]:
        _render_panel(
            "PURPLE CAP HOLDER",
            "accent-purple",
            "Top wicket taker",
            top_wickets,
            purple_cap_note or "Wicket totals based on dismissal data.",
            ["Player", "Value"],
            "Wicket columns are not available in the current dataset.",
            selected_year=selected_year,
        )

    row_two = st.columns(2)
    with row_two[0]:
        _render_panel(
            "TOP RUN GETTERS",
            "accent-blue",
            "Top 5 run scorers",
            top_runs,
            "Ranked by total batting runs.",
            ["Player", "Runs"],
            "No batting runs available.",
            selected_year=selected_year,
        )
    with row_two[1]:
        _render_panel(
            "TOP WICKET TAKERS",
            "accent-cyan",
            "Top 5 wicket takers",
            top_wickets,
            "Non-run-out dismissals only.",
            ["Player", "Value"],
            "Wicket columns are not available in the current dataset.",
            selected_year=selected_year,
        )

    row_three = st.columns(2)
    with row_three[0]:
        _render_panel(
            "HIGHEST STRIKE RATE",
            "accent-green",
            "Minimum 50 balls",
            top_strike,
            "Strike rate = runs / balls × 100.",
            ["Player", "Team", "Value"],
            "No players meet the minimum balls threshold.",
            selected_year=selected_year,
        )
    with row_three[1]:
        _render_panel(
            "LOWEST ECONOMY",
            "accent-red",
            "Minimum 10 overs",
            low_economy,
            "Economy = runs conceded / overs.",
            ["Player", "Value"],
            "No bowling data available.",
            selected_year=selected_year,
        )

    row_four = st.columns(2)
    with row_four[0]:
        _render_panel(
            "LOWEST INDIVIDUAL SCORE",
            "accent-red",
            "Single-innings scores",
            lowest_individual,
            "Lowest batting scores in a single match.",
            ["Player", "Team", "Value"],
            "No match-level score data available.",
            selected_year=selected_year,
        )
    with row_four[1]:
        _render_panel(
            "HIGHEST INDIVIDUAL SCORE",
            "accent-gold",
            "Single-innings scores",
            highest_individual,
            "Highest batting scores in a single match.",
            ["Player", "Team", "Value"],
            "No match-level score data available.",
            selected_year=selected_year,
        )

    st.markdown('<div class="section-title">Team Records</div>', unsafe_allow_html=True)
    team_totals = _team_totals(filtered_df)
    dot_balls = _dot_balls_by_team(filtered_df)
    team_left, team_middle, team_right = st.columns(3)
    with team_left:
        _render_panel(
            "HIGHEST TEAM TOTAL",
            "accent-orange",
            "By batting team",
            team_totals,
            "Total runs scored in the selected filters.",
            ["Team", "Total Runs"],
            "No team total data available.",
            selected_year=selected_year,
        )
    with team_middle:
        _render_panel(
            "LOWEST TEAM TOTAL",
            "accent-red",
            "By batting team",
            team_totals.sort_values("Total Runs", ascending=True),
            "Lowest totals in the selected filters.",
            ["Team", "Total Runs"],
            "No team total data available.",
            selected_year=selected_year,
        )
    with team_right:
        _render_panel(
            "MOST DOT BALLS",
            "accent-teal",
            "By batting team",
            dot_balls,
            "Dot balls where runs_off_bat = 0 and extras = 0.",
            ["Team", "Dot Balls"],
            "No dot-ball data available.",
            selected_year=selected_year,
        )


raw_df = load_ipl_data(DATA_CACHE_VERSION)

if raw_df.empty:
    st.error("No IPL data found. Add deliveries.csv plus matches.csv, or keep data/ipl_ball_by_ball.csv in the data folder.")
    st.stop()

all_years = get_year_options(raw_df)
all_teams = get_team_options(raw_df)

hero_left, hero_right = st.columns([3.2, 1.4], vertical_alignment="bottom")
with hero_left:
    st.markdown(
        """
        <div class="hero-wrap">
            <div>
                <div class="hero-title">IPL Analytics Dashboard</div>
                <div class="hero-subtitle">Explore key IPL achievements, records, and season-wise statistics</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with hero_right:
    selected_year = st.selectbox("Select Season (Year)", all_years, index=len(all_years) - 1 if len(all_years) > 1 else 0)
    refresh_clicked = st.button("Refresh Data", use_container_width=True)

if refresh_clicked:
    load_ipl_data.clear()
    st.rerun()

with st.sidebar:
    st.markdown("### Filters")
    selected_metric = st.selectbox("Search Type", METRIC_OPTIONS)
    selected_team = st.selectbox("Team Filter", all_teams, index=0)
    player_search = st.text_input("Search Player", placeholder="Enter player name...")
    search_clicked = st.button("Search", type="primary", use_container_width=True)
    st.markdown("---")
    st.caption("Use the sidebar filters for the focused search result, and the cards below for the full dashboard view.")

filtered_df = _filter_data(raw_df, selected_year, selected_team)
summary = _summary_metrics(filtered_df)

st.markdown('<div class="section-title">Overview</div>', unsafe_allow_html=True)
summary_cols = st.columns(5)
with summary_cols[0]:
    _render_summary_card("Matches", summary["matches"], "Completed", "linear-gradient(135deg, #ff9d1c, #ff6f1c)", "🏆")
with summary_cols[1]:
    _render_summary_card("Innings", summary["innings"], "Played", "linear-gradient(135deg, #1f6cff, #0f53d9)", "🏟️")
with summary_cols[2]:
    _render_summary_card("Runs", summary["runs"], "Total Runs", "linear-gradient(135deg, #57d86d, #2aa75a)", "🏏")
with summary_cols[3]:
    _render_summary_card("Wickets", summary["wickets"], "Total wickets", "linear-gradient(135deg, #c16bff, #7c34d8)", "⚡")
with summary_cols[4]:
    _render_summary_card("Teams", summary["teams"], "Competing", "linear-gradient(135deg, #ff6464, #d63b3b)", "👥")

if search_clicked:
    _render_metric_result(selected_metric, filtered_df, selected_year, player_search)

_render_dashboard_grid(filtered_df, selected_year, player_search)

st.markdown('<div class="section-title">IPL Winners List</div>', unsafe_allow_html=True)
winners_df = _get_winners_df(selected_year)
if winners_df.empty:
    st.caption("No winners data available for the selected year.")
else:
    _render_table_with_view_more(winners_df, columns=["Year", "Winner", "Runner-Up"], default_rows=8)
