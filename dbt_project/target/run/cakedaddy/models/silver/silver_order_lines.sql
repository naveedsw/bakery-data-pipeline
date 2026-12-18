
    

    create  table
      "warehouse"."silver"."silver_order_lines__dbt_tmp"
  
    
    as (
      -- Silver order lines: one row per product line, with the line total worked out
select
    line_id,
    order_id,
    product_id,
    quantity,
    cast(unit_price as decimal(10,2))              as unit_price,
    cast(quantity * unit_price as decimal(10,2))   as line_total
from "warehouse"."raw"."order_lines"
    );
    
  