"""Merge deliveries and matches data to add season information."""
import pandas as pd

# Load deliveries and matches
print("Loading deliveries.csv...")
deliveries = pd.read_csv("data/deliveries.csv")
print(f"Deliveries shape: {deliveries.shape}")

print("Loading matches.csv...")
matches = pd.read_csv("data/matches.csv")
print(f"Matches shape: {matches.shape}")

# Merge deliveries with matches to get season info
merged = deliveries.merge(
    matches[['id', 'Season']].rename(columns={'id': 'match_id', 'Season': 'season'}),
    on='match_id',
    how='left'
)

# Extract year from season (e.g., "IPL-2017" -> 2017)
merged['season'] = merged['season'].str.extract(r'(\d{4})').astype(int)

# Select and rename columns to canonical format
result = merged[['match_id', 'season', 'batting_team', 'bowling_team', 'batsman', 'batsman_runs', 'extra_runs']].copy()
result.columns = ['match_id', 'season', 'batting_team', 'opposition_team', 'striker', 'runs_off_bat', 'extras']

print(f"\nMerged result shape: {result.shape}")
print(f"\nFirst 2 rows:")
print(result.head(2))

# Save to ipl_ball_by_ball.csv
result.to_csv("data/ipl_ball_by_ball.csv", index=False)
print("\n✓ Saved to ipl_ball_by_ball.csv with season information")
