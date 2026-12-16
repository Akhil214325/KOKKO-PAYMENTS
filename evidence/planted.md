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
