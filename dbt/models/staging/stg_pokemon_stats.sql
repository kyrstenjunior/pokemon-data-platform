with source as (
    select *
    from read_parquet('../data/silver/pokemon_stats.parquet')
)

select
    cast(pokemon_id as integer) as pokemon_id,
    lower(trim(stat_name)) as stat_name,
    cast(base_stat as integer) as base_stat,
    cast(effort as integer) as effort
from source
where pokemon_id is not null
    and stat_name is not null