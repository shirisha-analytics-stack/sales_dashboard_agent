# Sales Dashboard Agent (Databricks + Python + Streamlit)

A starter project you can open in Visual Studio Code. It demonstrates an end-to-end workflow:

1. Seed a small, documented sales dataset into Unity Catalog.
2. Chat with a Python dashboard agent.
3. The agent selects approved sales metrics and tables from a metadata registry.
4. The app validates the generated SQL against a read-only allowlist.
5. It previews the results locally.
6. It creates a **draft Databricks AI/BI (Lakeview) dashboard** using the Lakeview REST API.

## Important scope of this starter

- This first version uses a deterministic planner (not an LLM) so the workflow is reproducible and safe to test.
- It creates a Databricks draft dashboard with KPI counter widgets and SQL datasets. The Streamlit app also previews monthly and regional charts.
- The dashboard JSON schema is version-sensitive. If you want additional native Lakeview chart widgets, export a sample dashboard created in your workspace and use its `.lvdash.json` widget structures as templates.
- The sample sales data is fictional. Do not use it for business decisions.
- This starter uses a Databricks personal access token for local development. For shared or production deployment, use OAuth/service-principal authentication and least-privilege permissions. Never commit `.env`.

## 1. Prerequisites

- Visual Studio Code
- Python 3.10 or newer
- A Databricks workspace
- A Databricks SQL Warehouse
- A catalog and schema where you can create tables
- A development token with the required permissions (local test only)

You need:
- `CAN USE` on the SQL Warehouse
- `USE CATALOG` on the target catalog
- `USE SCHEMA`, `CREATE TABLE`, and `SELECT` on the target schema/tables
- Permission to create dashboards in your workspace folder (Workspace access entitlement and dashboard permissions)

## 2. Open the project in VS Code

Unzip the project, then in VS Code choose **File → Open Folder** and select `sales_dashboard_agent`.

Open Terminal → New Terminal and run:

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\\Scripts\\Activate.ps1
```

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

## 3. Configure `.env`

Open `.env` and set the values for your workspace. Do not add quotes unless required.

```dotenv
DATABRICKS_HOST=https://<your-workspace-host>
DATABRICKS_TOKEN=<your-development-token>
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/<your-warehouse-id>
DATABRICKS_WAREHOUSE_ID=<your-warehouse-id>
DATABRICKS_CATALOG=<your-catalog>
DATABRICKS_SCHEMA=sales_agent_demo
DATABRICKS_PARENT_PATH=
```

Example host shape: `https://<workspace-name>.cloud.databricks.com` (the exact host differs by cloud/region).
`DATABRICKS_PARENT_PATH` is optional. Leave it blank to create the dashboard in the caller's home folder. If set, the folder must already exist, for example `/Shared/Analytics`.

Do not put `/` after the host. Do not use a SQL Warehouse name in place of its ID.

## 4. Create the demo tables

1. In Databricks, open **SQL Editor**.
2. Select the SQL Warehouse you configured above.
3. Open `sql/01_create_sales_tables.sql` from this project.
4. Replace `YOUR_CATALOG` with the catalog name from `.env`.
5. Run the script.

It creates:
- `sales_orders`
- `sales_customers`
- `sales_products`

The table names and column definitions are also documented in `metadata/sales_metadata.json`.
The script drops and recreates only the three demo tables in the `sales_agent_demo` schema. Do not run it against a schema containing production tables.

## 5. Check your connection

With the virtual environment active:

```bash
python -m streamlit run app.py
```

The app opens in your browser. Click **Test Databricks connection** in the sidebar. If it succeeds, the app can query the demo tables.

## 6. Create the dashboard

In the chat box, try:

- `Create a sales dashboard`
- `Show monthly revenue`
- `Show revenue by region`
- `Show top products`

The starter planner recognizes those intents and uses fixed, reviewed SQL templates from `agent/sql_templates.py`; it does not let a model invent arbitrary SQL.

Choose **Create Databricks dashboard** to create a draft dashboard in your workspace. The app returns a link to the draft when the API response includes its dashboard ID.

The generated Lakeview draft contains KPI counter widgets for:
- Total revenue
- Order count
- Average order value
- Units sold

The dashboard also includes query datasets for monthly revenue, regional revenue, and product performance. You can open the draft in Databricks and add/edit native charts using the datasets.

## 7. Project structure

```text
sales_dashboard_agent/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── agent/
│   ├── __init__.py
│   ├── dashboard_agent.py
│   └── sql_templates.py
├── metadata/
│   └── sales_metadata.json
├── services/
│   ├── __init__.py
│   ├── databricks_sql.py
│   └── lakeview_api.py
├── sql/
│   └── 01_create_sales_tables.sql
└── tests/
    └── test_guardrails.py
```

## 8. Security and guardrails included

- The planner maps known intents to pre-reviewed SQL templates.
- SQL validator only accepts SELECT/WITH statements.
- SQL validator rejects semicolons, comments, DDL/DML keywords, and statements outside the allowlist.
- Table references are restricted to the configured catalog/schema and the three registered tables.
- Queries have a row limit where appropriate.
- Credentials are loaded from environment variables, not source code.
- Dashboard creation is a separate explicit button (human confirmation).
- The app does not automatically publish the dashboard.

These checks are a starter layer, not a complete security boundary. Databricks Unity Catalog permissions remain the authoritative access control. Use a least-privilege service principal/OAuth in production, and enforce user-level authorization before execution.

## 9. Troubleshooting

**401 / 403 from Databricks**
- Confirm the host and token are correct.
- Confirm the token belongs to the intended workspace.
- Confirm the principal has permission to use the SQL Warehouse and create dashboards.

**SQL warehouse errors**
- Confirm `DATABRICKS_HTTP_PATH` starts with `/sql/1.0/warehouses/`.
- Confirm the warehouse is running/available.
- Confirm the configured catalog/schema and demo tables exist.

**Table not found**
- Run the SQL setup script after replacing `YOUR_CATALOG`.
- Ensure `.env` catalog and schema match the SQL script.

**Dashboard API rejects serialized_dashboard**
- Lakeview dashboard JSON is a versioned format. Create a simple dashboard in your workspace, export its `.lvdash.json`, and compare its widget definitions with `services/lakeview_api.py`.
- API endpoint is `/api/2.0/lakeview/dashboards`.
- The initial implementation intentionally uses the documented counter widget structure and keeps visual chart previews in Streamlit.

## 10. Next engineering steps

1. Replace the deterministic planner with LangGraph or an LLM tool-calling agent only after the deterministic workflow passes.
2. Add a metadata sync tool using `information_schema` and Unity Catalog comments.
3. Add per-user identity passthrough or a scoped service principal.
4. Add dashboard update/versioning, approval, audit logging, and MLflow tracing.
5. Add more Lakeview visualizations by reusing widget JSON exported from your workspace.
6. Deploy the app as a Databricks App after local validation.
