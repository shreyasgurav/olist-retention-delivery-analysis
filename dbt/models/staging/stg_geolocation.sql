-- One row per zip code prefix: the average latitude and longitude.
-- The raw table has about 1M rows for about 19K prefixes, and a few points fall outside Brazil.
-- We drop points outside a rough Brazil bounding box before averaging.
select
    geolocation_zip_code_prefix          as zip_prefix,
    avg(cast(geolocation_lat as double)) as lat,
    avg(cast(geolocation_lng as double)) as lng
from {{ source('raw', 'geolocation') }}
where cast(geolocation_lat as double) between -34 and 6
  and cast(geolocation_lng as double) between -74 and -34
group by 1
