-- 1. DROP Tables if they exist to allow re-runs
DROP TABLE IF EXISTS Final_Cleaned_Data;

-- 2. Create the Master Table
CREATE TABLE Final_Cleaned_Data AS
WITH UniqueOrders AS (
    SELECT 
        *,
        ROW_NUMBER() OVER(PARTITION BY "Order ID", "Product ID" ORDER BY "Row ID") as row_num
    FROM Orders
)
SELECT 
    o."Row ID",
    o."Order ID",
    
    -- --- FIX: PASS RAW DATES ---
    -- Do NOT use strftime here. It fails on MM/DD/YYYY formats.
    -- We pass the raw string to Python instead.
    o."Order Date",
    o."Ship Date",
    
    -- Ship Mode
    UPPER(TRIM(o."Ship Mode")) as ShipMode,
    
    -- Customer & Location
    o."Customer ID",
    UPPER(TRIM(o."Customer Name")) as "Customer Name",
    o."Segment",
    UPPER(TRIM(o."City")) as City,
    UPPER(TRIM(o."State")) as State,
    UPPER(TRIM(o."Region")) as Region,
    
    -- Product
    o."Product ID",
    UPPER(TRIM(o."Category")) as Category,
    UPPER(TRIM(o."Sub-Category")) as "Sub-Category",
    o."Product Name",
    
    -- Metrics (Handling Nulls)
    CAST(COALESCE(o."Sales", 0) AS FLOAT) as Sales,
    CAST(COALESCE(o."Quantity", 0) AS INTEGER) as Quantity,
    CAST(COALESCE(o."Discount", 0) AS FLOAT) as Discount,
    CAST(COALESCE(o."Profit", 0) AS FLOAT) as Profit,
    
    -- Status (Defaulting to Delivered since column is missing)
    'Delivered' as Status,

    -- Derived Columns
    (CAST(COALESCE(o."Sales", 0) AS FLOAT) * CAST(COALESCE(o."Quantity", 0) AS INTEGER)) as LineItemTotal,
    
    CASE 
        WHEN o."Sales" > 0 THEN (o."Profit" / o."Sales") 
        ELSE 0 
    END as ProfitMargin,

    -- Returns Logic
    CASE 
        WHEN r."Returned" = 'Yes' THEN 1 
        ELSE 0 
    END as IsReturned,
    
    -- People Logic
    COALESCE(p."Person", 'Unknown Rep') as SalesPerson

FROM UniqueOrders o
LEFT JOIN Returns r ON o."Order ID" = r."Order ID"
LEFT JOIN People p ON o."Region" = p."Region"
WHERE o.row_num = 1;