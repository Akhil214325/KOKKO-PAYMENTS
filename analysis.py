"""Analysis of the SYNTHETIC complaints data. Run: python3 analysis.py
Uses every row of data/complaints.csv. Writes summary.json, which the web page reads."""
import json

import pandas as pd

FIRM = "KOKKO"
FILE = "data/complaints.csv"

df = pd.read_csv(FILE)
print("Rows loaded:", len(df), "| rows dropped: 0")

auto = df[df.handling_method == "Automated"]
human = df[df.handling_method == "Human"]
# Hidden group: automated, unresolved, and never passed to a person
no_human = auto[(~auto.resolved) & (auto.human_escalation == "No")]


def pct(part, whole):
    return round(100 * part / whole, 1)


def resolved(d):
    return pct(int(d.resolved.sum()), len(d))


def gap(h, a):
    """Human minus automated, percentage points, from unrounded rates."""
    return round(100 * float(h.resolved.mean() - a.resolved.mean()), 1)


findings = []


def add(fid, question, values, where, label):
    findings.append({"id": fid, "question": question, "values": values,
                     "file": FILE, "filter": where, "evidence_label": "inferred" if fid == "F7" else "observed (synthetic)",
                     "type": label})


add("F1", "Is automation faster, and does it resolve as many complaints?",
    {"automated_median_first_response_minutes": float(auto.first_response_minutes.median()),
     "human_median_first_response_minutes": float(human.first_response_minutes.median()),
     "automated_resolved_pct": resolved(auto), "human_resolved_pct": resolved(human)},
    "split by handling_method", "planted (rules 3, 9)")

add("F2", "Does the overall gap hide a worse one?",
    {"overall_gap_points": gap(human, auto),
     **{f"{c.lower()}_gap_points": gap(human[human.complexity == c], auto[auto.complexity == c])
        for c in ("Low", "Medium", "High")}},
    "human minus automated resolved rate, within each complexity", "planted (rules 2, 3, 5)")

unresolved_auto = int((~auto.resolved).sum())
add("F3", "How many failed automated complaints never reach a person?",
    {"complaints": len(no_human), "unresolved_automated": unresolved_auto,
     "pct_of_unresolved_automated": pct(len(no_human), unresolved_auto),
     "repeat_contact_pct": pct(int(no_human.repeat_contact.sum()), len(no_human)),
     "never_contacted_again": int((~no_human.repeat_contact).sum())},
    "handling_method = Automated, resolved = False, human_escalation = No", "planted (rule 11)")

add("F4", "Who is left without a person most often?",
    {need: {"complaints": int((no_human.support_need == need).sum()),
            "automated_complaints": int((auto.support_need == need).sum()),
            "pct_of_automated": pct(int((no_human.support_need == need).sum()),
                                    int((auto.support_need == need).sum()))}
     for need in ("Standard", "Language support", "Accessibility support")},
    "handling_method = Automated, resolved = False, human_escalation = No; divided by all Automated complaints, by support_need",
    "emergent, weak kind (rules 7 and 11 together)")

esc, not_esc = df[df.human_escalation == "Yes"], df[df.human_escalation == "No"]
add("F5", "Does escalation make outcomes worse?",
    {"escalated_resolved_pct": resolved(esc), "not_escalated_resolved_pct": resolved(not_esc),
     "human_handled_resolved_pct": resolved(human),
     "escalated_after_automation_failed": int((esc.handling_method == "Automated").sum())},
    "split by human_escalation; then human_escalation = Yes split by handling_method",
    "emergent (rules 3 and 11 together)")

rare = auto[(auto.complexity == "High") & (auto.workload == "High")
            & (auto.support_need == "Accessibility support")]
add("F6", "Is there a small group with much worse outcomes?",
    {"complaints": len(rare), "resolved": int(rare.resolved.sum()),
     "resolved_pct": resolved(rare), "all_complaints_resolved_pct": resolved(df)},
    "Automated, complexity = High, workload = High, support_need = Accessibility support",
    "planted (rules 2, 4, 5, 7); visible only at scale")

period_days = (pd.Timestamp(df.complaint_date.max()) - pd.Timestamp(df.complaint_date.min())).days + 1
support = no_human[no_human.support_need != "Standard"]
add("F7", "How much extra work would the change send to people?",
    {"cases_people_handle_now": len(esc), "extra_cases": len(no_human),
     "extra_pct": pct(len(no_human), len(esc)),
     "extra_cases_per_day": round(len(no_human) / period_days, 1),
     "phase_1_cases": len(support), "phase_1_extra_pct": pct(len(support), len(esc))},
    "human_escalation = Yes, against Automated + resolved = False + human_escalation = No; phase 1 is the second group with support_need not Standard",
    "inferred from F3 (arithmetic, not a pattern)")

summary = {
    "label": f"Synthetic data. {FIRM} is fictitious.",
    "firm": FIRM, "file": FILE, "rows": len(df),
    "period": [df.complaint_date.min(), df.complaint_date.max()],
    "decision": "Should every unresolved automated complaint go to a person, "
                "instead of only high-complexity ones?",
    "findings": findings,
    "cannot_tell": [
        "Whether escalating a failed automated complaint then fixes it: no outcome is recorded after escalation.",
        "Whether staff performance targets cause poor resolution: there is no target or staff column.",
        "What real customers would do: this shows only what the generator's rules produce.",
    ],
}
with open("summary.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(summary, f, indent=2)

for x in findings:
    print(f"\n{x['id']} {x['question']}\n  {x['values']}\n  Filter: {x['filter']}\n  {x['type']}")
print("\nSaved summary.json")
