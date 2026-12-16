# FinFlow Payments – Synthetic Data Design

## Dataset information

- Company: FinFlow Payments 
- Dataset: Synthetic customer complaint records
- Number of records: 50,000
- Random seed: 20261207
- Period: 1 January 2025 – 30 November 2026
- Purpose: Examine complaint resolution, automation, workload and access to human support.

All records are artificially generated. They do not represent real customers or actual company performance.

## Deliberately introduced patterns

### 1. Complaint categories
Five complaint categories are generated: payment delays, refund problems, declined cards, suspected fraud and account access.

### 2. Complaint complexity
Complaints are assigned low, medium or high complexity. The resolution probability decreases as complexity increases.

### 3. Handling method
Complaints are assigned automated or human handling. The generator gives human-handled complaints a higher initial resolution probability.

### 4. Workload
Complaints are assigned low, normal or high workload. High workload reduces the resolution probability.

### 5. Automation and complexity interaction
Automated handling combined with high complexity receives an additional reduction in resolution probability.

### 6. Complaint category effects
Suspected fraud and account-access complaints receive additional reductions in resolution probability.

### 7. Customer support needs
Customers are assigned standard, language-support or accessibility-support needs. Non-standard support needs receive an additional reduction in resolution probability.

### 8. Repeat contact
Unresolved complaints have a higher probability of repeat contact than resolved complaints.

### 9. Response times
Automated complaints generally receive shorter first-response times than human-handled complaints.

### 10. Customer satisfaction
Resolved complaints generally receive higher satisfaction scores than unresolved complaints.

### 11. Human escalation
Human-handled complaints are recorded as escalated. Unresolved, high-complexity automated complaints are also marked for escalation.

## Randomness and limitations

The generator uses NumPy's random number generator with a fixed seed of 20261207. Random variation is used for complaint characteristics, resolution outcomes, response times, repeat contacts and satisfaction scores.

The dataset is designed for educational analysis. Its relationships are artificial and must not be presented as evidence about real payment companies or customers.

## Important distinction

Findings that directly reproduce these generator rules must be labelled as planted. Any proposed emergent finding must be investigated carefully and must not simply repeat a rule deliberately introduced by the generator.
## Amendment 1 – 16 December 2026 (before any analysis commit)

Firm renamed from FinFlow Payments to KOKKO (fictitious), because a real
FinTech product uses the name FinFlow. Language-support share changed from 17%
to 15% to match a published anchor. Code fences that stopped generator.py
running were removed. The seed is unchanged.

### Size of each rule (percentage points on an 82% base chance of resolution)
- Rule 2: medium complexity -10, high complexity -22. Reasoning: harder cases
  need more judgement.
- Rule 3: human handling +8. Reasoning: people can ask follow-up questions.
- Rule 4: high workload -10. Reasoning: less time and attention per case.
- Rule 5: automated and high complexity, a further -12. Reasoning: automation
  copes poorly with unusual cases.
- Rule 6: suspected fraud -8, account access -5. Reasoning: both need checks.
- Rule 7: language or accessibility support need -5. Reasoning: standard
  service does not fit every customer.
- Rule 8: repeat contact 65% if unresolved, 12% if resolved.
- Rule 9: typical (median) first response about 4.5 minutes automated, 20 human.
- Rule 10: satisfaction averages about 4.0 if resolved, 2.2 if unresolved,
  before rounding and limiting to 1-5.

### Mechanism missing from the original list
- Rule 12: unresolved complaints take longer: median recorded time about 33
  hours, against about 7.4 hours for resolved complaints.

### Realism
- Response and resolution times vary randomly (lognormal); satisfaction varies
  randomly (normal).
- Dates, category, complexity, support need, workload and handling method are
  drawn independently, so there is no planted trend over time.

## Amendment 2 – 16 December 2026 (before any analysis commit)

A small table of fictitious customer comments was added (`make_voices.py` writes
`data/voices.csv`, 120 rows). `generator.py` and `data/complaints.csv` are unchanged.

How comments are chosen:
- 60 comments come from automated, unresolved, never-escalated complaints where the
  customer made contact again and scored 1 or 2: 20 each for standard, language
  support and accessibility support. These comments are negative.
- 60 comments come from resolved complaints scored 4 or 5: 30 automated and 30
  human. These comments are positive.
- Wording comes from a short list of templates, so lines repeat. Comment counts are
  chosen by design and must not be read as a survey.

Deliberate gap: customers whose complaint was unresolved and who never made contact
again have no comments. Their silence is the voice this record does not contain.
