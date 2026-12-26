with source as (
    select *
    from read_parquet('../data/silver/pokemon.parquet')
)

select
    cast(pokemon_id as integer) as pokemon_id,
    lower(trim(name)) as pokemon_name,
    cast(height as integer) as height_dm,
    cast(weight as integer) as weight_hg,
    cast(base_experience as integer) as base_experience,
    cast("order" as integer) as pokedex_order,
    cast(is_default as boolean) as is_default
from source
where pokemon_id is not null