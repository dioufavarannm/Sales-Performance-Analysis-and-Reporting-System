import pandas as pd
import sqlite3
import os

DB_NAME = "superstore.db"

def init_database():
    """Step 1: Load CSVs and execute the SQL cleaning script."""
    print("--- STEP 1: LOADING DATA ---")
    
    conn = sqlite3.connect(DB_NAME)
    
    # 1. Load CSVs to SQL (Raw Tables)
    try:
        # Note: Adjust paths if your CSVs are not in a 'data' folder
        pd.read_csv("data/Orders.csv").to_sql("Orders", conn, if_exists="replace", index=False)
        pd.read_csv("data/Returns.csv").to_sql("Returns", conn, if_exists="replace", index=False)
        pd.read_csv("data/People.csv").to_sql("People", conn, if_exists="replace", index=False)
        print("✔ CSVs loaded into raw SQL tables.")
    except Exception as e:
        print(f"❌ Error loading CSVs: {e}")
        return

    # 2. Execute Cleaning Script
    try:
        with open("src/sql_cleaning.sql", "r") as f:
            sql_script = f.read()
        
        cursor = conn.cursor()
        cursor.executescript(sql_script)
        conn.commit()
        print("✔ SQL Cleaning & Joins executed successfully.")
    except Exception as e:
        print(f"❌ Error executing SQL script: {e}")
    finally:
        conn.close()