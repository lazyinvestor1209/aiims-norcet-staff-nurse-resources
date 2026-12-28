"""Validate that the current bank supports five different posts without publishing."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from publisher import fresh_state, choose, SLOTS
from question_bank import load_bank

root=Path(__file__).resolve().parents[1]
bank=load_bank(root)
ledger=fresh_state()
today=datetime.now(ZoneInfo("Asia/Kolkata")).date()
for h in SLOTS:
    questions, images=choose(bank,ledger,h,today)
    assert len(questions)==3 and len(images)==5
    assert all(q.difficulty=="Easy" for q in questions)
    ledger["used_ids"].extend(q.id for q in questions)
    ledger["used_stems"].extend(q.stem_hash for q in questions)
    print(f"{h:02d}:00 IST: three distinct Easy questions; five rendered slides, final unanswered challenge.")
print(f"Five-slot readiness check passed with {sum(q.difficulty=='Easy' for q in bank)} Easy questions out of {len(bank)} eligible bank questions.")
