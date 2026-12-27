with source as (
    select *
    from read_parquet('../data/silver/pokemon_types.parquet')
)

select 
    cast(pokemon_id as integer) as pokemon_id,
    cast(type_id as integer) as type_id,
    lower(trim(type_name)) as type_name,
    cast(slot as integer) as slot
from source
where pokemon_id is not null
    and type_id is not null