
import pandas as pd
import numpy as np

df = pd.read_csv("data/master_justice_gap_integrated.csv")

checks = [
    (
        "Police Investigation Pendency Rate (PIPR)",
        "pol_pending_end_year",
        "pol_eligible_workload",
        "pol_pipr_pct_derived"
    ),
    (
        "Substantive Chargesheeting Rate (CSR)",
        "pol_chargesheets_total",
        "pol_total_workload",
        "pol_substantive_csr_pct_derived"
    ),
    (
        "Official Chargesheeting Rate",
        "pol_chargesheets_total",
        "pol_disposed_total",
        "pol_chargesheeting_rate_pct_official"
    )
]

for title, numerator, denominator, stored in checks:

    print(f"\n===== {title} =====")

    calculated = (
        df[numerator] / df[denominator]
    ) * 100

    difference = calculated - df[stored]

    valid = (
        df[denominator].notna()
        & (df[denominator] != 0)
        & calculated.notna()
        & df[stored].notna()
    )

    matches = np.isclose(
        calculated[valid],
        df.loc[valid, stored],
        atol=0.02
    )

    print("Rows checked:", valid.sum())
    print("Matching rows:", matches.sum())
    print("Non-matching rows:", (~matches).sum())

    if valid.any():
        print(
            "Maximum absolute difference:",
            difference[valid].abs().max()
        )

    if (~valid).any():
        print("Rows with invalid or zero denominators:")
        print(df.loc[~valid, "meta_state_ut"].to_list())

    if (~matches).any():
        print("Mismatching States/UTs:")
        print(
            df.loc[valid].loc[
                ~matches,
                ["meta_state_ut", stored]
            ].to_string(index=False)
        )

print("\n===== POLICE FORMULA VERIFICATION COMPLETED =====")
