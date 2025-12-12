select
    game_id,
    team_name,
    player_name,
    points,
    assists,
    rebounds
from {{ source('nba_source', 'raw_nba_box_scores') }}