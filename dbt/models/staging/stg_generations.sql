with source as (
    select * from read_parquet('../data/silver/generations.parquet')
)

select
    cast(generation_id as integer) as generation_id,
    lower(trim(generation_name)) as generation_name,
    trim(display_name) as display_name
from source
where generation_id is not null