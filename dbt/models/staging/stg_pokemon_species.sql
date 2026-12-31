with source as (
    select * from read_parquet('../data/silver/pokemon_species.parquet')
)

select
    cast(species_id as integer) as species_id,
    lower(trim(name)) as species_name,
    lower(trim(generation_name)) as generation_name,
    cast(evolution_chain_id as integer) as evolution_chain_id,
    cast(is_legendary as boolean) as is_legendary,
    cast(is_mythical as boolean) as is_mythical,
    cast(is_baby as boolean) as is_baby,
    cast(capture_rate as integer) as capture_rate,
    cast(base_happiness as integer) as base_happiness,
    lower(trim(growth_rate_name)) as growth_rate_name,
    lower(trim(color_name)) as color_name,
    lower(trim(habitat_name)) as habitat_name,
    lower(trim(shape_name)) as shape_name
from source
where species_id is not null