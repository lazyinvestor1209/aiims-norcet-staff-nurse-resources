"""Validate two full days of unique, correctly mixed posts without publishing."""
from pathlib import Path
from datetime import datetime,timedelta
from collections import Counter
from zoneinfo import ZoneInfo
from publisher import fresh_state, choose, SLOTS, difficulty_plan, remember_questions
from question_bank import load_bank

root=Path(__file__).resolve().parents[1]
bank=load_bank(root)
ledger=fresh_state()
today=datetime.now(ZoneInfo("Asia/Kolkata")).date()
counts=Counter()
for day in (today,today+timedelta(days=1)):
    for h in SLOTS:
        questions, images=choose(bank,ledger,h,day)
        assert len(questions)==3 and len(images)==5
        assert tuple(q.difficulty for q in questions)==difficulty_plan(day,h)
        assert questions[-1].difficulty=="Easy"
        counts.update(q.difficulty for q in questions)
        remember_questions(ledger,questions)
        print(f"{day} {h:02d}:00 IST: {', '.join(q.difficulty for q in questions)}; five rendered slides, final unanswered challenge.")
assert counts=={"Easy":18,"Medium":9,"Difficult":3},counts
assert len(set(ledger["used_ids"]))==30
assert len(set(ledger["used_stems"]))==32  # 30 new + 2 historical seed stems
print(f"Two-day readiness check passed: {dict(counts)}; 30 unique questions, 60/30/10 mix.")
print(f"Eligible bank: {len(bank)}; classified totals: {dict(Counter(q.difficulty for q in bank))}")
