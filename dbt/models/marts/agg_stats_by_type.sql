with pokemon_types as (
    select * from {{ ref('stg_pokemon_types') }}
),

stats as (
    select * from {{ ref('fact_pokemon_stats') }}
)

select
    pt.type_name,
    count(distinct pt.pokemon_id) as pokemon_count,
    round(avg(s.total_base_stat), 2) as avg_total_base_stat,
    round(avg(s.attack), 2) as avg_attack,
    round(avg(s.defense), 2) as avg_defense,
    round(avg(s.speed), 2) as avg_speed,
    max(s.total_base_stat) as max_total_base_stat
from pokemon_types pt
join stats s
    on pt.pokemon_id = s.pokemon_id
group by pt.type_name
order by avg_total_base_stat desc
