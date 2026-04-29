"""Test the Orange Cap computation with the current data."""
import pandas as pd

# Helper functions from app.py
def _season_year_series(series):
    parsed = series.astype(str).str.extract(r"(\d{4})", expand=False)
    return pd.to_numeric(parsed, errors="coerce").astype("Int64")

# Load the data
print("Loading data from ipl_ball_by_ball.csv...")
df = pd.read_csv("data/ipl_ball_by_ball.csv")

print(f"Data shape: {df.shape}")
print(f"Data columns: {df.columns.tolist()}")

if df.empty:
    print("ERROR: Data is empty!")
    exit(1)

print(f"\nFirst 2 rows:")
print(df.head(2))

# Check if season column exists
if "season" not in df.columns:
    print("\nERROR: season column not found!")
    exit(1)

print(f"\nUnique seasons: {sorted(df['season'].dropna().unique())}")
print(f"Total rows: {len(df)}")
print(f"Rows with season: {df['season'].notna().sum()}")
print(f"Rows with striker: {df['striker'].notna().sum()}")

# Test the orange cap computation
print("\n" + "="*50)
print("Testing Orange Cap Computation")
print("="*50)

# Group by season and striker to get total runs
season_runs = (
    df.dropna(subset=["season"])
    .assign(season=_season_year_series(df["season"]))
    .dropna(subset=["season"])
    .groupby(["season", "striker"], dropna=False)
    .agg(Runs=("runs_off_bat", "sum"))
    .reset_index()
)

print(f"\nSeason runs shape: {season_runs.shape}")
print(f"First 10 rows:")
print(season_runs.head(10))

if not season_runs.empty:
    winners = season_runs.loc[season_runs.groupby("season")["Runs"].idxmax()].copy()
    winners = winners.rename(columns={"striker": "Player"}).sort_values("season", ascending=True).reset_index(drop=True)
    print(f"\nOrange Cap winners:")
    print(winners)
else:
    print("\nNo season_runs data!")

# Test orange cap for a specific year
print("\n" + "="*50)
print("Testing Orange Cap for 2017")
print("="*50)

filtered = df[df["season"] == 2017].copy()
print(f"Rows for 2017: {len(filtered)}")

if len(filtered) > 0:
    result = (
        filtered.groupby("striker", dropna=False)
        .agg(Runs=("runs_off_bat", "sum"))
        .reset_index()
        .rename(columns={"striker": "Player"})
        .sort_values(["Runs", "Player"], ascending=[False, True])
        .reset_index(drop=True)
    )
    print(f"\nTop 10 scorers in 2017:")
    print(result.head(10))
