import pandas as pd
import json
import sqlite3
import os

print("Starting to create data silos...")

# --- Silo 1: Engineering (Messy CSV) ---
# The "Messy" Part: Inconsistent 'Material_Spec'
eng_data = {
    'Part_ID': ['P-1001', 'P-1002', 'P-1003', 'P-1004', 'P-1005'],
    'Part_Name': ['Main Gear', 'Support Bracket', 'Housing', 'Actuator Rod', 'Mounting Plate'],
    'Material_Spec': ['Titanium Gr. 5', 'Alum 7075', 'Ti-6Al-4V', 'Aluminum 7075-T6', 'Titanium Grade 5'],
    'Quantity': [1, 2, 1, 1, 4]
}
eng_df = pd.DataFrame(eng_data)
eng_df.to_csv('bill_of_materials.csv', index=False)
print("  -> Created bill_of_materials.csv")

# --- Silo 2: Purchasing (Clean JSON) ---
# The "Messy" Part: 'Material_Name' doesn't 1:1 match Engineering specs
supplier_data = [
    {'Material_Name': 'Ti-6Al-4V', 'Supplier': 'Supplier-A', 'Cost_Per_Kg': 120.50},
    {'Material_Name': 'Ti-6Al-4V', 'Supplier': 'Supplier-B', 'Cost_Per_Kg': 118.75},
    {'Material_Name': 'Aluminum 7075-T6', 'Supplier': 'Supplier-A', 'Cost_Per_Kg': 45.20},
    {'Material_Name': 'Aluminum 7075-T6', 'Supplier': 'Supplier-C', 'Cost_Per_Kg': 44.90}
]
with open('supplier_prices.json', 'w') as f:
    json.dump(supplier_data, f, indent=4)
print("  -> Created supplier_prices.json")

# --- Silo 3: Manufacturing (Raw SQLite DB) ---
# The "Messy" Part: Raw transactional data needs aggregation
# Remove old DB if it exists
if os.path.exists('machine_logs.db'):
    os.remove('machine_logs.db')

# Create and connect to a new SQLite DB
conn = sqlite3.connect('machine_logs.db')
cursor = conn.cursor()

# Create the table
cursor.execute('''
CREATE TABLE machine_logs (
    Log_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Part_ID TEXT,
    Machine_Type TEXT,
    Cycle_Time_Seconds INTEGER,
    Scrap_Flag INTEGER
)
''')

# Insert raw log data
log_data = [
    ('P-1001', 'CNC-Mill-A', 320, 0),
    ('P-1001', 'CNC-Mill-B', 325, 0),
    ('P-1001', 'CNC-Mill-A', 330, 1), # <-- Scrap
    ('P-1002', 'Laser-Cutter-A', 150, 0),
    ('P-1002', 'Laser-Cutter-A', 155, 0),
    ('P-1003', 'CNC-Mill-B', 480, 0),
    ('P-1003', 'CNC-Mill-B', 485, 0),
    ('P-1003', 'CNC-Mill-B', 490, 0),
    ('P-1004', 'Lathe-A', 210, 0),
    ('P-1004', 'Lathe-A', 215, 0),
    ('P-1004', 'Lathe-A', 610, 1), # <-- Anomalous cycle time + scrap
    ('P-1005', 'Laser-Cutter-B', 180, 0),
    ('P-1005', 'Laser-Cutter-B', 182, 0)
]
cursor.executemany('INSERT INTO machine_logs (Part_ID, Machine_Type, Cycle_Time_Seconds, Scrap_Flag) VALUES (?,?,?,?)', log_data)

conn.commit()
conn.close()
print("  -> Created machine_logs.db with raw data")

print("\nAll data silos created successfully. You are ready for Part 2.")