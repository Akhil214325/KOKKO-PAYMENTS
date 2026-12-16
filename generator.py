"""
Synthetic Complaint Dataset for a FICTITIOUS payments firm (see world.md)
Creates 50,000 fictional complaint records.
Random seed: 20261207

All records are synthetic. They do not represent real customers.
"""

import os

import numpy as np
import pandas as pd

SEED = 20261207
N = 50000

# Published real-world figures that set three base rates (sources in the data card)
ANCHORS = {
    # Klarna press release, 27 Feb 2024: AI assistant handled two-thirds of chats
    "automated_share": 0.65,
    # CSO Census 2022 / NISRA joint publication: 15% of people aged 3+ used a
    # language other than English or Irish at home
    "language_support_share": 0.15,
    # CSO Census 2022 Profile 4: 8% had a long-lasting condition to a great extent
    "accessibility_support_share": 0.08,
}

rng = np.random.default_rng(SEED)

# Complaint categories
categories = [
    "Payment delay",
    "Refund problem",
    "Card declined",
    "Suspected fraud",
    "Account access"
]

category = rng.choice(
    categories,
    size=N,
    p=[0.25, 0.22, 0.18, 0.17, 0.18]
)

# Complaint complexity
complexity = rng.choice(
    ["Low", "Medium", "High"],
    size=N,
    p=[0.40, 0.40, 0.20]
)

# Customer support needs
support_need = rng.choice(
    ["Standard", "Language support", "Accessibility support"],
    size=N,
    p=[
        1 - ANCHORS["language_support_share"] - ANCHORS["accessibility_support_share"],
        ANCHORS["language_support_share"],
        ANCHORS["accessibility_support_share"],
    ]
)

# Workload experienced by the operations team
workload = rng.choice(
    ["Low", "Normal", "High"],
    size=N,
    p=[0.20, 0.55, 0.25]
)

# Handling method
handling = rng.choice(
    ["Automated", "Human"],
    size=N,
    p=[ANCHORS["automated_share"], 1 - ANCHORS["automated_share"]]
)

# Generate dates
start_date = pd.Timestamp("2025-01-01")
end_date = pd.Timestamp("2026-11-30")

days = (end_date - start_date).days
date_offsets = rng.integers(0, days + 1, size=N)

complaint_date = start_date + pd.to_timedelta(date_offsets, unit="D")

# Initial probability of successful resolution
resolution_probability = np.full(N, 0.82)

# Complexity reduces the chance of successful resolution
resolution_probability -= np.where(complexity == "Medium", 0.10, 0)
resolution_probability -= np.where(complexity == "High", 0.22, 0)

# High workload reduces the chance of successful resolution
resolution_probability -= np.where(workload == "High", 0.10, 0)

# Automated handling has different outcomes depending on complaint type
resolution_probability -= np.where(
    (handling == "Automated") & (complexity == "High"),
    0.12,
    0
)

# Human handling improves the chance of resolution
resolution_probability += np.where(handling == "Human", 0.08, 0)

# Some categories are more difficult to resolve
resolution_probability -= np.where(
    category == "Suspected fraud", 0.08, 0
)

resolution_probability -= np.where(
    category == "Account access", 0.05, 0
)

# Support needs can create additional barriers
resolution_probability -= np.where(
    support_need != "Standard", 0.05, 0
)

resolution_probability = np.clip(
    resolution_probability, 0.10, 0.98
)

resolved = rng.random(N) < resolution_probability

# Repeat contact is more likely when the complaint is unresolved
repeat_probability = np.where(resolved, 0.12, 0.65)
repeat_contact = rng.random(N) < repeat_probability

# Time to first response in minutes
first_response_minutes = np.where(
    handling == "Automated",
    rng.lognormal(mean=1.5, sigma=0.55, size=N),
    rng.lognormal(mean=3.0, sigma=0.65, size=N)
)

first_response_minutes = np.round(
    np.clip(first_response_minutes, 1, 1440), 1
)

# Time to final resolution in hours
resolution_hours = np.where(
    resolved,
    rng.lognormal(mean=2.0, sigma=0.8, size=N),
    rng.lognormal(mean=3.5, sigma=0.9, size=N)
)

resolution_hours = np.round(
    np.clip(resolution_hours, 0.1, 720), 2
)

# Customer satisfaction score from 1 to 5
satisfaction = np.where(
    resolved,
    rng.normal(4.0, 0.7, size=N),
    rng.normal(2.2, 0.8, size=N)
)

satisfaction = np.rint(
    np.clip(satisfaction, 1, 5)
).astype(int)

# Human escalation
human_escalation = np.where(
    handling == "Human",
    "Yes",
    np.where(
        (complexity == "High") & (~resolved),
        "Yes",
        "No"
    )
)

# Create dataset
df = pd.DataFrame({
    "complaint_id": [f"FF{i:06d}" for i in range(1, N + 1)],
    "complaint_date": complaint_date,
    "complaint_category": category,
    "complexity": complexity,
    "support_need": support_need,
    "workload": workload,
    "handling_method": handling,
    "first_response_minutes": first_response_minutes,
    "resolved": resolved,
    "repeat_contact": repeat_contact,
    "resolution_hours": resolution_hours,
    "customer_satisfaction": satisfaction,
    "human_escalation": human_escalation
})

# Save reproducible CSV
os.makedirs("data", exist_ok=True)
df.to_csv("data/complaints.csv", index=False, lineterminator="\n")

print("Synthetic dataset created successfully.")
print("Number of records:", len(df))
print("Number of columns:", len(df.columns))
print("Dataset saved as data/complaints.csv")
print("Seed:", SEED)
print("\nResolution summary:")
print(df.groupby("handling_method")["resolved"].mean())
