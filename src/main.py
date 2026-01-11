import pandas as pd
from src.data_loader import init_database
from src.analysis import *
from src.visualization import run_dashboard

# Output formatting
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
pd.set_option('display.float_format', '{:,.2f}'.format)

def print_section(title):
    print("\n" + "#" * 70)
    print(f" {title} ")
    print("#" * 70)

def main():
    print_section("PART 1: DATA LOADING & SQL INTEGRATION")
    init_database()
    
    df = load_cleaned_data()
    if df.empty: return

    print_section("PART 2: PANDAS DATA ANALYSIS & REPORTING")

    # --- 1. Sales Performance Metrics ---
    m = get_comprehensive_metrics(df)
    print("\n[1] SALES METRICS:")
    print(f"   Total Sales:       ${m['Total Sales']:,.2f}")
    print(f"   Total Quantity:    {m['Total Quantity']:,}")
    print(f"   Total Profit:      ${m['Total Profit']:,.2f}")
    print(f"   Avg Sales/Order:   ${m['Avg Sales/Order']:,.2f}")
    print(f"   Profit Margin:     {m['Profit Margin']:.2%}")

    # --- 2. Top Performance ---
    top_sales, top_qty, top_cust = get_top_performers(df)
    print("\n[2] TOP PERFORMERS:")
    print("\n   --- Top 5 Products by Sales ---")
    print(top_sales)
    print("\n   --- Top 5 Products by Quantity ---")
    print(top_qty)
    print("\n   --- Top 5 Customers by Sales ---")
    print(top_cust)

    # --- 3. Geographical ---
    print("\n[3] GEOGRAPHICAL ANALYSIS (Top 5 Cities):")
    print(get_geo_analysis(df))

    # --- 4. Category & Sub-Category ---
    print("\n[4] SUB-CATEGORY ANALYSIS (Top 5):")
    print(get_category_analysis(df).head())

    # --- 5. Sales Rep Performance ---
    print("\n[5] SALES REP PERFORMANCE (Top 5):")
    print(get_rep_performance(df).head())

    # --- 6. Return Analysis ---
    ret_count, ret_rate, cat_ret = get_return_analysis(df)
    print("\n[6] RETURN ANALYSIS:")
    print(f"   Total Returned Orders: {ret_count}")
    print(f"   Overall Return Rate:   {ret_rate:.2%}")
    print("\n   --- Return Rate by Category ---")
    print(cat_ret[['ReturnRate']])

    # --- 7. Regional & Segment Insights ---
    print("\n[7] REGIONAL INSIGHTS:")
    print("\n   --- Sales & Profit by Region & Rep (Sample) ---")
    print(get_regional_insights(df).head())
    print("\n   --- Customer Segment Distribution ---")
    print(get_segment_dist(df))

    # --- 8. Product & Shipping ---
    disc_stats, status_stats, bad_prods = get_product_shipping_discount(df)
    print("\n[8] PRODUCT & DISCOUNT ANALYSIS:")
    print("\n   --- Discount Analysis (Are discounts profitable?) ---")
    print(disc_stats[['Sales', 'Profit', 'ProfitMargin']])
    
    print("\n   --- Order Status by Ship Mode ---")
    print(status_stats)
    
    print("\n   --- Top 5 Underperforming Products (Adj. Profit) ---")
    print(bad_prods[['TotalSales', 'AdjustedProfit']])

    # --- PART 3 ---
    print_section("PART 3: VISUALIZATION")
    input("Press Enter to launch dashboard...")
    run_dashboard()

if __name__ == "__main__":
    main()