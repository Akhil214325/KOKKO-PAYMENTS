"""Checks the SYNTHETIC dataset before analysis. Run: python3 check_world.py
Reads data/complaints.csv and writes checks.txt. Run generator.py first."""
import hashlib
import sys

import numpy as np
import pandas as pd

PATH = "data/complaints.csv"
# Must match ANCHORS in generator.py
ANCHORS = {
    "automated share": 0.65,
    "language support share": 0.15,
    "accessibility support share": 0.08,
}
df = pd.read_csv(PATH, parse_dates=["complaint_date"])
out = []
say = out.append

say("SYNTHETIC DATA, FICTITIOUS FIRM: checks on " + PATH)
say(f"Python {sys.version.split()[0]}, pandas {pd.__version__}, numpy {np.__version__}")
say("MD5: " + hashlib.md5(open(PATH, "rb").read()).hexdigest())
say(f"Rows {len(df)}, columns {len(df.columns)}")

say("\nAnchors: value in data against published value")
in_data = {
    "automated share": (df.handling_method == "Automated").mean(),
    "language support share": (df.support_need == "Language support").mean(),
    "accessibility support share": (df.support_need == "Accessibility support").mean(),
}
for name, target in ANCHORS.items():
    say(f"  {name}: {in_data[name]:.1%} against {target:.0%}")

say("\nImpossible values (each should be 0)")
start, end = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-11-30")
say(f"  blank cells: {int(df.isna().sum().sum())}")
say(f"  duplicate complaint_id: {int(df.complaint_id.duplicated().sum())}")
say(f"  dates outside period: {int((~df.complaint_date.between(start, end)).sum())}")
say(f"  zero or negative times: {int(((df.first_response_minutes <= 0) | (df.resolution_hours <= 0)).sum())}")
say(f"  satisfaction outside 1-5: {int((~df.customer_satisfaction.between(1, 5)).sum())}")

say("\nSmallest group in each grouping shown (privacy rule: at least 3)")
for cols in (["handling_method", "complexity"],
             ["handling_method", "support_need"],
             ["complexity", "human_escalation"],
             ["handling_method", "complexity", "workload", "support_need"]):
    say(f"  {' x '.join(cols)}: {int(df.groupby(cols).size().min())}")

text = "\n".join(out)
print(text)
open("checks.txt", "w", encoding="utf-8", newline="\n").write(text + "\n")
