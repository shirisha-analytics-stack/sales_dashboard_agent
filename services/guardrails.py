import re

BLOCKED = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|GRANT|REVOKE|"
    r"COPY|CALL|EXECUTE|USE|SET|RESET)\b",
    re.IGNORECASE
)
ALLOWED_TABLES = {"sales_orders", "sales_customers", "sales_products"}

def validate_read_only_sql(sql: str):
    """Conservative starter validation. Databricks grants remain the real security boundary."""
    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL is empty.")
    cleaned = sql.strip()
    if ";" in cleaned:
        raise ValueError("Multiple statements/semicolons are not allowed.")
    if "--" in cleaned or "/*" in cleaned or "*/" in cleaned:
        raise ValueError("SQL comments are not allowed.")
    if not re.match(r"^(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        raise ValueError("Only SELECT or WITH queries are allowed.")
    if BLOCKED.search(cleaned):
        raise ValueError("A blocked SQL operation was detected.")
    # Do not permit arbitrary table identifiers; only registered sales tables.
    refs = re.findall(r"\b(?:FROM|JOIN)\s+([A-Za-z0-9_`.]+)", cleaned, re.IGNORECASE)
    if not refs:
        raise ValueError("Query must read from an approved table.")
    for ref in refs:
        final_name = ref.replace("`", "").split(".")[-1].lower()
        if final_name not in ALLOWED_TABLES:
            raise ValueError(f"Table is not in the approved registry: {final_name}")
    return True
