
import pandas as pd

df = pd.read_csv("data/master_justice_gap_integrated.csv")

# States with negative overcrowding headcount
print("\n===== PRISON DATA INSPECTION =====")

prison_columns = [
    "meta_state_ut",
    "prs_inmates_total",
    "prs_capacity_total",
    "prs_overcrowding_headcount",
    "prs_occupancy_rate_pct",
    "prs_occupancy_rate_total"
]

negative = df[df["prs_overcrowding_headcount"] < 0]

print(negative[prison_columns].to_string(index=False))

print("\n===== COURT DATA INSPECTION =====")

court_columns = [
    "meta_state_ut",
    "crt_disposed_total",
    "crt_total_cases_for_trial",
    "crt_pending_previous_year",
    "crt_pending_end_year",
    "crt_clearance_rate_pct_derived"
]

high_clearance = df[
    df["crt_clearance_rate_pct_derived"] > 100
]

print(high_clearance[court_columns].to_string(index=False))

print("\n===== CHECKING PRISON FORMULAS =====")

df["calculated_occupancy"] = (
    df["prs_inmates_total"] / df["prs_capacity_total"] * 100
)

df["calculated_overcrowding"] = (
    df["prs_inmates_total"] - df["prs_capacity_total"]
)

print(df[[
    "meta_state_ut",
    "prs_occupancy_rate_pct",
    "calculated_occupancy",
    "prs_overcrowding_headcount",
    "calculated_overcrowding"
]].to_string(index=False))

print("\n===== INSPECTION COMPLETED =====")
