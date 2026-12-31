with pokemon as (
    select * from {{ ref('stg_pokemon') }}
),

types_agg as (
    select
        pokemon_id,
        string_agg(type_name, '/' order by slot) as type_combination,
        count(*) as type_count,
        max(case when slot = 1 then type_name end) as primary_type,
        max(case when slot = 2 then type_name end) as secondary_type
    from {{ ref('stg_pokemon_types') }}
    group by pokemon_id
),

species as (
    select * from {{ ref('stg_pokemon_species') }}
)

select
    p.pokemon_id,
    p.pokemon_name,
    p.pokedex_order,
    p.height_dm,
    p.weight_hg,
    p.base_experience,
    p.is_default,
    coalesce(t.type_combination, 'unknown') as type_combination,
    coalesce(t.type_count, 0) as type_count,
    t.primary_type,
    t.secondary_type,
    s.generation_name,
    s.is_legendary,
    s.is_mythical,
    s.is_baby,
    s.capture_rate,
    s.base_happiness,
    s.color_name,
    s.habitat_name
from pokemon p
left join types_agg t
    on p.pokemon_id = t.pokemon_id
left join species s
    on p.pokemon_id = s.species_id