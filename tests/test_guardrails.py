import pytest
from services.guardrails import validate_read_only_sql

def test_select_from_approved_table_passes():
    assert validate_read_only_sql(
        "SELECT SUM(net_amount) FROM demo.sales_agent_demo.sales_orders"
    )

@pytest.mark.parametrize("sql", [
    "DROP TABLE demo.sales_agent_demo.sales_orders",
    "DELETE FROM demo.sales_agent_demo.sales_orders",
    "SELECT * FROM system.information_schema.tables",
    "SELECT * FROM demo.sales_agent_demo.sales_orders; SELECT 1",
    "SELECT * FROM demo.sales_agent_demo.sales_orders -- comment",
])
def test_unsafe_sql_fails(sql):
    with pytest.raises(ValueError):
        validate_read_only_sql(sql)
