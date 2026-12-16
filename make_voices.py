"""Writes data/voices.csv: 120 FICTITIOUS customer comments, each tied to a complaint_id.
Run after generator.py: python3 make_voices.py. How comments are chosen: planted.md, Amendment 2."""
import pandas as pd

SEED = 20261207
df = pd.read_csv("data/complaints.csv")
auto = df.handling_method == "Automated"
left = auto & ~df.resolved & (df.human_escalation == "No") & df.repeat_contact & (df.customer_satisfaction <= 2)
happy = df.resolved & (df.customer_satisfaction >= 4)

GROUPS = [
    (left & (df.support_need == "Standard"), 20, [
        "The reply came in minutes. The answer never came at all.",
        "I had to get in touch again and start from the beginning.",
        "Please get rid of the bot. I want a person every time.",
        "It kept sending me the same steps. I had already done them.",
        "Nobody told me my complaint was still open. I found out by asking.",
    ]),
    (left & (df.support_need == "Language support"), 20, [
        "English is my second language. I could not explain the problem to the machine.",
        "I did not understand the reply and there was nobody to ask.",
        "Let me write in my own language, or let me talk to someone patient.",
        "I used a translator app for every message. It still did not help me.",
    ]),
    (left & (df.support_need == "Accessibility support"), 20, [
        "My screen reader could not follow the chat. I needed a phone call.",
        "The chat closed before I could finish typing.",
        "I asked for a person because of my disability and got the same menu again.",
        "Do not make me explain my condition twice. Just let me reach someone.",
    ]),
    (auto & happy, 30, [
        "Quick and simple. I did not need to speak to anyone.",
        "Sorted while I was on the bus.",
        "The automatic reply told me exactly what to do.",
    ]),
    (~auto & happy, 30, [
        "It took longer to get a reply, but the person understood the problem.",
        "She asked one question and fixed it.",
        "I felt listened to.",
    ]),
]
rows = []
for mask, n, lines in GROUPS:
    ids = df[mask].sample(n=n, random_state=SEED).complaint_id.sort_values()
    rows += [(cid, lines[i % len(lines)], "fictitious") for i, cid in enumerate(ids)]

voices = pd.DataFrame(rows, columns=["complaint_id", "comment", "label"])
assert voices.complaint_id.is_unique and voices.complaint_id.isin(df.complaint_id).all()
voices.to_csv("data/voices.csv", index=False, lineterminator="\n")
print("Saved data/voices.csv:", len(voices), "fictitious comments")
