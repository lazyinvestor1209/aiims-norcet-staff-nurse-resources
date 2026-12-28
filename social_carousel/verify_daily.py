"""Validate 10 consecutive days of unique, correctly mixed posts, without publishing."""
from pathlib import Path
from datetime import datetime,timedelta
from collections import Counter
from zoneinfo import ZoneInfo
from publisher import fresh_state, choose, SLOTS, difficulty_plan, remember_questions, render
from question_bank import load_bank
from fact_bank import compile_facts, REL
import approved_template as theme

root=Path(__file__).resolve().parents[1]
# Every dynamically compiled reserve question must fit both its answer pair
# and (if Easy) the unanswered bonus card before it can reach the scheduler.
facts=compile_facts(root/REL)
for question in facts:
    assert len(render(question,1))==2
    if question.difficulty=="Easy":
        theme.question(5,3,question.label,question.stem,question.options,
                       question.subject,challenge=True,difficulty=question.difficulty)
print(f"Fact reserve: {len(facts)}; {dict(Counter(q.difficulty for q in facts))}; all templates passed.")
bank=load_bank(root)
ledger=fresh_state()
today=datetime.now(ZoneInfo("Asia/Kolkata")).date()
counts=Counter()
for offset in range(10):
    day=today+timedelta(days=offset)
    for h in SLOTS:
        questions, images=choose(bank,ledger,h,day)
        assert len(questions)==3 and len(images)==6
        assert tuple(q.difficulty for q in questions)==difficulty_plan(day,h)
        assert questions[-1].difficulty=="Easy"
        counts.update(q.difficulty for q in questions)
        remember_questions(ledger,questions,bank)
        print(f"{day} {h:02d}:00 IST: {', '.join(q.difficulty for q in questions)}; six rendered slides, unanswered Q3 followed by promotion.")
assert counts=={"Easy":90,"Medium":45,"Difficult":15},counts
assert len(set(ledger["used_ids"]))==150
assert len(set(ledger["used_stems"]))==152  # 150 new + 2 historical seed stems
print(f"Ten-day readiness check passed: {dict(counts)}; 150 unique questions, 60/30/10 mix.")
print(f"Eligible bank: {len(bank)}; classified totals: {dict(Counter(q.difficulty for q in bank))}")
