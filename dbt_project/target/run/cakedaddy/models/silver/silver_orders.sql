
    

    create  table
      "warehouse"."silver"."silver_orders__dbt_tmp"
  
    
    as (
      -- Silver orders: one row per order, latest version only
with ranked as (
    select
        *,
        row_number() over (
            partition by order_id
            order by updated_at desc, _ingested_at desc
        ) as rn
    from "warehouse"."raw"."orders"
)

select
    order_id,
    customer_id,
    created_at,
    cast(created_at as date)                as order_date,
    updated_at,
    lower(trim(status))                     as status,
    (lower(trim(status)) = 'cancelled')     as is_cancelled,
    cast(order_total as decimal(10,2))      as order_total
from ranked
where rn = 1
    );
    
  