
    

    create  table
      "warehouse"."gold"."vw_top_products__dbt_tmp"
  
    
    as (
      -- Report table: best selling products (cancelled orders excluded)
select
    p.product_title,
    sum(l.quantity)   as units_sold,
    sum(l.line_total) as revenue
from "warehouse"."gold"."fact_order_lines" l
join "warehouse"."gold"."dim_product" p on l.product_key = p.product_key
where l.is_cancelled = false
group by p.product_title
order by revenue desc
    );
    
  