"""
Download raw NBA stats for Spacewise and save them to data/raw/.

Run from the project folder, with the virtual environment active:
    python pipeline/pull_data.py                   # every season in SEASONS
    python pipeline/pull_data.py --season 2025-26  # one season (good for a test run)

Project rules this script follows (see CLAUDE.md):
- It waits PAUSE_SECONDS after every request to NBA.com.
- It skips any table that is already saved, so nothing is downloaded twice.
"""

import argparse
import time
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import (
    leaguedashlineups,
    leaguedashplayerbiostats,
    leaguedashplayershotlocations,
    leaguedashplayerstats,
    leaguedashptstats,
    playerestimatedmetrics,
)

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

# Train on 2018-19 through 2024-25; 2025-26 is the test season (never trained on).
SEASONS = [
    "2018-19",
    "2019-20",
    "2020-21",
    "2021-22",
    "2022-23",
    "2023-24",
    "2024-25",
    "2025-26",
]

PAUSE_SECONDS = 3.5     # wait after every request (project rule: 3+ seconds)
MAX_TRIES = 3           # NBA.com sometimes times out, so retry a few times
TIMEOUT_SECONDS = 60    # give up on a single request after this long

# data/raw/, found relative to this file so the script works from any folder
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

REGULAR_SEASON = "Regular Season"

# Every table to download for each season:
#   (file name, nba_api endpoint, settings to send NBA.com)
TABLES = [
    # --- Five-man lineups: the rows we predict ---
    ("lineups_base", leaguedashlineups.LeagueDashLineups, {
        "group_quantity": 5,
        "measure_type_detailed_defense": "Base",
        "per_mode_detailed": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
    ("lineups_advanced", leaguedashlineups.LeagueDashLineups, {
        "group_quantity": 5,
        "measure_type_detailed_defense": "Advanced",
        "per_mode_detailed": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),

    # --- Individual players: what each player brings ---
    ("players_base", leaguedashplayerstats.LeagueDashPlayerStats, {
        "measure_type_detailed_defense": "Base",
        "per_mode_detailed": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
    ("players_advanced", leaguedashplayerstats.LeagueDashPlayerStats, {
        "measure_type_detailed_defense": "Advanced",
        "per_mode_detailed": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
    ("shot_locations", leaguedashplayershotlocations.LeagueDashPlayerShotLocations, {
        "distance_range": "By Zone",
        "per_mode_detailed": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
    ("tracking_catch_shoot", leaguedashptstats.LeagueDashPtStats, {
        "player_or_team": "Player",
        "pt_measure_type": "CatchShoot",
        "per_mode_simple": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
    ("tracking_pull_up", leaguedashptstats.LeagueDashPtStats, {
        "player_or_team": "Player",
        "pt_measure_type": "PullUpShot",
        "per_mode_simple": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
    ("tracking_possessions", leaguedashptstats.LeagueDashPtStats, {
        "player_or_team": "Player",
        "pt_measure_type": "Possessions",
        "per_mode_simple": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
    ("tracking_rebounding", leaguedashptstats.LeagueDashPtStats, {
        "player_or_team": "Player",
        "pt_measure_type": "Rebounding",
        "per_mode_simple": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
    ("tracking_defense", leaguedashptstats.LeagueDashPtStats, {
        "player_or_team": "Player",
        "pt_measure_type": "Defense",
        "per_mode_simple": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
    ("estimated_metrics", playerestimatedmetrics.PlayerEstimatedMetrics, {
        "season_type": REGULAR_SEASON,
    }),
    ("bio", leaguedashplayerbiostats.LeagueDashPlayerBioStats, {
        "per_mode_simple": "Totals",
        "season_type_all_star": REGULAR_SEASON,
    }),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def shot_locations_table(response):
    """Shot locations come with two header rows: a zone on top ("Corner 3")
    and FGM / FGA / FG_PCT underneath. Join them into one name, e.g. "Corner 3_FGA"."""
    result = response.get_dict()["resultSets"]
    zone_row, stat_row = result["headers"]
    skip = zone_row["columnsToSkip"]    # first few columns (player id, name...) have no zone
    span = zone_row["columnSpan"]       # each zone covers this many stat columns

    columns = []
    for i, stat in enumerate(stat_row["columnNames"]):
        if i < skip:
            columns.append(stat)
        else:
            zone = zone_row["columnNames"][(i - skip) // span]
            columns.append(f"{zone}_{stat}")

    return pd.DataFrame(result["rowSet"], columns=columns)


def download_table(name, endpoint, settings, season):
    """Ask NBA.com for one table. Returns a DataFrame, or None if every try failed."""
    for attempt in range(1, MAX_TRIES + 1):
        try:
            response = endpoint(season=season, timeout=TIMEOUT_SECONDS, **settings)
            if name == "shot_locations":
                table = shot_locations_table(response)
            else:
                table = response.get_data_frames()[0]

            if table.empty:
                raise ValueError("NBA.com returned an empty table")
            return table

        except Exception as error:
            print(f"    try {attempt}/{MAX_TRIES} failed: {error}")
            if attempt < MAX_TRIES:
                time.sleep(PAUSE_SECONDS * attempt * 2)   # wait longer after each failure

        finally:
            time.sleep(PAUSE_SECONDS)   # always pause after a request, success or not

    return None


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Download raw NBA stats into data/raw/.")
    parser.add_argument("--season", help="pull one season only, e.g. 2025-26")
    args = parser.parse_args()

    seasons = [args.season] if args.season else SEASONS
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    saved, skipped, failed = 0, 0, []

    for season in seasons:
        print(f"\n=== {season} ===")
        for name, endpoint, settings in TABLES:
            path = RAW_DIR / f"{name}_{season}.csv"

            if path.exists():
                print(f"  skip   {path.name} (already saved)")
                skipped += 1
                continue

            table = download_table(name, endpoint, settings, season)
            if table is None:
                print(f"  FAILED {path.name}")
                failed.append(path.name)
                continue

            table.to_csv(path, index=False)
            print(f"  saved  {path.name} ({len(table):,} rows)")
            saved += 1

    print(f"\nDone: {saved} saved, {skipped} skipped (cached), {len(failed)} failed.")
    if failed:
        print("Failed tables (re-run the script to retry just these):")
        for file_name in failed:
            print(f"  - {file_name}")


if __name__ == "__main__":
    main()
