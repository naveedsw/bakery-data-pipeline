
    

    create  table
      "warehouse"."gold"."vw_sales_monthly__dbt_tmp"
  
    
    as (
      -- Report table: revenue per month (cancelled orders excluded)
select
    d.year_month,
    count(*)                    as orders,
    sum(f.order_total)          as revenue,
    round(avg(f.order_total),2) as avg_order_value
from "warehouse"."gold"."fact_orders" f
join "warehouse"."gold"."dim_date" d on f.date_key = d.date_key
where f.is_cancelled = false
group by d.year_month
order by d.year_month
    );
    
  