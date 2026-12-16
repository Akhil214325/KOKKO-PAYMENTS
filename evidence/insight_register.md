# Insight register, claims and checks

Synthetic data. KOKKO is fictitious.

## Preparation steps

| Step | Rows before | Rows after |
|---|---|---|
| Load `data/complaints.csv` | 50,000 | 50,000 |
| Remove blanks, duplicates or impossible values (none found, see `checks.txt`) | 50,000 | 50,000 |

No rows were dropped. Filters below select groups for a question; they do not remove data.

## Insight register

Every finding uses `data/complaints.csv`. The code is `analysis.py` and the stored results are in `summary.json`.

| ID | Question and answer | Filter | Check | Label | What it changes |
|---|---|---|---|---|---|
| F1 | Is automation faster, and does it resolve as much? Median first reply 4.5 against 20 minutes; 65.1% against 75.7% resolved. | Split by `handling_method` | Check 3 | Observed; planted (rules 3, 9) | Speed cannot be the only measure |
| F2 | Does the average hide a worse gap? People resolve 10.6 points more overall, but 20.3 points more for high-complexity cases. | Human minus Automated, within `complexity` | Check 3 | Observed; planted (rules 2, 3, 5). **Corrects a misleading average** | Keep passing on complex cases |
| F3 | How many failed automated complaints never reach a person? 7,581 of 11,362 (66.7%). 2,555 of those customers never made contact again. | Automated, `resolved` = False, `human_escalation` = No | Checks 1, 2, 4 | Observed; planted (rule 11). **Hidden figure** | The main reason to change the rule |
| F4 | Who is left without a person most often? Standard 22.3%, language support 26.6%, accessibility support 26.8% of automated complaints. | F3 filter divided by all Automated, by `support_need` | Recomputed from `summary.json` counts | Observed; emergent, weak kind (rules 7 and 11) | These customers go first |
| F5 | Does escalation make outcomes worse? It looks so: 62.2% of escalated cases are resolved against 73.6% of the rest. But 3,781 of the escalated cases are automated failures, and people resolve 75.7% of the cases they handle from the start. | Split by `human_escalation`, then by `handling_method` | Check 3 | Observed; **emergent** (rules 3 and 11). **A false pattern** | Do not judge agents on escalated results |
| F6 | Is a small group much worse off? Automated, high complexity, high workload, accessibility need: 32 of 117 resolved (27.4%), against 68.8% overall. | All four conditions together | Group size in `checks.txt` | Observed; planted (rules 2, 4, 5, 7). **Only scale shows it** | Supports starting with accessibility needs |
| F7 | How much extra work is it? 7,581 cases on top of 21,260 (35.7% more, about 10.8 a day). Phase 1 is 1,979 cases (9.3% more). | F3 filter against `human_escalation` = Yes | Arithmetic from F3 | Inferred | Start in phases |

## Three claims tested

| Claim | Source | Verdict | What settles it |
|---|---|---|---|
| Automated service typically answers in under five minutes | CEO statement, `firm_record.md` R1 (claimed, fictitious) | **Holds** | Median `first_response_minutes` for Automated is 4.5 (F1) |
| Any complaint automation cannot fix is passed to a person | Team update, `firm_record.md` R2 (claimed, fictitious) | **Does not hold** | Only 3,781 of 11,362 were passed on; 7,581 were not (F3). The firm's picture of its own safety net is wrong. |
| "Human handling helps in every complexity band" | Claude, AI chat, 16 December 2026 (claimed; see `ai-log/`) | **Holds, in this world** | Resolved rates are 8.4, 7.9 and 20.3 points higher for low, medium and high complexity (F2), and higher in all 45 groups of complexity, workload and category (check 3). This follows from rule 3; it is not evidence about real firms. |

## Checks

| Check | Method | Result |
|---|---|---|
| 1. Hidden figure recounted | `independent_check.py`: raw rows, no pandas, no generator settings | 7,581 of 11,362: matches |
| 2. Same figure by year | Same script, 2025 and 2026 separately | 67.5% and 65.9%: stable |
| 3. Is the human advantage an effect of case mix? | Same script, within 45 groups of complexity, workload and category | Human higher in 45 of 45 |
| 4. **Independent, by hand** | Spreadsheet filter on 3 March 2025 | All rows: [YOUR COUNT]. Automated: [YOUR COUNT]. Automated, unresolved, not escalated: [YOUR COUNT]. Code gives: [CODE COUNT] |
| Extra: anchors | `check_world.py` | 65.0% against 65%; 15.0% against 15%; 7.9% against 8% |

## What the data cannot tell us

- **Whether passing a failed complaint to a person fixes it.** No outcome is recorded after escalation. This matters most to the decision.
- **Whether staff targets cause poor resolution.** There is no target or staff column.
- **What real customers do.** The data shows what the rules in `planted.md` produce. Before acting, a real firm would need its own complaint records, including outcomes after handover.
