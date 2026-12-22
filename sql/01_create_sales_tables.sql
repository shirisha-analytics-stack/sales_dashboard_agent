-- DEMO ONLY: replace YOUR_CATALOG with the catalog in your .env file.
-- This script drops/recreates only the sales_agent_demo schema's three demo tables.
-- Do not run against a schema containing production data.

CREATE SCHEMA IF NOT EXISTS YOUR_CATALOG.sales_agent_demo;

DROP TABLE IF EXISTS YOUR_CATALOG.sales_agent_demo.sales_orders;
DROP TABLE IF EXISTS YOUR_CATALOG.sales_agent_demo.sales_customers;
DROP TABLE IF EXISTS YOUR_CATALOG.sales_agent_demo.sales_products;

CREATE TABLE YOUR_CATALOG.sales_agent_demo.sales_customers (
  customer_id STRING NOT NULL,
  customer_name STRING,
  segment STRING,
  country STRING
) USING DELTA;

INSERT INTO YOUR_CATALOG.sales_agent_demo.sales_customers VALUES
('C001', 'Apex Consulting', 'Enterprise', 'USA'),
('C002', 'Bluebird Market', 'Small Business', 'USA'),
('C003', 'Cedar & Co', 'Consumer', 'Canada'),
('C004', 'Delta Office Group', 'Enterprise', 'USA'),
('C005', 'Evergreen Retail', 'Small Business', 'USA'),
('C006', 'Foxtrot Labs', 'Consumer', 'Canada');

CREATE TABLE YOUR_CATALOG.sales_agent_demo.sales_products (
  product_id STRING NOT NULL,
  product_name STRING,
  category STRING
) USING DELTA;

INSERT INTO YOUR_CATALOG.sales_agent_demo.sales_products VALUES
('P001', 'Wireless Mouse', 'Accessories'),
('P002', 'Mechanical Keyboard', 'Accessories'),
('P003', 'USB-C Dock', 'Electronics'),
('P004', '27-inch Monitor', 'Electronics'),
('P005', 'Ergonomic Chair', 'Office'),
('P006', 'Standing Desk', 'Office');

CREATE TABLE YOUR_CATALOG.sales_agent_demo.sales_orders (
  order_id STRING NOT NULL,
  line_id INT NOT NULL,
  order_date DATE,
  customer_id STRING,
  product_id STRING,
  region STRING,
  channel STRING,
  quantity INT,
  unit_price DECIMAL(10,2),
  discount_amount DECIMAL(10,2),
  net_amount DECIMAL(12,2)
) USING DELTA;

INSERT INTO YOUR_CATALOG.sales_agent_demo.sales_orders VALUES
('O1001',1,DATE'2026-01-05','C001','P003','West','Online',2,220.00,20.00,420.00),
('O1002',1,DATE'2026-01-12','C002','P001','Central','Retail',5,28.00,0.00,140.00),
('O1003',1,DATE'2026-01-20','C003','P005','East','Partner',1,310.00,10.00,300.00),
('O1004',1,DATE'2026-02-03','C004','P004','East','Online',3,265.00,45.00,750.00),
('O1005',1,DATE'2026-02-14','C005','P002','South','Retail',4,95.00,20.00,360.00),
('O1006',1,DATE'2026-02-26','C006','P006','West','Partner',1,520.00,20.00,500.00),
('O1007',1,DATE'2026-03-04','C001','P004','West','Online',2,265.00,30.00,500.00),
('O1008',1,DATE'2026-03-11','C002','P003','Central','Retail',2,220.00,0.00,440.00),
('O1009',1,DATE'2026-03-19','C003','P001','East','Online',8,28.00,8.00,216.00),
('O1010',1,DATE'2026-04-02','C004','P006','East','Partner',2,520.00,40.00,1000.00),
('O1011',1,DATE'2026-04-15','C005','P005','South','Retail',2,310.00,20.00,600.00),
('O1012',1,DATE'2026-04-27','C006','P002','West','Online',3,95.00,0.00,285.00),
('O1013',1,DATE'2026-05-06','C001','P006','West','Online',1,520.00,20.00,500.00),
('O1014',1,DATE'2026-05-13','C002','P004','Central','Retail',2,265.00,30.00,500.00),
('O1015',1,DATE'2026-05-21','C003','P003','East','Partner',1,220.00,10.00,210.00),
('O1016',1,DATE'2026-06-03','C004','P005','East','Online',3,310.00,30.00,900.00),
('O1017',1,DATE'2026-06-12','C005','P001','South','Retail',10,28.00,10.00,270.00),
('O1018',1,DATE'2026-06-25','C006','P004','West','Partner',1,265.00,15.00,250.00),
('O1019',1,DATE'2026-07-07','C001','P002','West','Online',5,95.00,25.00,450.00),
('O1020',1,DATE'2026-07-18','C002','P006','Central','Retail',1,520.00,20.00,500.00),
('O1021',1,DATE'2026-08-02','C003','P005','East','Online',1,310.00,10.00,300.00),
('O1022',1,DATE'2026-08-16','C004','P003','East','Partner',4,220.00,40.00,840.00),
('O1023',1,DATE'2026-09-05','C005','P004','South','Retail',2,265.00,30.00,500.00),
('O1024',1,DATE'2026-09-22','C006','P001','West','Online',6,28.00,0.00,168.00),
('O1025',1,DATE'2026-10-04','C001','P005','West','Online',2,310.00,20.00,600.00),
('O1026',1,DATE'2026-10-19','C002','P002','Central','Retail',6,95.00,30.00,540.00),
('O1027',1,DATE'2026-11-03','C003','P006','East','Partner',1,520.00,20.00,500.00),
('O1028',1,DATE'2026-11-17','C004','P004','East','Online',2,265.00,30.00,500.00),
('O1029',1,DATE'2026-12-01','C005','P003','South','Retail',3,220.00,30.00,630.00),
('O1030',1,DATE'2026-12-05','C006','P001','West','Online',12,28.00,16.00,320.00);

-- Helpful metadata comments for Unity Catalog discovery.
COMMENT ON TABLE YOUR_CATALOG.sales_agent_demo.sales_orders IS 'Fictional sales order line data for the sales dashboard demo.';
COMMENT ON COLUMN YOUR_CATALOG.sales_agent_demo.sales_orders.net_amount IS 'Net sales after discounts; use SUM(net_amount) for revenue.';
COMMENT ON TABLE YOUR_CATALOG.sales_agent_demo.sales_customers IS 'Fictional customer dimension for sales analysis.';
COMMENT ON TABLE YOUR_CATALOG.sales_agent_demo.sales_products IS 'Fictional product dimension for sales analysis.';
