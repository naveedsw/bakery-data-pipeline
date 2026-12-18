
    

    create  table
      "warehouse"."gold"."fact_order_lines__dbt_tmp"
  
    
    as (
      -- Fact: one row per product line inside an order
select
    l.line_id,
    l.order_id,
    p.product_key,
    f.customer_key,
    f.date_key,
    l.quantity,
    l.unit_price,
    l.line_total,
    f.is_cancelled
from "warehouse"."silver"."silver_order_lines" l
join "warehouse"."gold"."fact_orders" f
    on l.order_id = f.order_id
left join "warehouse"."gold"."dim_product" p
    on l.product_id = p.product_id
    );
    
  