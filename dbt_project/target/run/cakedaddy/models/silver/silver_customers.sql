
    

    create  table
      "warehouse"."silver"."silver_customers__dbt_tmp"
  
    
    as (
      -- Silver customers: one clean row per customer
with ranked as (
    select
        *,
        row_number() over (
            partition by customer_id
            order by _ingested_at desc
        ) as rn
    from "warehouse"."raw"."customers"
)

select
    customer_id,
    trim(name)             as customer_name,
    lower(trim(email))     as email,
    trim(city)             as city,
    trim(country)          as country,
    created_at
from ranked
where rn = 1
    );
    
  