-- Silver products: one clean row per product
select
    product_id,
    trim(title)                  as product_title,
    cast(price as decimal(10,2)) as price
from {{ source('raw', 'products') }}
