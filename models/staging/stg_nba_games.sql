{{
  config(
    materialized='table',
    contract={'enforced': true}
  )
}}

select
    game_id,
    game_date,  -- <--- Add this!
    home_team,
    home_score,
    away_team,
    away_score,
    game_status
from {{ source('nba_source', 'raw_nba_scores') }}

qualify row_number() over (partition by game_id order by game_date) = 1