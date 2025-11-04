import pandas as pd
import json
import sqlite3
from sqlalchemy import create_engine

print("Starting ETL pipeline...")

# --- 1. EXTRACT ---

# Extract from Engineering CSV
bom_df = pd.read_csv('bill_of_materials.csv')

# Extract from Purchasing JSON
with open('supplier_prices.json', 'r') as f:
    supplier_list = json.load(f)
supplier_df = pd.DataFrame(supplier_list)

# Extract from Manufacturing SQLite DB
mfg_conn = sqlite3.connect('machine_logs.db')
mfg_df = pd.read_sql_query("SELECT * FROM machine_logs", mfg_conn)
mfg_conn.close()

print("  -> Data extracted from 3 silos.")

# --- 2. TRANSFORM ---

# a. Clean Data: Standardize Engineering specs
material_map = {
    "Titanium Gr. 5": "Ti-6Al-4V",
    "Ti-6Al-4V": "Ti-6Al-4V",
    "Titanium Grade 5": "Ti-6Al-4V",
    "Alum 7075": "Aluminum 7075-T6",
    "Aluminum 7075-T6": "Aluminum 7075-T6"
}
bom_df['Clean_Material_Name'] = bom_df['Material_Spec'].map(material_map)

# b. Aggregate Data: Calculate avg cycle time and scrap rate
mfg_agg_df = mfg_df.groupby('Part_ID').agg(
    Avg_Cycle_Time_Seconds=('Cycle_Time_Seconds', 'mean'),
    Scrap_Rate=('Scrap_Flag', 'mean')
).reset_index()

# c. Aggregate Data: Find the *minimum* cost for each material
supplier_agg_df = supplier_df.groupby('Material_Name').agg(
    Min_Cost_Per_Kg=('Cost_Per_Kg', 'min')
).reset_index()

# d. Join (Calculate Cost): Merge all three sources
# For this demo, let's invent a 'Weight_Kg' to calculate material cost.
# In a real project, this would come from Engineering.
bom_df['Weight_Kg'] = bom_df['Quantity'] * [1.2, 0.8, 2.5, 0.5, 1.0] # Demo weights

# Join BOM with Supplier prices
cost_df = pd.merge(
    bom_df,
    supplier_agg_df,
    left_on='Clean_Material_Name',
    right_on='Material_Name',
    how='left'
)

# Join with Manufacturing data
final_cost_df = pd.merge(
    cost_df,
    mfg_agg_df,
    on='Part_ID',
    how='left'
)

# e. Calculate Final Costs
# Let's define some dummy 
# 
# cost rates for calculation
MACHINE_COST_PER_SECOND = 0.05 # $0.05/sec = $3/min
final_cost_df['Material_Cost'] = final_cost_df['Weight_Kg'] * final_cost_df['Min_Cost_Per_Kg']
final_cost_df['Machine_Cost'] = final_cost_df['Avg_Cycle_Time_Seconds'] * MACHINE_COST_PER_SECOND

# Calculate total cost, *including* the cost of scrap
# (Scrap_Rate * (Material_Cost + Machine_Cost)) is the cost of scrap per part
final_cost_df['Scrap_Cost_Impact'] = final_cost_df['Scrap_Rate'] * (final_cost_df['Material_Cost'] + final_cost_df['Machine_Cost'])
final_cost_df['Total_Cost'] = final_cost_df['Material_Cost'] + final_cost_df['Machine_Cost'] + final_cost_df['Scrap_Cost_Impact']

# Select and rename final columns for the database
final_analysis_table = final_cost_df[[
    'Part_ID', 'Part_Name', 'Clean_Material_Name', 'Total_Cost',
    'Material_Cost', 'Machine_Cost', 'Scrap_Cost_Impact',
    'Avg_Cycle_Time_Seconds', 'Scrap_Rate', 'Min_Cost_Per_Kg'
]].fillna(0) # Fill NaNs with 0 for simplicity

print("  -> Data transformed and costs calculated.")

# --- 3. LOAD ---

# Load into a new "core" SQLite database.
# (You could easily swap this for a PostgreSQL connection string)
core_db_engine = create_engine('sqlite:///core_cost_db.db')
final_analysis_table.to_sql(
    'Part_Cost_Analysis',
    core_db_engine,
    if_exists='replace',
    index=False
)

print(f"  -> Data loaded into 'Part_Cost_Analysis' table in core_cost_db.db")
print("\nETL pipeline complete. You are ready for Part 3.")

# Optional: Print the final table to see your work
print("\n--- Final Integrated Data ---")
print(final_analysis_table)