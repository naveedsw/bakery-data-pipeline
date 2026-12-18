"""Stage 7: a simple dashboard on the gold tables.

Run with:  streamlit run src/dashboard.py
"""
from pathlib import Path

import duckdb
import streamlit as st

DB_FILE = Path(__file__).resolve().parent.parent / "warehouse.duckdb"

st.set_page_config(page_title="Bakery Sales Dashboard", layout="wide")


@st.cache_data(ttl=60)
def query(sql: str):
    # read_only=True lets the dashboard run while no pipeline is writing
    con = duckdb.connect(str(DB_FILE), read_only=True)
    try:
        return con.execute(sql).df()
    finally:
        con.close()


st.title("Bakery Sales Dashboard")
st.caption("Built on the gold layer: fact_orders, fact_order_lines and the dimensions.")

# ---------- filters ----------
months = query("select distinct year_month from gold.vw_sales_monthly order by 1")["year_month"].tolist()
chosen = st.sidebar.multiselect("Months", months, default=months)
if not chosen:
    st.warning("Pick at least one month in the sidebar.")
    st.stop()
in_list = ", ".join(f"'{m}'" for m in chosen)

# ---------- KPI cards ----------
kpi = query(f"""
    select
        coalesce(sum(case when not f.is_cancelled then f.order_total end), 0) as revenue,
        count(*) filter (where not f.is_cancelled)                            as orders,
        count(*) filter (where f.is_cancelled)                                as cancelled,
        count(*)                                                              as all_orders
    from gold.fact_orders f
    join gold.dim_date d on f.date_key = d.date_key
    where d.year_month in ({in_list})
""").iloc[0]

avg_order = kpi["revenue"] / kpi["orders"] if kpi["orders"] else 0
cancel_rate = kpi["cancelled"] / kpi["all_orders"] if kpi["all_orders"] else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"£{kpi['revenue']:,.0f}")
c2.metric("Orders", f"{int(kpi['orders']):,}")
c3.metric("Avg order value", f"£{avg_order:,.2f}")
c4.metric("Cancellation rate", f"{cancel_rate:.1%}")

# ---------- charts ----------
left, right = st.columns(2)

with left:
    st.subheader("Revenue by month")
    monthly = query(f"""
        select year_month, revenue from gold.vw_sales_monthly
        where year_month in ({in_list}) order by year_month
    """)
    st.bar_chart(monthly, x="year_month", y="revenue")

with right:
    st.subheader("Top products by revenue")
    top = query(f"""
        select p.product_title, sum(l.line_total) as revenue
        from gold.fact_order_lines l
        join gold.dim_product p on l.product_key = p.product_key
        join gold.dim_date d on l.date_key = d.date_key
        where not l.is_cancelled and d.year_month in ({in_list})
        group by 1 order by 2 desc
    """)
    st.bar_chart(top, x="product_title", y="revenue", horizontal=True)

left2, right2 = st.columns(2)

with left2:
    st.subheader("Orders per day")
    daily = query(f"""
        select d.full_date as day, count(*) as orders
        from gold.fact_orders f join gold.dim_date d on f.date_key = d.date_key
        where not f.is_cancelled and d.year_month in ({in_list})
        group by 1 order by 1
    """)
    st.line_chart(daily, x="day", y="orders")

with right2:
    st.subheader("Top 10 cities by revenue")
    cities = query(f"""
        select c.city, sum(f.order_total) as revenue
        from gold.fact_orders f
        join gold.dim_customer c on f.customer_key = c.customer_key
        join gold.dim_date d on f.date_key = d.date_key
        where not f.is_cancelled and d.year_month in ({in_list})
        group by 1 order by 2 desc limit 10
    """)
    st.bar_chart(cities, x="city", y="revenue", horizontal=True)

with st.expander("Show the monthly table"):
    st.dataframe(monthly, width="stretch", hide_index=True)
