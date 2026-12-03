import pandas as pd
import numpy as np

df = pd.read_csv("data/master_justice_gap_integrated.csv")

checks = [
    (
        "Police Investigation Pendency Rate (PIPR)",
        df["pol_pending_end_year"],
        df["pol_total_workload"],
        df["pol_pipr_pct_derived"]
    ),
    (
        "Substantive Chargesheeting Rate (CSR)",
        df["pol_chargesheets_total"],
        df["pol_chargesheets_total"] + df["pol_fr_total"],
        df["pol_substantive_csr_pct_derived"]
    ),
    (
        "Official Chargesheeting Rate",
        df["pol_chargesheets_total"],
        df["pol_disposed_total"],
        df["pol_chargesheeting_rate_pct_official"]
    )
]

for title, numerator, denominator, stored in checks:

    calculated = (numerator / denominator) * 100

    difference = calculated - stored

    print(f"\n===== {title} =====")

    matches = np.isclose(
        calculated,
        stored,
        atol=0.051
    )

    print("Total States/UTs:", len(df))
    print("Matching rows:", matches.sum())
    print("Non-matching rows:", (~matches).sum())
    print("Maximum difference:", difference.abs().max())

    if (~matches).any():
        print("\nMismatching States/UTs:")

        print(
            df.loc[
                ~matches,
                ["meta_state_ut"]
            ].assign(
                Calculated=calculated[~matches],
                Stored=stored[~matches],
                Difference=difference[~matches]
            ).to_string(index=False)
        )

print("\n===== CORRECTED POLICE FORMULA AUDIT COMPLETED =====")