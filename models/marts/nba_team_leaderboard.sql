with game_logs as (
    select * from {{ ref('nba_game_logs') }}
)

select
    team,
    count(distinct game_id) as total_games,
    sum(is_win) as wins,
    count(distinct game_id) - sum(is_win) as losses,
    
    -- Calculate Win Percentage (handling division by zero just in case)
    round(
        safe_divide(sum(is_win), count(distinct game_id)), 3
    ) as win_percentage,

    -- Splits: Home vs Away
    sum(case when location = 'Home' and is_win = 1 then 1 else 0 end) as home_wins,
    sum(case when location = 'Away' and is_win = 1 then 1 else 0 end) as away_wins,

    -- Points Stats
    sum(team_score) as total_points_for,
    sum(opponent_score) as total_points_against,
    avg(team_score - opponent_score) as avg_point_differential

from game_logs
group by team
order by wins desc