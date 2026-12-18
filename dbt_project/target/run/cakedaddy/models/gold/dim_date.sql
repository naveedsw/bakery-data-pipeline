
    

    create  table
      "warehouse"."gold"."dim_date__dbt_tmp"
  
    
    as (
      -- Dimension: one row per calendar day (a "date spine")
with days as (
    select cast(d as date) as date_day
    from generate_series(date '2025-01-01', date '2028-12-31', interval 1 day) as t(d)
)

select
    cast(strftime(date_day, '%Y%m%d') as integer) as date_key,   -- e.g. 20261218
    date_day                                      as full_date,
    year(date_day)                                as year,
    quarter(date_day)                             as quarter,
    month(date_day)                               as month,
    monthname(date_day)                           as month_name,
    strftime(date_day, '%Y-%m')                   as year_month,
    day(date_day)                                 as day_of_month,
    dayname(date_day)                             as day_name,
    isodow(date_day) in (6, 7)                    as is_weekend
from days
    );
    
  