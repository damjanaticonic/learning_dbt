with games as (
    select * from {{ ref('stg_nba_games') }}
),

-- 1. Stack Home and Away games on top of each other
games_unpivoted as (
    select
        game_id,
        home_team as team,
        away_team as opponent,
        home_score as team_score,
        away_score as opponent_score,
        'Home' as location
    from games
    
    union all
    
    select
        game_id,
        away_team as team,
        home_team as opponent,
        away_score as team_score,
        home_score as opponent_score,
        'Away' as location
    from games
)

-- 2. Final calculations
select
    *,
    case 
        when team_score > opponent_score then 1 
        else 0 
    end as is_win
from games_unpivoted