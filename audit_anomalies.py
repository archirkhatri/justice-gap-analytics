
import pandas as pd

df = pd.read_csv("data/master_justice_gap_integrated.csv")

print("\n===== ANOMALY INVESTIGATION =====")

checks = {
    "Negative overcrowding headcount":
        ("prs_overcrowding_headcount", lambda x: x < 0),

    "Court clearance rate above 100%":
        ("crt_clearance_rate_pct_derived", lambda x: x > 100),

    "Prison occupancy above 150%":
        ("prs_occupancy_rate_pct", lambda x: x > 150),

    "Undertrial share above 100%":
        ("prs_undertrial_share_pct", lambda x: x > 100),
}

for title, (column, condition) in checks.items():
    print(f"\n--- {title} ---")

    result = df[condition(df[column])][
        ["meta_state_ut", column]
    ]

    if result.empty:
        print("No records found.")
    else:
        print(result.to_string(index=False))

print("\n===== INVESTIGATION COMPLETED =====")
