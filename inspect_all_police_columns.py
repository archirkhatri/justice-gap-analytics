import pandas as pd

df = pd.read_csv("data/master_justice_gap_integrated.csv")

row = df[df["meta_state_ut"] == "KARNATAKA"].iloc[0]

print("\n===== ALL POLICE COLUMNS: KARNATAKA =====")

for col in df.columns:
    if col.startswith("pol_"):
        print(f"{col}: {row[col]}")

print("\n===== POLICE COLUMN NAMES =====")

for col in df.columns:
    if col.startswith("pol_"):
        print(col)