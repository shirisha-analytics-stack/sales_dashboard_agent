import os
from databricks import sql
import pandas as pd
from dotenv import load_dotenv
from services.guardrails import validate_read_only_sql

load_dotenv()

def _settings():
    required = ["DATABRICKS_HOST", "DATABRICKS_TOKEN", "DATABRICKS_HTTP_PATH"]
    missing = [k for k in required if not os.getenv(k) or "<" in os.getenv(k, "")]
    if missing:
        raise RuntimeError("Set these values in .env: " + ", ".join(missing))
    host = os.environ["DATABRICKS_HOST"].replace("https://", "").rstrip("/")
    return host, os.environ["DATABRICKS_HTTP_PATH"], os.environ["DATABRICKS_TOKEN"]

def get_connection():
    host, http_path, token = _settings()
    return sql.connect(server_hostname=host, http_path=http_path, access_token=token)

def run_query(query: str) -> pd.DataFrame:
    validate_read_only_sql(query)
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()
            cols = [d[0] for d in cursor.description] if cursor.description else []
    return pd.DataFrame(rows, columns=cols)

def test_connection():
    return run_query("SELECT 1 AS connection_ok")
