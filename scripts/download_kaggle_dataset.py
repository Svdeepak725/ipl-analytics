"""Download and normalize the IPL Kaggle dataset into the project data folder.

This script downloads the dataset using KaggleHub, extracts the ball-by-ball
CSV, normalizes the key columns used by the app, and writes the result to:

data/ipl_ball_by_ball.csv

Usage:
    python scripts/download_kaggle_dataset.py
"""

from __future__ import annotations

from pathlib import Path
import shutil

import pandas as pd
import kagglehub

DATASET_ID = "anukaggle81/ipl-ball-by-ball-dataset-2008-2025"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = PROJECT_ROOT / "data" / "ipl_ball_by_ball.csv"


def _find_ball_csv(dataset_root: Path) -> Path:
    """Locate the ball-by-ball CSV inside the Kaggle dataset folder."""
    candidates = sorted(dataset_root.rglob("*.csv"))
    for candidate in candidates:
        if "ball_by_ball" in candidate.name.lower():
            return candidate
    if candidates:
        return candidates[0]
    raise FileNotFoundError(f"No CSV files found in {dataset_root}")


def _normalize_ball_data(csv_path: Path) -> pd.DataFrame:
    """Normalize Kaggle ball-by-ball columns into app-compatible columns."""
    df = pd.read_csv(csv_path)
    df.columns = df.columns.astype(str).str.strip().str.lower().str.replace(" ", "_", regex=False)

    match_id_col = "match_id" if "match_id" in df.columns else "id"
    batting_team_col = "batting_team"
    opposition_team_col = "bowling_team" if "bowling_team" in df.columns else "opposition_team"
    striker_col = "striker" if "striker" in df.columns else "batter_name"
    runs_col = "runs_off_bat" if "runs_off_bat" in df.columns else "batsman_run"
    extras_col = "extras" if "extras" in df.columns else "extra_run"

    normalized = pd.DataFrame(
        {
            "match_id": df[match_id_col],
            "batting_team": df[batting_team_col],
            "opposition_team": df[opposition_team_col],
            "striker": df[striker_col],
            "runs_off_bat": pd.to_numeric(df[runs_col], errors="coerce").fillna(0).astype(int),
            "extras": pd.to_numeric(df[extras_col], errors="coerce").fillna(0).astype(int),
        }
    )

    normalized = normalized.dropna(subset=["match_id", "batting_team", "striker"])
    normalized["batting_team"] = normalized["batting_team"].astype(str).str.strip()
    normalized["opposition_team"] = normalized["opposition_team"].astype(str).str.strip()
    normalized["striker"] = normalized["striker"].astype(str).str.strip()
    return normalized


def main() -> None:
    dataset_root = Path(kagglehub.dataset_download(DATASET_ID))
    csv_path = _find_ball_csv(dataset_root)
    normalized = _normalize_ball_data(csv_path)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    normalized.to_csv(OUTPUT_PATH, index=False)

    print(f"Downloaded dataset: {DATASET_ID}")
    print(f"Source CSV: {csv_path}")
    print(f"Saved normalized project data to: {OUTPUT_PATH}")
    print(f"Rows written: {len(normalized)}")


if __name__ == "__main__":
    main()
