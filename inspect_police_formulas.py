import pandas as pd

df = pd.read_csv("data/master_justice_gap_integrated.csv")

row = df[df["meta_state_ut"] == "KARNATAKA"].iloc[0]

columns = [
    "meta_state_ut",
    "pol_pending_end_year",
    "pol_eligible_workload",
    "pol_total_workload",
    "pol_chargesheets_total",
    "pol_disposed_total",
    "pol_pipr_pct_derived",
    "pol_substantive_csr_pct_derived",
    "pol_chargesheeting_rate_pct_official"
]

print("\n===== KARNATAKA: RAW POLICE DATA =====")

for col in columns:
    print(f"{col}: {row[col]}")

print("\n===== ALTERNATIVE CALCULATIONS =====")

print(
    "Pending / Eligible Workload:",
    row["pol_pending_end_year"]
    / row["pol_eligible_workload"] * 100
)

print(
    "Pending / Total Workload:",
    row["pol_pending_end_year"]
    / row["pol_total_workload"] * 100
)

print(
    "Chargesheets / Total Workload:",
    row["pol_chargesheets_total"]
    / row["pol_total_workload"] * 100
)

print(
    "Chargesheets / Disposed Cases:",
    row["pol_chargesheets_total"]
    / row["pol_disposed_total"] * 100
)