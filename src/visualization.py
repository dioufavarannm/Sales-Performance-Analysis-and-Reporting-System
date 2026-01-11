import matplotlib.pyplot as plt
import pandas as pd
from src.analysis import load_cleaned_data, get_top_n

# Use a professional style for all plots
plt.style.use('ggplot')

def run_dashboard():
    df = load_cleaned_data()
    if df.empty:
        print("❌ No data available for visualization.")
        return

    while True:
        # Clean Menu UI
        print("\n" + "-" * 40)
        print("   📊 VISUALIZATION DASHBOARD   ")
        print("-" * 40)
        print(" [1] Top 10 States by Sales      (Bar)")
        print(" [2] Monthly Sales Trend         (Line)")
        print(" [3] Sales Dist. by Region       (Pie)")
        print(" [4] Top 5 Products by Sales     (Bar)")
        print(" [5] Total Sales by Category     (Bar)")
        print("-" * 40)
        print(" [0] Exit Application")
        print("-" * 40)
        
        choice = input("Select an option >> ")
        
        if choice == '0':
            print("\nExiting....")
            break
            
        # Create the figure
        fig = plt.figure(figsize=(11, 7))
        
        if choice == '1':
            data = get_top_n(df, "State", "Sales", 10)
            # Plot
            ax = data.plot(kind='bar', color='#3498db', width=0.8)
            plt.title("Top 10 States by Revenue", fontsize=16)
            plt.ylabel("Total Sales ($)", fontsize=12)
            plt.xlabel("State", fontsize=12)
            plt.xticks(rotation=45)
            # Add value labels on top of bars
            for p in ax.patches:
                ax.annotate(f'${p.get_height()/1000:.0f}k', 
                            (p.get_x() + p.get_width() / 2., p.get_height()), 
                            ha = 'center', va = 'center', xytext = (0, 9), 
                            textcoords = 'offset points')
            
        elif choice == '2':
            if 'Order Date' in df.columns:
                df['YearMonth'] = df['Order Date'].dt.to_period('M')
                data = df.groupby('YearMonth')['Sales'].sum()
                data.plot(kind='line', marker='o', color='#27ae60', linewidth=2)
                plt.title("Monthly Sales Trend", fontsize=16)
                plt.ylabel("Sales ($)", fontsize=12)
                plt.xlabel("Month", fontsize=12)
            else:
                print("⚠️ Date column missing.")
            
        elif choice == '3':
            data = df.groupby("Region")["Sales"].sum()
            # Clean Pie Chart
            data.plot(kind='pie', autopct='%1.1f%%', startangle=90, 
                      colors=['#ff9999','#66b3ff','#99ff99','#ffcc99'],
                      wedgeprops={'edgecolor': 'white'})
            plt.title("Sales Distribution by Region", fontsize=16)
            plt.ylabel("")
            
        elif choice == '4':
            data = get_top_n(df, "Product Name", "Sales", 5)
            data.sort_values().plot(kind='barh', color='#e74c3c', width=0.7)
            plt.title("Top 5 Products by Revenue", fontsize=16)
            plt.xlabel("Total Sales ($)", fontsize=12)
            
        elif choice == '5':
            data = df.groupby("Category")["Sales"].sum().sort_values(ascending=False)
            ax = data.plot(kind='bar', color='#9b59b6', width=0.6)
            plt.title("Sales Performance by Category", fontsize=16)
            plt.ylabel("Sales ($)", fontsize=12)
            plt.xticks(rotation=0)
            
        else:
            print("⚠️ Invalid choice. Please try again.")
            continue

        plt.tight_layout()
        plt.show()