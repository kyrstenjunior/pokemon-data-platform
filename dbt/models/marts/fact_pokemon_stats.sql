with stats as (
    select * from {{ ref('stg_pokemon_stats') }}
)

select
    pokemon_id,
    max(case when stat_name = 'hp' then base_stat end) as hp,
    max(case when stat_name = 'attack' then base_stat end) as attack,
    max(case when stat_name = 'defense' then base_stat end) as defense,
    max(case when stat_name = 'special-attack' then base_stat end) as special-attack,
    max(case when stat_name = 'special-defense' then base_stat end) as special-defense,
    max(case when stat_name = 'speed' then base_stat end) as speed,
    sum(base_stat) as total_base_stat
from stats
group by pokemon_id