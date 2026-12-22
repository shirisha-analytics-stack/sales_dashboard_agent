import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

def create_sales_dashboard(catalog: str, schema: str, warehouse_id: str):
    host = os.environ["DATABRICKS_HOST"].rstrip("/")
    token = os.environ["DATABRICKS_TOKEN"]
    if not warehouse_id:
        raise RuntimeError("Set DATABRICKS_WAREHOUSE_ID in .env.")
    orders = f"{catalog}.{schema}.sales_orders"
    products = f"{catalog}.{schema}.sales_products"

    dashboard_definition = {
        "datasets": [
            {
                "name": "sales_kpis",
                "displayName": "Sales KPIs",
                "queryLines": [
                    f"""SELECT
SUM(net_amount) AS total_revenue,
COUNT(DISTINCT order_id) AS order_count,
ROUND(SUM(net_amount) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value,
SUM(quantity) AS units_sold
FROM {orders}"""
                ]
            },
            {
                "name": "monthly_revenue",
                "displayName": "Monthly Revenue",
                "queryLines": [
                    f"""SELECT DATE_TRUNC('MONTH', order_date) AS month,
SUM(net_amount) AS revenue
FROM {orders}
GROUP BY DATE_TRUNC('MONTH', order_date)
ORDER BY month"""
                ]
            },
            {
                "name": "regional_revenue",
                "displayName": "Revenue by Region",
                "queryLines": [
                    f"""SELECT region, SUM(net_amount) AS revenue
FROM {orders}
GROUP BY region
ORDER BY revenue DESC"""
                ]
            },
            {
                "name": "product_performance",
                "displayName": "Product Performance",
                "queryLines": [
                    f"""SELECT p.product_name, p.category, SUM(o.quantity) AS units_sold,
SUM(o.net_amount) AS revenue
FROM {orders} o
JOIN {products} p ON o.product_id = p.product_id
GROUP BY p.product_name, p.category
ORDER BY revenue DESC"""
                ]
            }
        ],
        "pages": [
            {
                "name": "sales_overview",
                "displayName": "Sales Overview",
                "pageType": "PAGE_TYPE_CANVAS",
                "layout": [
                    _counter("total_revenue_widget", "Total Revenue", "total_revenue", 0),
                    _counter("order_count_widget", "Orders", "order_count", 2),
                    _counter("aov_widget", "Average Order Value", "average_order_value", 4),
                    _counter("units_widget", "Units Sold", "units_sold", 6)
                ]
            }
        ]
    }

    body = {
        "display_name": "AI Generated - Sales Overview",
        "warehouse_id": warehouse_id,
        "serialized_dashboard": json.dumps(dashboard_definition)
    }
    parent_path = os.getenv("DATABRICKS_PARENT_PATH", "").strip()
    if parent_path:
        body["parent_path"] = parent_path

    response = requests.post(
        f"{host}/api/2.0/lakeview/dashboards",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=body,
        timeout=60
    )
    if not response.ok:
        raise RuntimeError(
            f"Lakeview API failed ({response.status_code}): {response.text[:2000]}"
        )
    return response.json()

def _counter(widget_name, label, field_name, x):
    return {
        "widget": {
            "name": widget_name,
            "queries": [{
                "name": "main_query",
                "query": {
                    "datasetName": "sales_kpis",
                    "fields": [{
                        "name": field_name,
                        "expression": f"SUM(`{field_name}`)" if field_name != "average_order_value"
                                      else "MAX(`average_order_value`)"
                    }],
                    "disaggregated": False
                }
            }],
            "spec": {
                "version": 2,
                "widgetType": "counter",
                "encodings": {
                    "value": {"fieldName": field_name, "displayName": label}
                }
            }
        },
        "position": {"x": x, "y": 0, "width": 2, "height": 3}
    }
