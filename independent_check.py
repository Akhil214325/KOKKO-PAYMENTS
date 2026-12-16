"""Recounts the numbers that matter from the raw rows, without pandas and without generator settings.
Run: python3 independent_check.py   (writes independent_check.txt)"""
import csv

with open("data/complaints.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
out = [f"Rows read: {len(rows)}"]


def is_left(r):
    return (r["handling_method"] == "Automated" and r["resolved"] == "False"
            and r["human_escalation"] == "No")


failed = [r for r in rows if r["handling_method"] == "Automated" and r["resolved"] == "False"]
left = [r for r in rows if is_left(r)]
out.append(f"Check 1. Hidden figure: {len(left)} of {len(failed)} = {100 * len(left) / len(failed):.1f}%")

for year in ("2025", "2026"):
    f_y = [r for r in failed if r["complaint_date"].startswith(year)]
    l_y = [r for r in f_y if is_left(r)]
    out.append(f"Check 2. Same figure in {year}: {len(l_y)} of {len(f_y)} = {100 * len(l_y) / len(f_y):.1f}%")

cells = {}
for r in rows:
    key = (r["complexity"], r["workload"], r["complaint_category"])
    c = cells.setdefault(key, {"Automated": [0, 0], "Human": [0, 0]})[r["handling_method"]]
    c[0] += r["resolved"] == "True"
    c[1] += 1
wins = sum(c["Human"][0] / c["Human"][1] > c["Automated"][0] / c["Automated"][1] for c in cells.values())
out.append(f"Check 3. Human resolved rate is higher in {wins} of {len(cells)} "
           "complexity x workload x category groups")

print("\n".join(out))
with open("independent_check.txt", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out) + "\n")
