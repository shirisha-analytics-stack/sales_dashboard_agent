import os
import json
import streamlit as st
import plotly.express as px
from dotenv import load_dotenv
from agent.dashboard_agent import SalesDashboardAgent
from agent.sql_templates import build_plans
from services.databricks_sql import run_query, test_connection
from services.lakeview_api import create_sales_dashboard

load_dotenv()
st.set_page_config(page_title="Sales Dashboard Agent", page_icon="📊", layout="wide")

catalog = os.getenv("DATABRICKS_CATALOG", "")
schema = os.getenv("DATABRICKS_SCHEMA", "sales_agent_demo")
warehouse_id = os.getenv("DATABRICKS_WAREHOUSE_ID", "")

st.title("📊 Sales Dashboard Agent")
st.caption("A guarded Python agent that queries approved sales tables and creates a Databricks AI/BI dashboard.")

with st.sidebar:
    st.subheader("Databricks configuration")
    st.write(f"Catalog: `{catalog or 'not configured'}`")
    st.write(f"Schema: `{schema}`")
    st.write(f"Warehouse ID: `{'configured' if warehouse_id else 'not configured'}`")
    if st.button("Test Databricks connection"):
        try:
            st.success(test_connection().to_string(index=False))
        except Exception as exc:
            st.error(str(exc))
    st.divider()
    st.markdown("**Registered tables**")
    st.code(f"{catalog}.{schema}.sales_orders\n{catalog}.{schema}.sales_customers\n{catalog}.{schema}.sales_products")

if not catalog:
    st.warning("Set DATABRICKS_CATALOG in your .env file before querying.")
    st.stop()

agent = SalesDashboardAgent(catalog, schema)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi! Ask me to create a sales dashboard, show monthly revenue, revenue by region, or top products."}
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask for a sales view...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    response = agent.respond(prompt)
    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        st.markdown(response)

st.divider()
st.subheader("Sales data preview")

try:
    plans = build_plans(catalog, schema)
    kpis = run_query(plans["sales_overview"].sql)
    monthly = run_query(plans["monthly_revenue"].sql)
    regions = run_query(plans["regional_revenue"].sql)
    products = run_query(plans["top_products"].sql)

    if not kpis.empty:
        row = kpis.iloc[0]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Net revenue", f"${float(row['total_revenue']):,.2f}")
        c2.metric("Orders", f"{int(row['order_count']):,}")
        c3.metric("Average order value", f"${float(row['average_order_value']):,.2f}")
        c4.metric("Units sold", f"{int(row['units_sold']):,}")

    left, right = st.columns(2)
    with left:
        st.markdown("#### Monthly revenue")
        if not monthly.empty:
            monthly["month"] = monthly["month"].astype(str)
            st.plotly_chart(px.line(monthly, x="month", y="revenue", markers=True,
                                    title="Net revenue by month"), use_container_width=True)
    with right:
        st.markdown("#### Revenue by region")
        if not regions.empty:
            st.plotly_chart(px.bar(regions, x="region", y="revenue",
                                   title="Net revenue by region"), use_container_width=True)

    st.markdown("#### Top products")
    st.dataframe(products, use_container_width=True, hide_index=True)

except Exception as exc:
    st.info("The live preview appears after the demo SQL tables are created and your Databricks connection is configured.")
    st.caption(str(exc))

st.divider()
st.subheader("Create a Databricks AI/BI dashboard")
st.write("This action creates a draft dashboard in your Databricks workspace. Review it in Databricks before publishing.")
confirm = st.checkbox("I understand this creates a new draft dashboard in my workspace.")
if st.button("Create Databricks dashboard", type="primary", disabled=not confirm):
    try:
        result = create_sales_dashboard(catalog, schema, warehouse_id)
        dashboard_id = result.get("dashboard_id")
        st.success(f"Draft dashboard created: {result.get('display_name', 'Sales Overview')}")
        if dashboard_id:
            host = os.getenv("DATABRICKS_HOST", "").rstrip("/")
            st.markdown(f"[Open dashboard draft]({host}/sql/dashboardsv3/{dashboard_id})")
        with st.expander("API response"):
            st.json({k: v for k, v in result.items() if k != "serialized_dashboard"})
    except Exception as exc:
        st.error(f"Could not create dashboard: {exc}")
