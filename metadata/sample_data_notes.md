# Sample data notes

The SQL seed script creates 30 fictional order lines dated January–December 2026,
six fictional customers, and six fictional products.

Expected dimensions:
- Regions: West, Central, East, South
- Channels: Online, Retail, Partner
- Customer segments: Enterprise, Small Business, Consumer
- Product categories: Accessories, Electronics, Office

The app computes KPI values from Databricks at runtime; it does not hard-code totals.
This prevents the preview and dashboard from drifting if you modify the sample rows.
