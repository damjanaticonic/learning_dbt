import sys
import requests
import pandas as pd
import pandas_gbq

# 1. Determine Date
try:
    target_date = sys.argv[1] # Expects YYYY-MM-DD
    print(f"Loading games for: {target_date}")
except IndexError:
    from datetime import datetime
    target_date = datetime.now().strftime('%Y-%m-%d')
    print(f"No date provided. Defaulting to today: {target_date}")

# 2. Fetch from Official NBA Stats API
url = "https://stats.nba.com/stats/scoreboardv2"
params = {
    "GameDate": target_date,
    "LeagueID": "00",
    "DayOffset": "0"
}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Referer": "https://www.nba.com/"
}

print(f"Requesting {url}...")
# We use verify=False to bypass the SSL issue
response = requests.get(url, params=params, headers=headers, verify=False)

if response.status_code != 200:
    print(f"Error: API returned {response.status_code}")
    sys.exit(1)

data = response.json()

# 3. Parse Data
# Result Set 0: GameHeader (IDs, Date, Status)
headers_0 = data['resultSets'][0]['headers']
rows_0 = data['resultSets'][0]['rowSet']
df_header = pd.DataFrame(rows_0, columns=headers_0)

# Result Set 1: LineScore (Points, Team Name, Wins/Losses)
headers_1 = data['resultSets'][1]['headers']
rows_1 = data['resultSets'][1]['rowSet']
df_linescore = pd.DataFrame(rows_1, columns=headers_1)

# --- DEBUGGING STEP ---
# This will print the actual columns so we can find the right name!
print("\n=== DEBUG INFO ===")
print("Available columns:", df_linescore.columns.tolist())
print("==================\n")
# ----------------------

# 4. Merge Data (The Magic Step) 🪄
# We merge the LineScore onto the Header twice: once for Home team, once for Away team.

# Select useful columns from LineScore to avoid clutter
# Note: This line below is where it was crashing because 'TEAM_NICKNAME' might be wrong.
score_cols = ['GAME_ID', 'TEAM_ID', 'PTS', 'TEAM_ABBREVIATION', 'TEAM_CITY_NAME', 'TEAM_NAME', 'FG_PCT']

# Merge Home Team Stats
df_final = pd.merge(
    df_header, 
    df_linescore[score_cols], 
    left_on=['GAME_ID', 'HOME_TEAM_ID'], 
    right_on=['GAME_ID', 'TEAM_ID'], 
    how='left'
).rename(columns={
    'PTS': 'home_score', 
    'TEAM_ABBREVIATION': 'home_team_abbr',
    'TEAM_CITY_NAME': 'home_team_city',
    'TEAM_NAME': 'home_team_name'
})

# Merge Away Team Stats
df_final = pd.merge(
    df_final, 
    df_linescore[score_cols], 
    left_on=['GAME_ID', 'VISITOR_TEAM_ID'], 
    right_on=['GAME_ID', 'TEAM_ID'], 
    how='left',
    suffixes=('', '_away')
).rename(columns={
    'PTS': 'away_score', 
    'TEAM_ABBREVIATION': 'away_team_abbr',
    'TEAM_CITY_NAME': 'away_team_city',
    'TEAM_NAME': 'away_team_name'
})

# 5. Clean & Finalize
final_cols = {
    'GAME_ID': 'game_id',
    'GAME_DATE_EST': 'game_date',
    'GAME_STATUS_TEXT': 'game_status',
    'home_team_name': 'home_team',  # Mapping generic name to specific column
    'home_score': 'home_score',
    'away_team_name': 'away_team',
    'away_score': 'away_score'
}

# Create the clean DataFrame (drop extra columns)
df_clean = df_final[final_cols.keys()].rename(columns=final_cols)

print(f"Found {len(df_clean)} games with scores.")

# 6. Load to BigQuery
project_id = 'iconic-data-analytics-dev' 
dataset_id = 'damjan_dev'
table_id = 'raw_nba_scores'

destination = f"{project_id}.{dataset_id}.{table_id}"

# IMPORTANT: Using 'append' so we can loop through history.
# If schema changes, you might need to run once with 'replace'.
print(f"Saving to {destination}...")
df_clean.to_gbq(destination, project_id=project_id, if_exists='append') 
print("Success.")