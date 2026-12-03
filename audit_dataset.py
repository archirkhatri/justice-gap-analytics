
import pandas as pd
import os

file_path = "data/master_justice_gap_integrated.csv"

print("\n===== JUSTICE GAP ANALYTICS: DATA AUDIT =====")

if not os.path.exists(file_path):
    print("ERROR: Integrated CSV not found!")
    raise SystemExit

df = pd.read_csv(file_path)

print("\n1. DATASET DIMENSIONS")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\n2. COLUMN NAMES")
for col in df.columns:
    print("-", col)

print("\n3. DUPLICATE ROWS")
print(df.duplicated().sum())

print("\n4. MISSING VALUES")
print(df.isnull().sum().to_string())

print("\n5. DATA TYPES")
print(df.dtypes.to_string())

print("\n6. POSSIBLE STATE/UT IDENTIFIER COLUMNS")
for col in df.columns:
    if any(word in col.lower() for word in
           ["state", "ut", "jurisdiction", "region"]):
        print("\nColumn:", col)
        print("Unique values:", df[col].nunique())
        print(df[col].dropna().unique())

print("\n7. NUMERIC SUMMARY")
print(df.describe().to_string())

print("\n===== AUDIT COMPLETED =====")
