-- Dimension: one row per customer
select
    row_number() over (order by customer_id) as customer_key,   -- surrogate key
    customer_id,
    customer_name,
    email,
    city,
    country,
    created_at
from "warehouse"."silver"."silver_customers"