"""Reviewed, parameter-free SQL templates. Table identifiers come only from config."""
from dataclasses import dataclass

@dataclass
class QueryPlan:
    key: str
    title: str
    sql: str
    description: str

def build_plans(catalog: str, schema: str):
    orders = f"{catalog}.{schema}.sales_orders"
    products = f"{catalog}.{schema}.sales_products"
    return {
        "sales_overview": QueryPlan(
            "sales_overview", "Sales overview",
            f"""SELECT
  SUM(net_amount) AS total_revenue,
  COUNT(DISTINCT order_id) AS order_count,
  ROUND(SUM(net_amount) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value,
  SUM(quantity) AS units_sold
FROM {orders}""",
            "Headline sales KPIs."
        ),
        "monthly_revenue": QueryPlan(
            "monthly_revenue", "Monthly revenue",
            f"""SELECT DATE_TRUNC('MONTH', order_date) AS month,
  SUM(net_amount) AS revenue,
  COUNT(DISTINCT order_id) AS order_count
FROM {orders}
GROUP BY DATE_TRUNC('MONTH', order_date)
ORDER BY month""",
            "Revenue and order count by month."
        ),
        "regional_revenue": QueryPlan(
            "regional_revenue", "Revenue by region",
            f"""SELECT region, SUM(net_amount) AS revenue,
  COUNT(DISTINCT order_id) AS order_count
FROM {orders}
GROUP BY region
ORDER BY revenue DESC""",
            "Revenue and orders by sales region."
        ),
        "top_products": QueryPlan(
            "top_products", "Top products",
            f"""SELECT p.product_name, p.category,
  SUM(o.quantity) AS units_sold,
  SUM(o.net_amount) AS revenue
FROM {orders} o
JOIN {products} p ON o.product_id = p.product_id
GROUP BY p.product_name, p.category
ORDER BY revenue DESC
LIMIT 10""",
            "Top products ranked by net revenue."
        )
    }
