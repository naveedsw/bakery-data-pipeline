
    

    create  table
      "warehouse"."gold"."dim_product__dbt_tmp"
  
    
    as (
      -- Dimension: one row per product
select
    row_number() over (order by product_id) as product_key,     -- surrogate key
    product_id,
    product_title,
    price
from "warehouse"."silver"."silver_products"
    );
    
  