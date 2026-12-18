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
from {{ ref('silver_order_lines') }} l
join {{ ref('fact_orders') }} f
    on l.order_id = f.order_id
left join {{ ref('dim_product') }} p
    on l.product_id = p.product_id
