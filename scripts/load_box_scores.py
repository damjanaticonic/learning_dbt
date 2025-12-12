import requests
import pandas as pd
import certifi

# 1. Get the list of today's games first
scoreboard_url = "https://cdn.nba.com/static/json/liveData/scoreboard/todaysScoreboard_00.json"
print("Fetching game list...")
response = requests.get(scoreboard_url, verify=False)
games = response.json()['scoreboard']['games']

player_stats = []

# 2. Loop through each game to get the Box Score
for game in games:
    game_id = game['gameId']
    print(f"Fetching box score for game {game_id}...")
    
    # Specific URL for this game's box score
    boxscore_url = f"https://cdn.nba.com/static/json/liveData/boxscore/boxscore_{game_id}.json"
    box_response = requests.get(boxscore_url, verify=False)
    data = box_response.json()['game']
    
    # Extract stats for Home Team Players
    for player in data['homeTeam']['players']:
        player_stats.append({
            'game_id': game_id,
            'team_city': data['homeTeam']['teamCity'],
            'team_name': data['homeTeam']['teamName'],
            'player_id': player['personId'],
            'player_name': player['name'],
            'points': player['statistics']['points'],
            'assists': player['statistics']['assists'],
            'rebounds': player['statistics']['reboundsTotal']
        })

    # Extract stats for Away Team Players
    for player in data['awayTeam']['players']:
        player_stats.append({
            'game_id': game_id,
            'team_city': data['awayTeam']['teamCity'],
            'team_name': data['awayTeam']['teamName'],
            'player_id': player['personId'],
            'player_name': player['name'],
            'points': player['statistics']['points'],
            'assists': player['statistics']['assists'],
            'rebounds': player['statistics']['reboundsTotal']
        })

# 3. Save to BigQuery
if player_stats:
    df = pd.DataFrame(player_stats)
    
    # Settings
    project_id = 'iconic-data-analytics-dev' 
    dataset_id = 'damjan_dev'
    table_id = 'raw_nba_box_scores'  # <--- New table name
    
    destination = f"{project_id}.{dataset_id}.{table_id}"
    
    print(f"Uploading {len(df)} rows to {destination}...")
    import pandas_gbq
    pandas_gbq.to_gbq(df, destination, project_id=project_id, if_exists='replace')
    print("Success! Box scores loaded.")
else:
    print("No player stats found (maybe the games haven't started yet?).")