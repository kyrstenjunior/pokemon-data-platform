with pokemon as (
    select * from {{ ref('dim_pokemon') }}
),

stats as (
    select * from {{ ref('fact_pokemon_stats') }}
)

select
    p.generation_name,
    count(distinct p.pokemon_id) as pokemon_count,
    count(distinct case when p.is_legendary then p.pokemon_id end) as lengendary_count,
    count(distinct case when p.is_mythical then p.pokemon_id end) as mythical_count,
    round(avg(s.total_base_stats), 1) as avg_total_base_stats,
    round(avg(s.hp), 1) as avg_hp,
    round(avg(s.attack), 1) as avg_attack,
    rount(avg(s.defense), 1) as avg_defense,
    rount(avg(s.speed), 1) as avg_speed
from pokemon p
left join stats s
    on p.pokemon_id = s.pokemon_id
where p.generation_name is not null
group by p.generation_name
order by p.generation_name