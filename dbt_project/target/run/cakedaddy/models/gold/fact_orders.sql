
    

    create  table
      "warehouse"."gold"."fact_orders__dbt_tmp"
  
    
    as (
      -- Fact: one row per order (the "header" of a sale)
select
    o.order_id,
    c.customer_key,
    cast(strftime(o.order_date, '%Y%m%d') as integer) as date_key,
    o.status,
    o.is_cancelled,
    o.order_total
from "warehouse"."silver"."silver_orders" o
left join "warehouse"."gold"."dim_customer" c
    on o.customer_id = c.customer_id
    );
    
  