"""Small deterministic conversational planner for the first working version."""
from agent.sql_templates import build_plans
from services.guardrails import validate_read_only_sql

class SalesDashboardAgent:
    def __init__(self, catalog: str, schema: str):
        self.plans = build_plans(catalog, schema)

    def respond(self, user_text: str):
        text = user_text.lower().strip()
        if not text:
            return "Tell me what sales view you want, for example: create a sales dashboard."
        if any(word in text for word in ["dashboard", "overview", "sales summary", "kpi"]):
            keys = ["sales_overview", "monthly_revenue", "regional_revenue", "top_products"]
        elif any(word in text for word in ["month", "trend", "over time"]):
            keys = ["monthly_revenue"]
        elif any(word in text for word in ["region", "territory"]):
            keys = ["regional_revenue"]
        elif any(word in text for word in ["product", "top seller", "best seller"]):
            keys = ["top_products"]
        else:
            return ("I can help with sales overview, monthly revenue, revenue by region, "
                    "or top products. Try: 'Create a sales dashboard'.")

        results = []
        for key in keys:
            plan = self.plans[key]
            validate_read_only_sql(plan.sql)
            results.append(plan)
        names = ", ".join(p.title for p in results)
        return f"I understood your request. I will use these approved views: {names}."
