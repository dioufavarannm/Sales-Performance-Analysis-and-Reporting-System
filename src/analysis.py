import sqlite3
import pandas as pd
import warnings
from dateutil import parser
from src.data_loader import DB_NAME

warnings.filterwarnings("ignore")

# ---------------- LOAD CLEAN DATA ----------------
def load_cleaned_data():
    conn = sqlite3.connect(DB_NAME)
    try:
        df = pd.read_sql("SELECT * FROM Final_Cleaned_Data", conn)
        if df.empty: return pd.DataFrame()

        # Date Parsing
        def parse_flexible(x):
            try: return parser.parse(str(x)) if pd.notna(x) else pd.NaT
            except: return pd.NaT
            
        df['Order Date'] = df['Order Date'].apply(parse_flexible)
        df['Ship Date'] = df['Ship Date'].apply(parse_flexible)
        
        # Numeric cleanup
        for col in ['Sales', 'Profit', 'Discount', 'Quantity']:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

        # Region cleanup
        if 'Region' in df.columns:
            df['Region'] = df['Region'].astype(str).str.strip()
            df = df[~df['Region'].str.match(r'^[\d\.]+$', na=False)]
            df = df[df['Region'] != 'None'] 

        return df
    except Exception as e:
        print(f"Error: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

# ---------------- HELPER FOR VISUALIZATION (RESTORED) ----------------
def get_top_n(df, dimension, metric, n=5):
    """Generic helper function used by src/visualization.py"""
    return df.groupby(dimension)[metric].sum().sort_values(ascending=False).head(n)

# ---------------- COMPREHENSIVE REPORTING FUNCTIONS ----------------

# --- 1. SALES METRICS ---
def get_comprehensive_metrics(df):
    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    # Syllabus 1.2: Avg sales per order
    avg_order_val = df.groupby("Order ID")["Sales"].sum().mean()
    
    return {
        "Total Sales": total_sales,
        "Total Profit": total_profit,
        "Profit Margin": (total_profit / total_sales) if total_sales else 0,
        "Avg Sales/Order": avg_order_val,
        "Total Quantity": df["Quantity"].sum()
    }

# --- 2. TOP PERFORMANCE ---
def get_top_performers(df):
    # Syllabus 2.1: Top N Products by Sales
    top_prod_sales = df.groupby("Product Name")["Sales"].sum().nlargest(5)
    # Syllabus 2.2: Top N Products by Quantity
    top_prod_qty = df.groupby("Product Name")["Quantity"].sum().nlargest(5)
    # Syllabus 2.3: Top N Customers by Sales
    top_cust = df.groupby("Customer Name")["Sales"].sum().nlargest(5)
    
    return top_prod_sales, top_prod_qty, top_cust

# --- 3. GEOGRAPHICAL ---
def get_geo_analysis(df):
    # Syllabus 3.2: Sales/Profit by City
    return df.groupby("City")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False).head(5)

# --- 4. CATEGORY ANALYSIS ---
def get_category_analysis(df):
    # Syllabus 4.2: Sub-Category Analysis
    return df.groupby("Sub-Category")[["Sales", "Quantity"]].sum().sort_values("Sales", ascending=False)

# --- 5 & 7. REP PERFORMANCE ---
def get_rep_performance(df):
    # Syllabus 5: Total Sales/Profit per Rep
    return df.groupby("SalesPerson")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False)

# --- 6. RETURN ANALYSIS ---
def get_return_analysis(df):
    total_orders = df["Order ID"].nunique()
    returned_orders = df[df["IsReturned"]==1]["Order ID"].nunique()
    
    # Syllabus 6.2: Return Rate
    rate = returned_orders / total_orders if total_orders else 0
    
    # Syllabus 6.3: Categories with high return rates
    cat_stats = df.groupby("Category").agg(
        TotalOrders=('Order ID', 'nunique'),
        ReturnedOrders=('IsReturned', 'sum') 
    )
    cat_stats['ReturnRate'] = cat_stats['ReturnedOrders'] / cat_stats['TotalOrders']
    
    return returned_orders, rate, cat_stats.sort_values("ReturnRate", ascending=False)

# --- 7. REGIONAL INSIGHTS ---
def get_regional_insights(df):
    # Syllabus 7.1: Agg Sales/Profit by Region AND Rep
    return df.groupby(["Region", "SalesPerson"])[["Sales", "Profit"]].sum()

def get_segment_dist(df):
    # Syllabus 7.2
    return df.groupby(["Region", "Segment"]).size().unstack(fill_value=0)

# --- 8. PRODUCT & DISCOUNT ANALYSIS ---
def get_product_shipping_discount(df):
    # Syllabus 8 Step 8 & 9: Discount Analysis
    df['DiscountRounded'] = df['Discount'].round(2)
    disc_stats = df.groupby("DiscountRounded")[["Sales", "Profit"]].sum()
    disc_stats['ProfitMargin'] = disc_stats['Profit'] / disc_stats['Sales']
    
    # Syllabus 8 Step 7: Order Status 
    status_stats = df.groupby(["ShipMode", "Status"]).size().unstack(fill_value=0)

    # Syllabus 8 Step 4: Underperforming Products
    prod_metrics = df.groupby("Product Name").agg(
        TotalSales=("Sales", "sum"),
        TotalProfit=("Profit", "sum"),
        TotalOrders=("Order ID", "nunique"),
        ReturnedCount=("IsReturned", "sum")
    )
    prod_metrics["ReturnRate"] = prod_metrics["ReturnedCount"] / prod_metrics["TotalOrders"]
    prod_metrics["AdjustedProfit"] = prod_metrics["TotalProfit"] * (1 - prod_metrics["ReturnRate"])
    underperforming = prod_metrics.sort_values("AdjustedProfit").head(5)

    return disc_stats, status_stats, underperforming