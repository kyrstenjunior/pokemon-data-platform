with source as (
    select *
    from read_parquet('../data/silver/types.parquet')
)

select
    cast(type_id as integer) as type_id,
    lower(trim(name)) as type_name,
    generation,
    damage_class
from source
where type_id is not null