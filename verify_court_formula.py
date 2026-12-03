
import pandas as pd
import numpy as np

df = pd.read_csv("data/master_justice_gap_integrated.csv")

# Recalculate court clearance rate
df["calculated_clearance_rate"] = (
    df["crt_disposed_total"]
    / df["crt_cases_sent_for_trial"]
) * 100

# Compare calculated and stored values
df["difference"] = (
    df["calculated_clearance_rate"]
    - df["crt_clearance_rate_pct_derived"]
)

print("\n===== COURT CLEARANCE RATE VERIFICATION =====")

print("\nComparison for all 36 States/UTs:")

print(df[[
    "meta_state_ut",
    "crt_disposed_total",
    "crt_cases_sent_for_trial",
    "crt_clearance_rate_pct_derived",
    "calculated_clearance_rate",
    "difference"
]].to_string(index=False))

# Check whether values match, allowing for rounding
matches = np.isclose(
    df["calculated_clearance_rate"],
    df["crt_clearance_rate_pct_derived"],
    atol=0.02
)

print("\n===== VERIFICATION SUMMARY =====")
print("Matching rows:", matches.sum())
print("Non-matching rows:", (~matches).sum())
print("Maximum absolute difference:", df["difference"].abs().max())

print("\n===== VERIFICATION COMPLETED =====")
